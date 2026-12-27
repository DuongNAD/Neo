"""Chấm điểm trên các chuyến đi giả lập, vì ở đó biết chắc đáp án.

Giới hạn cần nhớ: thời tiết, giờ lái xe và mức nổi tiếng của các nơi dùng để tạo chuyến đi
cũng chính là số liệu dùng để suy luận, nên điểm ở đây đẹp hơn thực tế. Vì vậy chấm hai kiểu:
`popular` bốc nơi đến theo mức nổi tiếng (lạc quan), `even` bốc đều mọi nơi (bi quan). Điểm này
cho biết phép tính có chạy đúng và xác suất có đáng tin không, chứ không thay được chuyến đi thật.
"""

import random
from collections import defaultdict
from dataclasses import replace
from datetime import date
from pathlib import Path
from statistics import median

from . import clarify, recheck, roads, trip, weather, weigh
from .core import Contradiction, Result, doubt
from .places import Place, distance_km, elevation_fit
from .weigh import SUSPICIOUS

DAYS = [date(2026, 1, 15), date(2026, 4, 15)]
STARTS = [
    trip.Start("Hà Nội", 21.03, 105.85),
    trip.Start("Hòa Lạc", 21.0, 105.5),
    trip.Start("Đà Nẵng", 16.06, 108.21),
    trip.Start("TP.HCM", 10.78, 106.70),
]
REACH_KM = 420  # chuyến dài nhất là 11 tiếng, xa hơn mức này thì không kịp về
WRONG = 0.05  # tỷ lệ lời kể bị nhớ nhầm


def make_trip(rng: random.Random, candidates: list[Place], cache: Path, even: bool = False) -> tuple[trip.Case, Place] | None:
    """Chọn một chuyến đi, rồi kể lại nó theo kiểu người thật: làm tròn, bỏ sót, có khi nhầm."""
    day, start = rng.choice(DAYS), rng.choice(STARTS)
    begin = rng.randint(6, 13)
    end = min(24, begin + rng.randint(5, 11))
    pace = rng.uniform(1.0, 1.7)
    near = [p for p in candidates if distance_km(start.lat, start.lon, p.lat, p.lon) <= REACH_KM]
    routes = roads.load(start.lat, start.lon, near, cache / "roads")
    reachable = {}
    for place in near:
        hours = routes[place.id][1] * pace
        if 0.3 <= hours and 2 * hours + 1 <= end - begin:
            reachable[place] = hours
    if not reachable:
        return None
    truth = rng.choices(list(reachable), [1 if even else p.weight for p in reachable])[0]
    there = weather.load(day, [truth], cache / "weather")[truth.id][begin:end]
    if not there:
        return None

    told = truth.elevation + rng.gauss(0, 50)
    if rng.random() < WRONG:
        told = rng.uniform(0, 1500)
    hours = reachable[truth] if rng.random() >= WRONG else rng.uniform(0.5, 4)
    rounded = max(0.5, round(hours * 2) / 2)
    clues: dict[str, dict] = {
        "do_cao": {"met": max(0, round(told / 50) * 50), "cau": "độ cao kể lại"},
        "xuat_phat": {"cau": "điểm xuất phát", "gio_di": [rounded - 0.25, rounded + 0.25]},
    }
    # Chỉ kể khi có thật; không nhắc tới thì không coi là bằng chứng ngược lại.
    for key, fit in (("lanh", weather.cold_fit), ("suong_mu", weather.fog_fit), ("mua", weather.rain_fit)):
        if rng.random() < fit(there):
            clues[key] = {"cau": key}
    return trip.Case("", day, begin, end, clues, [start], [], trip.PACES, [], {}, None, {}, []), truth


def observed(case: trip.Case, truth: Place, data: Path) -> dict[str, str]:
    """Đáp án cho câu hỏi đóng của bộ chấm, kể cả khi nơi thật đã rơi khỏi bảng."""
    start, = case.starts
    km, hours = roads.load(start.lat, start.lon, [truth], data / "roads")[truth.id]
    window = weather.load(case.day, [truth], data / "weather")[truth.id][case.begin:case.end]
    return clarify.labels(trip.Option(truth, start, km, hours), window)


