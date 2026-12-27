"""Thử che mốc trên tiêu đề quyển 5. Chỉ kiểm logic, không chấm độ đúng của sử liệu."""

import hashlib
import random
from collections import Counter
from itertools import pairwise
from pathlib import Path

from neo_timeline.chronicle import logic
from neo_timeline.chronicle.canchi import ERA_START, can_chi
from neo_timeline.chronicle.years import read_years

SOURCE = Path("data/quyen5.wikitext")
MODES = ("Bỏ thứ tự", "Chỉ trước sau", "Cách một năm", "Đổi sai ba mốc", "Dịch cả chuỗi")


def trial(years, seed, hidden=14, planted=3):
    rng = random.Random(seed)
    ids = [f"M{n}" for n in rng.sample(range(10000, 99999), len(years))]
    truth = dict(zip(ids, years, strict=True))
    mask = set(rng.sample(ids, hidden))
    visible = [key for key in ids if key not in mask]
    broken = set(rng.sample(visible, planted))
    names = rng.sample(range(10000, 99999), len(ids) - 1)
    links = [(f"L{n}", a, b, 1) for n, a, b in zip(names, ids[:-1], ids[1:], strict=True)]
    order = list(ids)
    rng.shuffle(order)
    rng.shuffle(links)
    for mode in MODES:
        bounds = {}
        for key in order:
            if key in mask:
                bounds[key] = (None, None)
            else:
                shift = mode == "Dịch cả chuỗi" or (mode == "Đổi sai ba mốc" and key in broken)
                year = truth[key] + int(shift)
                bounds[key] = (year, year)
        if mode == "Bỏ thứ tự":
            relations = []
        elif mode == "Chỉ trước sau":
            relations = [(label, a, b, None) for label, a, b, _ in links]
        else:
            relations = links
        # Hàm giải không nhận văn bản, vị trí dòng, can chi, niên hiệu hay đáp án.
        result = logic.solve(bounds, relations)
        row = Counter(rounds=1, conflicts=int(bool(result.conflicts)))
        for key in mask:
            w = result.windows.get(key)
            if w is None:
                row["stopped"] += 1
            elif w.low is None or w.high is None or w.low != w.high:
                row["unknown"] += 1
            elif w.low == truth[key]:
                row["right"] += 1
            else:
                row["wrong"] += 1
        yield mode, row


def main():
    raw = SOURCE.read_bytes()
    rows = read_years(raw.decode())
    # Tạo chuẩn nội bộ từ niên hiệu. Không dùng năm kết luận bằng bỏ phiếu.
    years = [ERA_START[r.era] + r.era_year - 1 for r in rows]
    if len(rows) != 68 or not all(b == a + 1 for a, b in pairwise(years)):
        raise ValueError("phép thử yêu cầu đúng 68 tiêu đề liên tiếp của quyển 5")
    print("SHA-256", hashlib.sha256(raw).hexdigest())
    print(f"{len(rows)} tiêu đề, {years[0]}–{years[-1]}, kiểm theo niên hiệu")
    for row, year in zip(rows, years, strict=True):
        if row.can_chi_read != can_chi(year):
            print(f"L{row.line} · {year} · ghi {row.can_chi_read}, tính {can_chi(year)}")
    print("Kiểm riêng, không đưa can chi vào phép suy năm")
    for shift in (0, 1, 60):
        count = sum(row.can_chi_read != can_chi(year + shift) for row, year in zip(rows, years, strict=True))
        print(f"Dịch {shift:+d} năm · không khớp can chi {count}/{len(rows)}")
    print("20 lần, seed 41–60, mỗi lần che 14 mốc, chỉ nhận năm từ các mốc còn lại")
    totals = {m: Counter() for m in MODES}
    for seed in range(41, 61):
        for mode, scores in trial(years, seed):
            totals[mode].update(scores)
    print("Cách thử | lượt | lượt có mâu thuẫn | đúng năm | sai năm | chưa chốt | tạm dừng")
    for mode, row in totals.items():
        keys = ("right", "wrong", "unknown", "stopped")
        if sum(row[k] for k in keys) != 20 * 14:
            raise ValueError("chưa chấm hết các năm bị che")
        print(mode, *(row[k] for k in ("rounds", "conflicts", *keys)), sep=" | ")


if __name__ == "__main__":
    main()
