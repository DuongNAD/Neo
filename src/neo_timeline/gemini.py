"""Gọi Gemini thay cho Claude: thẳng tới Google, hoặc qua một router kiểu OpenAI.

Khoá API đọc từ file `.env` hoặc biến môi trường, không bao giờ in ra hay ghi vào báo cáo.
Có nhiều khoá thì khoá này hết lượt sẽ chuyển sang khoá kế tiếp. Google tính hạn mức theo dự
án, nên nhiều khoá của cùng một dự án không cho thêm lượt.

Tìm trên mạng: gói miễn phí của Gemini không có Google Search, nên mặc định việc này vẫn do
Claude làm. Đặt NEO_TIM_MANG=gemini nếu dùng khoá trả phí.
"""

import base64
import copy
import json
import mimetypes
import os
import re
import time
import urllib.error
import urllib.request
from collections.abc import Sequence
from pathlib import Path

from .ai import TALK_COST, WEB_COST, AIError, Assistant

EFFORT = "low"
MODEL = "gemini-helium"  # bản nhanh và rẻ của Gemini 4, vẫn có mức suy nghĩ thấp
GOOGLE = "https://generativelanguage.googleapis.com/v1beta/interactions"
PRICES = {"gemini-helium": (1.5, 7.5), "gemini-4-neon": (3.0, 15.0)}  # USD mỗi triệu token vào, ra (12/2026)
PAUSE = 2  # giây, nghỉ khi máy chủ báo quá tải rồi mới hỏi tiếp
PATIENCE, MAX_HANGS = 120, 4  # lúc Google quá tải có lượt treo mãi: chờ ngần này giây rồi hỏi lại, tối đa mấy lần
KEY_FIELDS = ("NEO_GEMINI_KEYS", "API_KHAC")  # các mục trong .env có thể chứa khoá Gemini
NEXT_KEY = {400, 401, 402, 403, 429, 503}  # khoá sai, hết tiền, hết lượt hoặc quá tải: thử khoá kế tiếp


def settings(path: Path = Path(".env")) -> dict[str, str]:
    """Các mục NEO_... trong `.env`; biến môi trường được ưu tiên hơn.

    Khoá Gemini có thể nằm ở nhiều mục và mỗi khoá một dòng: tất cả được gộp lại, bỏ khoá trùng.
    """
    found, name = {}, ""
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            if match := re.match(r"\s*(?:export\s+)?([A-Z][A-Z0-9_]*)\s*=(.*)", line):
                name = match[1]
                found[name] = match[2].strip().strip("\"'")
            elif name:  # dòng nối tiếp của mục ở trên
                found[name] += "," + line.strip().strip("\"',")
    merged = found | dict(os.environ)
    if keys := split_keys(",".join(merged.get(field, "") for field in KEY_FIELDS)):
        merged["NEO_GEMINI_KEYS"] = ",".join(keys)
    return {k: v for k, v in merged.items() if k.startswith("NEO_") and v}


def split_keys(text: str) -> list[str]:
    """Tách danh sách khoá, bỏ khoá trùng mà vẫn giữ thứ tự."""
    return list(dict.fromkeys(k for k in re.split(r"[,;\s\"']+", text) if k))


def fits(data, schema: dict) -> bool:
    """Kiểm dữ liệu có đúng khuôn không, vì không phải router nào cũng ép model theo khuôn."""
    if "anyOf" in schema:
        return any(fits(data, option) for option in schema["anyOf"])
    if "enum" in schema:
        return data in schema["enum"]
    kind = schema.get("type")
    if kind == "object":
        return isinstance(data, dict) and all(
            name in data and fits(data[name], part) for name, part in schema.get("properties", {}).items()
        )
    if kind == "array":
        return isinstance(data, list) and all(fits(item, schema.get("items", {})) for item in data)
    if kind in ("number", "integer"):
        return isinstance(data, int if kind == "integer" else (int, float)) and not isinstance(data, bool)
    return isinstance(data, {"string": str, "boolean": bool, "null": type(None)}.get(kind, object))


NO_FILTER = "tra trực tiếp bằng Gemini chưa hỗ trợ --chan, hãy tắt NEO_TIM_MANG=gemini khi thử mù"


