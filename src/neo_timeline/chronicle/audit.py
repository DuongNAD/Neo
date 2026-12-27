"""Kiểm tra lại các bảng điểm do bên ngoài chép vào. Không nhập thành phiếu neo assess."""

import math
from statistics import mean, median

from .scoring import AXES, VERSION, WEIGHTS


def _check(ok, detail):
    if not ok:
        raise ValueError(detail)


def _points(values, where):
    _check(isinstance(values, list) and len(values) == len(WEIGHTS), where + " cần 10 điểm thành phần")
    wrong = []
    for point, (code, (_, weight)) in zip(values, WEIGHTS.items(), strict=True):
        _check(type(point) in (float, int) and 0 <= point <= weight, f"{where} · điểm ngoài thang {code}")
        if point not in {weight * level / 4 for level in range(5)}:
            wrong.append(code)
    return [sum(values[:5]), sum(values[5:])], wrong


def check(table):
    _check(isinstance(table, dict) and isinstance(table.get("name"), str), "thiếu tên bảng")
    rows, summary = table.get("rows"), table.get("summary")
    _check(isinstance(rows, list) and rows, "thiếu các hàng điểm")
    _check(isinstance(summary, list) and len(summary) == 2
           and all(type(v) in (int, float) and 0 <= v <= 100 for v in summary), "cần hai tổng T và K công bố")
    seen, flags = set(), []
    if "points" in table:
        totals, invalid = _points(table["points"], "tổng")
        if totals != summary:
            flags.append(f"Tổng thành phần {totals} khác công bố {summary}")
        if invalid:
            flags.append(f"{len(invalid)}/10 ô tổng không quy được về mức nguyên 0–4 · " + ", ".join(invalid))
    for row in rows:
        _check(isinstance(row, dict) and isinstance(row.get("id"), str) and row["id"].strip()
               and row["id"] not in seen, "mã dòng sai hoặc trùng")
        key = row["id"]
        seen.add(key)
        _check(all(type(row.get(k)) in (int, float) and 0 <= row[k] <= 100 for k in AXES), key + " sai T/K")
        if "points" not in row:
            continue
        totals, invalid = _points(row["points"], key)
        if invalid:
            flags.append(f"{key} sai bước " + ", ".join(invalid))
        cap = row.get("cap", 100)
        _check(type(cap) is int and 0 <= cap <= 100, f"{key} sai trần")
        if (totals[0] != row.get("raw", totals[0]) or min(totals[0], cap) != row["T"]
                or totals[1] != row["K"]):
            flags.append(f"{key} kiểm lại phép cộng hoặc trần")
        if row.get("groups") == 1 and row["points"][2] > WEIGHTS["T3"][1] / 4:
            flags.append(f"{key} khai một nhóm nhưng T3 vượt mức 1")
    stats = {}
    for i, axis in enumerate(AXES):
        series = [row[axis] for row in rows]
        avg = mean(series)
        stats[axis] = {"mean": avg, "median": median(series), "published": summary[i]}
        if not math.isclose(round(avg, 1), summary[i]):
            flags.append(f"{axis} công bố khác trung bình đều, cần biết cách tổng hợp")
    return {"name": table["name"], "count": len(rows), "stats": stats, "flags": flags}


def report(data):
    _check(isinstance(data, dict) and data.get("rubric") == VERSION and isinstance(data.get("tables"), list)
           and data["tables"], "cần các bảng điểm cho " + VERSION)
    lines = ["Đối chiếu số học từng bảng. Không gộp các đề khác nhau hoặc thay đổi điểm đã công bố."]
    for table in data["tables"]:
        result = check(table)
        lines.append(f'\n{result["name"]} · {result["count"]} hàng')
        for axis, stat in result["stats"].items():
            lines.append(f'  {axis} · công bố {stat["published"]} · trung bình {stat["mean"]:.1f} · trung vị {stat["median"]:g}')
        lines.extend("  CẦN DUYỆT · " + flag for flag in result["flags"])
    return "\n".join(lines)
