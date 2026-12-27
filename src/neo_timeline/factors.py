"""Tâm lý con người, tự nhiên và chuyện bất ngờ: thử nhiều diễn biến của cùng một chuyến đi.

Một chuyến đi không diễn ra đúng như lời kể. Người ta làm tròn số, nhớ lệch giờ, trời lạnh
hay tối thì muốn về; sương và mưa làm xe đi chậm; có khi tắc đường, hỏng xe, lạc đường.
Module này tạo nhiều diễn biến có đủ các yếu tố đó rồi cho điểm theo lời kể, thay vì tính
một diễn biến trơn tru duy nhất.

Mọi con số dưới đây là giả định tự chọn, chưa hiệu chỉnh bằng chuyến đi thật.
"""

import random
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from math import acos, cos, exp, pi, radians, sin, tan

SAMPLES = 300
# Đi nhóm thì phải chờ nhau: đợi đủ người mới đi, xe trước đợi xe sau, về cũng đợi cả nhóm.
WAIT_PAIR, WAIT_GROUP = 0.1, 0.3  # giờ chờ trung bình khi đi 2 người, khi đi từ 3 người
# Lý do dừng dọc đường: (khả năng khi chưa ai kể, số giờ trung bình mỗi lần).
STOPS = {"lạnh": (0.4, 0.2), "sương": (0.3, 0.2)}  # lạnh thì dừng sưởi, đổi lái; sương đẹp thì dừng chụp ảnh
TOLD_STOP = 0.25  # giờ trung bình của một lần dừng đã được kể
TOLD_TROUBLE = 1.0  # như trên, nhưng là hỏng xe, hết điện, phải sạc hay chờ người tới giúp
MAX_STOPS = 5
CONVOY = 1.05  # đi từ 2 xe trở lên thì chậm hơn một chút
CLOCK_ERROR = 0.25  # giờ; "12h đến 6h" thường lệch khoảng 15 phút
PART_ERROR = 1.0  # giờ; chỉ kể "sáng" hay "chiều" thì lệch cỡ một tiếng
UNTOLD_ERROR = 2.5  # giờ; không ai kể thì lấy giờ thường gặp, lệch 2–3 tiếng là chuyện thường. Số tự chọn.
MIN_STAY = 0.5  # đi chơi thì ít nhất cũng dừng lại nửa tiếng
# Chuyện không kiểm soát được: (tên, khả năng mỗi chuyến, số giờ chậm trung bình).
MISHAPS = [("tắc đường", 0.08, 0.4), ("hỏng xe, thủng lốp", 0.03, 0.6), ("lạc đường, đổi kế hoạch", 0.05, 0.5)]


def recall_spread(said: float) -> float:
    """Số càng tròn thì người kể càng có thể đang làm tròn: "1000 m" lỏng hơn "953 m"."""
    if said % 500 == 0:
        return 150
    return 100 if said % 100 == 0 else 60


LATE = 22
# Kể "11h vẫn chưa tới" mà quãng đường tính ra đã phải tới từ trước thì phần giờ dôi ra là la cà dọc đường.
# Khoảng một nửa số ngày có ghé thêm chỗ khác (xem `route.COUNTS`); số giờ trung bình là số tự chọn.
DALLY, DALLY_TIME = 0.5, 0.75


def near_preference(hours: float) -> float:
    """Đi trong ngày thì người ta hay chọn chỗ gần: xa thêm 2 tiếng thì khả năng giảm còn hơn một phần ba."""
    return exp(-hours / 2)


def sunset(day: date, lat: float, lon: float, timezone: float = 7) -> float:
    """Giờ mặt trời lặn, sai số vài phút (công thức gần đúng, chưa tính núi che)."""
    turn = 2 * pi * (day.timetuple().tm_yday - 81) / 365
    tilt = radians(23.44) * sin(turn)
    correction = (9.87 * sin(2 * turn) - 7.53 * cos(turn) - 1.5 * sin(turn)) / 60
    cosine = -tan(radians(lat)) * tan(tilt) - 0.0145 / (cos(radians(lat)) * cos(tilt))
    return 12 + acos(max(-1, min(1, cosine))) * 12 / pi + (timezone * 15 - lon) / 15 - correction


