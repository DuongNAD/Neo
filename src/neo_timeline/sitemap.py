"""Sơ đồ bên trong nơi đến: có những khu nào, nối nhau ra sao, leo từ khu này sang khu kia mất bao lâu.

Biết đã tới "Ba Vì" chưa đủ để kể lại một buổi chiều. Phải biết bãi xe nằm giữa hai ngôi đền thì mới
suy ra được: muốn qua đền thứ hai phải xuống lại bãi xe, và người mệt có thể ngồi lại đó chờ.

Khung của sơ đồ lấy từ OpenStreetMap, nên vị trí là thật. Độ cao lấy từ bản đồ và mô hình địa hình.
Thời gian leo là phép tính từ độ cao và quãng đường, với tốc độ tự chọn, chưa hiệu chỉnh.
"""

import heapq
import json
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from dataclasses import dataclass, field, replace
from html import escape
from math import atan2, cos, degrees, radians
from pathlib import Path

from .places import NEAR, USER_AGENT, Place, distance_km

MAIN, SPARE = "https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"
TRIES = [(MAIN, 0), (MAIN, 5), (SPARE, 0), (MAIN, 15)]  # (máy chủ, chờ mấy giây trước khi gọi); máy chủ công cộng hay bận
SOURCE = "https://www.openstreetmap.org"
RADIUS = 2500  # mét quanh nơi đến
SNAP = 150  # mét; khu nằm xa mọi con đường hơn mức này thì không tính được lối đi
SAME = 120  # mét; đền nằm sát đỉnh núi thì coi là một khu
NEAR_HUB = 1000  # mét; bãi xe xa hơn mức này thì không phải bãi xe của khu đó
MAX_SPOTS, MAX_FOOD = 10, 3
CROWDED = 300  # khu phố có hàng nghìn hàng quán, nên chỉ giữ chỗ được gọi tên và các điểm tham quan
COMMON = {"quan", "cafe", "ca", "phe", "nha", "hang", "cua", "tiem", "center", "trung", "tam", "ho", "den", "chua", "cho", "pho", "restaurant", "coffee"}
GENERIC = {"lang", "canh", "dong", "khu", "diem", "du", "lich", "sinh", "thai"}  # đứng đầu tên thì chỉ nói loại nơi
PARKING, FOOD, WORSHIP, PEAK = "bãi xe", "chỗ ăn", "đền, chùa, nhà thờ", "đỉnh núi"
ON_FOOT = {"steps", "footway", "path", "pedestrian"}
# Mét mỗi phút, (nhanh, chậm), kể cả nghỉ chân: đi ngang, leo lên, đi xuống.
FLAT, UP, DOWN = (80, 50), (10, 5), (20, 10)
NAMESAKE = 10  # km; hai nơi trùng hẳn tên chính trong khoảng này thì là một
FLOOR = 3.3  # mét mỗi tầng nhà, để dễ hình dung độ cao
WINDS = ["bắc", "đông bắc", "đông", "đông nam", "nam", "tây nam", "tây", "tây bắc"]

QUERY = """[out:json][timeout:50];
(
  nwr(around:{r},{lat},{lon})[amenity~"^(parking|place_of_worship|fast_food|restaurant|cafe|food_court|marketplace)$"];
  nwr(around:{r},{lat},{lon})[tourism~"^(attraction|viewpoint|museum|camp_site|picnic_site)$"];
  nwr(around:{r},{lat},{lon})[historic][name];
  nwr(around:{r},{lat},{lon})[natural~"^(peak|beach|waterfall|cave_entrance)$"];
  nwr(around:{r},{lat},{lon})[shop];
);
out center tags;
way(around:{r},{lat},{lon})[highway];
out geom;"""


@dataclass(frozen=True)
class Spot:
    name: str
    kind: str
    lat: float
    lon: float
    low: int = 0  # độ cao ít nhất và nhiều nhất, mét
    high: int = 0
    peak: str = ""  # tên đỉnh núi mà khu này nằm trên đó


