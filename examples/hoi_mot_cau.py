"""So cách chọn một câu trên cùng chuyến, cả khi gỡ nơi thật. Chỉ đọc dữ liệu đã lưu."""

import argparse
import hashlib
import random
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import quantiles

from neo_timeline import clarify, places, record, simulate, trip

DATA = Path("data")
LIST = DATA / "places_vn.txt"
SKIP = 0.20
ERRORS = (0.0, 0.10, 0.30)
METHODS = ("gốc", "km", "bit", "hạng 1")


def policies(answer):
    options = clarify.plans(answer)
    return {
        "gốc": None,
        "km": next((p for p in options if p.question.key == "km"), None),
        "bit": clarify.most_bits(answer, options),
        "hạng 1": clarify.best(options),
    }


def outcomes(before, plan, known, error):
    """Giữ nguyên mẫu số nếu máy không hỏi, thiếu đáp án hoặc người đi không nhớ."""
    if plan is None or plan.question.key not in known:
        yield 1.0, before, False
        return
    correct = known[plan.question.key]
    if correct not in plan.replies:
        raise ValueError("đáp án không thuộc các lựa chọn")
    yield SKIP, before, False
    for label, revision in plan.replies.items():
        chance = 1 - error if label == correct else error / (len(plan.replies) - 1)
        yield (1 - SKIP) * chance, revision.places, not revision.supported


def score(before, plan, known, truth, error):
    return tally(before, plan, truth, outcomes(before, plan, known, error))


def tally(before, plan, truth, branches):
    row = Counter(n=1)
    if plan:
        row["hỏi"] = 1
        row[plan.question.key] = 1
    was_right = before[0][0] == truth
    for w, after, unsupported in branches:
        top, p = after[0]
        right = top == truth
        high = p >= clarify.HIGH
        stable = clarify.stable(before, after)
        row["đúng"] += w * right
        row["ba"] += w * any(place == truth for place, _ in after[:3])
        row["sửa"] += w * (right and not was_right)
        row["hỏng"] += w * (was_right and not right)
        row["cao"] += w * high
        row["cao sai"] += w * (high and not right)
        row["mới cao"] += w * (high and not stable)
        row["ổn định"] += w * stable
        row["ổn định sai"] += w * (stable and not right)
        row["ngoài"] += w * unsupported
    return row


def run(pool, data, n, seed, even):
    rng = random.Random(seed)
    tables = defaultdict(Counter)
    paired = []
    count = 0
    for _ in range(100 * n):
        if count == n:
            break
        made = simulate.make_trip(rng, pool, data, even)
        if made is None:
            continue
        case, truth = made
        count += 1
        for missing in (False, True):
            candidates = [p for p in pool if p.id != truth.id] if missing else pool
            answer = trip.solve(case, candidates, data)
            chosen = policies(answer)
            known = simulate.observed(case, truth, data)
            listed = truth in dict(answer.places)
            if not listed and not missing:
                tables[False, "lọc", "gốc"][answer.removed[truth.id]] += 1
            for error in ERRORS:
                hits = {}
                for name, plan in chosen.items():
                    row = score(answer.places, plan, known, truth, error)
                    hits[name] = row["đúng"]
                    row["còn đích"] = int(listed)
                    tables[missing, error, name].update(row)
                if not missing and error == clarify.ERROR:
                    paired.append((hits["hạng 1"] - hits["bit"], hits["hạng 1"] - hits["gốc"]))
    if count < n:
        raise ValueError(f"chỉ tạo được {count}/{n} chuyến, kiểm tra danh sách nơi và dữ liệu đã lưu")
    return tables, paired


def interval(groups, repeats=10_000):
    """Bốc lại các chênh lệch theo chuyến, bảo toàn số mẫu của từng cách bốc đích."""
    rng = random.Random(20261226)
    n = sum(map(len, groups))
    samples = [100 * sum(sum(rng.choices(group, k=len(group))) for group in groups) / n for _ in range(repeats)]
    cuts = quantiles(samples, n=40, method="inclusive")
    return 100 * sum(map(sum, groups)) / n, cuts[0], cuts[-1]


def run_seed(args):
    seed, even, n = args
    with record.offline():
        return run(places.load(LIST), DATA, n, seed, even)


def summary(title, tables):
    print(f"\n{title}")
    print("Đích bị loại", dict(tables[False, "lọc", "gốc"]))
    fields = ("n", "còn đích", "hỏi", "đúng", "ba", "sửa", "hỏng", "cao", "cao sai", "mới cao", "ổn định", "ổn định sai", "ngoài")
    print("đích | nhầm | cách | " + " | ".join(fields))
    for missing in (False, True):
        for error in ERRORS:
            for name in METHODS:
                row = tables[missing, error, name]
                print(f"{'gỡ' if missing else 'gốc'} | {error:.0%} | {name} | " + " | ".join(f"{row[k]:.4f}" for k in fields))
        for name in METHODS[2:]:
            row = tables[missing, clarify.ERROR, name]
            print(name, {k: row[k] for k in ("loai", "di", "km", "mua")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, choices=range(1, 5), default=1)
    parser.add_argument("--seed-dau", type=int, default=9)
    parser.add_argument("--so-chuyen", type=int, default=100, help="số chuyến mỗi seed")
    args = parser.parse_args()
    if args.so_chuyen < 1:
        parser.error("mỗi seed cần ít nhất một chuyến")
    print(f"{len(places.load(LIST))} nơi, SHA-256 {hashlib.sha256(LIST.read_bytes()).hexdigest()}")
    print(f"Mã Neo {record.CODE}, bỏ qua {SKIP:.0%}, máy giả định nhầm {clarify.ERROR:.0%}", flush=True)
    jobs = [(args.seed_dau + i, i >= 4, args.so_chuyen) for i in range(8)]
    groups = [defaultdict(Counter) for _ in range(3)]
    paired = [[], []]
    with ProcessPoolExecutor(args.jobs) as workers:
        for (seed, even, _), (tables, differences) in zip(jobs, workers.map(run_seed, jobs), strict=True):
            paired[even].extend(differences)
            for key, row in tables.items():
                groups[even][key].update(row)
                groups[2][key].update(row)
            hits = [round(tables[False, clarify.ERROR, name]["đúng"], 4) for name in METHODS]
            print(f"Seed {seed}, bốc đều {even}, đúng hạng nhất {hits}", flush=True)
    for title, tables in zip(("Theo trọng số", "Bốc đều", "Chung"), groups, strict=True):
        summary(title, tables)
    for i, other in enumerate(("bit", "gốc")):
        delta, low, high = interval([[d[i] for d in group] for group in paired])
        print(f"Hạng 1 trừ {other}, điểm phần trăm {delta:+.4f}, khoảng bootstrap 95% [{low:+.4f}, {high:+.4f}]")


if __name__ == "__main__":
    main()