def prepare(candidates: list[Place], cache: Path) -> None:
    """Tải đường đi và thời tiết một lần; lần đầu mất vài phút vì máy chủ giới hạn lượt gọi."""
    for start in STARTS:
        near = [p for p in candidates if distance_km(start.lat, start.lon, p.lat, p.lon) <= REACH_KM]
        roads.load(start.lat, start.lon, near, cache / "roads")
    for day in DAYS:
        weather.load(day, candidates, cache / "weather")


SETUPS = {
    "chỉ độ cao": {"do_cao"},
    "thêm điểm đi và giờ đi": {"do_cao", "xuat_phat"},
    "thêm thời tiết": {"do_cao", "xuat_phat", "lanh", "suong_mu", "mua"},
}


def lie(rng: random.Random, case: trip.Case) -> tuple[trip.Case, str]:
    """Bản sao của vụ việc có một câu bị thay bằng câu sai rõ rệt, kèm tên manh mối sai."""
    if rng.random() < 0.5:
        told = case.clues["do_cao"]["met"]
        wrong = rng.choice([m for m in range(0, 2501, 100) if abs(m - told) >= 700])
        return replace(case, clues=case.clues | {"do_cao": {"met": wrong, "cau": "câu sai"}}), "độ cao"
    low, high = case.clues["xuat_phat"]["gio_di"]
    middle = (low + high) / 2
    wrong = rng.choice([h / 2 for h in range(1, 12) if abs(h / 2 - middle) >= 1.5])
    start = case.clues["xuat_phat"] | {"gio_di": [wrong - 0.25, wrong + 0.25]}
    return replace(case, clues=case.clues | {"xuat_phat": start}), "đường đi"


def _error(name: str, value: float, case: trip.Case, truth: Place, honest: trip.Answer) -> float:
    """Giá trị này lệch bao nhiêu so với sự thật: mét với độ cao, giờ với đường đi."""
    if name == "độ cao":
        return abs(value - truth.elevation)
    option = next(o for o in honest.result.fit if o.place == truth)
    return abs(value - sum(option.hours * pace * share for pace, share in case.paces.items()))


def run_lies(candidates: list[Place], cache: Path, trips: int, seed: int) -> dict[str, list]:
    """Cài một câu sai vào mỗi chuyến: còn tìm ra không, có bắt được không, đoán lại có đúng không."""
    prepare(candidates, cache)
    rng, rows, blamed = random.Random(seed), [], []
    while len(rows) < trips:
        if (made := make_trip(rng, candidates, cache)) is None:
            continue
        case, truth = made
        honest = trip.solve(case, candidates, cache)
        names = [c.name for c in trip.clues(case, honest.hours) if c.p_wrong]
        blamed += [doubt(honest.result, name) >= SUSPICIOUS for name in names]
        planted, name = lie(rng, case)
        try:
            fooled = trip.solve(planted, candidates, cache)
        except Contradiction:
            continue
        row = {
            "trước": truth in [p for p, _ in honest.places[:3]],
            "sau": truth in [p for p, _ in fooled.places[:3]],
            "bắt được": doubt(fooled.result, name) >= SUSPICIOUS,
            "tên": name,
            "thật": _error(name, 0, case, truth, honest) if truth in {o.place for o in honest.result.fit} else None,
        }
        if row["bắt được"] and row["thật"] is not None:
            said = planted.clues["do_cao"]["met"] if name == "độ cao" else sum(planted.clues["xuat_phat"]["gio_di"]) / 2
            guesses, _ = recheck.guess(weigh.Scale(fooled, candidates, cache), name)
            row["câu sai lệch"] = _error(name, said, case, truth, honest)
            row["đoán lệch"] = _error(name, guesses[0].value, case, truth, honest) if guesses else None
            row["đoán chắc"] = guesses[0].chance if guesses else None
        rows.append(row)
    return {"chuyến": rows, "nghi oan": blamed}


