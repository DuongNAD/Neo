"""Tuyến đi nhiều chỗ: mỗi manh mối chỉ cần khớp với MỘT chỗ trong ngày, không phải với mọi chỗ.

Mỗi khả năng trong `trip` là nơi xa nhất của chuyến đi. Ở đây tính thêm: nếu nơi xa nhất là X thì trên đường
còn có thể ghé những đâu, và các chỗ đó giải thích nốt được manh mối nào. Chỗ ghé thêm không miễn phí: phải
được chọn trong hàng trăm nơi, phải kịp giờ, và chuyến ghé nhiều chỗ vốn hiếm hơn. Nhờ vậy máy không nhồi thêm
điểm dừng chỉ để khớp hết lời kể (nguyên tắc giải thích gọn nhất, như khi chẩn đoán nhiều bệnh cùng lúc).
"""

import re
from collections import Counter, defaultdict
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from functools import cache, lru_cache
from itertools import combinations_with_replacement
from math import exp, factorial, prod

from . import roads, sitemap
from .core import Result
from .places import TOWN, Place, distance_km

# Số chỗ ghé trong một ngày của 417 chuyến đi trong ngày ở Lật Thuỷ, Nam Kinh (Qi và cộng sự, 2023, bảng 1).
COUNTS = {1: 0.5228, 2: 0.3645, 3: 0.0959, 4: 0.0168}
# Cùng nghiên cứu đó, bảng 2: thời gian đi trung bình mỗi chặng dưới nửa tiếng ở 55% số chuyến, dưới một tiếng ở 80%.
# Tức chỗ ghé càng xa nơi kia thì càng hiếm, cứ thêm một tiếng thì còn khoảng một phần năm.
HOP = 1.6
HOME = 3  # km; phố xá quanh chỗ xuất phát thì không tính là một chỗ ghé
NAMED = 6  # với mỗi nơi xa nhất, xét riêng tên của chừng này chỗ ghé, phần còn lại gộp theo loại nơi
BETTER = 0.05  # chỗ ghé phải khớp hơn nơi xa nhất chừng này thì mới tính là giải thích được manh mối
FAINT = 5e-3  # nơi mà ghé thêm gì cũng không đáng kể thì khỏi tính tuyến
SHOWN = 0.01
ELSEWHERE = "một chỗ khác chưa rõ"

# "chỗ đầu tiên mình leo rất nhiều bậc đá": chỉ điểm đầu của tuyến được giải thích câu này.
AT_ONE_END = re.compile(r"\b(chỗ|nơi|điểm|địa điểm)\b[^.,;]{0,20}\b(đầu tiên|cuối cùng|sau cùng)\b", re.IGNORECASE)


@dataclass(frozen=True)
class Stop:
    """Một chỗ có thể ghé thêm. `place` là None khi gộp nhiều nơi cùng loại lại."""

    place: Place | None
    chance: float  # khả năng được chọn, trước khi xét manh mối
    extra: float  # số giờ lái xe thêm
    fits: tuple[float, ...]


@dataclass(frozen=True)
class Route:
    goal: Place  # nơi xa nhất
    others: tuple[Place, ...]
    unknown: int  # số chỗ ghé thêm chưa gọi được tên, nhưng cần có để giải thích hết manh mối
    chance: float

    @property
    def places(self) -> tuple[Place, ...]:
        return (*self.others, self.goal)

    @property
    def name(self) -> str:
        return " + ".join([p.name for p in self.places] + [ELSEWHERE] * self.unknown)


@dataclass
class Plan:
    """Mọi tuyến có thể có nếu nơi xa nhất là một nơi cho trước."""

    gain: float = 1.0  # cho phép ghé thêm thì các manh mối dễ xảy ra hơn bao nhiêu lần
    sets: dict[tuple[tuple[Place, ...], int], float] = field(default_factory=dict)  # (chỗ có tên, số chỗ chưa rõ) -> khả năng
    seen: dict[str, dict[Place | None, float]] = field(default_factory=dict)  # manh mối -> nó xảy ra ở chỗ nào
    slips: dict[str, float] = field(default_factory=dict)  # manh mối -> khả năng nó là nhầm lẫn, đã xét cả các chỗ ghé thêm


