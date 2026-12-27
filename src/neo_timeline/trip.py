"""Dựng lại một chuyến đi từ các manh mối trong file TOML."""

import re
import tomllib
from bisect import bisect_left
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from datetime import date, datetime
from functools import cache
from itertools import accumulate
from math import ceil, exp
from pathlib import Path

from . import clarify, factors, media, roads, route, sitemap, tickets, weather
from .core import NOISE, Clue, Result, infer
from .places import MOUNTAIN, SEA, TOWN, Place, distance_km, elevation_fit

KNOWN = {"cau_hoi", "ngay", "tu", "den", "do_cao", "lanh", "suong_mu", "mua", "xuat_phat", "loi_ke", "anh", "quan_sat", "ve", "di_cung", "dung_lai", "truong_hop", "buoi", "quay_ve", "xe_di", "chua_toi"}

MAX_CASES = 4
# Không biết chắc đi nhanh hay chậm nên không quy ra một con số, mà xét cả ba mức rồi lấy
# trung bình. Hệ số nhân với thời gian lái xe khi đường thoáng -> khả năng của mức đó.
PACES = {1.0: 0.25, 1.3: 0.5, 1.6: 0.25}
PACE_NAMES = {"nhanh": 1.0, "binh_thuong": 1.3, "cham": 1.6}
MIN_STAY = factors.MIN_STAY
CITY, IN_CITY = 10, 0.05  # km quanh trung tâm thành phố vừa rời, và khả năng còn lại của phố phường trong đó. Số tự chọn.
HINTED = 0.6  # lời kể chỉ ngụ ý "lúc đó vẫn đang trên đường" thì tin chừng này. Số tự chọn.
AREA = 10  # km; các nơi quanh nhau trong khoảng này được cộng thành một vùng
# km/h khi đi nhanh. Thời gian lái xe tra được là của ô tô, xe máy đi gần như vậy, còn những cách này thì chậm hơn hẳn. Số tự chọn.
SPEEDS = {"xe buýt": 45, "xe đạp": 20, "xe đạp điện": 28, "đi bộ": 5.5}
VEHICLES = ["xe máy", "ô tô", *SPEEDS, "khác"]
SWAP = re.compile(r"(đổi|thay)( người| tay)? lái", re.IGNORECASE)
HOUR = re.compile(r"(?<!\d)(\d{1,2})(?::(\d{2})|h(\d{2})?)(?!\d)")
UNTOLD = "không kể"  # đứng thay tên buổi khi không ai kể giờ đi hoặc giờ về
USUAL = {"tu": 8, "den": 18}  # giờ đi, giờ về thường gặp của một chuyến trong ngày, dùng khi không ai kể. Số tự chọn.
PARTS = {"sáng sớm": 6, "sáng": 8, "trưa": 12, "chiều": 17, "tối": 20, "đêm": 22}  # giờ lấy tạm cho mỗi buổi
_PART = r"\b(sáng sớm|sáng|trưa|chiều|tối|đêm)\b(?! qua)"
LEAVING = re.compile(_PART + r"[^.,;]{0,30}\b(đi|đón|thuê|xuất phát|lên đường|khởi hành|rời)\b", re.IGNORECASE)
COMING = re.compile(_PART + r"[^.,;]{0,15}\bvề\b", re.IGNORECASE)
LASTING = re.compile(r"\b(chạy|đi|mất|hết|tốn|ngồi|leo|đạp|bay|sau)( (xe|bộ|máy|khoảng|tầm|chừng|gần|hơn|độ|mất|cỡ|tận))*\s*$", re.IGNORECASE)  # "chạy 2h"
LONGEST_RIDE = 6  # giờ; "đi 9h" thường là đi lúc 9h, "đi 2h" thì là đi hai tiếng
ARRIVED = re.compile(r"\s*(thì |mới |đã )?(đến|tới)\s+(?!\d)", re.IGNORECASE)
TROUBLE = re.compile(r"hết (điện|pin|xăng|bình)|\b(hỏng|hư|thủng|nổ|xịt|xẹp|chết máy|cứu|sạc|tai nạn|ngã xe)\b", re.IGNORECASE)


@dataclass(frozen=True)
class Start:
    name: str
    lat: float
    lon: float


@dataclass(frozen=True)
class Option:
    """Một khả năng: đi từ đâu và đến đâu. `start` là None khi chưa biết gì về điểm xuất phát."""

    place: Place
    start: Start | None = None
    km: float = 0.0  # đường bộ một chiều
    hours: float = 0.0  # thời gian đi một chiều khi đường thoáng
    slow: float = 1.0  # chậm hơn ô tô bao nhiêu lần, vì đi xe buýt, xe đạp hay đi bộ

    @property
    def guessed(self) -> bool:
        """Quãng đường chỉ là ước lượng từ đường chim bay, ví dụ nơi ở ngoài đảo."""
        if self.start is None:
            return False
        crow = distance_km(self.start.lat, self.start.lon, self.place.lat, self.place.lon)
        return abs(self.km - roads.estimate(crow)[0]) < 1e-6

    def span(self, paces) -> tuple[float, float]:
        """Số giờ đi một chiều, từ khi đi nhanh nhất đến khi đi chậm nhất."""
        return self.hours * min(paces), self.hours * max(paces)


@dataclass
class Case:
    question: str
    day: date
    begin: int
    end: int
    clues: dict[str, dict]
    starts: list[Start]
    shots: list[media.Shot]
    paces: dict[float, float]  # hệ số chậm -> khả năng, tổng bằng 1
    observations: list[dict]  # thứ nhìn thấy hoặc gặp ở đó, đã đánh giá cho từng nơi hay loại nơi
    scenarios: dict[str, dict]  # các giả định muốn so cạnh nhau, ghi đè lên [xuat_phat]
    payment: tickets.Payment | None  # tiền vé đã trả
    prices: dict[str, tuple[int, ...]]  # giá vé người lớn đã tra được của từng nơi
    told: list[str]  # lời kể không dùng để tìm nơi, như "đi cùng bạn"
    more: list[tuple[str, dict]] = field(default_factory=list)  # lời kể lại lần nữa về độ cao, vé, giờ đi
    people: int = 1  # số người đi cùng, tính cả người kể
    at_least: int = 1  # ít nhất mấy người, suy từ ảnh chụp chung
    vehicles: int = 1
    vague: dict[str, str] = field(default_factory=dict)  # đầu hay cuối chuyến chỉ được kể bằng buổi: {"tu": "sáng"}
    stops: list[str] = field(default_factory=list)  # lời kể về những lần dừng dọc đường
    stop_places: dict[str, set[str]] = field(default_factory=dict)  # lần dừng nào được kể là ở một nơi có tên
    seen_at: dict[str, list[tuple[float, bool]]] = field(default_factory=dict)  # mã nơi -> (giờ được kể ở đó, có phải lúc vừa tới)
    fog_seen: bool = False  # ảnh đã cho thấy có sương, nên số liệu nói "không sương" là số liệu sót
    trust: dict[str, dict[int, float]] = field(default_factory=dict)  # độ tin của từng mức giá vé, theo nguồn đã chấm
    turn: float | None = None  # giờ bắt đầu quay về, nếu được kể
    open_end: bool = False  # không ai kể giờ về tới nhà, nên `end` chỉ là ước tính
    ride: str = ""  # đi bằng gì
    still: list[dict] = field(default_factory=list)  # các mốc được kể mà lúc đó vẫn chưa tới nơi xa nhất


