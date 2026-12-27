"""Đề xuất các bước bị thiếu bằng cách so với từng chuỗi đã quan sát trước đó."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import pairwise

from . import axis, logic


@dataclass(frozen=True)
class Step:
    stage: str
    low: int
    high: int
    estimate: int | None
    source: str
    left: str
    right: str
    refs: tuple[str, ...]


@dataclass(frozen=True)
class Proposal:
    track: str
    steps: tuple[Step, ...]


def _positions(pattern, sequence):
    """Tìm cách ghép sớm nhất. Hai đầu phải trùng hai đầu của lượt đối chiếu."""
    if len(sequence) < len(pattern) or sequence[0] != pattern[0] or sequence[-1] != pattern[-1]:
        return None
    positions = [0]
    for stage in pattern[1:-1]:
        index = positions[-1] + 1
        while index < len(sequence) - 1 and sequence[index] != stage:
            index += 1
        if index >= len(sequence) - 1:
            return None
        positions.append(index)
    return [*positions, len(sequence) - 1]


def _project(old, current, dates):
    # Chỉ cho số ước tính khi bốn đầu mút và bước đối chiếu có thời điểm xác định.
    if any(dates[k].low != dates[k].high for k in old + current):
        return [None] * (len(old) - 2)
    a, b = (logic.ordinal(dates[k].low) for k in current)
    times = [logic.ordinal(dates[k].low) for k in old]
    duration = times[-1] - times[0]
    values = [a + (2 * (t - times[0]) * (b - a) + duration) // (2 * duration) for t in times]
    if any(y <= x for x, y in pairwise(values)):
        return [None] * (len(old) - 2)
    return [logic.civil(v) for v in values[1:-1]]


def _match(past, now, dates, rows):
    if dates[past[-1]].high >= dates[now[0]].low:
        return (), "lượt tham chiếu chưa kết thúc trước lượt cần dựng"
    before = [rows[k]["stage"] for k in past]
    after = [rows[k]["stage"] for k in now]
    pos = _positions(after, before)
    if pos is None:
        return (), "khác đầu mút hoặc thứ tự các mốc"
    reverse = _positions(after[::-1], before[::-1])
    if pos != [len(past) - 1 - p for p in reverse[::-1]]:
        return (), "có nhiều cách ghép mốc trùng tên"
    steps = []
    for i, (first, last) in enumerate(pairwise(pos)):
        if last == first + 1:
            continue
        a, b = now[i:i + 2]
        left, right = dates[a], dates[b]
        if logic.ordinal(right.low) - logic.ordinal(left.high) < last - first:
            return (), "khoảng giữa các mốc chưa đủ để giữ thứ tự riêng biệt"
        old = past[first:last + 1]
        estimates = _project(old, [a, b], dates)
        refs = tuple(dict.fromkeys(ref for k in [a, b, *old] for ref in
                                   (k, *dates[k].lower_refs, *dates[k].upper_refs)))
        for j, code in enumerate(old[1:-1], 1):
            steps.append(Step(
                rows[code]["stage"], logic.civil(logic.ordinal(left.low) + j),
                logic.civil(logic.ordinal(right.high) - (last - first - j)),
                estimates[j - 1], code, a, b, refs,
            ))
    return tuple(steps), "" if steps else "không có thêm mốc đã ghi"


def propose(data, base):
    """Chỉ đọc khung gốc. Mỗi chuỗi sinh tối đa một đề xuất, không ráp nhiều lượt."""
    target = (data.get("target") or "").strip()
    if not target:
        return [], []
    rows, dates = base.rows, base.analysis.windows
    tracks = defaultdict(list)
    # Giữ danh mục gốc để không xem việc một dòng bị loại là bằng chứng không có bước đó.
    for row in data.get("records", []):
        name = (row.get("track") or "").strip()
        if name and not (row.get("scenario") or "").strip():
            tracks[name].append(row["id"].strip())

    def prepare(codes):
        if len(codes) < 2:
            return "cần ít nhất hai mốc"
        for k in codes:
            if k not in rows or k not in dates or not rows[k].get("stage"):
                return f"{k} chưa kiểm được, thiếu tên bước hoặc có mâu thuẫn"
            if dates[k].low is None or dates[k].high is None:
                return f"{k} chưa đủ hai cận"
        codes.sort(key=lambda k: dates[k].low)
        if any(dates[x].high >= dates[y].low for x, y in pairwise(codes)):
            return "mốc trùng hoặc chồng lấn, chưa rõ thứ tự"
        return ""

    current = tracks.pop(target, [])
    if problem := prepare(current):
        return [], [f"{target} · {problem}"]
    proposals, issues = [], []
    for name, past in tracks.items():
        reason = prepare(past)
        if not reason and any(
            ref in current for k in past for ref in (*dates[k].lower_refs, *dates[k].upper_refs)
        ):
            reason = "thời điểm tham chiếu phụ thuộc vào lượt cần dựng"
        if not reason:
            steps, reason = _match(past, current, dates, rows)
        if reason:
            issues.append(f"{name} · {reason}")
        else:
            proposals.append(Proposal(name, steps))
    return proposals, issues


def describe(data, base, header):
    if not header.get("target"):
        return []
    proposals, issues = propose(data, base)
    unit = header["unit"]
    lines = ["", f"GIẢ THUYẾT CHO {header['target']} · so với các lượt trước"]
    if not proposals:
        lines.append("Chưa có chuỗi phù hợp để đề xuất thêm sự kiện.")
    else:
        lines.append("Mỗi lượt là một cách giải thích riêng. Ước tính giả sử giữ cùng tỷ lệ thời gian.")
    for proposal in proposals:
        lines.append(f"  Nếu lặp lại trình tự của {proposal.track}")
        for s in proposal.steps:
            estimate = "" if s.estimate is None else " · ước tính " + axis.show(s.estimate, unit)
            lines.append(f"    {s.left} → có thể có bước “{s.stage}” → {s.right} · {axis.interval(s.low, s.high, unit)}"
                         f"{estimate} · căn cứ {', '.join(s.refs)}")
    lines.extend(f"  Bỏ qua {msg}" for msg in issues)
    return lines
