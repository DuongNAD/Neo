"""Đối chứng đơn giản cho riêng phép che tiêu đề năm của quyển 5.

Chạy từ gốc dự án bằng uv run python examples/doi_chung_nien_dai.py.
Chỉ so quyết định chốt năm, để mở hoặc dừng ở từng mốc bị che.
"""

from collections import Counter
from itertools import pairwise
from unittest.mock import patch

from kiem_nien_dai import ERA_START, MODES, SOURCE, read_years, trial

from neo_timeline.chronicle import logic


def baseline(bounds, links):
    """Chỉ dùng các năm còn hiện và quan hệ kề nhau trên một chuỗi đơn."""
    hidden = {k for k, b in bounds.items() if b == (None, None)}
    result = dict.fromkeys(hidden, "unknown")
    if not links:
        return result
    successors = {a: b for _, a, b, _ in links}
    starts = set(bounds) - set(successors.values())
    if len(starts) != 1 or len(successors) != len(links) or len(links) != len(bounds) - 1:
        raise ValueError("đối chứng chỉ áp dụng cho một chuỗi đơn")
    order = [starts.pop()]
    while order[-1] in successors and len(order) < len(bounds):
        order.append(successors[order[-1]])
    if set(order) != set(bounds):
        raise ValueError("chuỗi không liên thông")
    known = [(i, bounds[k][0]) for i, k in enumerate(order) if k not in hidden]
    if not known:
        return result
    if all(gap == 1 for _, _, _, gap in links):
        origins = {year - i for i, year in known}
        if len(origins) != 1:
            return dict.fromkeys(hidden, "stopped")
        origin = origins.pop()
        return {k: origin + i for i, k in enumerate(order) if k in hidden}
    if any(gap is not None for _, _, _, gap in links):
        raise ValueError("chỉ thử quan hệ trước sau hoặc cách đúng một năm")
    for (i, left), (j, right) in pairwise(known):
        if right - left < j - i:
            return dict.fromkeys(hidden, "stopped")
        if right - left == j - i:
            for pos in range(i + 1, j):
                result[order[pos]] = left + pos - i
    return result


def main():
    years = [ERA_START[r.era] + r.era_year - 1 for r in read_years(SOURCE.read_text(encoding="utf-8"))]
    if len(years) != 68 or any(b != a + 1 for a, b in pairwise(years)):
        raise ValueError("thử nghiệm yêu cầu 68 tiêu đề năm liên tiếp")
    totals = {mode: Counter() for mode in MODES}
    solve = logic.solve
    comparisons = []

    def compare(bounds, links):
        # Cùng mã đã xáo trộn, cùng mốc che. Không chuyển đáp án cho đối chứng.
        guesses = baseline(bounds, links)
        result = solve(bounds, links)
        different = 0
        for key, guess in guesses.items():
            window = result.windows.get(key)
            decision = "stopped" if window is None else "unknown"
            if window and window.low is not None and window.low == window.high:
                decision = window.low
            different += guess != decision
        comparisons.append(different)
        return result

    for seed in range(41, 61):
        comparisons.clear()
        with patch.object(logic, "solve", compare):
            rows = list(trial(years, seed))
        for (mode, scores), different in zip(rows, comparisons, strict=True):
            totals[mode].update(scores)
            totals[mode]["different"] += different
    print("20 lượt che trên cùng 68 tiêu đề, 14 mốc mỗi lượt. Không phải 280 sự kiện độc lập.")
    print("Điều kiện | Neo đúng | sai | để mở | dừng | số quyết định khác đối chứng")
    for mode, counts in totals.items():
        print(mode, *(counts[k] for k in ("right", "wrong", "unknown", "stopped", "different")), sep=" | ")


if __name__ == "__main__":
    main()