@dataclass
class Answer:
    case: Case
    result: Result
    places: list[tuple[Place, float]]
    questions: list[tuple[str, float]]
    hours: dict[str, list[weather.Hour]] = field(repr=False, default_factory=dict)
    dropped: list[Place] = field(default_factory=list)  # bỏ vì thiếu số liệu thời tiết
    routes: list[route.Route] = field(repr=False, default_factory=list)  # các tuyến khả dĩ, `places` là nơi xa nhất của tuyến
    plans: dict[Option, route.Plan] = field(repr=False, default_factory=dict)
    removed: dict[str, str] = field(repr=False, default_factory=dict)  # mã nơi -> bước cuối cùng còn xét nơi đó
    pruned: int = 0  # số cặp điểm đi và đích bị bỏ riêng do bước 99,5%


def read_case(path: Path) -> Case:
    return build_case(tomllib.loads(path.read_text(encoding="utf-8")), path.parent)


def timed(raw: dict) -> bool:
    """Đã đủ ngày giờ để dựng chuyến đi chưa. Không kể giờ về tới nhà thì giờ bắt đầu quay về cũng đủ."""
    return {"ngay", "tu"} <= set(raw) and bool({"den", "quay_ve"} & set(raw))


def fill_hours(raw: dict) -> dict:
    """Hồ sơ đủ giờ để tính: giờ nào không ai kể thì lấy giờ thường gặp, kèm ghi chú để tính rộng ra. Hồ sơ gốc giữ nguyên.

    Ít ai nhớ giờ về tới nhà. Không có nó mà bỏ luôn cả vụ thì phí hết các manh mối khác.
    """
    if "ngay" not in raw or timed(raw):
        return raw
    known, guessed = dict(raw), {}
    if "tu" not in raw:
        last = raw.get("quay_ve") or raw.get("den", USUAL["den"])
        guessed["tu"] = max(min(USUAL["tu"], int(last) - 4), 0)
    if not {"den", "quay_ve"} & set(raw):
        guessed["den"] = min(max(USUAL["den"], int((known | guessed)["tu"]) + 4), 24)
    return known | guessed | {"buoi": raw.get("buoi", {}) | dict.fromkeys(guessed, UNTOLD)}


def slack(case: "Case", key: str) -> float:
    """Giờ đi ("tu") hay giờ về ("den") có thể lệch bao nhiêu tiếng; 0 là được kể rõ."""
    if key not in case.vague:
        return 0
    return factors.UNTOLD_ERROR if case.vague[key] == UNTOLD else factors.PART_ERROR


def possible(said: dict, raw: dict) -> bool:
    """Mốc "lúc đó vẫn chưa tới" phải nằm trong chuyến đi và còn chừa đủ giờ để tới nơi rồi quay về."""
    hour = said["gio"] if said.get("gio") is not None else raw["tu"] + (said.get("da_di") or 0)
    return raw["tu"] < hour <= (raw.get("quay_ve") or raw.get("den", 24)) - MIN_STAY


def build_case(raw: dict, folder: Path) -> Case:
    if unknown := set(raw) - KNOWN:
        raise ValueError(f"mục không hiểu trong vụ việc: {', '.join(sorted(unknown))}")
    if not timed(raw):
        raise ValueError(f"vụ việc còn thiếu: {', '.join(sorted({'ngay', 'tu', 'den'} - set(raw)))}")
    begin, turn = raw["tu"], raw.get("quay_ve")
    # Đường về dài nhất cũng chỉ bằng đường đi, nên lấy tạm khoảng giữa; biết nơi đến rồi thì `finish` tính lại.
    end = raw["den"] if "den" in raw else min(ceil(turn + (turn - begin) / 2), 24)
    if not (isinstance(begin, int) and isinstance(end, int)):
        raise ValueError("tu và den phải là giờ chẵn, ví dụ 12")
    if raw.get("truong_hop") and "xuat_phat" not in raw:
        raise ValueError("muốn so các trường hợp thì cần mục xuat_phat")
    _check_sections(raw)
    if not 0 <= begin < end <= 24:
        raise ValueError(f"khoảng giờ {begin}–{end} không hợp lệ")
    if turn is not None and not begin < turn <= end:
        raise ValueError(f"giờ bắt đầu quay về {turn} phải nằm giữa {begin} và {end}")
    if raw.get("xe_di") and raw["xe_di"] not in VEHICLES:
        raise ValueError(f"xe_di chỉ nhận: {', '.join(VEHICLES)}")
    start = raw.get("xuat_phat", {})
    return Case(
        question=raw.get("cau_hoi", "Tôi đã đi đâu?"),
        day=raw["ngay"],
        begin=begin,
        end=end,
        clues={k: raw[k] for k in ("do_cao", "lanh", "suong_mu", "mua", "xuat_phat") if k in raw},
        starts=[Start(s["ten"], s["lat"], s["lon"]) for s in start.get("noi", [])],
        shots=[media.read(folder / p) for p in raw.get("anh", {}).get("file", [])],
        paces=_paces(start, PACES),
        observations=list(raw.get("quan_sat", [])),
        scenarios=raw.get("truong_hop", {}),
        payment=tickets.read(raw["ve"]) if "ve" in raw else None,
        prices=tickets.prices(),
        told=raw.get("loi_ke", []),
        people=raw.get("di_cung", {}).get("nguoi") or raw.get("ve", {}).get("nguoi") or 1,
        at_least=raw.get("di_cung", {}).get("it_nhat") or 1,
        vehicles=raw.get("di_cung", {}).get("xe") or raw.get("ve", {}).get("xe") or 1,
        vague=dict(raw.get("buoi", {})),
        stops=list(raw.get("dung_lai", [])),
        turn=turn,
        open_end="den" not in raw,
        ride=raw.get("xe_di") or "",
        still=[s for s in raw.get("chua_toi", []) if possible(s, raw)],
    )


