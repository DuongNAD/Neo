"""Đọc phiếu khảo cứu ngoại tuyến. Tách đối chiếu văn bản khỏi kiểm tra niên đại."""

import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

from . import axis, captures, counts, logic
from .canchi import CAN, CHI, can_chi, is_valid_can_chi

RELATIONS = {
    "before": "có năm sớm hơn", "not_after": "không muộn hơn", "same": "cùng năm", "gap": "cách năm",
    "related": "liên quan", "supports": "ủng hộ", "challenges": "phản bác",
    "copy": "chép từ", "above": "nằm trên",
    "range": "cách trong một khoảng",
}
TOP = {"version", "title", "question", "hypothesis", "limits", "notes", "records", "links", "unit", "start", "end", "target", "speed", "focus", "counts"}
COMMON = {"id", "kind", "source", "locator", "quote", "note", "verification", "scenario", "basis"}
RECORD = COMMON | {"title", "place", "person", "context", "method", "family", "low", "high", "cycle", "track", "stage", "format",
                   "routeRole", "lat", "lon", "radius", "stay", "photoOffset", "timeOf"}
LINK = COMMON | {"from", "to", "gap", "minimum", "maximum"}


def _unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"khóa JSON bị lặp {key!r}")
        obj[key] = value
    return obj


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique)


def _distance(value, field):
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    if not re.fullmatch(r"-?[0-9]{1,7}", str(value).strip()):
        raise ValueError(f"{field} cần số nguyên tối đa 7 chữ số")
    number = int(value)
    if number < 0:
        raise ValueError(f"{field} cần khoảng cách không âm")
    return number


def _fields(data, allowed, where, unit):
    if not isinstance(data, dict) or set(data) - allowed:
        raise ValueError(f"{where} sai định dạng hoặc có trường lạ")
    out = {}
    for k, v in data.items():
        if k in ("version", "records", "links", "counts"):
            continue
        if k in ("low", "high", "start", "end"):
            out[k] = axis.moment(v, unit, f"{where}.{k}")
        elif k in ("gap", "minimum", "maximum"):
            out[k] = _distance(v, f"{where}.{k}")
        elif k in ("lat", "lon", "radius", "speed", "stay") and type(v) in (int, float):
            out[k] = v
        elif v is not None:
            if not isinstance(v, str):
                raise ValueError(f"{where}.{k} cần văn bản")
            out[k] = v.strip()
    return out


def parse(data):
    unit = data.get("unit") if isinstance(data, dict) else None
    if unit not in (None, "", *axis.LABELS):
        raise ValueError("đơn vị cần là year, day hoặc minute")
    unit = unit or "year"
    header = _fields(data, TOP, "phiếu", unit)
    header["unit"] = unit
    if header.get("start") is not None and header.get("end") is not None and header["start"] > header["end"]:
        raise ValueError("phạm vi xem bị đảo đầu và cuối")
    if type(data.get("version")) is not int or data["version"] != 1:
        raise ValueError("cần phiếu Neo phiên bản 1")
    rows, links, used = {}, {}, set()
    for key, schema, target in (("records", RECORD, rows), ("links", LINK, links)):
        items = data.get(key, [])
        if not isinstance(items, list) or len(items) > (200 if key == "records" else 600):
            raise ValueError(f"danh sách {key} không hợp lệ hoặc quá dài")
        for i, item in enumerate(items, 1):
            row = _fields(item, schema, f"{key}[{i}]", unit)
            code = row.get("id", "")
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,31}", code) or code in used:
                raise ValueError(f"mã thiếu, lặp hoặc không hợp lệ {code!r}")
            used.add(code)
            if row.get("format") not in (None, "", "log", "media"):
                raise ValueError(f"{code} có định dạng nguồn lạ")
            if row.get("format") == "media" and unit != "minute":
                raise ValueError(f"{code} cần phiếu theo phút để đọc giờ ảnh hoặc video")
            if row.get("routeRole") not in (None, "", "depart", "arrive", "via"):
                raise ValueError(f"{code} có vai trò di chuyển lạ")
            if row.get("timeOf") not in (None, "", "event", "report"):
                raise ValueError(f"{code} cần timeOf là event hoặc report")
            target[code] = row
            cycle = row.get("cycle")
            if cycle and not (re.fullmatch(f"[{CAN}][{CHI}]", cycle) and is_valid_can_chi(cycle)):
                raise ValueError(f"{code} cần một cặp can chi chữ Hán hợp lệ")
    header["counts"] = counts.parse(data.get("counts", []), unit, used)
    return header, rows, links


