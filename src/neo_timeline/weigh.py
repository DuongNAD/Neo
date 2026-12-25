"""Cân manh mối: cái nào giá trị, cái nào đáng ngờ, và ít nhất cần mấy cái là đủ.

Giá trị đo bằng số nơi còn phải nghi sau khi có manh mối. Độ đáng ngờ là khả năng manh mối
đó sai khi đặt cạnh mọi manh mối khác. Nặng ký mà dễ sai thì phải kiểm lại trước tiên.
"""

from dataclasses import dataclass, replace
from itertools import combinations
from math import log2
from pathlib import Path

from . import route, trip
from .core import Clue, Contradiction, doubt, infer
from .places import Place
from .propose import HUNCH

ENOUGH = 0.8  # nơi đứng đầu đạt mức này thì coi là đã đủ manh mối
MAX_SET = 4
SUSPICIOUS = 1 / 3  # bình thường chỉ 5–10%, lên tới mức này là đã tăng vài lần
# Thứ hay làm lệch từng loại manh mối. Dùng để nhắc người đọc, không tính vào xác suất.
RISKS = {
    "độ cao": "số tròn thường là làm tròn; độ cao ở chỗ đứng khác độ cao đỉnh núi",
    "đường đi": "giờ đi hay nhớ nhầm; tắc đường hoặc nghỉ dọc đường làm sai khoảng cách",
    "tiền vé": "giá đăng trên mạng có thể đã cũ; có thể gồm vé giảm giá hoặc phí khác",
    "sương mù": "số liệu thời tiết là mô hình, hay sót sương trên núi",
    "lạnh": "lạnh là cảm nhận; đi xe máy hay đứng chỗ gió thì thấy lạnh hơn",
    "mưa": "số liệu thời tiết là mô hình, mưa nhỏ cục bộ dễ sót",
    HUNCH: "AI ghép từ chính các manh mối khác, nên không phải căn cứ độc lập",
    "nơi chụp": "ảnh gửi qua ứng dụng nhắn tin có thể mất hoặc sai vị trí",
}
OTHER_RISK = "do AI đánh giá theo mô tả trên web, có thể nghiêng về nơi nổi tiếng vì có nhiều bài viết hơn"


@dataclass
class Weight:
    name: str
    quote: str
    alone: float  # số nơi còn phải nghi nếu chỉ có manh mối này
    lost: float  # xác suất của nơi đứng đầu giảm bao nhiêu nếu bỏ manh mối này
    without: Place  # nơi đứng đầu khi bỏ manh mối này
    doubt: float  # khả năng manh mối này sai
    orphan: bool  # không trường hợp đứng đầu nào khớp với nó
    confirmed: bool = False  # ảnh đã xác nhận, nên chỗ lệch là do số liệu tra được chứ không phải lời kể

    @property
    def suspicious(self) -> bool:
        return not self.confirmed and (self.doubt >= SUSPICIOUS or self.orphan)

    @property
    def risk(self) -> str:
        return next((text for key, text in RISKS.items() if self.name.startswith(key)), OTHER_RISK)


@dataclass
class Step:
    """Trạng thái sau khi nhận thêm một manh mối."""

    name: str
    top: list[tuple[Place, float]]
    left: float
    suspects: list[str]  # tên các manh mối đang bị nghi là sai


def spread(places: list[tuple[Place, float]]) -> float:
    """Số nơi còn phải nghi: 1 là đã rõ, 10 là như phải chọn giữa 10 nơi ngang nhau."""
    return 2 ** -sum(p * log2(p) for _, p in places if p > 0)


class Scale:
    """Giữ sẵn mức hợp của mọi nơi với mọi manh mối, để thử nhiều bộ manh mối mà không phải tính lại."""

    def __init__(self, answer: trip.Answer, candidates: list[Place], cache: Path):
        case, hours = answer.case, answer.hours
        self.answer = answer
        self.unplaced = {trip.Option(p): p.weight for p in candidates}
        self.placed = trip.prior(case, candidates, cache) if case.starts else {}
        self.groups: dict[str, list[Clue]] = {}
        self._rooms: dict = {}
        weather_names = {c.name for c in trip._weather_clues(case, hours)}
        for clue in trip.clues(case, hours):
            travel = clue.name == "kịp đi về" or clue.name.startswith("đường đi")
            options = self.placed if travel else self.unplaced
            if clue.name in weather_names:
                known = {o.place.id: clue.fit(o) for o in options if o.place.id in hours}
                # Nơi chưa tra thời tiết nhận mức trung bình, để không được lợi hay bị thiệt.
                average = sum(known.values()) / len(known) if known else 1.0
                table = {o.place.id: known.get(o.place.id, average) for o in options}
            elif travel:
                table = {o: clue.fit(o) for o in options}
            else:
                table = {o.place.id: clue.fit(o) for o in options}
            frozen = replace(clue, fit=lambda o, t=table, by_option=travel: t[o] if by_option else t[o.place.id])
            self.groups.setdefault("đường đi" if clue.name == "kịp đi về" else clue.name, []).append(frozen)

    def _room(self, option):
        if option not in self._rooms:
            self._rooms[option] = trip.room(self.answer.case, option, self.answer.hours.get(option.place.id))
        return self._rooms[option]

    def names(self) -> list[str]:
        return sorted(self.groups, key=lambda name: name == HUNCH)  # suy đoán từ mọi manh mối thì xét sau cùng

    def with_only(self, names, doubts: bool = False) -> tuple[list[tuple[Place, float]], dict[str, float]]:
        """Thứ hạng các nơi và độ đáng ngờ của từng manh mối, nếu chỉ có những manh mối này. `doubts`: có cần độ đáng ngờ đúng không."""
        clues = [clue for name in names for clue in self.groups[name]]
        travel = any(name.startswith("đường đi") for name in names)
        pool = self.placed if travel else self.unplaced
        result, plans = infer(pool, clues), {}
        if travel:  # chưa biết giờ và đường đi thì chưa nói được là còn kịp ghé chỗ khác
            fits = {c.name: c.fit for c in clues if not trip.travels(c.name)}
            ends = {c.name for c in clues if route.AT_ONE_END.search(c.quote)}
            plans = route.widen(result, [o for o, _ in result.ranking], lambda n, o: fits[n](o), self._room, list(fits), ends, trip.told(self.answer.case), doubts)
            result = infer({o: w * (plans[o].gain if o in plans else 1.0) for o, w in pool.items()}, clues)
        slips = {o: plan.slips for o, plan in plans.items()}
        return trip.by_place(result), {c.name: doubt(result, c.name, slips) for c in clues if c.name in self.groups}


