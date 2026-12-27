"""Gọi AI qua Claude Code trên máy, chạy không tương tác, dùng đăng nhập sẵn có. Gemini nằm ở `gemini.py`.

Mỗi lượt gọi chỉ được một loại công cụ. Lượt xem ảnh không được lên mạng, lượt lên mạng
không được xem ảnh, nên nội dung lạ trên web không thể lấy ảnh của người dùng ra ngoài.
Câu trả lời được lưu lại, nên chạy lại cùng một vụ không tốn thêm lượt gọi.
"""

import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
from collections.abc import Sequence
from pathlib import Path

from . import journal, keep, search_guard

MODEL = "claude-opus-5-6"
EFFORT = "high"
EFFORTS = ["low", "medium", "high"]
TOTAL = 5.0  # USD theo giá API, trần cho cả vụ
SHARE = 0.2  # một lượt gọi không được tốn quá chừng này của trần
TIMEOUT = 900  # giây
TALK_COST = 0.1  # USD, như dòng dưới nhưng cho một lượt không lên mạng
WEB_COST = 0.2  # USD, đoán ban đầu cho một lượt tra mạng, để tính cả các lượt đang chạy dở; gặp lượt đắt hơn thì lấy theo lượt đó
SEEN = 60_000  # ký tự, phần giữ lại của mỗi kết quả tìm hay trang đã mở


# Các mảnh để ghép khuôn JSON mà AI phải trả lời đúng.
TEXT, NUMBER, WHOLE = {"type": "string"}, {"type": "number"}, {"type": "integer"}


def record(**properties) -> dict:
    return {"type": "object", "properties": properties, "required": list(properties), "additionalProperties": False}


def maybe(schema: dict) -> dict:
    return {"anyOf": [schema, {"type": "null"}]}


def many(items: dict) -> dict:
    return {"type": "array", "items": items}


def choice(options) -> dict:
    return {"type": "string", "enum": list(options)}


class AIError(RuntimeError):
    pass


class Leaked(AIError):
    """Kết quả tìm có trang bị cấm nên câu trả lời bị bỏ. Lỗi do công cụ chứ không do câu hỏi, nên hỏi lại thì có thể dùng được."""


def guessed_cost(ai) -> str:
    """Phần nào của chi phí chỉ là ước tính và vì sao, viết tiếp được vào sau số USD. Biết giá của mọi lượt thì để trống."""
    parts = [f"{usd:.2f} USD là ước tính vì {why}" for why, usd in getattr(ai, "guessed", {}).items()]
    return f", trong đó {' và '.join(parts)}" if parts else ""