def _check_sections(raw: dict) -> None:
    """Báo sớm khi thiếu hoặc gõ sai tên mục, thay vì lặng lẽ bỏ qua manh mối."""
    required = {
        "do_cao": {"met", "cau"}, "lanh": {"cau"}, "suong_mu": {"cau"}, "mua": {"cau"}, "xuat_phat": {"cau"},
        "ve": {"cau", "tong"}, "quan_sat": {"ten", "cau", "khac"},
    }
    allowed = {
        "xuat_phat": {"gio_di", "noi", "toc_do"},
        "ve": {"xe", "gui_xe", "cho_moi_xe", "nguoi"},
        "quan_sat": {"hop", "hop_loai", "nguon"},
    }
    sections = [(key, raw[key]) for key in required if key in raw and key != "quan_sat"]
    for seen in raw.get("quan_sat", []):
        sections.append(("quan_sat", seen))
        if wrong := set(seen.get("hop_loai", {})) - {TOWN, MOUNTAIN, SEA}:
            raise ValueError(f"loại nơi không có: {', '.join(sorted(wrong))}; chỉ nhận: {TOWN}; {MOUNTAIN}; {SEA}")
    for key, section in sections:
        if missing := required[key] - set(section):
            raise ValueError(f"mục {key} còn thiếu: {', '.join(sorted(missing))}")
        if unknown := set(section) - required[key] - allowed.get(key, set()):
            raise ValueError(f"mục {key} có tên không hiểu: {', '.join(sorted(unknown))}")
    start = raw.get("xuat_phat", {})
    span = start.get("gio_di", [0, 0])
    if not (isinstance(span, list) and len(span) == 2 and span[0] <= span[1]):
        raise ValueError("gio_di phải có dạng [ít nhất, nhiều nhất], ví dụ [1, 1.5]")
    if "toc_do" in start and start["toc_do"] not in PACE_NAMES:
        raise ValueError(f"toc_do chỉ nhận: {', '.join(PACE_NAMES)}")


def _paces(start: dict, default: dict[float, float]) -> dict[float, float]:
    return {PACE_NAMES[start["toc_do"]]: 1.0} if "toc_do" in start else default


def headcount(case: Case, place: Place) -> tuple[int, bool]:
    """Số người đi, và con số đó là đúng bấy nhiêu hay chỉ là ít nhất.

    Không được kể thì suy từ tiền vé ở nơi đó, không có vé thì ít nhất mỗi xe một người.
    """
    if case.people > 1:
        return case.people, True
    # Đổi lái thì phải có người ngồi sau, nên ít nhất một xe chở hai người.
    least = max(case.vehicles + any(SWAP.search(text) for text in case.stops), case.at_least)
    groups = case.payment.groups(case.prices.get(place.id, ())) if case.payment else []
    enough = [n for n, _ in groups if n >= least]
    usual = [n for n in enough if not case.payment.crowded(n)] or enough
    return (min(usual), True) if usual else (max(case.people, least), False)


def road_stops(case: Case, place: Place) -> list[str]:
    """Các lần dừng thật sự nằm trên đường. Dừng ở chính nơi đến thì đã nằm trong giờ ở lại, không phải giờ đi đường."""
    return [text for text in case.stops if place.id not in case.stop_places.get(text, ())]


def told_parts(text: str) -> dict[str, str]:
    """Đầu và cuối chuyến kể bằng buổi, không có giờ: "sáng thuê xe rồi đi, chiều về" -> {"tu": "sáng", "den": "chiều"}."""
    found = {}
    if left := LEAVING.search(text):
        found["tu"] = left[1].lower()
    if back := COMING.search(text):
        found["den"] = back[1].lower()
    return found


def _lasting(text: str, found: re.Match, begin: int) -> bool:
    """"chạy 2h mới tới" là đi mất hai tiếng, không phải tới lúc 2h. "đi 9h" trong chuyến bắt đầu lúc 8h thì vẫn là giờ."""
    after, length = text[found.end():], int(found[1])
    if re.match(r"\s*(đồng hồ|liền|liên tục)", after, re.IGNORECASE):
        return True
    return length <= LONGEST_RIDE and bool(LASTING.search(text[:found.start()])) and (length < begin - 1 or bool(ARRIVED.match(after)))


def told_hour(text: str, begin: int, end: int) -> tuple[float, bool] | None:
    """(giờ được kể, có phải lúc vừa tới). "khoảng 1h ra hồ" trong chuyến 10h–20h là 13h. Giờ nằm ngoài chuyến đi thì bỏ."""
    found = next((f for f in HOUR.finditer(text) if not _lasting(text, f, begin)), None)
    if not found:
        return None
    hour = int(found[1]) + int(found[2] or found[3] or 0) / 60
    hour += 12 * (hour < begin - 1 and hour + 12 <= end + 1)
    return (hour, bool(ARRIVED.match(text[found.end():]))) if begin - 1 <= hour <= end + 1 else None


def heard(case: Case, place: Place, days: list[factors.Day]) -> list[factors.Day]:
    """Giữ các diễn biến hợp với giờ được kể ở chính nơi này: đã có mặt lúc 12h thì phải tới trước đó, và chưa rời trước mốc cuối.

    Chỉ dùng khi tả diễn biến, không dùng để xếp hạng: nơi nào không có giờ được kể thì không bị xét, nên so như vậy là không công bằng.
    """
    if not (told := case.seen_at.get(place.id)):
        return days
    (first, arrived), last = min(told), max(told)[0]

    def fit(day: factors.Day) -> float:
        late, early = max(day.arrive - first, 0) / 0.25, max(first - day.arrive, 0) / 0.5 * arrived
        return exp(-(late**2 + early**2 + (max(last - day.leave, 0) / 0.25) ** 2) / 2)

    kept = [replace(day, weight=day.weight * fit(day)) for day in days]
    # Gần như không diễn biến nào hợp thì lời kể và phép tính đang chống nhau: để nguyên, đừng ép.
    return kept if sum(d.weight for d in kept) > 0.01 * sum(d.weight for d in days) else days


def _people(case: Case, place: Place) -> int:
    return headcount(case, place)[0]


def _pause(text: str) -> float:
    """Số giờ trung bình của một lần dừng. Hỏng xe hay hết điện thì lâu hơn hẳn dừng chụp ảnh."""
    return factors.TOLD_TROUBLE if TROUBLE.search(text) else factors.TOLD_STOP


