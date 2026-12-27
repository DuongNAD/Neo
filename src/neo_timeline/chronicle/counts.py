"""Số liệu đi kèm phạm vi: đếm ai, ở đâu, trong khoảng nào. Khác phạm vi thì không so, không cộng."""

import re
from itertools import combinations

from . import axis

TEXT = {"id", "title", "source", "family", "locator", "quote", "verification", "method", "note", "who", "place", "within"}
FIELDS = TEXT | {"start", "end", "atLeast", "atMost"}
SCOPE = (("who", "đối tượng"), ("place", "nơi"), ("start", "khoảng thời gian"), ("end", "khoảng thời gian"))


def _number(value, field):
    if value is None or isinstance(value, str) and not value.strip():
        return None
    if type(value) not in (int, str) or not re.fullmatch(r"[0-9]{1,12}", str(value).strip()):
        raise ValueError(f"{field} cần số nguyên không âm")
    return int(value)


def parse(items, unit, used):
    if not isinstance(items, list) or len(items) > 200:
        raise ValueError("danh sách counts không hợp lệ hoặc quá dài")
    rows = {}
    for i, item in enumerate(items, 1):
        if not isinstance(item, dict) or set(item) - FIELDS:
            raise ValueError(f"counts[{i}] sai định dạng hoặc có trường lạ")
        if any(item.get(k) is not None and not isinstance(item[k], str) for k in TEXT):
            raise ValueError(f"counts[{i}] cần văn bản")
        row = {k: item[k].strip() for k in TEXT if item.get(k)}
        code = row.get("id", "")
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,31}", code) or code in used:
            raise ValueError(f"mã thiếu, lặp hoặc không hợp lệ {code!r}")
        used.add(code)
        row |= {k: axis.moment(item.get(k), unit, f"{code}.{k}") for k in ("start", "end")}
        row |= {k: _number(item.get(k), f"{code}.{k}") for k in ("atLeast", "atMost")}
        for low, high in (("start", "end"), ("atLeast", "atMost")):
            if row[low] is not None and row[high] is not None and row[low] > row[high]:
                raise ValueError(f"{code} có hai cận bị đảo")
        rows[code] = row
    for code in rows:
        seen, step = {code}, rows[code].get("within")
        while step:
            if step not in rows:
                raise ValueError(f"{code} nằm trong {step!r} chưa có trên phiếu")
            if step in seen:
                raise ValueError(f"{code} nằm trong chính nó qua một vòng")
            seen.add(step)
            step = rows[step].get("within")
    return rows


def _show(row):
    low, high = row["atLeast"], row["atMost"]
    if low is None and high is None:
        return "chưa quy ra số"
    if low == high:
        return f"{low:,}".replace(",", ".")
    parts = [f"ít nhất {low:,}" if low is not None else "", f"nhiều nhất {high:,}" if high is not None else ""]
    return ", ".join(p for p in parts if p).replace(",", ".").replace(". n", ", n")


def _key(value):
    return " ".join(value.casefold().split()) if isinstance(value, str) else value


def differences(a, b):
    """Hai danh sách: chiều phạm vi khác nhau và chiều chưa ghi đủ để so."""
    differ, blank = [], []
    for field, label in SCOPE:
        x, y = a.get(field), b.get(field)
        target = blank if x in (None, "") or y in (None, "") else differ if _key(x) != _key(y) else None
        if target is not None and label not in target:
            target.append(label)
    return differ, blank


def _above(rows, code):
    step = rows[code].get("within")
    while step:
        yield step
        step = rows[step].get("within")


def report(rows, unit):
    if not rows:
        return []
    checked = {k: r for k, r in rows.items() if all(r.get(x) for x in ("source", "locator", "quote", "verification"))}
    lines = ["", "SỐ LIỆU THEO PHẠM VI · không cộng, không lấy trung bình"]
    for code, row in rows.items():
        scope = " · ".join(x for x in (row.get("who"), row.get("place"), axis.interval(row["start"], row["end"], unit)
                                       if row["start"] is not None or row["end"] is not None else "") if x)
        state = f"{row.get('source')} · {row.get('locator')}" if code in checked else "chưa dùng, thiếu căn cứ truy vết"
        lines.append(f"  [{code}] {_show(row)} · {scope or 'chưa ghi phạm vi'} · {state}" + (f" · {row['note']}" if row.get("note") else ""))
    for a, b in combinations(checked, 2):
        if b in _above(rows, a) or a in _above(rows, b):
            part, total = (a, b) if b in _above(rows, a) else (b, a)
            low, high = checked[part]["atLeast"], checked[total]["atMost"]
            if low is not None and high is not None and low > high:
                lines.append(f"  [CONFLICT] {part} nằm trong {total} nhưng lớn hơn cả tổng")
            else:
                lines.append(f"  {part} nằm trong {total}, đã tính trong đó, không cộng thêm")
            continue
        differ, blank = differences(checked[a], checked[b])
        if differ or blank:
            why = [f"khác {', '.join(differ)}"] if differ else []
            why += [f"chưa ghi {', '.join(blank)}"] if blank else []
            lines.append(f"  {a} ↔ {b} · không so trực tiếp · {' · '.join(why)}")
            continue
        x, y = checked[a], checked[b]
        apart = any(p["atMost"] is not None and q["atLeast"] is not None and p["atMost"] < q["atLeast"] for p, q in ((x, y), (y, x)))
        lines.append(f"  [CONFLICT] {a} ↔ {b} · cùng phạm vi, {_show(x)} và {_show(y)} không thể cùng đúng" if apart
                     else f"  {a} ↔ {b} · cùng phạm vi, chưa loại trừ nhau")
    return lines