class Assistant:
    def __init__(
        self, cache: Path, model: str = MODEL, effort: str = EFFORT, total: float = TOTAL, run=subprocess.run,
    ):
        self.cache, self.model, self.effort, self.total, self._run = cache, model, effort, total, run
        self.reserve = 0.0  # phần của trần để dành cho việc về sau, tra mạng không được tiêu vào
        self.journal: list[dict] = []  # việc đã giao, phần suy nghĩ và câu trả lời, theo thứ tự
        self._lock = threading.Condition()
        self.blocked: tuple[str, ...] = ()  # tên miền không được mở, để vụ thử không tra ra bài kể gốc
        self._spent = {"cost": 0.0, "calls": 0, "searching": 0, "held": 0.0, "talk": TALK_COST, "web": WEB_COST, "guessed": {}}  # dùng chung giữa các agent của một vụ
        self.used: dict[str, dict] = {}  # mọi câu trả lời đã dùng trong vụ này, để ghi vào hồ sơ

    @property
    def cost(self) -> float:
        return self._spent["cost"]

    @cost.setter
    def cost(self, value: float) -> None:
        self._spent["cost"] = value

    @property
    def calls(self) -> int:
        return self._spent["calls"]

    @calls.setter
    def calls(self, value: int) -> None:
        self._spent["calls"] = value

    @property
    def guessed(self) -> dict[str, float]:
        """Phần của `cost` không biết giá thật nên chỉ ước tính: lý do -> số USD."""
        return self._spent["guessed"]

    def guess(self, cost: float, why: str) -> None:
        """Đánh dấu một khoản chỉ là ước tính. Nơi gọi vẫn cộng nó vào `cost`, để trần chặn được như với tiền thật."""
        with self._lock:
            self.guessed[why] = self.guessed.get(why, 0.0) + cost

    def agent(self, number: int) -> "Assistant":
        """Agent thứ `number` trong nhóm. Claude dùng chung một đăng nhập nên mọi agent là một."""
        return self

    def key(self, prompt: str, schema: dict, web: bool, images: Sequence[Path]) -> str:
        parts = [self.model, self.effort, prompt, json.dumps(schema, sort_keys=True), str(web)]
        parts += [hashlib.sha256(p.read_bytes()).hexdigest() for p in images]
        if web and self.blocked:  # câu trả lời tra được lúc chưa cấm có thể lấy từ chính trang đang bị cấm
            parts.append("chan " + " ".join(sorted(set(self.blocked))))
        return hashlib.sha256(chr(0).join(parts).encode()).hexdigest()[:24]

    def ask(self, prompt: str, schema: dict, *, web: bool = False, images: Sequence[Path] = ()) -> dict:
        """Trả về dữ liệu đúng `schema`."""
        if web and images:
            raise ValueError("một lượt không được vừa xem ảnh vừa lên mạng")
        key = self.key(prompt, schema, web, images)
        entry = {"viec": journal.task(prompt)}
        self.journal.append(entry)  # ghi ngay lúc giao, vì nhiều lượt chạy cùng lúc
        try:
            data = self._ask(self.cache / f"{key}.json", prompt, schema, web, images, entry)
        except AIError as error:
            self.used[key] = {"loi": str(error)}  # chạy lại phải gặp đúng lỗi này thì mới ra kết quả cũ
            entry["loi"] = str(error)
            raise
        self.used[key] = {"tra_loi": json.loads(json.dumps(data))}
        entry["tra_loi"] = self.used[key]["tra_loi"]
        return data

    def _ask(self, saved: Path, prompt: str, schema: dict, web: bool, images: Sequence[Path], entry: dict) -> dict:
        thoughts = saved.with_suffix(".nghi.json")
        if (data := keep.load(saved)) is not None:
            entry |= keep.load(thoughts, {})
            return data
        kind = "web" if web else "talk"
        with self._lock:
            if web and self.reserve and self.cost + self._spent["web"] * (self._spent["searching"] + 1) > self.total * (1 - self.reserve):
                raise AIError(f"ngừng tra mạng, để dành {self.reserve * self.total:.1f} USD cho các bước sau; chạy lại sẽ tra tiếp")
            # Gần chạm trần thì chờ các lượt đang chạy xong đã, để nhiều lượt cùng lúc không cùng nhau vượt trần.
            while self._spent["held"] > 1e-9 and self.cost + self._spent["held"] + self._spent[kind] > self.total:
                self._lock.wait()
            if self.cost >= self.total:
                raise AIError(f"đã dùng hết {self.total:g} USD{' (có phần chỉ là ước tính)' if self.guessed else ''} cho vụ này; chạy lại sẽ tiếp từ chỗ dừng")
            held = self._spent[kind]
            self._spent["held"] += held
            self._spent["searching"] += web
        try:
            data, cost, notes = self._call(prompt, schema, web, images)
            with self._lock:
                self._spent[kind] = max(self._spent[kind], cost)
                self.calls += 1
                self.cost += cost
        finally:
            with self._lock:
                self._spent["searching"] -= web
                self._spent["held"] -= held
                self._lock.notify_all()
        if seen := notes.pop("thay", None):
            keep.save(saved.with_suffix(".web.json"), seen, indent=1)  # để về sau soát được AI có vớ phải bài kể gốc hay bản chép lại của nó không
        entry |= notes | {"usd": cost}
        if notes:
            keep.save(thoughts, notes, indent=1)
        keep.save(saved, data, indent=1)
        return data

    def _call(self, prompt: str, schema: dict, web: bool, images: Sequence[Path]) -> tuple[dict, float, dict]:
        """Một lượt gọi thật. Trả về dữ liệu, số USD đã tốn và phần suy nghĩ kèm những thứ đã tra."""
        tools = ["WebSearch", "WebFetch"] if web else ["Read"] if images else []
        with tempfile.TemporaryDirectory() as folder:  # thư mục trống, AI không thấy file nào khác
            for number, image in enumerate(images, 1):
                name = f"anh_{number}{image.suffix.lower()}"
                shutil.copy(image, Path(folder) / name)
                prompt += f"\nẢnh {number}: ./{name}"
            budget = min(SHARE * self.total, self.total - self.cost)
            if budget <= 0:
                raise AIError("đã dùng hết ngân sách cho vụ này")
            command = [
                "claude", "-p", "--model", self.model, "--effort", self.effort, "--json-schema", json.dumps(schema),
                "--output-format", "stream-json", "--verbose", "--thinking-display", "summarized",
                "--restricted", "--strict-mcp-config", "--no-session-persistence", "--permission-prompts", "none",
                "--max-budget-usd", f"{budget:g}", "--tools", ",".join(tools),
            ]
            if tools:
                command += ["--allowedTools", ",".join(tools)]
            if web and self.blocked:
                command += ["--disallowedTools", ",".join(f"WebFetch(domain:{site})" for site in self.blocked), "--settings", _filter(self.blocked)]
            try:
                # Lượt không dùng công cụ chỉ hỏi một lần, nên ghi bộ nhớ đệm là trả thêm tiền mà không bao giờ đọc lại.
                quiet = None if tools else os.environ | {"DISABLE_PROMPT_CACHING": "1"}
                done = self._run(
                    command, input=prompt, capture_output=True, text=True, encoding="utf-8", cwd=folder, timeout=TIMEOUT, env=quiet
                )
            except FileNotFoundError:
                raise AIError("không thấy lệnh 'claude'. Hãy cài Claude Code rồi đăng nhập") from None
            except subprocess.TimeoutExpired:
                raise AIError(f"AI không trả lời trong {TIMEOUT} giây") from None
        answer, notes = _read_stream(done.stdout)
        if answer is None:
            raise AIError(f"AI trả lời không đọc được: {(done.stderr or done.stdout)[-300:]}")
        data = answer.get("structured_output")
        if answer.get("is_error") or not isinstance(data, dict):
            with self._lock:
                self.cost += answer.get("total_cost_usd") or 0  # lượt hỏng vẫn tốn tiền
            raise AIError(f"AI dừng giữa chừng ({answer.get('subtype')}): {str(answer.get('result'))[:300]}")
        if web and self.blocked and _shown(done.stdout, self.blocked):
            with self._lock:
                self.cost += answer.get("total_cost_usd") or 0
            raise Leaked("kết quả tìm có trang bị cấm, nên bỏ câu trả lời này")
        if web and (seen := _seen(done.stdout)):
            notes["thay"] = seen
        return data, answer.get("total_cost_usd") or 0, notes