@dataclass(frozen=True)
class Walk:
    """Đường từ bãi xe tới một khu."""

    spot: Spot
    metres: float
    foot: bool  # có đoạn chỉ đi bộ được
    steps: float = 0  # số mét là bậc thang
    line: tuple = ()
    measured: bool = True  # False: bản đồ không có đường, chỉ ước lượng từ đường chim bay

    def climb(self, hub: Spot) -> tuple[int, int]:
        return max(self.spot.low - hub.high, 0), max(self.spot.high - hub.low, 0)

    def minutes(self, hub: Spot, down: bool = False) -> tuple[float, float]:
        pace, (low, high) = DOWN if down else UP, self.climb(hub)
        return self.metres / FLAT[0] + low / pace[0], self.metres / FLAT[1] + high / pace[1]


@dataclass
class Layout:
    place: Place
    hub: Spot
    walks: list[Walk]
    ways: list[tuple[str, tuple]] = field(default_factory=list)  # (loại đường, các điểm) để vẽ
    town: bool = False  # khu phố đông, đã lọc bớt
    told: list[str] = field(default_factory=list)  # tên trên bản đồ của các chỗ được lời kể gọi tên

    @property
    def spots(self) -> list[Spot]:
        return [self.hub, *(w.spot for w in self.walks)]

    @property
    def climbs(self) -> list[Walk]:
        """Các khu phải leo bộ mới tới, gần nhất đứng trước."""
        return [w for w in self.walks if w.foot and w.climb(self.hub)[1] >= 30 and w.spot.kind != FOOD]

    @property
    def food(self) -> list[Walk]:
        return [w for w in self.walks if w.spot.kind == FOOD]


# --- Tải bản đồ ---------------------------------------------------------------------------


def fetch(place: Place, cache: Path) -> dict | None:
    """Bản đồ quanh nơi đến, đã rút gọn. Chỉ gửi toạ độ của nơi đó. Không tải được thì trả về None."""
    path = cache / f"{place.lat:.3f}_{place.lon:.3f}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    body = urllib.parse.urlencode({"data": QUERY.format(r=RADIUS, lat=place.lat, lon=place.lon)}).encode()
    for server, pause in TRIES:
        time.sleep(pause)
        try:
            request = urllib.request.Request(server, data=body, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=45) as response:
                raw = trim(json.load(response)["elements"])
        except (OSError, json.JSONDecodeError, KeyError):
            continue
        cache.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(raw, ensure_ascii=False), encoding="utf-8")
        return raw
    return None


def trim(elements: list[dict]) -> dict:
    spots, ways = [], []
    for item in elements:
        tags = item.get("tags", {})
        if "highway" in tags and "geometry" in item:
            ways.append({"loai": tags["highway"], "diem": [[p["lat"], p["lon"]] for p in item["geometry"]]})
            continue
        at = item.get("center", item)
        kind = _kind(tags)
        if kind and "lat" in at and tags.get("access") != "private":
            height = tags.get("ele", "")
            spots.append(
                {"ten": tags.get("name", ""), "loai": kind, "lat": at["lat"], "lon": at["lon"], "cao": int(float(height)) if height.replace(".", "", 1).isdigit() else None}
            )
    return {"khu": spots, "duong": ways}


def _kind(tags: dict) -> str:
    amenity, tourism, natural = tags.get("amenity"), tags.get("tourism"), tags.get("natural")
    if amenity == "parking":
        return PARKING
    if amenity in ("fast_food", "restaurant", "cafe", "food_court", "marketplace") or "shop" in tags:
        return FOOD
    if amenity == "place_of_worship":
        return WORSHIP
    if natural:
        return {"peak": PEAK, "beach": "bãi biển", "waterfall": "thác nước", "cave_entrance": "hang động"}.get(natural, "")
    return {"viewpoint": "điểm ngắm cảnh", "museum": "bảo tàng"}.get(tourism) or ("di tích" if "historic" in tags else "điểm tham quan" if tourism in ("attraction", "camp_site", "picnic_site") else "")


# --- Dựng sơ đồ ---------------------------------------------------------------------------


def _metres(a, b) -> float:
    return distance_km(a[0], a[1], b[0], b[1]) * 1000


