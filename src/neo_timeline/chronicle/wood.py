"""Đối chiếu các khoảng tuổi vòng gỗ đã công bố. Không tính lại đường cong C14."""

from .logic import civil, ordinal


def compare(intervals, year, *, min_lag=0):
    """So tuổi vòng gỗ với hạn muộn nhất để đem dùng, không lấp các khoảng đứt."""
    if type(min_lag) is not int or min_lag < 0 or type(year) is not int:
        raise ValueError("cần năm nguyên và số năm trễ tối thiểu không âm")
    if not isinstance(intervals, list) or not intervals:
        raise ValueError("cần ít nhất một khoảng năm đã hiệu chỉnh")
    limit = civil(ordinal(year) - min_lag)
    spans = []
    for span in intervals:
        if (not isinstance(span, list) or len(span) != 2 or any(type(n) is not int or n == 0 for n in span)
                or span[0] > span[1]):
            raise ValueError("khoảng năm không hợp lệ")
        spans.append(tuple(span))
    if all(start > limit for start, _ in spans):
        return "muộn hơn hạn"
    if any(start <= limit <= end for start, end in spans):
        return "chứa hạn"
    if all(end < limit for _, end in spans):
        return "sớm hơn hạn"
    return "hạn ở khoảng trống giữa các dải"


def report(data, year, min_lag=0):
    if (not isinstance(data, dict) or not isinstance(data.get("samples"), list) or not data["samples"]
            or any(not isinstance(data.get(key), str) or not data[key].strip() for key in ("site", "source", "url"))):
        raise ValueError("cần địa điểm, nguồn, đường dẫn và mẫu gỗ")
    lines = [f'{data["site"]} · năm sử dụng giả định {year} · độ trễ tối thiểu {min_lag} năm',
             f'{data["source"]} · {data["url"]}']
    seen = set()
    for sample in data["samples"]:
        for key in ("id", "lab"):
            if (not isinstance(sample, dict) or not isinstance(sample.get(key), str)
                    or not sample[key].strip() or (key, sample[key]) in seen):
                raise ValueError(f"thiếu hoặc trùng {key} mẫu")
            seen.add((key, sample[key]))
        parts = [sample["id"], sample["lab"]]
        for level in ("68.2", "95.4"):
            if level not in sample:
                parts.append(level + "% chưa có dải")
                continue
            spans = sample[level]
            state = compare(spans, year, min_lag=min_lag)
            detail = " hoặc ".join(f"{a}–{b}" for a, b in spans)
            parts.append(f"{level}% {detail} ({state})")
        if not any(k in sample for k in ("68.2", "95.4")):
            raise ValueError("thiếu cả hai dải hiệu chỉnh")
        lines.append(" · ".join(parts))
    lines.append("Đây là tuổi phần gỗ lấy mẫu. Không suy năm đóng cọc hoặc xác suất thuộc trận đánh.")
    return "\n".join(lines)
