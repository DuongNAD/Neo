"""Đối chiếu hai bảng chấm câu chuyện đã có, từng chuyến một. Không gọi AI hay in lời kể."""

import argparse
import re
from collections import Counter
from math import comb
from pathlib import Path
from statistics import mean

from neo_timeline import grade

HALVES = 18  # 9 phiếu độc lập, mỗi phiếu cho 0, 1 hoặc 2 nửa điểm


def read_sheet(path, truth):
    """Đọc bảng do grade.report sinh ra. Chỉ khôi phục điểm nếu khớp cả đáp án, độ làm tròn và số phiếu."""
    text = path.read_text(encoding="utf-8")
    heading = re.match(r"Điểm: (\d+)% của (\d+) sự việc\..*?Số câu trong chuyện trái sự thật: (\d+)\.", text)
    if not heading or int(heading[2]) != len(truth) or not re.search(r"(?m)^9 người chấm khác ý nhau ở ", text):
        raise ValueError(f"{path.name} không khớp số sự việc hoặc số người chấm")
    rows = text.splitlines()[4:4 + len(truth)]
    if len(rows) != len(truth):
        raise ValueError(f"{path.name} thiếu dòng điểm")
    points, marks = [], Counter()
    for number, (line, item) in enumerate(zip(rows, truth, strict=True), 1):
        cells = [c.strip() for c in line.split("|")]
        if (len(cells) != 6 or cells[0] or cells[-1] or cells[1] != item["noi_dung"].replace("|", "/").strip()
                or cells[2] not in grade.POINTS or not re.fullmatch(r"[01]\.\d{2}", cells[3])):
            raise ValueError(f"{path.name} có dòng {number} không khớp đáp án hoặc sai định dạng")
        value = round(float(cells[3]) * HALVES)
        if not 0 <= value <= HALVES or f"{value / HALVES:.2f}" != cells[3]:
            raise ValueError(f"{path.name} có điểm không hợp lệ ở dòng {number}")
        points.append(value)
        marks[cells[2]] += 1
    if f"{mean(points) / HALVES:.0%}" != heading[1] + "%":
        raise ValueError(f"{path.name} có tổng điểm không khớp")
    return points, marks, int(heading[3])


def sign_test(wins, losses):
    """Kiểm định dấu hai phía trên từng chuyến, loại các cặp bằng điểm."""
    n = wins + losses
    return min(1.0, 2 * sum(comb(n, k) for k in range(min(wins, losses) + 1)) / (2 ** n))


def compare(folders):
    if not folders or len({p.resolve() for p in folders}) != len(folders):
        raise ValueError("cần các thư mục chuyến riêng biệt")
    scores, details, missing, wrong = [], [[], []], [0, 0], [0, 0]
    lines = ["Vụ | Số việc | Neo | Hỏi thẳng | Chênh lệch (điểm %)"]
    for folder in folders:
        truth = grade.read_truth(folder / grade.ANSWER)
        pair = []
        for i, name in enumerate(("cham_ket_qua.md", "cham_hoi_thang.md")):
            points, marks, against = read_sheet(folder / name, truth)
            pair.append(mean(points) / HALVES)
            details[i].extend(points)
            missing[i] += marks[grade.SILENT]
            wrong[i] += against
        a, b = pair
        scores.append((a, b))
        lines.append(f"{folder.name} | {len(truth)} | {a:.2%} | {b:.2%} | {(a-b)*100:+.2f}")
    wins = sum(a > b for a, b in scores)
    losses = sum(a < b for a, b in scores)
    lines.extend([
        "Trung bình theo chuyến " + " / ".join(f"{mean(col):.2%}" for col in zip(*scores)),
        f"Trung bình theo {len(details[0])} sự việc " + " / ".join(f"{mean(x)/HALVES:.2%}" for x in details),
        f"Không nhắc {missing[0]} / {missing[1]}. Số câu nói trái {wrong[0]} / {wrong[1]}.",
        f"Neo cao hơn {wins}, thấp hơn {losses}, ngang {len(scores)-wins-losses}. Kiểm định dấu hai phía p = {sign_test(wins, losses):.5f}.",
        "Chỉ mô tả các cặp đã chấm. Kiểm tra riêng phiên bản, lượt chạy lại và các chuyến thiếu bài.",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folders", type=Path, nargs="+", metavar="THƯ_MỤC")
    args = parser.parse_args()
    try:
        print(compare(args.folders))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