def _conditions(case: Case, option: Option, hours: list[weather.Hour] | None) -> factors.Conditions:
    place = option.place
    dark = factors.sunset(case.day, place.lat, place.lon)
    mountain = place.kind == MOUNTAIN
    foggy = "suong_mu" in case.clues
    group = {"people": _people(case, place), "vehicles": case.vehicles, "told_stops": tuple(_pause(text) for text in road_stops(case, place))}
    if not hours:
        return factors.Conditions(fog=float(foggy), dark=dark, mountain=mountain, **group)
    return factors.Conditions(
        fog=1.0 if foggy else round(sum(h.fog for h in hours) / len(hours), 1),
        rain=round(sum(h.rain for h in hours)),
        warmest=round(max(h.temperature for h in hours)),
        dark=dark,
        mountain=mountain,
        **group,
    )


def _days(
    case: Case, option: Option, hours: list[weather.Hour] | None, told: list[float] | None = None
) -> list[factors.Day]:
    """Các diễn biến có thể có nếu đi tới nơi này."""
    told = told or case.clues["xuat_phat"].get("gio_di")
    return factors.live_through(
        option.hours, case.begin, case.end, tuple(told) if told else None, case.paces, _conditions(case, option, hours),
        (slack(case, "tu"), slack(case, "den")), case.turn, case.open_end,
        tuple(((s["da_di"], True) if s.get("gio") is None else (s["gio"], False)) + (HINTED if s.get("chac") == "suy ra" else 1.0,) for s in case.still),
    )


def _shots_there(case: Case) -> list[media.Shot]:
    """Ảnh có vị trí, chụp đúng ngày đó và không phải ở điểm xuất phát, theo thứ tự thời gian."""
    shots = [
        s
        for s in case.shots
        if s.lat is not None
        and (s.taken is None or s.taken.date() == case.day)
        and all(distance_km(s.lat, s.lon, o.lat, o.lon) > 2 for o in case.starts)
    ]
    return sorted(shots, key=lambda s: (s.taken is None, s.taken or datetime.min))


def _observed_fit(seen: dict, place: Place) -> float:
    """Mức đã đánh giá cho đúng nơi đó, không có thì theo loại nơi, không có nữa thì lấy `khac`."""
    return seen.get("hop", {}).get(place.id, seen.get("hop_loai", {}).get(place.kind, seen["khac"]))


