"""Mốc thiên văn tính được, không dựa vào lời kể nào. Sai số vài phút, đủ để soát ngày và giờ."""

from datetime import datetime, timedelta
from math import acos, asin, atan2, cos, degrees, radians, sin, tau

EPOCH = datetime(2000, 1, 1, 12)  # J2000


def _delta(year):
    """Chênh giữa giờ đều và giờ quay của Trái Đất. Espenak và Meeus 2006, đủ cho 500–2150."""
    if 500 <= year < 1600:
        u = (year - 1000) / 100
        seconds = 1574.2 - 556.01 * u + 71.23472 * u**2 + 0.319781 * u**3 - 0.8503463 * u**4 - 0.005050998 * u**5 + 0.0083572073 * u**6
    elif 1600 <= year < 1986:
        seconds = -20 + 32 * ((year - 1820) / 100) ** 2 if year < 1950 else 45.45 + 1.067 * (year - 1975)
    else:
        seconds = 63.86 + 0.3345 * (year - 2000)
    return timedelta(seconds=seconds)


def new_moon(near):
    """Lúc sóc gần nhất, giờ UT. Meeus, Astronomical Algorithms, chương 49, giữ các số hạng từ 0,002 ngày."""
    k = round((near - datetime(2000, 1, 6, 18)).total_seconds() / 86400 / 29.530588861)
    t = k / 1236.85
    e = 1 - 0.002516 * t - 0.0000074 * t * t
    sun = radians(2.5534 + 29.1053567 * k - 0.0000014 * t * t)
    moon = radians(201.5643 + 385.81693528 * k + 0.0107582 * t * t + 0.00001238 * t**3)
    node = radians(160.7108 + 390.67050284 * k - 0.0016118 * t * t)
    days = (5.09766 + 29.530588861 * k + 0.00015437 * t * t - 0.00000015 * t**3  # tính từ JDE 2451545
            - 0.40720 * sin(moon) + 0.17241 * e * sin(sun) + 0.01608 * sin(2 * moon) + 0.01039 * sin(2 * node)
            + 0.00739 * e * sin(moon - sun) - 0.00514 * e * sin(moon + sun) + 0.00208 * e * e * sin(2 * sun))
    return EPOCH + timedelta(days=days) - _delta(near.year)


def _sun(moment):
    """Kinh độ trung bình, kinh độ biểu kiến và độ nghiêng trục, tính bằng radian. Sai số khoảng 0,01°."""
    n = (moment - EPOCH).total_seconds() / 86400
    g = radians((357.529 + 0.98560028 * n) % 360)
    mean = (280.459 + 0.98564736 * n) % 360
    return radians(mean), radians(mean + 1.915 * sin(g) + 0.020 * sin(2 * g)) % tau, radians(23.439 - 0.00000036 * n)


def sun_longitude(moment):
    """Kinh độ Mặt Trời theo độ. Cốc vũ là lúc 30°, tháng chứa Cốc vũ là tháng Ba của lịch âm dương."""
    return degrees(_sun(moment)[1])


def _equation(moment):
    """Giờ mặt trời thật trừ giờ trung bình, tính bằng phút, kèm xích vĩ theo radian."""
    mean, lam, tilt = _sun(moment)
    right = atan2(cos(tilt) * sin(lam), cos(lam)) % tau
    return ((mean - right + tau / 2) % tau - tau / 2) / tau * 1440, asin(sin(tilt) * sin(lam))


def noon(day, lon, *, hours):
    """Lúc Mặt Trời qua kinh tuyến lon (đông là dương), theo đồng hồ lệch hours so với UT.

    Tàu biển trước đây chỉnh đồng hồ theo mốc này, nên nó cho biết giờ tàu lệch giờ bờ bao nhiêu.
    """
    mean = datetime(day.year, day.month, day.day, 12) - timedelta(hours=lon / 15)
    return mean - timedelta(minutes=_equation(mean)[0]) + timedelta(hours=hours)


def sunrise(day, lat, lon, *, hours, altitude=-0.833):
    """Lúc mép trên Mặt Trời ló lên, theo đồng hồ lệch hours so với UT. Chưa tính núi che.

    altitude=-6 cho lúc trời bắt đầu sáng rõ (bình minh dân dụng).
    """
    noon = datetime(day.year, day.month, day.day, 12) - timedelta(hours=lon / 15)
    rise = noon
    for _ in range(3):
        equation, dec = _equation(rise)
        arc = (sin(radians(altitude)) - sin(radians(lat)) * sin(dec)) / (cos(radians(lat)) * cos(dec))
        if not -1 <= arc <= 1:
            raise ValueError("ngày này Mặt Trời không mọc hoặc không lặn")
        rise = noon - timedelta(minutes=equation) - timedelta(days=acos(arc) / tau)
    return rise + timedelta(hours=hours)

