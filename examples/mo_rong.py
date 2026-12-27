"""So hai bảng xếp hạng trước và sau khi mở lại các phương án ngoài nhóm 99,5%."""

import argparse
import hashlib
import random
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from neo_timeline import clarify, places, record, simulate, trip

DATA = Path("data")
LIST = DATA / "places_vn.txt"
SKIP = 0.20
CASES = ("gốc", "gỡ đích", "cài sai")
MODES = ("trước", "trước mở", "sau", "chỉ khi không khớp", "sau mở")


def replies(plan, known):
    """Xét cả lúc bỏ qua. Chia đều 10% nhầm giữa các lựa chọn sai."""
    if plan is None or plan.question.key not in known:
        yield None, 1.0
        return
    correct = known[plan.question.key]
    if correct not in plan.replies:
        raise ValueError("nhãn thật không nằm trong các lựa chọn")
    yield None, SKIP
    for label in plan.replies:
        share = 1 - clarify.ERROR if label == correct else clarify.ERROR / (len(plan.replies) - 1)
        yield label, (1 - SKIP) * share


def score(row, truth, base, ranked, w, *, opened=False):
    """Luôn đối chiếu với bảng thường ở cùng nhánh trả lời."""
    before = base[0][0] == truth
    right = ranked[0][0] == truth
    before3 = any(p == truth for p, _ in base[:3])
    in3 = any(p == truth for p, _ in ranked[:3])
    high = ranked[0][1] >= clarify.HIGH
    row["n"] += w
    row["mở"] += w * opened
    row["có đích"] += w * any(p == truth for p, _ in ranked)
    row["đầu"] += w * right
    row["sửa 1"] += w * (right and not before)
    row["hỏng 1"] += w * (before and not right)
    row["ba"] += w * in3
    row["sửa 3"] += w * (in3 and not before3)
    row["hỏng 3"] += w * (before3 and not in3)
    row["cao"] += w * high
    row["cao sai"] += w * (high and not right)
    row["đổi đầu"] += w * (base[0][0] != ranked[0][0])


def compare(usual, expanded, truth, data):
    """Chỉ bộ chấm biết nơi thật. Khóa câu hỏi trước khi tạo câu trả lời."""
    plan = clarify.best(clarify.plans(usual))
    other = clarify.reapply(expanded, plan) if plan else None
    known = simulate.observed(usual.case, truth, data)
    tables = defaultdict(Counter)
    info = tables["lọc"]
    info["chuyến"] = 1
    info["phương án thường"] = len(usual.result.ranking)
    info["phương án mở"] = len(expanded.result.ranking)
    info["không dùng lại được câu"] = int(plan is not None and other is None)
    info["hỏi"] = int(plan is not None)
    if truth.id in usual.removed:
        info[usual.removed[truth.id]] = 1
        for rank, (p, _) in enumerate(expanded.places, 1):
            if p == truth:
                info["hạng khi lấy lại " + str(rank)] += 1
    score(tables["trước"], truth, usual.places, usual.places, 1)
    score(tables["trước mở"], truth, usual.places, expanded.places, 1, opened=bool(usual.pruned))
    for label, w in replies(plan, known):
        base = plan.replies[label].places if label is not None else usual.places
        conflict = label is not None and not plan.replies[label].supported
        open_now = bool(usual.pruned) and label is not None
        after = other.replies[label].places if open_now and other else base
        info["không khớp"] += w * conflict
        info["khớp lại"] += w * bool(conflict and other and other.replies[label].supported)
        score(tables["sau"], truth, base, base, w)
        score(tables["chỉ khi không khớp"], truth, base, after if conflict else base, w, opened=open_now and conflict)
        score(tables["sau mở"], truth, base, after, w, opened=open_now)
    return tables


def run(pool, data, n, seed, even, scenario):
    rng, wrong = random.Random(seed), random.Random(seed + 10_000)
    tables = defaultdict(Counter)
    for _ in range(100 * n):
        if tables["lọc"]["chuyến"] == n:
            break
        made = simulate.make_trip(rng, pool, data, even)
        if made is None:
            continue
        case, truth = made
        if scenario == "cài sai":
            case, _ = simulate.lie(wrong, case)
        candidates = [p for p in pool if p.id != truth.id] if scenario == "gỡ đích" else pool
        usual = trip.solve(case, candidates, data)
        expanded = trip.solve(case, candidates, data, full_pool=True) if usual.pruned else usual
        for name, row in compare(usual, expanded, truth, data).items():
            tables[name].update(row)
    if tables["lọc"]["chuyến"] != n:
        raise ValueError("không tạo đủ chuyến, kiểm tra lại dữ liệu đã lưu")
    return tables


def worker(args):
    with record.offline():
        return run(places.load(LIST), DATA, *args)


def report(scenario, group, tables):
    print(f"\n{scenario} · {group}")
    print("Bước lọc", dict(sorted((k, round(v, 4)) for k, v in tables["lọc"].items())))
    fields = list(tables["trước"])
    print("cách | " + " | ".join(fields))
    for name in MODES:
        print(name + " | " + " | ".join(f"{tables[name][key]:.4f}" for key in fields))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, choices=range(1, 5), default=1)
    parser.add_argument("--seed-dau", type=int, default=25)
    parser.add_argument("--so-chuyen", type=int, default=100, help="số chuyến mỗi seed")
    parser.add_argument("--tinh-huong", choices=CASES, help="mặc định chạy cả ba tình huống")
    args = parser.parse_args()
    if args.so_chuyen < 1:
        parser.error("mỗi seed cần ít nhất một chuyến")
    print(f"{len(places.load(LIST))} nơi, SHA-256 {hashlib.sha256(LIST.read_bytes()).hexdigest()}")
    print(f"Mã Neo {record.CODE}, bỏ qua {SKIP:.0%}, nhầm {clarify.ERROR:.0%}", flush=True)
    with ProcessPoolExecutor(args.jobs) as workers:
        for scenario in ([args.tinh_huong] if args.tinh_huong else CASES):
            jobs = [(args.so_chuyen, args.seed_dau + i, i >= 4, scenario) for i in range(8)]
            groups = [defaultdict(Counter) for _ in range(3)]
            for (_, seed, even, _), tables in zip(jobs, workers.map(worker, jobs), strict=True):
                for key, row in tables.items():
                    groups[even][key].update(row)
                    groups[2][key].update(row)
                print(f"{scenario}, seed {seed}, trong ba sau hỏi {tables['sau']['ba']:.4f} → {tables['sau mở']['ba']:.4f}", flush=True)
            for name, tables in zip(("theo trọng số", "bốc đều", "chung"), groups, strict=True):
                report(scenario, name, tables)


if __name__ == "__main__":
    main()