def _words(name: str) -> list[str]:
    """Các tiếng trong tên, bỏ dấu, vì bản đồ và lời kể hay đặt dấu khác nhau (thuỷ, thủy)."""
    bare = "".join(c for c in unicodedata.normalize("NFD", name.lower().replace("đ", "d")) if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", bare)


def same_name(a: str, b: str) -> bool:
    """Hai cách gọi của một chỗ: "Vincom Bà Triệu" và "Vincom Center Bà Triệu"."""
    a, b = set(_words(a)), set(_words(b))
    return bool(a and b) and (a <= b or b <= a)


def _head(name: str) -> list[str]:
    """Tên chính, bỏ phần chú thích: "Suối Voi (Lộc Tiên)" và "Suối Voi, Phú Lộc" đều là "Suối Voi"."""
    return _words(re.split(r"[,(]| - ", name)[0])


def _core(name: str) -> list[str]:
    """Tên chính, bỏ thêm chữ chỉ loại ở đầu: "Làng muối Lý Nhơn" và "Cánh đồng muối Lý Nhơn" là một chỗ. Còn một chữ thì để nguyên."""
    head = _head(name)
    rest = next((head[n:] for n, word in enumerate(head) if word not in GENERIC), [])
    return rest if len(rest) > 1 else head


def names(place: Place, text: str) -> bool:
    """Đoạn chữ, hoặc địa chỉ trang không dấu như "review-hang-mua", có gọi tên nơi này không."""
    head = _head(place.name)
    return len(head) > 1 and f" {' '.join(head)} " in f" {' '.join(_words(text))} "


def same_spot(a: Place, b: Place) -> bool:
    """Hai điểm sát nhau, hoặc gần nhau và cùng tên. Hai điểm tham quan khác tên cách nhau 2 km vẫn là hai chỗ.

    Toạ độ do AI nhớ có khi lệch vài km, nên tên chính giống hệt nhau thì được phép cách xa hơn.
    """
    far = distance_km(a.lat, a.lon, b.lat, b.lon)
    if far < 0.7 or far < NEAR and same_name(a.name, b.name):
        return True
    return far < NAMESAKE and len(_core(a.name)) > 1 and _core(a.name) == _core(b.name)


def named_on_map(raw: dict, names: list[str], centre: tuple) -> list[dict]:
    """Chỗ trên bản đồ ứng với từng tên được kể: phải có đủ các tiếng riêng, tên ngắn nhất rồi gần nhất thì thắng."""
    found = []
    for name in names:
        need = set(_words(re.split(r"[,(]", name)[0])) - COMMON  # bỏ phần địa chỉ, chú thích
        fits = [k for k in raw["khu"] if len(need) > 1 and need <= set(_words(k["ten"]))]
        best = min(fits, key=lambda k: (len(_words(k["ten"])), _metres(centre, (k["lat"], k["lon"]))), default=None)
        if best and best not in found:
            found.append(best)
    return found


def _thin(raw: dict, told: list[dict], centre: tuple) -> dict:
    """Bản đồ khu phố đông: giữ chỗ được gọi tên, các bãi xe và vài điểm tham quan gần nhất."""
    def far(item: dict) -> float:
        return _metres(centre, (item["lat"], item["lon"]))

    parks = sorted((k for k in raw["khu"] if k["loai"] == PARKING), key=far)[:3]
    sights = sorted((k for k in raw["khu"] if k["ten"] and k["loai"] not in (PARKING, FOOD) and k not in told), key=far)
    return raw | {"khu": told + parks + sights[: MAX_SPOTS - len(told)]}


def build(place: Place, raw: dict | None, height, names: list[str] = ()) -> Layout | None:
    """Chọn bãi xe làm gốc rồi tìm đường tới từng khu. Không có gì ngoài một điểm thì không có sơ đồ."""
    if not raw or len(raw["khu"]) < 2:
        return None
    centre = (place.lat, place.lon)
    town, named = len(raw["khu"]) > CROWDED, named_on_map(raw, list(names), centre)
    if town:
        raw = _thin(raw, named, centre)
    peaks = [k for k in raw["khu"] if k["loai"] == PEAK and k["ten"]]
    spots = []
    for item in raw["khu"]:
        name, at, peak = item["ten"], (item["lat"], item["lon"]), ""
        top = min((p for p in peaks if _metres(at, (p["lat"], p["lon"])) <= SAME), key=lambda p: _metres(at, (p["lat"], p["lon"])), default=None)
        if item["loai"] == PEAK:
            if not name or any(k["loai"] != PEAK and k["ten"] and _metres(at, (k["lat"], k["lon"])) <= SAME for k in raw["khu"]):
                continue  # đỉnh đã có đền ở sát bên thì hai thứ là một khu
        elif not name and item["loai"] not in (PARKING, FOOD):
            continue
        elif top:
            peak = top["ten"]
        spots.append((Spot(name or {PARKING: "bãi xe", FOOD: "hàng ăn"}[item["loai"]], item["loai"], *at, peak=peak), item["cao"], top and top["cao"]))
    parks = [s for s in spots if s[0].kind == PARKING and _metres(centre, (s[0].lat, s[0].lon)) <= NEAR_HUB]
    middle = (Spot("khu trung tâm", PARKING, *centre), None, None)  # bản đồ không ghi bãi xe thì tính từ giữa khu
    start = min(parks, key=lambda s: _metres(centre, (s[0].lat, s[0].lon)), default=middle)
    graph = _graph(raw["duong"])
    routes = _routes(graph, (start[0].lat, start[0].lon))
    near = []
    for spot, told, top in spots:
        if spot == start[0]:
            continue
        walk = _walk(spot, graph, routes, start[0])
        if walk.metres <= 2 * RADIUS:
            near.append((walk, told, top))
    # Khu đông hàng quán thì vài hàng gần nhất là đủ.
    near.sort(key=lambda row: (row[0].metres, row[0].spot.name))
    seen, kept, foods = set(), [], 0
    for walk, told, top in near:
        if walk.spot.kind == PARKING or walk.spot.name in seen or walk.spot.kind == FOOD and foods >= MAX_FOOD:
            continue
        seen.add(walk.spot.name)
        foods += walk.spot.kind == FOOD
        kept.append((walk, told, top))
    kept = kept[:MAX_SPOTS]
    if not kept:
        return None

    def tall(spot: Spot, told, top) -> Spot:
        ground = height(spot.lat, spot.lon)
        # Sát biển thì độ cao là 0 mét, khác với không có số liệu.
        levels = [told] if told and spot.kind == PEAK else [x for x in (ground, told, top) if x is not None]
        return replace(spot, low=min(levels), high=max(levels)) if levels else spot

    hub = tall(*start)
    walks = [replace(walk, spot=tall(walk.spot, told, top)) for walk, told, top in kept]
    return Layout(place, hub, walks, [(w["loai"], tuple(map(tuple, w["diem"]))) for w in raw["duong"]], town, [k["ten"] for k in named if any(k["ten"] == w.spot.name for w in walks)])


def _graph(ways: list[dict]) -> dict:
    graph: dict[tuple, list] = {}
    for way in ways:
        points = [tuple(p) for p in way["diem"]]
        for a, b in zip(points, points[1:]):
            size = _metres(a, b)
            graph.setdefault(a, []).append((b, size, way["loai"]))
            graph.setdefault(b, []).append((a, size, way["loai"]))
    return graph


def _nearest(graph: dict, at: tuple) -> tuple[tuple | None, float]:
    best = min(graph, key=lambda p: _metres(p, at), default=None)
    return best, _metres(best, at) if best else float("inf")


def _routes(graph: dict, start: tuple) -> dict:
    """Đường ngắn nhất từ bãi xe tới mọi điểm: {điểm: (số mét, điểm trước, loại đường của chặng cuối)}."""
    first, gap = _nearest(graph, start)
    done: dict = {}
    queue = [(gap, first, None, "")] if first and gap <= SNAP else []
    while queue:
        metres, at, before, kind = heapq.heappop(queue)
        if at in done:
            continue
        done[at] = (metres, before, kind)
        for other, size, way in graph[at]:
            if other not in done:
                heapq.heappush(queue, (metres + size, other, at, way))
    return done


def _walk(spot: Spot, graph: dict, routes: dict, hub: Spot) -> Walk:
    at = (spot.lat, spot.lon)
    end, gap = _nearest(graph, at)
    if end not in routes or gap > SNAP:
        return Walk(spot, _metres(at, (hub.lat, hub.lon)) * 1.4, True, line=((hub.lat, hub.lon), at), measured=False)
    line, foot, steps, node = [at], False, 0.0, end
    while node is not None:
        line.append(node)
        _, before, kind = routes[node]
        foot = foot or kind in ON_FOOT
        if kind == "steps":
            steps += _metres(node, before)
        node = before
    return Walk(spot, routes[end][0] + gap, foot, steps, tuple(reversed(line)))


# --- Đọc sơ đồ thành lời ------------------------------------------------------------------


def _toward(hub: Spot, spot: Spot) -> str:
    east, north = (spot.lon - hub.lon) * cos(radians(hub.lat)), spot.lat - hub.lat
    return WINDS[round(degrees(atan2(east, north)) / 45) % 8]


def _span(low: float, high: float, step: int = 1) -> str:
    low, high = step * round(low / step), step * round(high / step)
    return f"{low}" if low == high else f"{low}–{high}"


def title(spot: Spot) -> str:
    return f"{spot.name} ({spot.peak})" if spot.peak and spot.peak not in spot.name else spot.name


def between(layout: Layout, a: Walk, b: Walk) -> bool:
    """Muốn đi từ khu này sang khu kia có phải quay lại bãi xe không."""
    shared = [p for p in a.line if p in set(b.line)]
    return a.measured and b.measured and bool(shared) and max(_metres(p, (layout.hub.lat, layout.hub.lon)) for p in shared) <= 60


def seen_on_map(layout: Layout) -> list[str]:
    """Điều đọc thẳng từ bản đồ mở."""
    hub, lines = layout.hub, []
    around = [f"{title(w.spot)} [{w.spot.kind}], cách {_about(w.metres)} về phía {_toward(hub, w.spot)}" for w in layout.walks]
    lines.append(f"bản đồ OpenStreetMap ghi quanh {hub.name} (cao khoảng {_span(hub.low, hub.high, 10)} m) có, tính theo đường đi: " + "; ".join(around))
    return lines


def _about(metres: float) -> str:
    return f"{metres / 1000:.1f} km" if metres >= 1000 else f"{10 * max(round(metres / 10), 1)} m"


def _visit(layout: Layout, walks: list[Walk]) -> tuple[float, float]:
    """Số giờ cần để leo các khu này, cộng 30 đến 60 phút ăn uống, chụp ảnh."""
    both = [[w.minutes(layout.hub)[i] + w.minutes(layout.hub, True)[i] for w in walks] for i in (0, 1)]
    return sum(both[0]) / 60 + 0.5, sum(both[1]) / 60 + 1.0


def worked_out(layout: Layout, told: float | None, stays: list[tuple[float, float]]) -> list[str]:
    """Điều máy tính ra từ sơ đồ. `stays` là các khoảng ở lại có thể có, (số giờ, khả năng)."""
    hub, lines = layout.hub, []
    eat = min(layout.food, key=lambda w: w.metres, default=None)
    lines.append(
        f"chỗ dừng chân đầu tiên là {hub.name}, cao khoảng {_span(hub.low, hub.high, 10)} m"
        + (f"; chỗ ăn gần nhất là {title(eat.spot)}, cách {_about(eat.metres)}" if eat else "")
    )
    for walk in layout.climbs[:4]:
        low, high = walk.climb(hub)
        way = f"{_about(walk.steps)} là bậc thang" if walk.steps else "đường mòn"
        lines.append(
            f"từ {hub.name} lên {title(walk.spot)}: đi bộ {_about(walk.metres)}, {way}, cao thêm {_span(low, high, 10)} m "
            f"(bằng leo {_span(low / FLOOR, high / FLOOR)} tầng nhà); lên mất {_span(*walk.minutes(hub), 5)} phút, "
            f"xuống {_span(*walk.minutes(hub, True), 5)} phút" + ("" if walk.measured else " (bản đồ không có lối đi, chỉ ước lượng)")
        )
    near = [w for w in layout.climbs if w.metres <= 1500][:2]
    total = sum(w for _, w in stays)
    if near and total:
        low, high = _visit(layout, near[:1])
        longer = sum(w for hours, w in stays if hours > high) / total
        lines.append(
            f"chỉ leo {title(near[0].spot)} rồi ăn uống, chụp ảnh thì cần khoảng {low:.1f}–{high:.1f} tiếng; "
            f"khoảng {longer:.0%} số diễn biến có thể có là ở lại lâu hơn thế, khi đó phần giờ dư phải có việc khác hoặc ngồi nghỉ, chờ nhau"
        )
    if len(near) == 2:
        a, b = near
        if between(layout, a, b):
            lines.append(
                f"{title(a.spot)} và {title(b.spot)} nằm về hai phía ({_toward(hub, a.spot)} và {_toward(hub, b.spot)}) của {hub.name}; "
                f"muốn đi từ nơi này sang nơi kia phải xuống lại {hub.name}"
            )
        low, high = _visit(layout, near)
        if total:
            enough = sum(w for hours, w in stays if hours >= (low + high) / 2) / total
            lines.append(
                f"leo cả {title(a.spot)} và {title(b.spot)}, tính thêm 30–60 phút ăn uống, chụp ảnh, cần khoảng {low:.1f}–{high:.1f} tiếng; "
                f"khoảng {enough:.0%} số diễn biến có thể có là ở lại đủ lâu để làm vậy"
            )
    if told and layout.climbs:
        gap = {s.name: max(s.low - told, told - s.high, 0) for s in layout.spots}
        best = min(layout.spots, key=lambda s: gap[s.name])
        far = max((w.spot for w in layout.climbs), key=lambda s: s.high)
        if gap[far.name] - gap[best.name] > 50:
            lines.append(
                f"độ cao {told:.0f} m đã kể gần với {best.name} ({_span(best.low, best.high, 10)} m) hơn là {title(far)} "
                f"({_span(far.low, far.high, 10)} m), nên có thể là độ cao ở {best.name}"
            )
    return lines


# --- Vẽ -----------------------------------------------------------------------------------

COLOURS = {PARKING: "#2563eb", FOOD: "#d97706", WORSHIP: "#dc2626", PEAK: "#57534e"}


def _free_place(x: float, y: float, width: float, height: float, taken: list[tuple], frame: tuple) -> tuple[float, bool]:
    """Chỗ đặt chữ gần chấm nhất mà ít đè lên thứ khác nhất: cao thấp ra sao và nằm bên phải hay bên trái chấm."""
    def cost(choice: tuple[float, bool]) -> tuple:
        low, right = choice
        x0, y0 = x + 16 if right else x - 16 - width, low - 8
        covered = sum(
            max(0, min(x0 + width, b) - max(x0, a)) * max(0, min(y0 + height, d) - max(y0, c)) for a, c, b, d in taken
        )
        outside = max(0, frame[0] - x0) + max(0, x0 + width - frame[2]) + max(0, frame[1] - y0) + max(0, y0 + height - frame[3])
        return round(covered + 100 * outside), abs(low - y + 4), not right

    return min(((y - 4 + step, right) for step in range(-240, 241, 12) for right in (True, False)), key=cost)


def draw(layout: Layout, stops: dict[str, list[int]], heading: str) -> str:
    """Sơ đồ SVG đúng tỉ lệ. `stops` cho biết mỗi khu ứng với những cảnh số mấy của câu chuyện."""
    hub = layout.hub
    # Khu phố có quá nhiều chỗ để vẽ hết, nên chỉ vẽ chỗ mà câu chuyện nhắc tới.
    shown = [w for w in layout.walks if w.spot.name in stops or (w.metres <= 1100 and not layout.town)] or layout.walks[:3]
    beyond = [w for w in layout.walks if w not in shown and w.metres <= 2000 and not layout.town]
    points = [(hub.lat, hub.lon), *(p for w in shown for p in w.line)]
    south, north, west, east = min(p[0] for p in points), max(p[0] for p in points), min(p[1] for p in points), max(p[1] for p in points)
    turn = cos(radians(hub.lat))
    size = max((north - south), (east - west) * turn, 0.002)
    wide, tall, edge, top = 900, 620, 130, 90
    scale = min((wide - 2 * edge) / max((east - west) * turn, size * 0.4), (tall - edge - top) / max(north - south, size * 0.4))
    middle = ((north + south) / 2, (east + west) / 2)

    def at(p):
        return wide / 2 + (p[1] - middle[1]) * turn * scale, (tall + top) / 2 - 20 - (p[0] - middle[0]) * scale

    def path(line):
        return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in map(at, line))

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wide} {tall}" font-family="system-ui, sans-serif" font-size="15">',
        f'<defs><clipPath id="khung"><rect x="0" y="68" width="{wide}" height="{tall - 108}"/></clipPath></defs>',
        f'<rect width="{wide}" height="{tall}" fill="#fafaf9"/>',
        f'<text x="24" y="34" font-size="20" font-weight="600" fill="#1c1917">{escape(heading)}</text>', '<g clip-path="url(#khung)">',
    ]
    for kind, line in layout.ways:
        if not any(0 <= x <= wide and 0 <= y <= tall for x, y in map(at, line)) or (layout.town and kind in ON_FOOT):
            continue
        style = 'stroke="#a8a29e" stroke-width="2" stroke-dasharray="5 4"' if kind in ON_FOOT else f'stroke="#d6d3d1" stroke-width="{2 if layout.town else 5}"'
        out.append(f'<path d="{path(line)}" fill="none" {style}/>')
    for walk in shown:
        if walk.foot:
            dash = ' stroke-dasharray="2 7"' if not walk.measured else ""
            out.append(f'<path d="{path(walk.line)}" fill="none" stroke="#dc2626" stroke-width="3" stroke-linecap="round" stroke-opacity="0.7"{dash}/>')
    out.append("</g>")
    spots = [hub, *(w.spot for w in shown)]
    taken = [(x - 10, y - 10, x + 10, y + 10) for x, y in (at((s.lat, s.lon)) for s in spots)]  # chữ không được đè lên chấm nào
    for spot in spots:
        x, y = at((spot.lat, spot.lon))
        walk = next((w for w in shown if w.spot == spot), None)
        level = f"{_span(spot.low, spot.high, 10)} m" if spot.high and not layout.town else ""
        if walk in layout.climbs:
            level += f", leo {_span(*walk.minutes(hub), 5)} phút"
        numbers, name = stops.get(spot.name, []), title(spot)
        lift = 0 if level else 17  # không có dòng độ cao thì số cảnh nằm ngay dưới tên
        tall_box, wide_box = (62 if numbers else 38) - lift, 9 * max(len(name), len(level), 3 * len(numbers))
        low, right = _free_place(x, y, wide_box, tall_box, taken, (0, 62, wide, tall - 44))
        left_edge = x + 16 if right else x - 16 - wide_box
        taken.append((left_edge, low - 8, left_edge + wide_box, low - 8 + tall_box))
        side, anchor = (x + 16, "start") if right else (x - 16, "end")
        halo = 'paint-order="stroke" stroke="#fafaf9" stroke-width="5"'
        if abs(low - y) > 30:
            out.append(f'<path d="M{x:.1f},{y:.1f} L{side:.1f},{low:.1f}" stroke="#78716c" stroke-width="1"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{COLOURS.get(spot.kind, "#0f766e")}" stroke="#fff" stroke-width="2"/>')
        out.append(f'<text x="{side:.1f}" y="{low + 9:.1f}" text-anchor="{anchor}" font-weight="600" fill="#1c1917" {halo}>{escape(name)}</text>')
        out.append(f'<text x="{side:.1f}" y="{low + 26:.1f}" text-anchor="{anchor}" font-size="13" fill="#57534e" {halo}>{escape(level)}</text>')
        for n, number in enumerate(numbers):
            cx = side + (11 + 26 * n if right else -11 - 26 * (len(numbers) - 1 - n))
            out.append(f'<circle cx="{cx:.1f}" cy="{low + 45 - lift:.1f}" r="11" fill="#1c1917"/>')
            out.append(f'<text x="{cx:.1f}" y="{low + 49.5 - lift:.1f}" text-anchor="middle" font-size="13" font-weight="600" fill="#fff">{number}</text>')
    if beyond:
        text = "Ngoài khung: " + "; ".join(f"{title(w.spot)}, {_about(w.metres)} về phía {_toward(hub, w.spot)}" for w in beyond[:3])
        out.append(f'<text x="24" y="58" font-size="13" fill="#57534e">{escape(text)}</text>')
    bar = next(m for m in (1000, 500, 200, 100, 50) if m / 111_195 * scale < 220 or m == 50)
    length = bar / 111_195 * scale
    out += [
        f'<path d="M24,{tall - 24} h{length:.1f}" stroke="#1c1917" stroke-width="3"/>',
        f'<text x="{24 + length + 10:.1f}" y="{tall - 19}" font-size="13" fill="#57534e">{bar} m · hướng bắc ở trên · nét đỏ: {"đường từ bãi xe" if layout.town else "lối leo bộ"} · số đen: thứ tự cảnh · © OpenStreetMap</text>',
        "</svg>",
    ]
    return "\n".join(out) + "\n"