@dataclass(frozen=True)
class Conditions:
    """Điều kiện tự nhiên ở nơi đến trong khoảng giờ đó."""

    fog: float = 0  # 0–1
    rain: float = 0  # mm
    warmest: float | None = None
    dark: float | None = None  # giờ mặt trời lặn
    mountain: bool = False
    people: int = 1
    vehicles: int = 1
    told_stops: tuple[float, ...] = ()  # số giờ trung bình của từng lần dừng đã được kể

    @property
    def stops(self) -> list[tuple[float, float]]:
        """(khả năng, số giờ trung bình) của từng lần dừng. Đã được kể thì chắc chắn có."""
        if self.told_stops:
            return [(1.0, mean) for mean in self.told_stops[:MAX_STOPS]]
        cold = self.warmest is not None and self.warmest < 15 and self.vehicles > 1
        return [STOPS["lạnh"]] * cold + [STOPS["sương"]] * (self.fog >= 0.5)

    @property
    def slower(self) -> float:
        """Sương, mưa và đi theo đoàn làm xe chậm thêm bao nhiêu lần."""
        return (1 + 0.25 * self.fog + (0.15 if self.rain >= 1 else 0)) * (CONVOY if self.vehicles > 1 else 1)

    @property
    def wait(self) -> float:
        """Số giờ chờ nhau trung bình lúc đi."""
        return 0 if self.people < 2 else WAIT_PAIR if self.people == 2 else WAIT_GROUP


@dataclass(frozen=True)
class Day:
    """Một diễn biến có thể đã xảy ra. Các mốc là giờ trong ngày."""

    depart: float
    arrive: float
    leave: float
    home: float
    mishap: str
    weight: float


@lru_cache(maxsize=8)
def _draws(paces: tuple[tuple[float, float], ...], seed: int = 7) -> tuple:
    """Rút ngẫu nhiên một lần rồi dùng chung cho mọi nơi, để các nơi được so công bằng."""
    rng = random.Random(seed)
    rows = []
    for _ in range(SAMPLES):
        pace = rng.choices([p for p, _ in paces], [w for _, w in paces])[0] * rng.uniform(0.93, 1.07)
        mishap, delay = "", 0.0
        roll = rng.random()
        for name, chance, mean in MISHAPS:
            if roll < chance:
                mishap, delay = name, rng.expovariate(1 / mean)
                break
            roll -= chance
        rows.append(
            (
                rng.gauss(0, CLOCK_ERROR), rng.gauss(0, CLOCK_ERROR), pace, mishap, delay, rng.random() < 0.5,
                # Giờ kể là giờ hẹn (còn phải chờ) hay giờ đã lăn bánh thì chưa biết, nên chia đôi.
                rng.expovariate(1) if rng.random() < 0.5 else 0.0,
                rng.expovariate(1),
                tuple((rng.random(), rng.expovariate(1), rng.random() < 0.5) for _ in range(MAX_STOPS)),
            )
        )
    return tuple(rows)


@lru_cache(maxsize=1)
def _dallies(seed: int = 11) -> tuple[float, ...]:
    """Rút riêng, để có thêm nó thì các con số cũ không đổi."""
    rng = random.Random(seed)
    return tuple(rng.expovariate(1) for _ in range(SAMPLES))