def weigh(scale: Scale) -> list[Weight]:
    names = scale.names()
    full, doubts = scale.with_only(names, doubts=True)
    winner, chance = full[0]
    result = scale.answer.result
    top = [trip._best_option(result, place) for place, p in scale.answer.places[:3] if p >= 0.03]
    rows = []
    for name in names:
        rest, _ = scale.with_only([n for n in names if n != name])
        rows.append(
            Weight(
                name=name,
                quote=scale.groups[name][-1].quote,
                alone=spread(scale.with_only([name])[0]),
                lost=chance - dict(rest).get(winner, 0),
                without=rest[0][0],
                doubt=doubts[name],
                orphan=bool(top)
                and all(trip.unmet(scale.answer, o, name) for o in top),
                confirmed=scale.answer.case.fog_seen and name == "sương mù",
            )
        )
    return sorted(rows, key=lambda w: (-w.lost, w.alone))


def fewest(scale: Scale, enough: float = ENOUGH) -> tuple[list[str], float]:
    """Bộ manh mối nhỏ nhất vẫn ra đúng nơi mà cả bộ đầy đủ đưa ra, kèm xác suất nó đạt được."""
    winner = scale.with_only(scale.names())[0][0][0]
    names = [n for n in scale.names() if n != HUNCH]  # nó cần đủ mọi manh mối kia, nên không phải là một manh mối riêng
    best: tuple[list[str], float] = (names, scale.with_only(names)[0][0][1])
    top_small = 0.0
    for size in range(1, min(MAX_SET, len(names)) + 1):
        found: tuple[list[str], float] | None = None
        for chosen in combinations(names, size):
            try:
                ranking, _ = scale.with_only(chosen)
            except Contradiction:
                continue
            place, chance = ranking[0]
            if place == winner and chance > (found[1] if found else 0):
                found = (list(chosen), chance)
        if found and found[1] >= enough:
            return found
        if found and found[1] > top_small:
            best, top_small = found, found[1]
    return best


def walk(scale: Scale, order: list[str] | None = None) -> list[Step]:
    """Đưa manh mối vào từng cái một và ghi lại suy luận đổi ra sao."""
    order = order or scale.names()
    steps = []
    for count in range(1, len(order) + 1):
        ranking, doubts = scale.with_only(order[:count], doubts=True)
        steps.append(
            Step(order[count - 1], ranking[:3], spread(ranking), [n for n, d in doubts.items() if d >= SUSPICIOUS])
        )
    return steps


def _count(left: float) -> str:
    return f"{left:.0f}" if left >= 10 else f"{left:.1f}"


def report(scale: Scale, order: list[str] | None = None) -> str:
    rows = weigh(scale)
    lines = ["TỪNG MANH MỐI MỘT", "  thêm manh mối | còn phải nghi | đứng đầu | đang bị nghi là sai"]
    for step in walk(scale, order):
        top = ", ".join(f"{p.name} {x:.0%}" for p, x in step.top)
        lines.append(f"  {step.name} | {_count(step.left)} nơi | {top} | {', '.join(step.suspects) or 'không'}")
    lines += ["", "GIÁ TRỊ VÀ ĐỘ TIN CẬY", "  manh mối | một mình nó còn mấy nơi | bỏ nó đi thì | khả năng sai | dễ lệch vì"]
    winner = scale.answer.places[0][0]
    for row in rows:
        effect = f"giảm {row.lost:.0%}" if row.lost >= 0.005 else "gần như không đổi"
        if row.without != winner:
            effect += f", {row.without.name} lên đầu"
        wrong = f"{row.doubt:.0%}" + (", không nơi nào khớp" if row.orphan else "")
        if row.confirmed:
            wrong = f"ảnh xác nhận; số liệu thời tiết sót {row.doubt:.0%}"
        lines.append(f"  {row.name} | {_count(row.alone)} | {effect} | {wrong} | {row.risk}")
    chosen, chance = fewest(scale)
    lines += ["", f"ÍT MANH MỐI NHẤT: chỉ cần {len(chosen)} cái ({', '.join(chosen)}) đã ra {winner.name} với {chance:.0%}."]
    check = [r.name for r in rows if r.suspicious]
    if check:
        lines.append(f"NÊN KIỂM LẠI TRƯỚC: {', '.join(check)}.")
    return "\n".join(lines)
