"""Thử một điểm ghé giữa hai mốc, dùng cùng mạng thời gian với phần còn lại của phiếu."""

import math
import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ..places import distance_km
from . import axis, notebook

if TYPE_CHECKING:
    from .timeline import View

LABELS = {"possible": "Chưa bị loại", "ruled_out": "Không kịp theo giả định", "unknown": "Chưa đủ dữ kiện"}


@dataclass(frozen=True)
class Test:
    via: str | None
    status: str
    reason: str
    refs: tuple[str, ...] = ()
    minimum: int | None = None
    low: int | None = None
    high: int | None = None
    legs: tuple[int, ...] = ()


@dataclass(frozen=True)
class Journey:
    depart: str
    arrive: str
    speed: float
    available: int
    tests: tuple[Test, ...]


def _number(raw, label, limit=None):
    if raw is None or not str(raw).strip():
        raise ValueError(f"thiếu {label}")
    if isinstance(raw, str) and not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)", raw.strip()):
        raise ValueError(f"{label} không hợp lệ")
    try:
        value = float(raw)
    except (OverflowError, ValueError):
        raise ValueError(f"{label} không hợp lệ") from None
    if not math.isfinite(value) or (abs(value) > limit if limit else value < 0):
        raise ValueError(f"{label} không hợp lệ")
    return value


def _point(row):
    return (_number(row.get("lat"), "vĩ độ", 90), _number(row.get("lon"), "kinh độ", 180),
            _number(row.get("radius"), "bán kính sai số"))


def _km(a, b):
    # Cận dưới trên mặt cầu. Mỗi đầu mút có thể lệch về phía đầu kia.
    return max(0.0, distance_km(*a[:2], *b[:2]) - (a[2] + b[2]) / 1000)


def _minutes(km, speed):
    minutes = km * 60 / speed
    if not math.isfinite(minutes) or minutes > 2**53 - 1:
        raise ValueError("thời lượng ngoài phạm vi tính")
    return math.ceil(minutes - 1e-9)


def _test(view, depart, arrive, origin, destination, speed, via):
    rows, windows = view.rows, view.analysis.windows
    codes = (depart, via, arrive) if via else (depart, arrive)
    if via and (via not in rows or via not in windows):
        return Test(via, "unknown", "mốc chưa được đối chiếu hoặc có mâu thuẫn", codes)
    try:
        direct = _km(origin, destination)
        constraints = []
        if via:
            middle = _point(rows[via])
            stay = _number(rows[via].get("stay") or 0, "số phút dừng")
            if not stay.is_integer() or stay > 9_999_999:
                raise ValueError("số phút dừng phải là số nguyên tối đa 7 chữ số")
            distances = (_km(origin, middle), _km(middle, destination))
            legs = tuple(_minutes(d, speed) for d in distances)
            # Mốc X là một lúc có mặt tại điểm ghé. Thời gian dừng có thể nằm hai bên X.
            # Không cộng hai thời lượng đã làm tròn vào tổng thời gian di chuyển.
            total = _minutes(max(direct, sum(distances)), speed) + int(stay)
            constraints.extend([("@đến", depart, via, (legs[0], None)),
                                ("@rời", via, arrive, (legs[1], None))])
        else:
            total = _minutes(direct, speed)
            legs = (total,)
        constraints.append(("@tổng", depart, arrive, (total, None)))
    except ValueError as exc:
        return Test(via, "unknown", str(exc), codes)

    # Giải lại để giữ cả các quan hệ gián tiếp, kể cả khi hai cửa sổ riêng lẻ rất rộng.
    result, _ = notebook.analyze(rows, view.links, extra=constraints)
    conflict = next((c for c in result.conflicts if depart in c.members), None)
    if conflict:
        refs = tuple(dict.fromkeys([*codes, *(r for r in conflict.refs if not r.startswith("@"))]))
        return Test(via, "ruled_out", "không thỏa đồng thời thời gian và giới hạn di chuyển",
                    refs, total, legs=legs)
    refs = dict.fromkeys(codes)
    for code in codes:
        w = result.windows[code]
        refs.update((r, None) for r in (*w.lower_refs, *w.upper_refs) if not r.startswith("@"))
    window = result.windows[via] if via else None
    return Test(via, "possible", "", tuple(refs), total,
                window.low if window else None, window.high if window else None, legs)


def assess(data, header, view: "View"):
    """Không chọn điểm thay người nhập. Một cặp đầu cuối và từng điểm ghé độc lập."""
    roles = {"depart": [], "arrive": [], "via": []}
    for item in data.get("records", []):
        role = (item.get("routeRole") or "").strip()
        scenario = (item.get("scenario") or "").strip()
        if role and (not scenario or scenario == view.name):
            roles[role].append(item["id"].strip())
    if not any(roles.values()):
        return None, ""
    if header["unit"] != "minute":
        return None, "cần phiếu theo phút"
    if len(roles["depart"]) != 1 or len(roles["arrive"]) != 1:
        return None, "chọn đúng một mốc đi và một mốc đến"
    a, b = roles["depart"][0], roles["arrive"][0]
    dates = view.analysis.windows
    for k in (a, b):
        if k not in dates:
            return None, f"{k} chưa được đối chiếu hoặc có mâu thuẫn"
    if dates[a].low is None or dates[b].high is None:
        return None, "cần giờ đi sớm nhất và giờ đến muộn nhất"
    try:
        speed = _number(header.get("speed"), "tốc độ tối đa")
        if speed == 0:
            return None, "tốc độ tối đa phải lớn hơn 0"
        points = []
        for k in (a, b):
            try:
                points.append(_point(view.rows[k]))
            except ValueError as exc:
                return None, f"{k} · {exc}"
    except ValueError as exc:
        return None, str(exc)
    available = dates[b].high - dates[a].low
    tests = tuple(_test(view, a, b, *points, speed, k) for k in [None, *roles["via"]])
    return Journey(a, b, speed, available, tests), ""


def describe(data, header, view):
    journey, issue = assess(data, header, view)
    if issue:
        return [f"DI CHUYỂN · Chưa đủ dữ kiện · {issue}"]
    if not journey:
        return []
    lines = [f"DI CHUYỂN · {journey.depart} → {journey.arrive} · tối đa {journey.speed:g} km/h",
             f"Chênh lệch hai cận ngoài · {journey.available} phút. Thử riêng từng điểm."]
    for test in journey.tests:
        name = "Chỉ hai đầu"
        if test.via:
            row = view.rows.get(test.via, {})
            name = f"Qua {test.via} " + (row.get("place") or row.get("title") or "")
        details = [name.strip(), LABELS[test.status]]
        if test.minimum is not None:
            details.append(f"cần ít nhất {test.minimum} phút")
        if test.low is not None:
            details.append("có thể có mặt " + axis.interval(test.low, test.high, "minute"))
        if test.reason:
            details.append(test.reason)
        lines.append("  " + " · ".join(details) + f" [{', '.join(test.refs)}]")
    lines.append("Khoảng cách trên mặt cầu đã trừ sai số. Chưa kiểm tra đường thực hay xác nhận đã ghé.")
    return lines