class Gemini(Assistant):
    def __init__(self, cache: Path, effort: str, config: dict[str, str], searcher: Assistant, open_url=urllib.request.urlopen):
        router = config.get("NEO_ROUTER_URL", "").rstrip("/")
        self.keys = split_keys(config.get("NEO_ROUTER_KEYS" if router else "NEO_GEMINI_KEYS", ""))
        if not self.keys:
            raise ValueError(f"chưa có khoá nào: hãy điền {'NEO_ROUTER_KEYS' if router else 'NEO_GEMINI_KEYS'} vào file .env")
        super().__init__(cache, config.get("NEO_GEMINI_MODEL", MODEL), effort)
        self.router, self.searcher, self._open = router, searcher, open_url
        self.own_search = config.get("NEO_TIM_MANG") == "gemini" and not router

    def agent(self, number: int) -> "Gemini":
        """Mỗi agent bắt đầu bằng một khoá riêng; chi phí và số lượt vẫn cộng chung."""
        helper, shift = copy.copy(self), number % len(self.keys)
        helper.keys = self.keys[shift:] + self.keys[:shift]
        return helper

    def _call(self, prompt: str, schema: dict, web: bool, images: Sequence[Path]) -> tuple[dict, float, dict]:
        if web and self.blocked and self.own_search:
            raise AIError(NO_FILTER)
        if web and not self.own_search:
            if self.blocked != getattr(self.searcher, "blocked", ()):
                raise AIError("hai bộ lọc tên miền không khớp, dừng tra mạng")
            before = self.searcher.cost
            data = self.searcher.ask(prompt, schema, web=True)
            return data, self.searcher.cost - before, {}
        pictures = [(mimetypes.guess_type(p.name)[0] or "image/jpeg", base64.b64encode(p.read_bytes()).decode()) for p in images]
        body = self._router_body(prompt, schema, pictures) if self.router else self._google_body(prompt, schema, web, pictures)
        text, cost = self._read(self._send(body), web)
        match = re.search(r"\{.*\}", text, re.S)  # vài router bọc JSON trong khối ```
        try:
            data = json.loads(match[0]) if match else None
        except json.JSONDecodeError:
            data = None
        if not fits(data, schema):
            with self._lock:
                self.cost += cost
            raise AIError(f"{self.model} trả lời sai khuôn: {text[:200]}")
        return data, cost, {}

    def _google_body(self, prompt: str, schema: dict, web: bool, pictures: list[tuple[str, str]]) -> dict:
        body = {
            "model": self.model,
            "input": [{"type": "text", "text": prompt}] + [{"type": "image", "mime_type": m, "data": d} for m, d in pictures],
            "generation_config": {"thinking_level": self.effort},
            "response_format": {"type": "text", "mime_type": "application/json", "schema": schema},
            "store": False,  # không để Google lưu lại lượt hỏi
        }
        return body | ({"tools": [{"type": "google_search"}, {"type": "url_context"}]} if web else {})

    def _router_body(self, prompt: str, schema: dict, pictures: list[tuple[str, str]]) -> dict:
        text = f"{prompt}\n\nChỉ trả về một đối tượng JSON đúng khuôn sau:\n{json.dumps(schema, ensure_ascii=False)}"
        parts = [{"type": "text", "text": text}]
        parts += [{"type": "image_url", "image_url": {"url": f"data:{m};base64,{d}"}} for m, d in pictures]
        return {
            "model": self.model,
            "messages": [{"role": "user", "content": parts}],
            "reasoning_effort": self.effort,
            "response_format": {"type": "json_schema", "json_schema": {"name": "tra_loi", "schema": schema}},
        }

    def _send(self, body: dict) -> dict:
        """Thử lần lượt từng khoá; lượt nào treo thì bỏ. Khoá nào dùng được thì lần sau dùng tiếp khoá đó."""
        problems, hangs = [], 0
        while len(problems) - hangs < len(self.keys) and hangs < MAX_HANGS:
            key = self.keys[0]
            auth = {"Authorization": f"Bearer {key}"} if self.router else {"x-goog-api-key": key, "Api-Revision": "2026-05-20"}
            request = urllib.request.Request(
                f"{self.router}/chat/completions" if self.router else GOOGLE,
                data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json", "User-Agent": "neo-timeline"} | auth,
            )
            try:
                with self._open(request, timeout=PATIENCE) as response:
                    return json.load(response)
            except urllib.error.HTTPError as error:
                reason = error.read().decode("utf-8", "replace")
                for secret in self.keys:
                    reason = reason.replace(secret, "[khoá]")
                problems.append(f"lượt {len(problems) + 1}: lỗi {error.code}, {' '.join(reason.split())[:200]}")
                if error.code not in NEXT_KEY:
                    break
                self.keys.append(self.keys.pop(0))
                if error.code == 503:
                    time.sleep(PAUSE)
            except TimeoutError:
                hangs += 1
                problems.append(f"lượt {len(problems) + 1}: chờ {PATIENCE} giây không có trả lời")
                self.keys.append(self.keys.pop(0))
            except urllib.error.URLError as error:
                raise AIError(f"không nối được tới {self.router or 'Google'}: {error}") from None
        raise AIError(f"{self.model} không trả lời. " + "; ".join(problems))

    def _read(self, answer: dict, web: bool = False) -> tuple[str, float]:
        usage = answer.get("usage") or {}
        if self.router:
            text = ((answer.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
            read, written = usage.get("prompt_tokens") or 0, usage.get("completion_tokens") or 0
        else:
            parts = [c for step in answer.get("steps", []) if step.get("type") == "model_output" for c in step.get("content", [])]
            text = "".join(c.get("text", "") for c in parts if c.get("type") == "text")
            read, written = usage.get("total_input_tokens") or 0, (usage.get("total_output_tokens") or 0) + (usage.get("total_thought_tokens") or 0)
        # Không biết giá thì thà tính dư. Tính 0 đồng là báo miễn phí, và trần chi tiêu không bao giờ chặn lại.
        price_in, price_out = PRICES.get(self.model) or map(max, zip(*PRICES.values()))
        cost = (read * price_in + written * price_out) / 1e6
        if not read + written:
            cost = WEB_COST if web else TALK_COST
            self.guess(cost, f"máy chủ không báo số token nên tính {cost:g} USD mỗi lượt")
        elif self.model not in PRICES:
            self.guess(cost, f"chưa biết giá của {self.model} nên tính theo giá cao nhất trong bảng giá")
        return text, cost
