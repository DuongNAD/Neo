"""Danh sách nơi có thể đã đến, lấy từ GeoNames, kèm độ cao và mức độ hay được ghé thăm."""

import csv
import io
import json
import urllib.request
import zipfile
from collections import defaultdict
from dataclasses import dataclass
from importlib.resources import files
from math import asin, cos, exp, floor, radians, sin, sqrt
from pathlib import Path

URL = "https://download.geonames.org/export/dump/VN.zip"  # CC BY 4.0
USER_AGENT = "neo-timeline/0.1 (research script)"
RADIUS_KM = 5  # đi chơi "ở một nơi" thường loanh quanh trong bán kính này

TOWN, MOUNTAIN, SEA = "thị trấn, thành phố", "núi, khu du lịch", "biển"
TOWNS = {"PPLC", "PPLA", "PPLA2"}
NATURE = {"PRK"}


@dataclass(frozen=True)
class Place:
    id: str
    name: str
    lat: float
    lon: float
    elevation: int
    kind: str  # TOWN, MOUNTAIN hoặc SEA
    weight: float  # khả năng được chọn đi chơi trước khi xét manh mối
    nearby: tuple[int, ...] = ()  # độ cao các điểm xung quanh

    @property
    def spot(self) -> str:
        """Khoá cho bộ nhớ đệm: đổi toạ độ hay độ cao thì số liệu cũ không còn dùng được."""
        return f"{self.id}@{self.lat:.3f},{self.lon:.3f},{self.elevation}"

    @property
    def region(self) -> str:
        """Ước lượng cũ chỉ để đối chiếu. Có thể nhầm miền nên không dùng để hỏi hoặc xếp hạng."""
        if self.lat >= 20:
            return "miền Bắc"
        if 11.3 <= self.lat < 15.5 and self.lon < 108.9 and self.elevation >= 300:
            return "Tây Nguyên"
        return "miền Nam" if self.lat < 11.6 else "miền Trung"


def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 12742 * asin(sqrt(min(h, 1.0)))


def fetch(target: Path) -> None:
    request = urllib.request.Request(URL, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        archive = zipfile.ZipFile(io.BytesIO(response.read()))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(archive.read("VN.txt"))


def _spots() -> list[dict[str, str]]:
    text = files(__package__).joinpath("spots.csv").read_text(encoding="utf-8")
    return list(csv.DictReader(io.StringIO(text)))


def load(path: Path) -> list[Place]:
    """Thị trấn, thành phố, vườn quốc gia của GeoNames cộng các điểm du lịch trong spots.csv."""
    points, hotels, base = [], [], []
    with path.open(encoding="utf-8") as f:
        for line in f:
            row = line.rstrip("\n").split("\t")
            code, dem = row[7], row[16]
            if dem in ("", "-9999"):
                continue
            point = (float(row[4]), float(row[5]), int(dem))
            points.append(point)
            if code == "HTL":
                hotels.append(point)
            if code in TOWNS | NATURE:
                base.append((f"gn{row[0]}", row[1], *point, code))

    grid, hotel_grid = _grid(points), _grid(hotels)
    places = []
    for id_, name, lat, lon, elevation, code in base:
        n_hotels = len(_near(hotel_grid, lat, lon))
        kind = MOUNTAIN if code in NATURE else TOWN
        weight = 1 + min(n_hotels, 20) / 4 + (2 if code in NATURE else 0)
        places.append(_place(grid, id_, name, lat, lon, elevation, kind, weight))
    for row in _spots():
        lat, lon = float(row["lat"]), float(row["lon"])
        places = [p for p in places if distance_km(p.lat, p.lon, lat, lon) > 3]
        places.append(
            _place(grid, row["id"], row["name"], lat, lon, int(row["elevation"]), row["kind"], 6)
        )
    return places


def _place(grid, id_, name, lat, lon, elevation, kind, weight) -> Place:
    nearby = tuple(sorted(p[2] for p in _near(grid, lat, lon)))
    return Place(id_, name, lat, lon, elevation, kind, weight, nearby)


def _grid(points):
    cells = defaultdict(list)
    for point in points:
        cells[floor(point[0] * 10), floor(point[1] * 10)].append(point)
    return cells


def _near(cells, lat, lon, radius=RADIUS_KM):
    i, j = floor(lat * 10), floor(lon * 10)
    return [
        p
        for di in (-1, 0, 1)
        for dj in (-1, 0, 1)
        for p in cells.get((i + di, j + dj), ())
        if distance_km(lat, lon, p[0], p[1]) <= radius
    ]


def settle(known: list[Place], start: dict) -> dict:
    """Toạ độ điểm xuất phát: lấy từ danh sách nếu có đúng tên ở gần đó, không thì dùng số AI đưa."""
    lat, lon = start["lat"], start["lon"]
    if not (8 < lat < 24 and 102 < lon < 110):
        raise ValueError(f"toạ độ của {start['ten']} không nằm ở Việt Nam")
    for place in known:
        if place.name.casefold() == start["ten"].casefold() and distance_km(lat, lon, place.lat, place.lon) < 20:
            lat, lon = place.lat, place.lon
    return {"ten": start["ten"], "lat": round(lat, 3), "lon": round(lon, 3)}


def ground_height(lat: float, lon: float) -> int:
    """Độ cao mặt đất theo mô hình địa hình của Open-Meteo."""
    url = f"https://api.open-meteo.com/v1/elevation?latitude={lat:.4f}&longitude={lon:.4f}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        return round(json.load(response)["elevation"][0])


NEAR = 3  # km; toạ độ AI nhớ lệch cỡ này là thường, nên cùng tên trong khoảng này là cùng một chỗ


def add_new(known: list[Place], proposed: list[dict], height=ground_height) -> list[Place]:
    """Nơi nghi vấn do AI đề xuất. Độ cao tự tra lại, nơi trùng với danh sách thì bỏ."""
    added: list[Place] = []
    for item in proposed:
        lat, lon = item["lat"], item["lon"]
        if not (8 < lat < 24 and 102 < lon < 110):
            continue
        if any(distance_km(lat, lon, p.lat, p.lon) < 3 for p in [*known, *added]):
            continue
        id_ = f"ai-{lat:.3f}-{lon:.3f}"
        added.append(Place(id_, item["ten"], lat, lon, height(lat, lon), item.get("loai", MOUNTAIN), 3))
    return added


def elevation_fit(place: Place, said: float, spread: float = 100) -> float:
    """Độ cao kể lại hợp với nơi này tới đâu.

    Tính cả độ cao xung quanh, vì người ta hay nhớ độ cao của đỉnh hay đèo đã lên chứ
    không phải của trung tâm. Riêng khu núi thì khách đi suốt từ chân lên đỉnh, nên mọi
    độ cao nằm giữa hai mức đó đều hợp lý.
    """

    def near(elevation: float) -> float:
        return exp(-(((elevation - said) / spread) ** 2) / 2)

    levels = (place.elevation, *place.nearby)
    if place.kind == MOUNTAIN:
        around = near(min(max(said, min(levels)), max(levels)))
    else:
        around = sum(map(near, levels)) / len(levels)
    return 0.7 * near(place.elevation) + 0.3 * around
