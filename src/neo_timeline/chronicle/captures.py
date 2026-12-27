"""Tạo mốc theo siêu dữ liệu và đối chiếu lại với chính tệp đã đọc."""

import hashlib
import re
from datetime import timedelta, timezone

from .. import media
from . import axis


def _zone(offset):
    if not re.fullmatch(r"[+-](?:(?:0[0-9]|1[0-3]):[0-5][0-9]|14:00)", offset):
        raise ValueError("múi giờ ảnh cần dạng +07:00 hoặc -05:00, tối đa 14 giờ")
    delta = timedelta(hours=int(offset[1:3]), minutes=int(offset[4:]))
    return timezone(-delta if offset.startswith("-") else delta)


def _time(shot, fallback):
    if not shot.taken:
        return None, "Thiếu giờ gốc đọc được."
    if shot.clock == "mvhd":
        return shot.taken, "Giả định mvhd dùng UTC. Giờ tạo tệp có thể khác giờ quay."
    if shot.clock != "DateTimeOriginal":
        return None, "Chỉ có giờ sửa ảnh. Chưa biết giờ chụp."
    if not (shot.offset or fallback):
        return None, "Thiếu múi giờ ảnh. Giữ giờ máy ghi trong trích dẫn."
    try:
        zone = _zone(shot.offset or fallback)
    except ValueError:
        return None, "OffsetTimeOriginal không hợp lệ. Chưa quy đổi giờ chụp."
    local = shot.taken.replace(tzinfo=zone).astimezone(media.VIETNAM)
    basis = "Theo OffsetTimeOriginal " + shot.offset if shot.offset else "Giả định múi giờ ảnh " + fallback
    return local.replace(tzinfo=None), basis + "."


def _entry(name, raw, code, fallback):
    shot = media.decode(name, raw)
    row = {"id": code, "source": name, "format": "media", "locator": shot.clock or "GPS",
           "title": {"mvhd": "Giờ tạo tệp video", "DateTimeOriginal": "Giờ chụp theo EXIF"}.get(
               shot.clock, "Tệp chưa rõ giờ chụp hoặc quay")}
    parts = []
    if shot.taken:
        suffix = " +07:00" if shot.clock == "mvhd" else (" " + shot.offset if shot.offset else "")
        parts.append(f"{shot.clock} {shot.taken.isoformat(' ')}{suffix}")
    if (shot.lat is not None and shot.lon is not None
            and abs(shot.lat) <= 90 and abs(shot.lon) <= 180):
        row.update(lat=shot.lat, lon=shot.lon)
        parts.append(f"GPS {shot.lat}, {shot.lon}")
    if not parts:
        row["locator"] = ""
    row["quote"] = " · ".join(parts)
    row["verification"] = "SHA-256 " + hashlib.sha256(raw).hexdigest()
    if fallback and shot.clock == "DateTimeOriginal" and not shot.offset:
        row["photoOffset"] = fallback
    try:
        stamp, row["note"] = _time(shot, fallback)
        if stamp:
            low = stamp.replace(second=0, microsecond=0)
            high = low if stamp == low else low + timedelta(minutes=1)
            row.update(low=low.isoformat(" ", "minutes"), high=high.isoformat(" ", "minutes"))
    except OverflowError:
        row["note"] = "Giờ nằm ngoài lịch hỗ trợ sau khi quy đổi."
    return row


def read(paths, fallback=""):
    if not 1 <= len(paths) <= 200:
        raise ValueError("cần từ 1 đến 200 tệp ảnh hoặc video")
    if fallback:
        _zone(fallback)
    records, names, fingerprints = [], set(), set()
    for path in paths:
        name = path.name.strip()
        if not name or name in names:
            raise ValueError(f"tên nguồn trống hoặc bị lặp {name!r}")
        names.add(name)
        row = _entry(name, path.read_bytes(), f"M{len(records) + 1}", fallback)
        if row["verification"] in fingerprints:
            raise ValueError(f"{name} trùng nội dung với một tệp đã nhập")
        fingerprints.add(row["verification"])
        records.append(row)
    return {"version": 1, "unit": "minute", "title": "Dòng thời gian theo ảnh và video",
            "notes": "Giờ quy về UTC+07:00, bao ngoài đến phút. Chưa xác minh đồng hồ, người hay vật trong ảnh. "
                     "Tệp không có giờ và GPS đọc được sẽ ở dạng nháp.",
            "records": records, "links": []}


def matches(row, raw):
    """Đối chiếu phần trích từ tệp. Vai trò, bán kính và thời gian dừng do người dùng giả định."""
    try:
        fallback = row.get("photoOffset", "")
        if fallback:
            _zone(fallback)
        expected = _entry(row["source"], raw, row["id"], fallback)
        for key in ("verification", "quote", "locator", "photoOffset"):
            if (row.get(key) or "") != (expected.get(key) or ""):
                return False
        for key in ("low", "high"):
            if row.get(key) != axis.moment(expected.get(key), "minute", key):
                return False
        for key in ("lat", "lon"):
            value = row.get(key)
            if (None if value in ("", None) else float(value)) != expected.get(key):
                return False
        return bool(expected["quote"])
    except (ValueError, OverflowError):
        return False