def live_through(
    hours: float, begin: float, end: float, told: tuple[float, float] | None,
    paces: dict[float, float], conditions: Conditions = Conditions(), vague: tuple[float, float] = (0, 0),
    turn: float | None = None, open_end: bool = False, still: tuple[tuple[float, bool, float], ...] = (),
) -> list[Day]:
    """Các diễn biến kịp đi về trong khoảng đã kể, kèm mức hợp với lời kể và với thói quen.

    `vague` là độ lệch của giờ đi và giờ về, tính bằng giờ; 0 là được kể rõ.
    `turn` là giờ bắt đầu quay về nếu được kể. `open_end`: không ai kể giờ về tới nhà, nên giờ đó tính từ `turn` cộng đường về.
    `still` là các mốc mà lúc đó còn chưa tới nơi: (giờ, có phải tính từ lúc đi không, chắc tới đâu).
    """
    days = []
    wide = [error / CLOCK_ERROR if error else 1.0 for error in vague]
    draws = _draws(tuple(sorted(paces.items())))
    slower, stops, wait = conditions.slower, conditions.stops, conditions.wait
    for (early, late, pace, mishap, delay, on_the_way_out, meet, gather, breaks), dally in zip(draws, _dallies()):
        one_way = hours * pace * slower
        out = one_way + (delay if on_the_way_out else 0)
        back = one_way + (0 if on_the_way_out else delay)
        for (chance, mean), (roll, length, going) in zip(stops, breaks):
            if roll < chance:
                out, back = (out + mean * length, back) if going else (out, back + mean * length)
        depart, home = begin + early * wide[0] + meet * wait, end + late * wide[1]
        # Lúc về thường gọn hơn lúc đi, nên chỉ tính một nửa thời gian chờ.
        arrive, leave = depart + out, home - back - gather * wait / 2
        if open_end:
            leave = turn + late
            home = leave + back + gather * wait / 2
        weight = 1.0
        for hour, since_start, sure in still:
            if (gap := hour + depart * since_start - arrive) > 0:  # phải la cà lâu hơn chừng này thì mới khớp lời kể
                weight *= 1 - sure + sure * DALLY * exp(-gap / DALLY_TIME)
                arrive += (gap + dally * DALLY_TIME) * (sure == 1)
        if leave - arrive < MIN_STAY or home > 24 + CLOCK_ERROR:
            continue
        if turn is not None and not open_end:
            weight *= exp(-(((leave - turn) / 0.5) ** 2) / 2)
        if open_end and home > LATE:
            weight *= 0.4  # đi trong ngày thì ít ai chọn chỗ mà về tới nhà quá khuya
        if told:
            outside = max(told[0] - out, out - told[1], 0)
            weight *= exp(-((outside / 0.35) ** 2) / 2)
        if conditions.mountain and conditions.dark is not None and leave > conditions.dark + 0.25:
            weight *= 0.4  # ít ai muốn đổ đèo khi trời đã tối
        if conditions.warmest is not None and conditions.warmest < 12 and leave - arrive > 4:
            weight *= 0.6  # lạnh thì khó ở ngoài trời lâu
        days.append(Day(depart, arrive, leave, home, mishap, weight))
    return days


def plausibility(days: list[Day]) -> float:
    """Mức hợp chung của một nơi, từ 0 đến 1: phần diễn biến vừa kịp giờ vừa hợp lời kể."""
    return sum(d.weight for d in days) / SAMPLES


def interval(days: list[Day], pick, mass: float = 0.8) -> tuple[float, float]:
    """Khoảng giữa chứa `mass` khả năng của một mốc, ví dụ giờ tới nơi."""
    ordered = sorted((pick(d), d.weight) for d in days)
    total = sum(w for _, w in ordered)
    low, high, seen = ordered[0][0], ordered[-1][0], 0.0
    found_low = False
    for value, weight in ordered:
        seen += weight
        if not found_low and seen >= total * (1 - mass) / 2:
            low, found_low = value, True
        if seen >= total * (1 + mass) / 2:
            high = value
            break
    return low, high


def share(days: list[Day], test) -> float:
    total = sum(d.weight for d in days)
    return sum(d.weight for d in days if test(d)) / total if total else 0.0
