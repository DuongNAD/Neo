"""Đọc nơi chụp và giờ chụp có sẵn trong ảnh JPEG, HEIC và video MP4/MOV, không cần thư viện ngoài.

Chỉ đọc thông tin máy ghi kèm, không nhìn nội dung ảnh. File chỉ được đọc trên máy này.
Ảnh gửi qua mạng xã hội thường đã bị xoá phần này.
"""

import re
import struct
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

VIETNAM = timezone(timedelta(hours=7))
HEIC = {b"heic", b"heix", b"mif1", b"msf1", b"hevc"}
ISO6709 = re.compile(rb"([+-]\d{2}\.\d+)([+-]\d{3}\.\d+)(?:([+-]\d+(?:\.\d+)?))?")


@dataclass(frozen=True)
class Shot:
    path: str
    lat: float | None = None
    lon: float | None = None
    altitude: float | None = None
    taken: datetime | None = None  # giờ địa phương
    clock: str = ""  # loại dấu thời gian, tách giờ chụp khỏi giờ sửa hay tạo tệp
    offset: str = ""


def read(path: Path) -> Shot:
    return decode(path.name, path.read_bytes())


def decode(name: str, data: bytes) -> Shot:
    """Dùng cùng dãy byte khi cần truy vết phiên bản của ảnh hoặc video."""
    if data[:2] == b"\xff\xd8":
        return _jpeg(name, data)
    if data[4:8] == b"ftyp" and data[8:12] in HEIC:
        # Khối Exif nằm liền một mạch trong file, nên tìm theo chữ ký là đủ.
        match = re.search(rb"Exif\0\0(?=II\*\0|MM\0\*)", data)
        return _safe_exif(name, data[match.end() :]) if match else Shot(name)
    if data[4:8] in (b"ftyp", b"moov", b"wide", b"mdat"):
        return _video(name, data)
    raise ValueError(f"{name}: chỉ đọc được JPEG, HEIC, MP4 và MOV")


def _jpeg(name: str, data: bytes) -> Shot:
    position = 2
    while position + 4 <= len(data) and data[position] == 0xFF and data[position + 1] != 0xDA:
        marker, size = data[position + 1], struct.unpack(">H", data[position + 2 : position + 4])[0]
        segment = data[position + 4 : position + 2 + size]
        if marker == 0xE1 and segment.startswith(b"Exif\0\0"):
            return _safe_exif(name, segment[6:])
        position += 2 + size
    return Shot(name)


def _safe_exif(name: str, tiff: bytes) -> Shot:
    try:
        return _exif(name, tiff)
    except (struct.error, IndexError, KeyError, ValueError, ZeroDivisionError, TypeError, OverflowError):
        return Shot(name)  # phần thông tin bị hỏng: coi như không có


SIZES = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 7: 1, 9: 4, 10: 8}


def _exif(name: str, tiff: bytes) -> Shot:
    order = {b"II": "<", b"MM": ">"}[tiff[:2]]

    def directory(offset: int) -> dict[int, object]:
        entries = {}
        (count,) = struct.unpack_from(order + "H", tiff, offset)
        for i in range(count):
            tag, kind, n = struct.unpack_from(order + "HHI", tiff, offset + 2 + i * 12)
            size = SIZES.get(kind, 1) * n
            at = offset + 10 + i * 12
            if size > 4:
                (at,) = struct.unpack_from(order + "I", tiff, at)
            raw = tiff[at : at + size]
            if kind == 2:
                entries[tag] = raw.split(b"\0")[0].decode("ascii", "replace")
            elif kind == 5:
                pairs = struct.unpack(f"{order}{2 * n}I", raw)
                entries[tag] = [a / b if b else None for a, b in zip(pairs[::2], pairs[1::2])]  # 0/0 là "không rõ"
            elif kind == 4:
                entries[tag] = struct.unpack(f"{order}{n}I", raw)[0]
            elif kind == 1:
                entries[tag] = raw[0]
        return entries

    main = directory(struct.unpack_from(order + "I", tiff, 4)[0])
    detail = directory(main[0x8769]) if 0x8769 in main else {}
    gps = directory(main[0x8825]) if 0x8825 in main else {}

    def degrees(value_tag: int, reference_tag: int, negative: str) -> float | None:
        if value_tag not in gps or reference_tag not in gps:
            return None
        d, m, s = gps[value_tag]
        if None in (d, m, s) or not (0 <= m < 60 and 0 <= s < 60):
            return None
        if gps[reference_tag] not in (("N", "S") if negative == "S" else ("E", "W")):
            return None
        return (d + m / 60 + s / 3600) * (-1 if gps[reference_tag] == negative else 1)

    original = detail.get(0x9003)
    stamp = original or main.get(0x0132)
    altitude = gps[6][0] * (-1 if gps.get(5) == 1 else 1) if 6 in gps and gps[6][0] is not None else None
    return Shot(
        name,
        degrees(2, 1, "S"),
        degrees(4, 3, "W"),
        altitude,
        datetime.strptime(stamp, "%Y:%m:%d %H:%M:%S") if stamp else None,
        "DateTimeOriginal" if original else "ModifyDate" if stamp else "",
        str(detail.get(0x9011, "")) if original else "",
    )


def _video(name: str, data: bytes) -> Shot:
    start = data.find(b"moov")
    header = data[start:] if start >= 0 else b""
    lat = lon = altitude = taken = None
    for label in (b"\xa9xyz", b"com.apple.quicktime.location.ISO6709"):
        at = header.find(label)
        match = ISO6709.search(header, at) if at >= 0 else None
        if match:
            lat, lon = float(match[1]), float(match[2])
            altitude = float(match[3]) if match[3] else None
            break
    at = header.find(b"mvhd")
    if at >= 0 and at + 12 <= len(header):
        version = header[at + 4]
        if version == 0 or (version == 1 and at + 16 <= len(header)):
            seconds = struct.unpack_from(">Q" if version == 1 else ">I", header, at + 8)[0]
            if seconds > 2082844800:  # mốc 1904; giá trị 0 nghĩa là máy không ghi giờ
                try:
                    utc = datetime(1904, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=seconds)
                    taken = utc.astimezone(VIETNAM).replace(tzinfo=None)
                except OverflowError:
                    pass
    return Shot(name, lat, lon, altitude, taken, "mvhd" if taken else "")
