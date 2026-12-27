"""Đo riêng thời gian trip.solve và đối chiếu kết quả trên 41 ca cố định."""

import hashlib
import json
import random
import statistics
import time
from pathlib import Path

from neo_timeline import places, record, simulate, trip

DATA = Path("data")


def cases(pool):
    rng = random.Random(407)
    for i in range(40):
        made = simulate.make_trip(rng, pool, DATA, even=bool(i % 2))
        if made is None:
            raise ValueError(f"không tạo được ca thứ {i + 1}, kiểm tra lại dữ liệu")
        case, _ = made
        if i in (1, 3, 5, 7):
            case.more = [("xuat_phat", {"cau": "câu khác", "gio_di": [1.25, 1.75]})]
            case.starts = simulate.STARTS[:2]
        yield case
    yield trip.read_case(Path("examples/hom_qua.toml"))


def measure(tests, pool):
    costs, results = [], []
    for case in tests:
        start = time.perf_counter()
        answer = trip.solve(case, pool, DATA)
        costs.append(time.perf_counter() - start)
        results.append((
            [(p.id, v) for p, v in answer.places],
            answer.questions,
            [(r.name, r.chance) for r in answer.routes],
            answer.removed,
            trip.report(answer),
        ))
    payload = json.dumps(results, ensure_ascii=False, sort_keys=True).encode()
    digest = hashlib.sha256(payload).hexdigest()
    print(f"{len(tests)} ca, tổng {sum(costs):.4f} s, trung vị {statistics.median(costs):.4f} s, SHA-256 {digest}", flush=True)
    return digest


def main():
    with record.offline():
        pool = places.load(DATA / "places_vn.txt")
        tests = list(cases(pool))
        print(f"Mã Neo {record.CODE}", flush=True)
        if measure(tests, pool) != measure(tests, pool):
            raise ValueError("hai lượt chạy cho kết quả khác nhau")


if __name__ == "__main__":
    main()
