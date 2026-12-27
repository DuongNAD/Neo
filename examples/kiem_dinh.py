"""Đo xếp hạng khi có và khi bỏ đúng nơi thật. Chỉ dùng bộ nhớ đệm của neo score."""

import argparse
import hashlib
import random
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import mean, median

from neo_timeline import places, record, simulate, trip

DATA = Path("data")
LIST = DATA / "places_vn.txt"
FULL = "thêm thời tiết"
WITHOUT = "bỏ nơi thật"


def paired(pool, folder, n, seed, even):
    """Bốc lại đúng các chuyến của simulate.run, chỉ đổi tập ứng viên lúc giải."""
    rows = simulate.run(pool, folder, n, seed, even)
    rng = random.Random(seed)
    removed = []
    while len(removed) < n:
        made = simulate.make_trip(rng, pool, folder, even)
        if made is None:
            continue
        case, truth = made
        rest = [p for p in pool if p.id != truth.id]
        ranking = trip.solve(case, rest, folder).places
        removed.append(simulate._score(ranking, truth))
    rows[WITHOUT] = removed
    return rows


def run_seed(seed):
    with record.offline():
        pool = places.load(LIST)
        return [paired(pool, DATA, 100, seed, even) for even in (False, True)]


def run_lies(seed):
    with record.offline():
        return simulate.run_lies(places.load(LIST), DATA, 100, seed)


def summarize_lies(results):
    found = {"chuyến": [], "nghi oan": []}
    for result in results:
        for key, items in found.items():
            items.extend(result[key])
    print(simulate.report_lies(found))
    for key in ("trước", "sau", "bắt được"):
        print(f"{key} {sum(row[key] for row in found['chuyến'])}/{len(found['chuyến'])}")
    print(f"Bị nghi trước khi cài {sum(found['nghi oan'])}/{len(found['nghi oan'])} manh mối")


def selection(full, removed, threshold):
    """Đếm trên cùng chuyến. Chỉ trả lời khi điểm hạng nhất đạt ngưỡng ở lần đang xét."""
    kept = errors = missing = new = 0
    for a, b in zip(full, removed, strict=True):
        answer = a["p1"] >= threshold
        after = b["p1"] >= threshold
        kept += answer
        errors += answer and not a["top1"]
        missing += after
        new += after and not answer
    return kept, errors, missing, new


def summary(rows):
    for name, items in rows.items():
        hits = [sum(r[k] for r in items) for k in ("top1", "top3", "in80")]
        size = median(r["size80"] for r in items)
        km = median(r["km"] for r in items)
        print(f"{name} | {hits} | {size:g} nơi | {km:.1f} km")
    full = rows[FULL]
    before = rows["thêm điểm đi và giờ đi"]
    changes = Counter((a["top1"], b["top1"]) for a, b in zip(before, full, strict=True))
    print(f"Thời tiết, sai thành đúng {changes[False, True]}, đúng thành sai {changes[True, False]}")
    for name in (FULL, WITHOUT):
        items = rows[name]
        print(f"{name}, đầu bảng trung bình {mean(r['p1'] for r in items):.2%}")
    print("Ngưỡng | trả lời khi đủ đích | sai trong số đã trả lời | vẫn trả lời khi gỡ đích | mới vượt ngưỡng sau khi gỡ")
    for t in (0.0, 0.5, 0.8, 0.95):
        kept, errors, missing, new = selection(full, rows[WITHOUT], t)
        risk = f"{errors}/{kept}" if kept else "chưa đo được"
        print(f"{t:.0%} | {kept}/{len(full)} | {risk} | {missing}/{len(full)} | {new}")
    print(f"Brier nhị phân cho hạng 1 đúng, có nơi thật {mean((r['p1'] - r['top1'])**2 for r in full):.5f}")
    print(f"Sau khi bỏ, hạng 1 còn trong 10 km {sum(r['km'] <= 10 for r in rows[WITHOUT])}/{len(full)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, choices=range(1, 5), default=1)
    parser.add_argument("--seed-dau", type=int, default=1, help="giá trị đầu trong bốn seed liên tiếp")
    parser.add_argument("--cai-sai", action="store_true", help="chỉ thử cài một manh mối sai vào 400 chuyến")
    args = parser.parse_args()
    seeds = range(args.seed_dau, args.seed_dau + 4)
    print(f"Seed {seeds[0]} đến {seeds[-1]}")
    print(f"{len(places.load(LIST))} nơi, SHA-256 {hashlib.sha256(LIST.read_bytes()).hexdigest()}")
    print(f"Mã Neo {record.CODE}")
    series = [defaultdict(list), defaultdict(list)]
    with ProcessPoolExecutor(args.jobs) as workers:
        if args.cai_sai:
            summarize_lies(workers.map(run_lies, seeds))
            return
        for seed, result in zip(seeds, workers.map(run_seed, seeds), strict=True):
            for group, tables in zip(series, result, strict=True):
                for name, items in tables.items():
                    group[name].extend(items)
            print(f"Xong seed {seed}", flush=True)
    for name, rows in zip(("Theo trọng số", "Bốc đều"), series, strict=True):
        print(f"\n{name}, 400 chuyến | [đúng đầu, trong 3, nhóm 80%] | cỡ nhóm và km trung vị")
        summary(rows)


if __name__ == "__main__":
    main()
