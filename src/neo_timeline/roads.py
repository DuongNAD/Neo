"""Quãng đường và thời gian lái xe thật, lấy từ máy chủ thử nghiệm công cộng của OSRM.

Chỉ gửi toạ độ điểm xuất phát và các nơi ứng viên, không gửi tên hay ảnh. Thời gian OSRM
trả về là khi đường thoáng; đi chậm hơn được tính bằng hệ số ở `trip.PACES`.
"""

import json
import time
import urllib.request
from pathlib import Path

from .places import USER_AGENT, Place, distance_km

URL = "https://router.project-osrm.org/table/v1/driving/"
BATCH = 90
SNAP_KM = 2  # điểm xa đường ô tô hơn mức này thì thời gian lái xe không còn đúng


def estimate(crow_km: float) -> tuple[float, float]:
    """(km, giờ) khi không tra được: đường dài hơn đường chim bay 40%, chạy 55 km/h."""
    return crow_km * 1.4, crow_km * 1.4 / 55


def load(lat: float, lon: float, places: list[Place], cache: Path) -> dict[str, tuple[float, float]]:
    """(km, giờ) một chiều từ điểm xuất phát tới từng nơi. Nơi không tra được thì ước lượng."""
    path = cache / f"{lat:.3f}_{lon:.3f}.json"
    stored = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    missing = [p for p in places if p.spot not in stored]
    for start in range(0, len(missing), BATCH):
        batch = missing[start : start + BATCH]
        points = ";".join(f"{o:.5f},{a:.5f}" for a, o in [(lat, lon), *((p.lat, p.lon) for p in batch)])
        request = urllib.request.Request(
            f"{URL}{points}?sources=0&annotations=duration,distance", headers={"User-Agent": USER_AGENT}
        )
        if start:
            time.sleep(1.1)  # máy chủ thử nghiệm yêu cầu tối đa 1 lượt mỗi giây
        with urllib.request.urlopen(request, timeout=60) as response:
            answer = json.load(response)
        rows = zip(batch, answer["distances"][0][1:], answer["durations"][0][1:], answer["destinations"][1:], strict=True)
        for place, metres, seconds, snapped in rows:
            usable = metres is not None and seconds is not None and snapped["distance"] < SNAP_KM * 1000
            stored[place.spot] = [metres / 1000, seconds / 3600] if usable else None
        cache.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(stored), encoding="utf-8")
    return {
        p.id: tuple(stored[p.spot]) if stored[p.spot] else estimate(distance_km(lat, lon, p.lat, p.lon))
        for p in places
    }