def _filter(sites: Sequence[str]) -> str:
    """Cài đặt để Claude Code lọc tên miền bị cấm khỏi mọi lượt tìm, chứ không trông vào việc AI tự nhớ."""
    parts = [sys.executable, search_guard.__file__, *sites]
    line = subprocess.list2cmdline(parts) if os.name == "nt" else shlex.join(parts)
    return json.dumps({"hooks": {"PreToolUse": [{"matcher": "WebSearch", "hooks": [{"type": "command", "command": line}]}]}})


def _events(text: str):
    """Từng sự kiện mà `claude` in ra, mỗi dòng một cái."""
    for line in text.splitlines():
        try:
            yield json.loads(line)
        except json.JSONDecodeError:
            continue


def _blocks(text: str):
    """Từng khối nội dung trong chuỗi sự kiện đó."""
    for event in _events(text):
        blocks = (event.get("message") or {}).get("content") if event.get("type") in ("assistant", "user") else None
        yield from (b for b in (blocks if isinstance(blocks, list) else []) if isinstance(b, dict))


def _seen(text: str) -> list[dict]:
    """Mọi lượt tìm và mở trang, kèm đúng thứ mà công cụ trả về cho AI."""
    asked, found = {}, []
    for block in _blocks(text):
        if block.get("type") == "tool_use" and block.get("name") in ("WebSearch", "WebFetch"):
            asked[block["id"]] = {"cong_cu": block["name"], "hoi": block["input"].get("query") or block["input"].get("url") or ""}
        elif block.get("tool_use_id") in asked:
            shown = block.get("content")
            found.append(asked[block["tool_use_id"]] | {"ra": (shown if isinstance(shown, str) else json.dumps(shown, ensure_ascii=False))[:SEEN]})
    return found


def _shown(text: str, sites: Sequence[str]) -> bool:
    """Có địa chỉ thuộc tên miền bị cấm trong thứ công cụ trả về, trang AI định mở hay câu trả lời không. Để chắc bộ lọc có chạy thật."""
    looked, address = set(), re.compile(r"https?://(?:[\w-]+\.)*(?:" + "|".join(map(re.escape, sites)) + r")\.?(?![\w.-])", re.IGNORECASE)
    if any(e.get("type") == "result" and address.search(json.dumps(e.get("structured_output"), ensure_ascii=False)) for e in _events(text)):
        return True
    for block in _blocks(text):
        if block.get("type") == "tool_use" and block.get("name") in ("WebSearch", "WebFetch"):
            if block["name"] == "WebFetch" and address.search(block.get("input", {}).get("url", "")):
                return True
            looked.add(block["id"])
        elif block.get("tool_use_id") in looked and address.search(json.dumps(block.get("content"), ensure_ascii=False)):
            return True
    return False


def _read_stream(text: str) -> tuple[dict | None, dict]:
    """Tách dòng kết quả, phần tóm tắt suy nghĩ và những thứ đã tra khỏi chuỗi sự kiện mà `claude` in ra."""
    answer, thoughts, looked = None, [], []
    for line in text.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "result":
            answer = event
        elif event.get("type") == "assistant":
            for block in event["message"]["content"]:
                if block["type"] == "thinking" and block["thinking"].strip():
                    thoughts.append(block["thinking"].strip())
                elif block["type"] == "tool_use" and (target := block["input"].get("query") or block["input"].get("url")):
                    looked.append(target)
    return answer, {k: v for k, v in (("nghi", "\n\n".join(thoughts)), ("tim", looked)) if v}
