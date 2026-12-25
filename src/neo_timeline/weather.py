"""Thời tiết từng giờ của một ngày đã qua, lấy từ Open-Meteo (miễn phí, không cần khoá).

Đây là số liệu mô hình trên ô lưới vài km, không phải trạm đo tại chỗ, nên sương mù
cục bộ trên núi có thể bị bỏ sót. Vì vậy thời tiết chỉ được coi là bằng chứng có thể sai.
"""

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import date, timedelta
from math import exp
from pathlib import Path

from .places import USER_AGENT, Place

RECENT = "https://api.open-meteo.com/v1/forecast"
ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"  # không có tầm nhìn xa
HOURLY = ["temperature_2m", "relative_humidity_2m", "precipitation", "cloud_cover_low", "weather_code"]
BATCH = 100


@dataclass(frozen=True)
class Hour:
    hour: int
    temperature: float
    humidity: float
    rain: float
    low_cloud: float
    code: int
    visibility: float | None = None

    @property
    def fog(self) -> float:
        """Khả năng giờ này có sương mù, từ 0 đến 1."""
        if self.code in (45, 48) or (self.visibility is not None and self.visibility < 1000):
            return 0.95
        damp = 1 / (1 + exp(-(self.humidity - 93) / 2.5))
        return 0.9 * damp * (0.4 + 0.6 * self.low_cloud / 100)


def _hours(block: dict) -> list[Hour | None]:
    """24 giờ trong ngày. Giờ nào thiếu số liệu thì là None, không tự điền."""
    columns = [block[name] for name in HOURLY]
    visibility = block.get("visibility") or [None] * 24
    if len(columns[0]) != 24:
        return []
    return [
        None if None in values else Hour(i, *values, seen)
        for i, (*values, seen) in enumerate(zip(*columns, visibility))
    ]


def _request(day: date, batch: list[Place], recent: bool) -> list[dict]:
    query = {
        "latitude": ",".join(f"{p.lat:.4f}" for p in batch),
        "longitude": ",".join(f"{p.lon:.4f}" for p in batch),
        "elevation": ",".join(str(p.elevation) for p in batch),
        "hourly": ",".join(HOURLY + (["visibility"] if recent else [])),
        "start_date": day.isoformat(),
        "end_date": day.isoformat(),
        "timezone": "Asia/Bangkok",
    }
    url = f"{RECENT if recent else ARCHIVE}?{urllib.parse.urlencode(query)}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                data = json.load(response)
            return data if isinstance(data, list) else [data]
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == 3:
                raise
            time.sleep(61)  # vượt hạn mức theo phút của gói miễn phí
    raise AssertionError


def load(day: date, places: list[Place], cache: Path, today: date | None = None) -> dict[str, list[Hour]]:
    """Thời tiết trong ngày của từng nơi; chỉ tải phần chưa có trong bộ nhớ đệm."""
    today = today or date.today()
    if day > today:
        raise ValueError(f"ngày {day} chưa tới")
    path = cache / f"{day.isoformat()}.json"
    stored: dict[str, dict] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    missing = [p for p in places if p.spot not in stored]
    recent = today - day < timedelta(days=80)
    for start in range(0, len(missing), BATCH):
        batch = missing[start : start + BATCH]
        for place, answer in zip(batch, _request(day, batch, recent), strict=True):
            stored[place.spot] = answer["hourly"]
        if day < today:  # ngày hôm nay chưa trọn nên không lưu
            cache.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(stored), encoding="utf-8")
    return {p.id: _hours(stored[p.spot]) for p in places}


def cold_fit(hours: list[Hour]) -> float:
    """"Lạnh" hợp với giờ ấm nhất trong khoảng: 17 °C là lưng chừng, dưới 13 °C gần như chắc."""
    return 1 / (1 + exp((max(h.temperature for h in hours) - 17) / 2))


def fog_fit(hours: list[Hour]) -> float:
    return 0.02 + 0.98 * sum(h.fog for h in hours) / len(hours)


def rain_fit(hours: list[Hour]) -> float:
    return 0.05 + 0.9 * min(1.0, sum(h.rain for h in hours) / 2)