def span(row):
    """Giờ báo tin chỉ cho biết sự việc không muộn hơn lúc ấy. Đừng coi đó là giờ xảy ra."""
    return (None if row.get("timeOf") == "report" else row.get("low"), row.get("high"))


def analyze(rows, links, *, extra=(), clocks=None):
    warnings, relations = [], []
    bounds = {code: span(row) for code, row in rows.items()}
    for label, row in links.items():
        a, b, kind = (row.get(k) for k in ("from", "to", "kind"))
        if kind and kind not in RELATIONS:
            raise ValueError(f"{label} có loại liên kết lạ")
        if any(endpoint and endpoint not in rows for endpoint in (a, b)):
            raise ValueError(f"{label} trỏ tới mã không có trong phiếu")
        if not (kind and a and b) or (kind == "gap" and row.get("gap") is None) or (
            kind == "range" and row.get("minimum") is None and row.get("maximum") is None
        ):
            warnings.append(f"{label} chưa đủ thông tin, giữ ở dạng nháp")
            continue
        if a == b:
            raise ValueError(f"{label} cần hai mục khác nhau")
        if kind == "range":
            relations.append((label, a, b, (row.get("minimum") or 0, row.get("maximum"))))
        elif kind in ("same", "gap", "before", "not_after"):
            gap = {"same": 0, "before": None, "not_after": "not_after", "gap": row.get("gap")}[kind]
            relations.append((label, a, b, gap))
    return logic.solve(bounds, [*relations, *extra], clocks=clocks), warnings


def _year(y):
    return f"{-y} TCN" if y < 0 else str(y)


def describe(window):
    low, high = window.low, window.high
    if low is None and high is None:
        return "chưa xác định năm"
    if low is None:
        return f"muộn nhất {_year(high)}"
    if high is None:
        return f"sớm nhất {_year(low)}"
    return _year(low) if low == high else f"{_year(low)} – {_year(high)}"


def verify(entries, source, path):
    raw = path.read_bytes()
    media = any(r.get("format") == "media" and r.get("source") == source for r in entries.values())
    lines = [] if media else raw.decode("utf-8-sig").splitlines()
    label = "SIÊU DỮ LIỆU" if media else "NGUYÊN VĂN"
    results = [f"ĐỐI CHIẾU {label} · {source}", f"SHA-256 {hashlib.sha256(raw).hexdigest()}"]
    counts = [0, 0, 0]
    excluded = set()
    for code, row in entries.items():
        if row.get("source") != source:
            continue
        match = re.fullmatch(r"L([1-9][0-9]{0,8})", row.get("locator", ""))
        quote = row.get("quote")
        if row.get("format") == "media" and quote:
            state = 0 if captures.matches(row, raw) else 1
        elif not match or not quote or int(match[1]) > len(lines):
            state = 2
        else:
            line = lines[int(match[1]) - 1]
            same = quote == line.strip() if row.get("format") == "log" else quote in line
            state = 0 if same else 1
        counts[state] += 1
        if state:
            excluded.add(code)
        message = ("khớp", "không khớp", "chưa kiểm được")[state]
        results.append(f"  {code} {row.get('locator', '')} · {message}")
    if not sum(counts):
        results.append("Không có mục mang đúng tên nguồn này.")
    results.append(f"Khớp {counts[0]} · Không khớp {counts[1]} · Chưa kiểm được {counts[2]}")
    return results, excluded


