"""Một độ phân giải và một giờ địa phương thống nhất cho mỗi hồ sơ."""

import re
from datetime import date

from .logic import civil, ordinal

LABELS = {"year": "năm", "day": "ngày", "minute": "phút"}


def moment(value, unit, field):
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    raw = str(value).strip()
    if unit == "year":
        if not re.fullmatch(r"-?[0-9]{1,7}", raw) or not int(raw):
            raise ValueError(f"{field} cần năm nguyên khác 0, tối đa 7 chữ số")
        return int(raw)
    fmt = "YYYY-MM-DD" if unit == "day" else "YYYY-MM-DD HH:MM"
    try:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}" + ("" if unit == "day" else r"[ T][0-9]{2}:[0-9]{2}"), raw):
            raise ValueError
        n = date.fromisoformat(raw[:10]).toordinal()
        if unit == "day":
            return n
        h, m = map(int, raw[11:].split(":"))
        if h > 23 or m > 59:
            raise ValueError
        return (n - 1) * 1440 + h * 60 + m + 1
    except ValueError:
        raise ValueError(f"{field} cần thời điểm hợp lệ dạng {fmt}") from None


def show(n, unit):
    if n is None:
        return "?"
    if unit == "year":
        return f"{-n} TCN" if n < 0 else str(n)
    number, minutes = divmod(ordinal(n) - 1, 1440) if unit == "minute" else (ordinal(n) - 1, 0)
    if not 0 <= number < date.max.toordinal():
        return "ngoài lịch 0001–9999"
    day = date.fromordinal(number + 1).isoformat()
    return f"{day} {minutes // 60:02}:{minutes % 60:02}" if unit == "minute" else day


def interval(low, high, unit):
    if low is None and high is None:
        return "chưa rõ thời điểm"
    if low is None:
        return "muộn nhất " + show(high, unit)
    if high is None:
        return "sớm nhất " + show(low, unit)
    return show(low, unit) if low == high else f"{show(low, unit)} – {show(high, unit)}"


def union(windows):
    """Hợp các khoảng trên trục rời rạc. Giữ lỗ hổng, kể cả khi một cận còn mở."""
    spans = sorted(((w.low, w.high) for w in windows),
                   key=lambda span: float("-inf") if span[0] is None else span[0])
    merged = []
    for lo, hi in spans:
        if not merged:
            merged.append((lo, hi))
            continue
        start, end = merged[-1]
        if end is None:
            break
        if lo is not None and ordinal(lo) > ordinal(end) + 1:
            merged.append((lo, hi))
        else:
            merged[-1] = start, None if hi is None else max(end, hi)
    return merged


def gaps(windows, start=None, end=None):
    """Các đơn vị chưa có mốc xác định. Phạm vi xem không được thêm vào ràng buộc."""
    points = sorted({ordinal(w.low) for w in windows if w.low is not None and w.low == w.high})
    first = ordinal(start) if start is not None else (points[0] if points else None)
    last = ordinal(end) if end is not None else (points[-1] if points else None)
    if first is None or last is None or first > last:
        return
    cursor = first
    for t in points:
        if first <= t <= last:
            if cursor < t:
                yield civil(cursor), civil(t - 1)
            cursor = t + 1
    if cursor <= last:
        yield civil(cursor), civil(last)