def _still_clues(case: Case, hours: dict[str, list[weather.Hour]] | None = None, *, travel=None) -> list[Clue]:
    """Manh mối tính được ngay. Có thêm thời tiết thì giờ đi được tính sát hơn."""
    clues = []

    def height(name, said):
        spread = factors.recall_spread(said["met"])
        return Clue(name, said["cau"], lambda o: elevation_fit(o.place, said["met"], spread))

    def ticket(name, paid):
        return Clue(name, paid.quote, lambda o: tickets.fit(paid, case.prices.get(o.place.id), case.trust.get(o.place.id)), p_wrong=0.1)

    def road(name, said):
        def fit(o):
            if travel is not None and said is case.clues["xuat_phat"]:
                return travel(o)[0]
            return factors.plausibility(_days(case, o, (hours or {}).get(o.place.id), said.get("gio_di")))

        return Clue(name, said["cau"], fit)

    if said := case.clues.get("do_cao"):
        clues.append(height("độ cao", said))
    if case.starts and "xuat_phat" in case.clues:
        window = longest(case)
        clues.append(
            Clue(
                "kịp đi về",
                span(case),
                lambda o: float(2 * o.hours * 0.9 + MIN_STAY <= window),
                p_wrong=0,
            )
        )
        clues.append(road("đường đi", case.clues["xuat_phat"]))
    for seen in case.observations:
        clues.append(Clue(seen["ten"], seen["cau"], lambda o, s=seen: _observed_fit(s, o.place), 0.1, min(NOISE, seen.get("ti_le") or NOISE)))
    if case.payment:
        clues.append(ticket("tiền vé", case.payment))
    # Kể lại lần nữa mà khác lần trước thì giữ cả hai, để máy tự cân xem câu nào đáng ngờ.
    for number, (key, said) in enumerate(case.more, 2):
        if key == "do_cao":
            clues.append(height(f"độ cao, lời khác ({number})", said))
        elif key == "ve":
            clues.append(ticket(f"tiền vé, lời khác ({number})", tickets.read(said)))
        elif key == "xuat_phat" and case.starts and said.get("gio_di"):
            clues.append(road(f"đường đi, lời khác ({number})", said))
    if located := _shots_there(case):
        shot = located[len(located) // 2]
        clues.append(
            Clue(
                "nơi chụp",
                shot.path,
                lambda o: exp(-((distance_km(shot.lat, shot.lon, o.place.lat, o.place.lon) / 5) ** 2) / 2),
                p_wrong=0.01,
            )
        )
    return clues


def _weather_clues(case: Case, hours: dict[str, list[weather.Hour]]) -> list[Clue]:
    fits = {
        "lanh": ("lạnh", weather.cold_fit),
        "suong_mu": ("sương mù", weather.fog_fit),
        "mua": ("mưa", weather.rain_fit),
    }

    def clue(key):
        name, fit = fits[key]
        # Số liệu mô hình dễ sót sương mù trên núi, nên cho phép sai nhiều hơn.
        doubt = 0.05 if key != "suong_mu" else 0.5 if case.fog_seen else 0.2
        return Clue(name, case.clues[key]["cau"], lambda o: fit(hours[o.place.id]), doubt)

    return [clue(key) for key in fits if key in case.clues]


def _within(start: Start, candidates: list[Place], case: Case) -> list[Place]:
    """Bỏ sớm nơi quá xa, để không phải tra đường tới mọi nơi trong nước.

    Kể cả đường thẳng tắp và chạy 80 km/h suốt chặng thì những nơi này cũng không kịp đi về.
    """
    limit = (longest(case) - MIN_STAY) / 2 * 80
    return [p for p in candidates if distance_km(start.lat, start.lon, p.lat, p.lon) <= limit]


def _left_city(start: Start, candidates: list[Place]) -> set[str]:
    """ "Từ Hà Nội đi chơi" là rời Hà Nội, nên phố phường quanh đó khó là nơi đến. Kể một địa chỉ cụ thể thì không suy ra được vậy."""
    def plain(name: str) -> str:
        return "".join(sitemap._words(name))

    towns = [(p, distance_km(start.lat, start.lon, p.lat, p.lon)) for p in candidates if p.kind == TOWN]
    if not any(far < CITY and plain(p.name) == plain(start.name) for p, far in towns):
        return set()
    return {p.id for p, far in towns if far < CITY}


def prior(case: Case, candidates: list[Place], cache: Path) -> dict[Option, float]:
    """Khả năng ban đầu của từng nơi, khi mới biết xuất phát từ đâu và chưa xét manh mối nào."""
    weights = {}
    starts = case.starts or [None]
    for start in starts:
        routes = roads.load(start.lat, start.lon, _within(start, candidates, case), cache / "roads") if start else {}
        inside = _left_city(start, candidates) if start else set()
        for place in candidates:
            if start is None:
                weights[Option(place)] = place.weight
            elif place.id in routes:
                km, one_way = routes[place.id]
                slow = km / SPEEDS[case.ride] / one_way if case.ride in SPEEDS and one_way else 1.0
                liking = place.weight * factors.near_preference(one_way * slow) * (IN_CITY if place.id in inside else 1.0)
                weights[Option(place, start, km, one_way * slow, slow)] = liking / len(starts)
    return weights


def clues(case: Case, hours: dict[str, list[weather.Hour]]) -> list[Clue]:
    return _still_clues(case, hours) + _weather_clues(case, hours)


def travels(name: str) -> bool:
    """Manh mối về cả chuyến đi, không phải về một chỗ nào trên đường."""
    return name == "kịp đi về" or name.startswith("đường đi")


def room(case: Case, option: Option, hours: list[weather.Hour] | None):
    """Khả năng kịp ghé `count` chỗ và lái thêm `extra` giờ, trong những ngày kịp tới nơi xa nhất là `option`."""
    return _room(case, _days(case, option, hours))


def _room(case: Case, simulated: list[factors.Day]):
    days = sorted((d.leave - d.arrive, d.weight) for d in simulated)
    stays, before = [stay for stay, _ in days], [0.0, *accumulate(w for _, w in days)]
    total, pace = before[-1], sum(slow * share for slow, share in case.paces.items())

    @cache
    def left(count: int, extra: float) -> float:
        return 1 - before[bisect_left(stays, count * MIN_STAY + extra * pace)] / total if total else 0.0

    return left


def _travel(case: Case, hours: dict[str, list[weather.Hour]]):
    """Mỗi bước giải có bộ nhớ riêng. Dùng cùng lần mô phỏng để tính điểm và giờ còn trống."""
    @cache
    def stats(option: Option):
        simulated = _days(case, option, hours.get(option.place.id))
        return factors.plausibility(simulated), _room(case, simulated)

    return stats


def by_place(result: Result) -> list[tuple[Place, float]]:
    total: dict[Place, float] = defaultdict(float)
    for option, probability in result.ranking:
        total[option.place] += probability
    return sorted(total.items(), key=lambda x: -x[1])


def _removed(candidates, weights, reachable, kept, dropped) -> dict[str, str]:
    """Chỉ ghi nơi mất hết phương án. Một điểm đi bị loại chưa chắc loại cả đích."""
    lost = {p.id: "trước khi tính đường" for p in candidates}
    lost.update((o.place.id, "không kịp đi về") for o in weights)
    lost.update((o.place.id, "ngoài nhóm 99,5%") for o in reachable)
    lost.update((p.id, "thiếu thời tiết") for p in dropped)
    for option in kept:
        lost.pop(option.place.id, None)
    return lost


def solve(case: Case, candidates: list[Place], cache: Path, *, full_pool: bool = False) -> Answer:
    """Lọc trước khi tra thời tiết. full_pool chỉ bỏ bước thu hẹp theo điểm 99,5%."""
    if wrong := {id_ for seen in case.observations for id_ in seen.get("hop", {})} - {p.id for p in candidates}:
        raise ValueError(f"mục hop có mã nơi không tồn tại: {', '.join(sorted(wrong))}")
    weights = prior(case, candidates, cache)
    hours: dict[str, list[weather.Hour]] = {}
    travel = _travel(case, hours)
    still = _still_clues(case, travel=travel)
    first = infer(weights, still)
    reachable, ends = [o for o, _ in first.ranking], {c.name for c in still if route.AT_ONE_END.search(c.quote)}

    def widen(result: Result, found: list[Clue], pool: dict[Option, float], detail: bool = True) -> tuple[Result, dict[Option, route.Plan]]:
        """Tính lại khi cho phép ghé thêm chỗ khác trên đường tới từng nơi."""
        places_only = [c.name for c in found if not travels(c.name)]
        table = {
            name: {o: result.fit[o][name] if o in result.fit else first.fit[o].get(name) for o in reachable} for name in places_only
        }
        for row in table.values():  # nơi chưa tra thời tiết nhận mức trung bình, để không được lợi hay bị thiệt
            known = [f for f in row.values() if f is not None]
            row.update({o: sum(known) / len(known) for o, f in row.items() if f is None})
        plans = route.widen(result, reachable, lambda name, o: table[name][o], lambda o: travel(o)[1], places_only, ends, told(case), detail)
        return infer({o: w * (plans[o].gain if o in plans else 1.0) for o, w in pool.items()}, found), plans

    first, _ = widen(first, still, weights, detail=False)  # mới chỉ để thu hẹp danh sách
    travel.cache_clear()
    shortlist = first.credible(0.995)
    # Giữ nguyên thứ tự và mọi ràng buộc cứng. Không dùng credible(1) vì nó có dung sai.
    kept = [o for o, _ in first.ranking] if full_pool else shortlist
    needs_weather = any(k in case.clues for k in ("lanh", "suong_mu", "mua"))
    dropped: list[Place] = []
    if needs_weather or len(shortlist) <= 200:
        nearby = {o.place.id: o.place for o in kept}
        try:
            loaded = weather.load(case.day, list(nearby.values()), cache / "weather")
        except OSError:
            if needs_weather:
                raise
            loaded = {}  # thời tiết ở đây chỉ để tả thêm, không có mạng thì vẫn trả lời được
        windows = {k: v[case.begin : case.end] for k, v in loaded.items()}
        hours = {k: v for k, v in windows.items() if v and None not in v}
        if needs_weather:
            dropped = [p for id_, p in nearby.items() if id_ not in hours]
            kept = [o for o in kept if o.place.id in hours]
    travel = _travel(case, hours)
    pool = {o: weights[o] for o in kept}
    found = _still_clues(case, hours, travel=travel) + _weather_clues(case, hours)
    result, plans = widen(infer(pool, found), found, pool)

    return Answer(
        case,
        result,
        by_place(result),
        clarify.by_bits(case, result, hours),
        hours,
        dropped,
        route.rank(result, plans),
        plans,
        _removed(candidates, weights, reachable, kept, dropped),
        len(first.ranking) - len(shortlist) if not full_pool else 0,
    )


def areas(answer: Answer, count: int = 4) -> list[tuple[list[Place], float]]:
    """Cộng xác suất của các nơi ở gần nhau. Đúng vùng mà sai điểm vẫn là biết được nhiều, và một vùng nhiều tên thì không bị chia nhỏ."""
    left, found = list(answer.places), []
    while left and len(found) < count:
        def around(place: Place) -> list[tuple[Place, float]]:
            return [(p, x) for p, x in left if distance_km(p.lat, p.lon, place.lat, place.lon) <= AREA]

        # Tâm vùng là nơi gom được nhiều nhất, trong số các nơi đang dẫn đầu.
        near = max((around(p) for p, _ in left[:20]), key=lambda rows: sum(x for _, x in rows))
        found.append(([p for p, _ in near], sum(x for _, x in near)))
        taken = {p.id for p, _ in near}
        left = [(p, x) for p, x in left if p.id not in taken]
    return found


def road(answer: Answer, place: Place) -> float:
    """Số km đường bộ một chiều tới nơi này."""
    return _best_option(answer.result, place).km


def _best_option(result: Result, place: Place) -> Option:
    return next(option for option, _ in result.ranking if option.place == place)


def told(case: Case) -> Callable[[str, Option], bool]:
    """Hàm cho biết đã có gì để nói về một nơi cho một manh mối: đã tra, hoặc ít nhất biết điều đó hiếm tới đâu."""
    rated = {s["ten"] for s in case.observations if s.get("ti_le") is not None}
    return lambda name, option: name in rated or not _unknown(case, option, name)


def unmet(answer: Answer, option: Option, name: str) -> bool:
    """Đã tra rồi mà cả nơi này lẫn các chỗ có thể ghé thêm đều không khớp với manh mối."""
    plan = answer.plans.get(option)
    alone = answer.result.fit[option][name] < 0.25 and not _unknown(answer.case, option, name)
    return alone and (plan is None or plan.slips.get(name, 1.0) >= 0.5)


def _unknown(case: Case, option: Option, name: str) -> bool:
    """Chưa tra được gì về nơi này cho manh mối đó, khác hẳn với tra rồi mà không khớp."""
    if name.startswith("tiền vé"):
        return option.place.id not in case.prices
    seen = next((s for s in case.observations if s["ten"] == name), None)
    if seen is not None and seen.get("ti_le") is not None:  # mức theo loại nơi chỉ là tỉ lệ chung, chưa phải điều đã tra
        return option.place.id not in seen["hop"]
    return seen is not None and option.place.id not in seen.get("hop", {}) and option.place.kind not in seen.get("hop_loai", {})


def _facts(answer: Answer, option: Option) -> dict[str, str]:
    """Số liệu đứng sau từng manh mối, để người đọc tự kiểm tra lại được."""
    around = option.place.nearby or (option.place.elevation,)
    facts = {"độ cao": f"{option.place.elevation} m, xung quanh {around[0]}–{around[-1]} m"}
    if option.start is not None:
        fast, slow = option.span(answer.case.paces)
        facts["đường đi"] = f"{option.km:.0f} km {'ước lượng, không tra được đường' if option.guessed else 'đường bộ'}, {fast:.1f}–{slow:.1f} tiếng mỗi chiều"
    if answer.case.payment:
        facts["tiền vé"] = tickets.explain(
            answer.case.payment, answer.case.prices.get(option.place.id), answer.case.trust.get(option.place.id)
        )
    if hours := answer.hours.get(option.place.id):
        facts["lạnh"] = f"ấm nhất {max(h.temperature for h in hours):.0f} °C"
        facts["sương mù"] = (
            f"độ ẩm {min(h.humidity for h in hours):.0f}–{max(h.humidity for h in hours):.0f}%, "
            f"khả năng có sương trung bình {sum(h.fog for h in hours) / len(hours):.0%}"
        )
        facts["mưa"] = f"{sum(h.rain for h in hours):.1f} mm"
    return facts


def _compare(answer: Answer, first: Option, second: Option) -> list[str]:
    a, b = first.place.name, second.place.name
    lines = ["", f"VÌ SAO {a.upper()} HƠN {b.upper()}"]
    facts_a, facts_b = _facts(answer, first), _facts(answer, second)
    ratios = {
        name: value / answer.result.support[second][name]
        for name, value in answer.result.support[first].items()
    }
    ratios["nổi tiếng và gần"] = (first.place.weight * factors.near_preference(first.hours)) / (
        second.place.weight * factors.near_preference(second.hours)
    )
    for name, ratio in sorted(ratios.items(), key=lambda x: -x[1]):
        side = f"nghiêng về {a} x{ratio:.1f}" if ratio > 1.1 else f"nghiêng về {b} x{1 / ratio:.1f}" if ratio < 0.9 else "ngang nhau"
        detail = f" ({a}: {facts_a[name]}; {b}: {facts_b[name]})" if name in facts_a else ""
        lines.append(f"  {name}: {side}{detail}")
    return lines


def with_scenario(case: Case, change: dict) -> Case:
    """Cùng một vụ nhưng đổi giả định về đường đi, ví dụ đi 1 tiếng thay vì 2."""
    if unknown := set(change) - {"gio_di", "toc_do"}:
        raise ValueError(f"trường hợp có mục không hiểu: {', '.join(sorted(unknown))}")
    return replace(
        case,
        clues=case.clues | {"xuat_phat": case.clues["xuat_phat"] | change},
        paces=_paces(change, case.paces),
        scenarios={},
    )


def compare_scenarios(case: Case, candidates: list[Place], cache: Path) -> str:
    """Bảng xác suất của các nơi đứng đầu theo từng trường hợp."""
    answers = {name: solve(with_scenario(case, change), candidates, cache) for name, change in case.scenarios.items()}
    tables = {name: dict(answer.places) for name, answer in answers.items()}
    shown: list[Place] = []
    for answer in answers.values():
        shown += [p for p, probability in answer.places[:3] if p not in shown and probability >= 0.05]
    lines = ["THEO TỪNG TRƯỜNG HỢP", "  " + " | ".join(["nơi", *tables])]
    for place in shown:
        cells = [f"{table.get(place, 0):.0%}" for table in tables.values()]
        lines.append("  " + " | ".join([f"{place.name} ({place.elevation} m)", *cells]))
    winners = [answer.places[0][0].name for answer in answers.values()]
    if len(set(winners)) == 1:
        lines.append(f"  {winners[0]} đứng đầu ở mọi trường hợp.")
    else:
        lines.append("  Nơi đứng đầu đổi theo trường hợp, nên chưa kết luận được nếu chưa rõ thời gian đi.")
    return "\n".join(lines)


def longest(case: Case) -> float:
    """Chuyến đi dài nhất còn hợp với lời kể, để không loại oan nơi xa khi giờ chỉ là tên buổi."""
    if case.open_end:  # đường đi phải xong trước giờ quay về, và đường về dài bằng đường đi
        return 2 * (case.turn - case.begin) - MIN_STAY + 1.5 * (slack(case, "tu") + slack(case, "den"))
    return case.end - case.begin + 1.5 * (slack(case, "tu") + slack(case, "den"))


def pace_line(case: Case) -> str:
    """Loại xe và tốc độ, viết cho người đề xuất nơi. Không kể đi xe gì thì để trống."""
    if case.ride in SPEEDS:
        fast = SPEEDS[case.ride]
        return f", đi bằng {case.ride} nên chừng {fast / max(PACES):.0f}–{fast / min(PACES):.0f} km/h"
    return f", đi bằng {case.ride}" if case.ride and case.ride != "khác" else ""


def finish(answer: Answer) -> int:
    """Giờ về tới nhà ước tính khi lời kể chỉ nói giờ bắt đầu quay về."""
    case, place = answer.case, answer.places[0][0]
    option = _best_option(answer.result, place)
    days = _days(case, option, answer.hours.get(place.id)) if option.start else []
    return min(ceil(factors.interval(days, lambda d: d.home)[1]), 24) if days else case.end


def window(case: Case) -> str:
    """Khoảng giờ của chuyến đi, ghi rõ khi giờ về tới nhà là do máy tính."""
    if case.open_end:
        return f"{case.begin}h, {_clock(case.turn)} bắt đầu quay về, về tới nơi trước khoảng {case.end}h (máy tính)"
    return f"{case.begin}h–{case.end}h" + (f" ({rough(case)})" if UNTOLD in case.vague.values() else "")


def rough(case: Case) -> str:
    """Những mốc phải lấy tạm từ tên buổi."""
    names = {"tu": ("lúc đi", case.begin), "den": ("lúc về", case.end)}
    return " và ".join(
        f"{names[k][0]} không rõ giờ (lấy tạm {names[k][1]}h, có thể lệch 2–3 tiếng)" if case.vague[k] == UNTOLD
        else f"{names[k][0]} là \"{case.vague[k]}\" (lấy tạm {names[k][1]}h, lệch cỡ một tiếng)"
        for k in ("tu", "den") if k in case.vague
    )


def span(case: Case) -> str:
    if case.open_end:
        return f"từ {case.begin}h, {_clock(case.turn)} bắt đầu quay về, không nói giờ về tới nơi" + (f"; {rough(case)}" if case.vague else "")
    return f"từ {case.begin}h đến {case.end}h" + (f"; {rough(case)}" if case.vague else "")


def _clock(hours: float) -> str:
    minutes = round(hours * 60 / 15) * 15
    return f"{minutes // 60}:{minutes % 60:02d}"


def _about(low: float, high: float) -> str:
    return _clock(low) if _clock(low) == _clock(high) else f"{_clock(low)}–{_clock(high)}"


def course(answer: Answer, place: Place) -> list[str]:
    """Diễn biến máy tính được nếu nơi này đúng, đã xét tâm lý, tự nhiên và chuyện bất ngờ."""
    case, option = answer.case, _best_option(answer.result, place)
    hours, lines = answer.hours.get(place.id), []
    begin, end = float(case.begin), float(case.end)
    if option.start is not None:
        days = _days(case, option, hours)
        if not days:
            return [f"đi {option.km:.0f} km một chiều, kể cả chạy nhanh cũng không kịp dừng lại chơi"]
        days = heard(case, place, days)
        begin, end = factors.interval(days, lambda d: d.arrive)[0], factors.interval(days, lambda d: d.leave)[1]
        stay = factors.interval(days, lambda d: d.leave - d.arrive)
        lines += [
            *([f"lời kể chỉ nói {rough(case)}, nên các giờ dưới đây rộng hơn thường lệ"] if case.vague else []),
            f"rời {option.start.name} khoảng {_about(*factors.interval(days, lambda d: d.depart))}, đi {option.km:.0f} km",
            f"tới nơi khoảng {_about(*factors.interval(days, lambda d: d.arrive))}",
            f"ở lại {stay[0]:.1f}–{stay[1]:.1f} tiếng",
            f"rời đi khoảng {_about(*factors.interval(days, lambda d: d.leave))}",
        ]
        for said in case.still:
            when = f"sau {said['da_di']:g} tiếng đi" if said.get("gio") is None else f"lúc {_clock(said['gio'])}"
            likely = "có lẽ " if said.get("chac") == "suy ra" else ""
            lines.append(f"{when} {likely}vẫn chưa tới nơi, theo lời kể \"{said['cau']}\", nên nơi quá gần khó đúng")
        if case.open_end:
            lines.append(f"lời kể không nói giờ về tới nơi; tính từ quãng đường thì khoảng {_about(*factors.interval(days, lambda d: d.home))}")
        if case.ride in SPEEDS:
            fast, slow = option.span(case.paces)
            lines.append(f"{'đi bộ' if case.ride == 'đi bộ' else 'đi bằng ' + case.ride}, nên tính khoảng {option.km / slow:.0f}–{option.km / fast:.0f} km/h; mỗi chiều mất {_clock(fast)}–{_clock(slow)} tiếng chưa kể lúc nghỉ")
        people, exact = headcount(case, place)
        if wait := _conditions(case, option, hours).wait:
            lines.append(
                f"đi {'' if exact else 'ít nhất '}{people} người nên thường phải chờ nhau, trung bình khoảng "
                f"{wait * 60:.0f} phút lúc đi (giả định); vì vậy {case.begin}h có thể là giờ hẹn chứ chưa phải giờ lăn bánh"
            )
        if stops := road_stops(case, place):
            pauses = " và ".join(f"{_pause(text) * 60:.0f} phút" for text in stops)
            lines.append(
                f"có {len(stops)} lần dừng dọc đường được kể, giả định trung bình {pauses}, thực tế có thể lâu hơn nhiều, "
                "chưa biết lúc đi hay lúc về; đã cộng vào các khoảng giờ ở trên"
            )
        dark = factors.sunset(case.day, place.lat, place.lon)
        night = factors.share(days, lambda d: d.home > dark + 0.25)
        lines.append(f"mặt trời lặn lúc {_clock(dark)}, khả năng về tới nơi khi trời đã tối {night:.0%}")
        trouble = factors.share(days, lambda d: d.mishap)
        lines.append(
            f"khả năng có trục trặc dọc đường (tắc đường, hỏng xe, lạc) {trouble:.0%}, "
            "suy từ giờ đi đã kể và mức giả định ban đầu, chưa có bằng chứng trực tiếp"
        )
    if case.payment and case.prices.get(place.id):
        groups = case.payment.groups(case.prices[place.id])
        easy = [g for g in groups if not case.payment.crowded(g[0])] or groups
        lines += [f"tiền vé khớp với {n} người, mỗi vé {price:,}đ".replace(",", ".").replace("người.", "người,") for n, price in easy]
    if there := [h for h in hours or [] if int(begin) <= h.hour <= end]:
        cold, warm = min(h.temperature for h in there), max(h.temperature for h in there)
        lines.append(
            f"số liệu thời tiết lúc ở đó: {cold:.0f}–{warm:.0f} °C, độ ẩm {min(h.humidity for h in there):.0f}–"
            f"{max(h.humidity for h in there):.0f}%, mây thấp {sum(h.low_cloud for h in there) / len(there):.0f}%, "
            f"mưa {sum(h.rain for h in there):.1f} mm"
        )
    return lines


def stays(answer: Answer, place: Place) -> list[tuple[float, float]]:
    """Các khoảng ở lại có thể có nếu nơi này đúng, (số giờ, khả năng)."""
    option = _best_option(answer.result, place)
    if option.start is None:
        return []
    return [(d.leave - d.arrive, d.weight) for d in _days(answer.case, option, answer.hours.get(place.id))]


def matches(answer: Answer, place: Place) -> list[str]:
    """Mức khớp của nơi này với từng manh mối, kèm số liệu để người đọc tự kiểm."""
    option, case = _best_option(answer.result, place), answer.case
    facts = _facts(answer, option)
    quotes = {c.name: c.quote for c in clues(case, answer.hours)}
    lines = []
    for name, fit in sorted(answer.result.fit[option].items(), key=lambda x: -x[1]):
        verdict = "chưa biết" if _unknown(case, option, name) else "khớp" if fit >= 0.6 else "khớp một phần" if fit >= 0.25 else "KHÔNG KHỚP"
        if name.startswith("dấu hiệu") and verdict != "chưa biết" and abs(fit - 0.5) < 0.1:
            verdict = "chưa đủ căn cứ"  # các nguồn yếu hoặc trái nhau, nên vẫn nằm quanh mức trung tính
        rated = next((s for s in case.observations if s["ten"] == name and s.get("ti_le") is not None), None)
        if rated and verdict != "chưa biết":  # so với tỉ lệ chung của các nơi, không so với một mức cố định
            usual = rated["hop_loai"].get(place.kind, rated["khac"])
            verdict = "khớp" if fit >= 2 * usual or fit >= 0.6 else "KHÔNG KHỚP" if fit <= 0.7 * usual else "chưa đủ căn cứ"
        where = max((plan.seen.get(name, {}) if (plan := answer.plans.get(option)) else {}).items(), key=lambda x: x[1], default=(place, 0.0))
        if where[0] is not None and where[0] != place and where[1] >= 0.5:
            verdict = f"khớp ở {where[0].name}, một chỗ ghé khác trong ngày"
        detail = f" ({facts[name]})" if name in facts else ""
        if name == "sương mù" and case.fog_seen and fit < 0.25:
            verdict = "ảnh xác nhận, số liệu thời tiết bỏ sót"
        lines.append(f'{verdict}: {name}, "{quotes[name]}"{detail}')
    return lines


def report(answer: Answer) -> str:
    """Giữ nhiều trường hợp song song, vì trường hợp hợp lý nhất chưa chắc đã đúng.

    Mỗi dòng ghi rõ đến từ lời kể, từ ảnh, tra được, hay chỉ là suy đoán.
    """
    case, result = answer.case, answer.result
    lines = [f"{case.question} ({case.day:%d/%m/%Y}, {window(case)})", "", "ĐÃ BIẾT"]
    lines += [f"  [lời kể] {text}" for text in case.told]
    for shot in sorted((s for s in case.shots if s.taken), key=lambda s: s.taken):
        other_day = ", khác ngày đang hỏi nên không dùng" if shot.taken.date() != case.day else ""
        lines.append(f"  [ảnh] {shot.taken:%d/%m/%Y %H:%M} chụp {shot.path}{other_day}")

    quotes = {c.name: c.quote for c in clues(case, answer.hours)}
    cases = [(p, x) for p, x in answer.places[:MAX_CASES] if x >= 0.03] or answer.places[:1]
    options = [_best_option(result, place) for place, _ in cases]
    for number, ((place, probability), option) in enumerate(zip(cases, options), 1):
        lines += ["", f"TRƯỜNG HỢP {number}: {place.name} ({place.elevation} m), {probability:.0%}"]
        lines += [f"    {text}" for text in matches(answer, place)]
        lines += [f"    [máy tính] {text}" for text in course(answer, place)]
    if answer.dropped:
        lines += ["", f"Bỏ vì thiếu số liệu thời tiết: {', '.join(p.name for p in answer.dropped[:5])}."]
    rest = 1 - sum(x for _, x in cases)
    lines += ["", f"Các nơi khác trong danh sách: {rest:.0%}. Nơi không có trong danh sách thì máy không xét được."]

    # Manh mối không khớp với trường hợp nào: hoặc dữ liệu thiếu, hoặc mọi trường hợp đều sai.
    orphans = [n for n in quotes if all(unmet(answer, o, n) for o in options)]
    if orphans:
        lines.append(
            f"CẢNH BÁO: không trường hợp nào ở trên khớp với {', '.join(orphans)}. "
            "Số liệu tra được có thể sót, lời kể có thể nhầm, hoặc nơi đúng nằm ngoài các trường hợp này."
        )
    if len(options) > 1:
        lines += _compare(answer, options[0], options[1])
    useful = [(q, gain) for q, gain in answer.questions if gain >= 0.1]
    if useful:
        lines += ["", "CÒN THIẾU: biết thêm một điều dưới đây thì phân định rõ hơn"]
        lines += [f"  {question} (khoảng {gain:.1f} bit)" for question, gain in useful[:3]]
    lines += ["", "KHÔNG BIẾT ĐƯỢC: ngoài những gì ghi ở trên, các manh mối này không cho biết đã làm gì, nói gì hay gặp ai."]
    return "\n".join(lines)