def report(data, source=None, text=None):
    if (source is None) != (text is None) or (source is not None and not source.strip()):
        raise ValueError("để so nguyên văn, cung cấp cả --source và --text")
    header, rows, links = parse(data)
    if header.get("target") or header["unit"] != "year" or any(r.get("scenario") or r.get("verification") for r in (rows | links).values()):
        from .timeline import report as reconstruct

        return reconstruct(data, source, text)
    result, warnings = analyze(rows, links)
    entries = rows | links
    lines = [header.get("title") or "Phiếu khảo cứu", header.get("question") or "Chưa nêu câu hỏi"]
    for key, label in (("hypothesis", "Giả thuyết"), ("limits", "Điều có thể bác bỏ"), ("notes", "Ghi chú")):
        if header.get(key):
            lines.append(f"{label} · {header[key]}")
    lines += ["", "NIÊN ĐẠI THEO GIẢ ĐỊNH ĐÃ NHẬP"]
    if not rows:
        lines.append("Phiếu trống. Chưa đủ dữ kiện.")
    for conflict in result.conflicts:
        group = ", ".join(conflict.members)
        lines.append(f"MÂU THUẪN · {group} · Đối chiếu {', '.join(conflict.refs)}")
    for code, row in rows.items():
        name = row.get("title") or "chưa đặt tên"
        window = result.windows.get(code)
        if not window:
            lines.append(f"  {code} {name} · tạm dừng suy năm trong nhóm này")
            continue
        refs = ", ".join(dict.fromkeys(window.lower_refs + window.upper_refs))
        lines.append(f"  {code} {name} · {describe(window)}" + (f" · dựa vào {refs}" if refs else ""))
        if cycle := row.get("cycle"):
            if window.low is not None and window.low == window.high and window.low > 0:
                expected = can_chi(window.low)
                mark = "khớp" if cycle == expected else "CẦN DUYỆT"
                lines.append(f"    {mark} · ghi {cycle}, tính theo năm {window.low} là {expected}")
            else:
                lines.append(f"    Chưa đối chiếu {cycle}, cần một năm CN xác định.")
    for code, row in links.items():
        label = RELATIONS.get(row.get("kind"), "chưa chọn")
        if row.get("kind") == "gap" and row.get("gap") is not None:
            label = f"sớm hơn {row['gap']} năm"
        if row.get("kind") == "range":
            label = f"sớm hơn từ {row.get('minimum') or 0} đến {row.get('maximum') if row.get('maximum') is not None else '?'} năm"
        lines.append(f"  {code} · {row.get('from') or '?'} → {row.get('to') or '?'} · {label}")
        if row.get("kind") == "copy" and row.get("from") and row.get("to"):
            lines.append("    Có quan hệ sao chép. Chưa coi hai bản là độc lập.")
    lines += warnings + ["", "DẤU VẾT NGUỒN"]
    families = defaultdict(list)
    for code, row in entries.items():
        family = row.get("family") or row.get("source")
        if family:
            families[family.casefold()].append(code)
        provenance = " · ".join(row.get(k) or "?" for k in ("source", "locator", "quote"))
        missing = any(not row.get(k) for k in ("source", "locator", "quote"))
        lines.append(f"  {code} · {provenance}" + (" · thiếu căn cứ truy vết" if missing else ""))
        extra = [row[k] for k in ("place", "context", "method", "note") if row.get(k)]
        if extra:
            lines.append("    " + " · ".join(extra))
    for codes in families.values():
        if len(codes) > 1:
            lines.append(f"Chung nguồn hoặc nhóm gốc · {', '.join(codes)}. Chưa coi là độc lập.")
    if text is not None:
        lines += ["", *verify(entries, source, text)[0]]
    lines += ["", "Khớp văn bản hoặc nhất quán về năm chưa xác nhận sự kiện có thật."]
    return "\n".join(lines)