class _Clues:
    """Biến mức khớp của một chỗ thành sức nặng của manh mối, đúng theo cách `core.infer` đã tính."""

    def __init__(self, result: Result, names: list[str]):
        self.names, self.lines = [], []
        for name in names:
            if name not in result.noise:
                continue
            option = next((o for o, _ in result.ranking if result.fit[o][name] > 1e-9), None)
            if option is None:
                continue
            slip = result.noise[name]
            self.names.append(name)
            self.lines.append(((result.support[option][name] - slip) / result.fit[option][name], slip))

    def weight(self, number: int, fit: float) -> float:
        slope, slip = self.lines[number]
        return slope * fit + slip


@lru_cache(2**18)
def _drive(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    return roads.estimate(distance_km(lat1, lon1, lat2, lon2))[1]


@cache
def _groups(kinds: int, named: int) -> list[tuple[int, tuple[int, ...], float]]:
    """Mọi cách chọn tối đa ba chỗ ghé thêm trong `kinds` nhóm, kèm khả năng ban đầu. `named` nhóm đầu là một nơi cụ thể nên chỉ chọn một lần."""
    found = []
    for count, share in COUNTS.items():
        for group in combinations_with_replacement(range(kinds), count - 1):
            times = Counter(group)
            if all(times[i] == 1 for i in times if i < named):
                found.append((count, group, share * factorial(count - 1) / prod(map(factorial, times.values()))))
    return found


def _stops(goal, table: list[tuple], clues: _Clues, mine: tuple[float, ...]) -> tuple[list[Stop], int]:
    """Những chỗ có thể ghé thêm khi đi tới `goal`: vài chỗ gọi được tên đứng đầu, rồi phần còn lại gộp theo loại."""
    here, start, limit, own = goal.place, goal.start, goal.hours, [clues.weight(i, f) for i, f in enumerate(mine)]
    pulls, total = [], 0.0
    for other, place, fits in table:
        if other.hours > limit or other.start != start or place is here:
            continue
        hop = _drive(place.lat, place.lon, here.lat, here.lon) * goal.slow
        extra, pull = max(other.hours + hop - limit, 0.0), place.weight * exp(-HOP * hop)
        if hop < 0.4 and sitemap.same_spot(place, here):
            continue
        total += pull
        pulls.append((place, extra, pull, fits))
    if not total:
        return [], 0
    better, rest = [], defaultdict(lambda: [0.0, 0.0, [0.0] * len(mine)])
    for place, extra, pull, fits in pulls:
        theirs = tuple(f if f > m + BETTER else 0.0 for f, m in zip(fits, mine))
        if any(theirs):
            value = pull * prod(clues.weight(i, f) / own[i] for i, f in enumerate(theirs) if f)
            better.append((-value, place.id, Stop(place, pull / total, extra, theirs)))
        else:
            group = rest[None]
            group[0], group[1] = group[0] + pull, group[1] + pull * extra
    better.sort(key=lambda x: x[:2])
    named = [stop for _, _, stop in better[:NAMED]]
    for _, _, stop in better[NAMED:]:
        group, pull = rest[stop.place.kind], stop.chance * total
        group[0], group[1] = group[0] + pull, group[1] + pull * stop.extra
        group[2] = [x + pull * f for x, f in zip(group[2], stop.fits)]
    return named + [Stop(None, w / total, x / w, tuple(f / w for f in fits)) for w, x, fits in rest.values()], len(named)


def plan(goal, table: list[tuple], clues: _Clues, mine: tuple[float, ...], room: Callable[[int, float], float], at_end: set[str], detail: bool = True) -> Plan:
    """Cộng mọi cách ghé thêm tối đa ba chỗ. `room(n, h)` là khả năng kịp ghé `n` chỗ khi phải lái thêm `h` giờ."""
    stops, named = _stops(goal, table, clues, mine)
    alone, ends = [clues.weight(i, f) for i, f in enumerate(mine)], [name in at_end for name in clues.names]
    # Sức nặng của từng manh mối ở từng chỗ ghé, so với khi nó xảy ra ngay ở nơi xa nhất.
    lift = [[clues.weight(i, f or own * ends[i]) / alone[i] if f or ends[i] else 0.0 for i, (f, own) in enumerate(zip(s.fits, mine))] for s in stops]
    helps = [any(s.fits) for s in stops]
    usual = total = 0.0
    sets: dict[tuple[tuple[Place, ...], int], float] = defaultdict(float)
    seen: list[dict[Place | None, float]] = [defaultdict(float) for _ in clues.names]
    wrong, slips = [slip / a for (_, slip), a in zip(clues.lines, alone)], [0.0] * len(alone)
    for count, group, chance in _groups(len(stops), named):
        for i in group:
            chance *= stops[i].chance
        if group:
            chance *= room(count, round(sum(stops[i].extra for i in group), 1))
        if not chance:
            continue
        usual += chance
        value, picks, lifts = chance, [], []
        for i, end in enumerate(ends):
            row = [lift[k][i] for k in group]
            if end:  # chưa biết thứ tự, nên chỗ nào cũng có thể là điểm đầu
                whole = 1 + sum(row)
                value *= whole / count
                lifts.append(whole / count)
                picks.append([1 / whole, *(x / whole for x in row)])
            elif row and (best := max(row)) > 1:
                value *= best
                lifts.append(best)
                picks.append(row.index(best) + 1)
            else:
                picks.append(0)
                lifts.append(1.0)
        total += value
        if not detail:
            continue
        for i, lifted in enumerate(lifts):
            slips[i] += value * wrong[i] / lifted
        told = tuple(sorted((stops[i].place for i in group if i < named), key=lambda p: p.id))
        sets[told, sum(i >= named and helps[i] for i in group)] += value
        where = [goal.place, *(stops[i].place for i in group)]
        for table_, pick in zip(seen, picks):
            if isinstance(pick, int):
                table_[where[pick]] += value
            else:
                for place, part in zip(where, pick):
                    table_[place] += value * part
    if not total or not detail:
        return Plan(total / usual if total else 1.0)
    return Plan(
        total / usual, {k: v / total for k, v in sets.items()},
        {name: {p: v / total for p, v in row.items()} for name, row in zip(clues.names, seen)},
        {name: x / total for name, x in zip(clues.names, slips)},
    )


def widen(result: Result, options: list, fits, room: Callable, names: list[str], at_end: set[str], told=lambda name, option: True, detail: bool = True) -> dict[object, Plan]:
    """Kế hoạch ghé thêm của từng khả năng còn đáng kể. Khả năng không có trong bảng thì coi như không đổi.

    `told(name, option)`: đã biết gì về nơi đó cho manh mối này chưa. Nơi chưa biết gì thì không được dùng để giải thích
    manh mối, nếu không thì chỗ nào khớp dở cũng đổ được cho "một nơi nào đó chưa tra". Bỏ `detail` thì chỉ tính `gain`.
    """
    clues = _Clues(result, names)
    if not clues.names or result.ranking[0][0].start is None:
        return {}
    rows = {o: tuple(fits(name, o) for name in clues.names) for o in options}
    table = [
        (o, o.place, tuple(f if told(name, o) else 0.0 for name, f in zip(clues.names, rows[o]))) for o in options
        if not (o.place.kind == TOWN and distance_km(o.start.lat, o.start.lon, o.place.lat, o.place.lon) < HOME)
    ]
    best = [clues.weight(i, max(column)) for i, column in enumerate(zip(*rows.values()))]
    scores = {o: chance * prod(max(b / clues.weight(i, f), 1.0) for i, (b, f) in enumerate(zip(best, rows[o]))) for o, chance in result.ranking}
    bar = FAINT * max(scores.values())
    return {o: plan(o, table, clues, rows[o], room(o), at_end, detail) for o, score in scores.items() if score >= bar}


def rank(result: Result, plans: Mapping[object, Plan]) -> list[Route]:
    """Các tuyến khả dĩ nhất. Tuyến không cần gọi thêm chỗ nào thì chỉ có nơi xa nhất."""
    total: dict[tuple[Place, tuple[Place, ...], int], float] = defaultdict(float)
    for option, chance in result.ranking:
        found = plans[option].sets if option in plans else {((), 0): 1.0}
        for (others, unknown), share in found.items():
            total[option.place, others, unknown] += chance * share
    ordered = sorted(total.items(), key=lambda x: (-x[1], x[0][0].id, [p.id for p in x[0][1]], x[0][2]))
    return [Route(goal, others, unknown, chance) for (goal, others, unknown), chance in ordered]


def visited(routes: list[Route]) -> list[tuple[Place, float]]:
    """Khả năng đã ghé từng nơi. Một ngày ghé nhiều chỗ nên các số này cộng lại có thể quá 100%."""
    total: dict[Place, float] = defaultdict(float)
    for route in routes:
        for place in route.places:
            total[place] += route.chance
    return sorted(total.items(), key=lambda x: (-x[1], x[0].id))
