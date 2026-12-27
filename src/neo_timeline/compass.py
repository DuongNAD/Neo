"""Hướng trên bản đồ từ điểm xuất phát đến đích, tính theo góc phương vị trên mặt cầu."""

from math import atan2, cos, degrees, fsum, isfinite, radians, sin

from .places import RADIUS_KM, distance_km

LABELS = ("Bắc", "Đông Bắc", "Đông", "Đông Nam", "Nam", "Tây Nam", "Tây", "Tây Bắc")
SPREAD = 45.0  # sai số nhớ hướng giả định, đơn vị độ
GUESS = 0.10  # phần chọn ngẫu nhiên, chưa đo trên người đi thật


def bearing(start, place) -> float | None:
    """Góc tăng theo chiều kim đồng hồ từ Bắc. Quá gần điểm đi thì không gán hướng."""
    if distance_km(start.lat, start.lon, place.lat, place.lon) <= RADIUS_KM:
        return None
    a, b, delta = radians(start.lat), radians(place.lat), radians(place.lon - start.lon)
    east = sin(delta) * cos(b)
    north = cos(a) * sin(b) - sin(a) * cos(b) * cos(delta)
    return degrees(atan2(east, north)) % 360


def replies(angle: float, spread: float = SPREAD) -> dict[str, float]:
    """Lấy độ dài phần giao giữa khoảng nhớ và từng cung 45°, kể cả qua mốc Bắc."""
    if not isfinite(angle):
        raise ValueError("góc phương vị phải là số hữu hạn")
    if not 0 < spread <= 90:
        raise ValueError("độ lệch hướng phải lớn hơn 0 và tối đa 90 độ")
    row = {}
    for i, label in enumerate(LABELS):
        delta = (angle - i * 45 + 180) % 360 - 180
        overlap = max(0.0, min(22.5, delta + spread) - max(-22.5, delta - spread))
        row[label] = (1 - GUESS) * overlap / (2 * spread) + GUESS / len(LABELS)
    return row


def distribution(ranking):
    """Nơi quá gần nhận mức trung bình theo điểm để xác suất của nó không đổi sau khi hỏi."""
    seen = {}
    for option, _ in ranking:
        if option.start is None:
            return {}
        angle = bearing(option.start, option.place)
        if angle is not None:
            seen[option] = replies(angle)
    mass = fsum(p for o, p in ranking if o in seen)
    if not mass:
        return {}
    if len(seen) < len(ranking):
        neutral = {label: fsum(p * seen[o][label] for o, p in ranking if o in seen) / mass for label in LABELS}
        for o, _ in ranking:
            seen.setdefault(o, neutral)
    return seen
