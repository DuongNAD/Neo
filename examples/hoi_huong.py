"""Đo câu hỏi về hướng trên cùng chuyến, với các mức sai số khi nhớ lại."""

import argparse
import hashlib
import random
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

from neo_timeline import clarify, compass, places, record, simulate, trip

if __package__:
    from . import hoi_mot_cau as study
else:
    import hoi_mot_cau as study

# (bán kính góc nhớ, độ lệch cố định, xác suất bỏ qua)
SETTINGS = {
    "hướng": (45, 0, 0.2),
    "nhớ sát": (22.5, 0, 0.2),
    "nhớ xa": (90, 0, 0.2),
    "lệch phải": (45, 45, 0.2),
    "bỏ nửa": (45, 0, 0.5),
}


def outcomes(before, plan, angle, spread, bias, skip):
    if plan is None or angle is None:
        yield 1.0, before, False
        return
    yield skip, before, False
    for label, p in compass.replies(angle + bias, spread).items():
        revision = plan.replies[label]
        yield (1 - skip) * p, revision.places, not revision.supported


def compare(answer, truth, data):
    conventional = clarify.best(clarify.plans(answer))
    direction = clarify.direction(answer)
    chosen = clarify.best([direction]) if direction else None
    # Chỉ sinh lời đáp khi đã cố định cả hai câu.
    angle = compass.bearing(answer.case.starts[0], truth)
    known = simulate.observed(answer.case, truth, data)
    rows = {
        "gốc": study.score(answer.places, None, {}, truth, clarify.ERROR),
        "hỏi": study.score(answer.places, conventional, known, truth, clarify.ERROR),
    }
    for name, settings in SETTINGS.items():
        branches = outcomes(answer.places, chosen, angle, *settings)
        row = study.tally(answer.places, chosen, truth, branches)
        row["gần"] = int(angle is None)
        rows[name] = row
    return rows


def run(pool, data, n, seed, even):
    rng = random.Random(seed)
    totals = defaultdict(Counter)
    paired = []
    for _ in range(100 * n):
        if len(paired) == n:
            break
        made = simulate.make_trip(rng, pool, data, even)
        if made is None:
            continue
        case, truth = made
        for missing in (False, True):
            candidates = [p for p in pool if p.id != truth.id] if missing else pool
            answer = trip.solve(case, candidates, data)
            rows = compare(answer, truth, data)
            for name, row in rows.items():
                totals[missing, name].update(row)
            if not missing:
                paired.append(tuple(rows["hướng"][k] - rows["hỏi"][k] for k in ("đúng", "ba")))
    if len(paired) != n:
        raise ValueError("không tạo đủ chuyến, kiểm tra lại dữ liệu")
    return totals, paired


def worker(args):
    with record.offline():
        return run(places.load(study.LIST), study.DATA, *args)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, choices=range(1, 5), default=1)
    parser.add_argument("--seed-dau", type=int, default=33)
    parser.add_argument("--so-chuyen", type=int, default=100, help="số chuyến mỗi seed")
    args = parser.parse_args()
    if args.so_chuyen < 1:
        parser.error("mỗi seed cần ít nhất một chuyến")
    print(f"{len(places.load(study.LIST))} nơi, SHA-256 {hashlib.sha256(study.LIST.read_bytes()).hexdigest()}")
    print(f"Mã Neo {record.CODE}, sai số hướng ±{compass.SPREAD:g}°, chọn ngẫu nhiên {compass.GUESS:.0%}", flush=True)
    jobs = [(args.so_chuyen, args.seed_dau + i, i >= 4) for i in range(8)]
    groups = [defaultdict(Counter) for _ in range(3)]
    paired = [[], []]
    with ProcessPoolExecutor(args.jobs) as workers:
        for (_, seed, even), (totals, diffs) in zip(jobs, workers.map(worker, jobs), strict=True):
            paired[even].extend(diffs)
            for key, row in totals.items():
                groups[even][key].update(row)
                groups[2][key].update(row)
            print(f"Seed {seed}, hỏi {totals[False, 'hỏi']['đúng']:.4f}, hướng {totals[False, 'hướng']['đúng']:.4f}", flush=True)
    fields = ("n", "hỏi", "đúng", "ba", "sửa", "hỏng", "cao", "cao sai", "ổn định", "ổn định sai", "ngoài")
    for name, tables in zip(("Theo trọng số", "Bốc đều", "Chung"), groups, strict=True):
        print(f"\n{name}, {tables[False, 'hướng']['gần']} đích gần")
        print("đích | cách | " + " | ".join(fields))
        for (missing, mode), row in tables.items():
            print(f"{'gỡ' if missing else 'gốc'} | {mode} | " + " | ".join(f"{row[k]:.4f}" for k in fields))
    for index, metric in enumerate(("Hướng trừ hỏi", "Trong ba, hướng trừ hỏi")):
        delta, low, high = study.interval([[pair[index] for pair in group] for group in paired])
        print(f"{metric}, điểm phần trăm {delta:+.4f}, khoảng bootstrap 95% [{low:+.4f}, {high:+.4f}]")


if __name__ == "__main__":
    main()