def report_lies(found: dict[str, list]) -> str:
    rows, blamed = found["chuyến"], found["nghi oan"]

    def share(key: str) -> str:
        return f"{sum(row[key] for row in rows) / len(rows):.0%}"

    lines = [
        f"CÀI MỘT CÂU SAI vào {len(rows)} chuyến",
        f"  nơi đúng trong 3 nơi đầu: chưa cài {share('trước')}, đã cài {share('sau')}",
        f"  bắt được câu sai {share('bắt được')}, bị nghi trước khi cài {sum(blamed) / len(blamed):.0%}",
    ]
    for name, unit in (("độ cao", "m"), ("đường đi", "tiếng")):
        caught = [row for row in rows if row["tên"] == name and "câu sai lệch" in row]
        guessed = [row for row in caught if row["đoán lệch"] is not None]
        if guessed:
            before, after = median(r["câu sai lệch"] for r in guessed), median(r["đoán lệch"] for r in guessed)
            digits = 0 if unit == "m" else 1
            usual = median(r["thật"] for r in guessed)
            blind = median(abs(r["thật"] - usual) for r in guessed)  # lúc nào cũng đoán một số cố định
            lines.append(
                f"  {name}: đoán lại được {len(guessed)}/{len(caught)} câu đã bắt; "
                f"câu sai lệch {before:.{digits}f} {unit}, giá trị đoán lệch {after:.{digits}f} {unit}, "
                f"luôn đoán một số cố định thì lệch {blind:.{digits}f} {unit} (trung vị)"
            )
    return "\n".join(lines)


def run(candidates: list[Place], cache: Path, trips: int, seed: int, even: bool = False) -> dict[str, list[dict]]:
    if trips < 1:
        raise ValueError("cần ít nhất một chuyến")
    prepare(candidates, cache)
    rng = random.Random(seed)
    scores: dict[str, list[dict]] = defaultdict(list)
    done = 0
    while done < trips:
        made = make_trip(rng, candidates, cache, even)
        if made is None:
            continue
        done += 1
        case, truth = made
        nearest = max(candidates, key=lambda p: elevation_fit(p, case.clues["do_cao"]["met"]) * p.weight)
        scores["cách đơn giản: nơi hợp độ cao nhất"].append(_score([(nearest, 1.0)], truth))
        for name, keys in SETUPS.items():
            told = replace(
                case,
                clues={k: v for k, v in case.clues.items() if k in keys},
                starts=case.starts if "xuat_phat" in keys else [],
            )
            scores[name].append(_score(trip.solve(told, candidates, cache).places, truth))
    return dict(scores)


def _score(ranking: list[tuple[Place, float]], truth: Place) -> dict:
    order = [place for place, _ in ranking]
    group = Result(ranking).credible()
    return {
        "top1": order[0] == truth,
        "top3": truth in order[:3],
        "in80": truth in group,
        "size80": len(group),
        "km": distance_km(order[0].lat, order[0].lon, truth.lat, truth.lon),
        "p1": ranking[0][1],
    }


def report(scores: dict[str, list[dict]]) -> str:
    n = len(next(iter(scores.values())))
    lines = [f"{n} chuyến đi giả lập", "manh mối | đúng ngay | trong 3 nơi đầu | trong nhóm 80% | cỡ nhóm 80% (trung vị) | lệch trung vị"]
    for name, rows in scores.items():

        def share(key):
            return f"{sum(r[key] for r in rows) / n:.0%}"

        def middle(key):
            return sorted(r[key] for r in rows)[n // 2]

        lines.append(f"{name} | {share('top1')} | {share('top3')} | {share('in80')} | {middle('size80')} | {middle('km'):.0f} km")
    rows = scores[list(SETUPS)[-1]]
    lines += ["", "Xác suất có đáng tin không (dùng đủ manh mối):"]
    for low, high in ((0, 0.25), (0.25, 0.5), (0.5, 0.75), (0.75, 1.01)):
        group = [r for r in rows if low <= r["p1"] < high]
        if group:
            lines.append(
                f"  máy nói {sum(r['p1'] for r in group) / len(group):.0%} -> đúng thật {sum(r['top1'] for r in group) / len(group):.0%} ({len(group)} chuyến)"
            )
    return "\n".join(lines)
