"""Đọc tiêu đề năm trong Toàn thư và kiểm tra chéo ba nguồn thông tin.

Mỗi tiêu đề cho ba manh mối về năm: niên hiệu cộng năm thứ mấy, năm liền sau
tiêu đề trước, và can chi. Năm chỉ được đề xuất khi ít nhất hai manh mối đồng ý.
Mọi chỗ lệch đều mang trạng thái "review" để người đọc duyệt, không tự sửa.
"""

import argparse
import csv
import re
import sys
from collections import Counter
from dataclasses import asdict, dataclass, fields
from pathlib import Path

from .canchi import CAN, CHI, DIGITS, ERA_START, can_chi, is_valid_can_chi, parse_number

HEADING = re.compile(rf"^[:\s]*([{CAN}][{CHI}])([^\W\d_]{{0,4}}?)([{DIGITS}]+)年")


@dataclass
class YearRow:
    year: int | None  # năm đề xuất; None khi không có hai manh mối nào đồng ý
    status: str  # "ok" hoặc "review"
    can_chi_read: str
    can_chi_expected: str
    era: str
    era_year: int
    line: int
    heading: str
    note: str


def read_years(text: str) -> list[YearRow]:
    rows: list[YearRow] = []
    era = ""
    previous: int | None = None

    for line_no, line in enumerate(text.splitlines(), 1):
        match = HEADING.match(line)
        if not match:
            continue
        read, explicit_era, number = match.groups()
        era = explicit_era or era  # "丁亥三年" dùng tiếp niên hiệu của năm trước
        era_year = parse_number(number)

        by_era = ERA_START[era] + era_year - 1 if era in ERA_START else None
        by_sequence = previous + 1 if previous is not None else None
        votes = Counter(y for y in (by_era, by_sequence) if y is not None)
        for candidate in votes:
            votes[candidate] += can_chi(candidate) == read
        agreed = [y for y, n in votes.items() if n >= 2]
        year = agreed[0] if len(agreed) == 1 else None

        notes = []
        if not is_valid_can_chi(read):
            notes.append(f"{read} không phải cặp can chi có thật")
        elif year is not None and can_chi(year) != read:
            notes.append(f"can chi ghi {read}, năm {year} phải là {can_chi(year)}")
        if by_era is None:
            notes.append(f"chưa biết niên hiệu '{era}'")
        elif year is not None and by_era != year:
            notes.append(f"niên hiệu cho năm {by_era}")
        if year is not None and by_sequence is not None and by_sequence != year:
            notes.append(f"không liền sau năm {previous}")
        if year is None:
            notes.append("các manh mối không thống nhất")

        rows.append(
            YearRow(
                year=year,
                status="review" if notes else "ok",
                can_chi_read=read,
                can_chi_expected=can_chi(year) if year is not None else "",
                era=era,
                era_year=era_year,
                line=line_no,
                heading=match[0].lstrip(": "),
                note="; ".join(notes),
            )
        )
        previous = year if year is not None else by_sequence
    return rows


def write_csv(rows: list[YearRow], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # utf-8-sig để Excel mở đúng chữ Hán và tiếng Việt
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, [field.name for field in fields(YearRow)])
        writer.writeheader()
        writer.writerows(asdict(row) for row in rows)


def main(argv: list[str] | None = None) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Xuất bảng năm từ tiêu đề trong quyển 5")
    parser.add_argument("--input", type=Path, default=Path("data/quyen5.wikitext"))
    parser.add_argument("--output", type=Path, default=Path("data/years.csv"))
    args = parser.parse_args(argv)
    if not args.input.exists():
        parser.error(f"chưa có {args.input}, hãy chạy 'uv run neo chronicle fetch' trước")

    rows = read_years(args.input.read_text(encoding="utf-8"))
    write_csv(rows, args.output)
    review = [row for row in rows if row.status == "review"]
    print(f"{len(rows)} tiêu đề năm, {len(review)} cần duyệt -> {args.output}")
    for row in review:
        print(f"  dòng {row.line}: {row.heading} -> {row.year or '?'} ({row.note})")


if __name__ == "__main__":
    main()
