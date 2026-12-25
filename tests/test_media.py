import struct
from datetime import datetime

import pytest

from neo_timeline.media import read


def tiff(order="<"):
    """Khối Exif nhỏ nhất có giờ chụp và GPS: 21°27'24" Bắc, 105°38'42" Đông, cao 930 m."""
    p = lambda fmt, *v: struct.pack(order + fmt, *v)
    entry = lambda tag, kind, n, value: p("HHI", tag, kind, n) + value
    main = 8
    detail = main + 2 + 2 * 12 + 4
    gps = detail + 2 + 12 + 4
    blob = gps + 2 + 6 * 12 + 4
    stamp, lat, lon, alt = blob, blob + 20, blob + 44, blob + 68
    return b"".join(
        [
            b"II*\0" if order == "<" else b"MM\0*",
            p("I", main),
            p("H", 2), entry(0x8769, 4, 1, p("I", detail)), entry(0x8825, 4, 1, p("I", gps)), p("I", 0),
            p("H", 1), entry(0x9003, 2, 20, p("I", stamp)), p("I", 0),
            p("H", 6),
            entry(1, 2, 2, b"N\0\0\0"), entry(2, 5, 3, p("I", lat)),
            entry(3, 2, 2, b"E\0\0\0"), entry(4, 5, 3, p("I", lon)),
            entry(5, 1, 1, b"\0\0\0\0"), entry(6, 5, 1, p("I", alt)), p("I", 0),
            b"2026:12:23 14:05:09\0",
            p("6I", 21, 1, 27, 1, 24, 1), p("6I", 105, 1, 38, 1, 42, 1), p("2I", 930, 1),
        ]
    )  # fmt: skip


def jpeg(block):
    app1 = b"Exif\0\0" + block
    return b"\xff\xd8\xff\xe1" + struct.pack(">H", len(app1) + 2) + app1 + b"\xff\xda"


@pytest.mark.parametrize("order", ["<", ">"])
@pytest.mark.parametrize("wrap", [jpeg, lambda b: b"\0\0\0\x18ftypheic" + b"\0" * 40 + b"Exif\0\0" + b])
def test_reads_place_and_time_from_photo(tmp_path, order, wrap):
    path = tmp_path / "anh"
    path.write_bytes(wrap(tiff(order)))
    shot = read(path)
    assert (shot.lat, shot.lon) == pytest.approx((21.4567, 105.645), abs=1e-3)
    assert shot.altitude == 930
    assert shot.taken == datetime(2026, 12, 23, 14, 5, 9)


def test_reads_place_and_local_time_from_video(tmp_path):
    seconds = int((datetime(2026, 12, 23, 7, 0) - datetime(1904, 1, 1)).total_seconds())
    header = b"moov" + b"\0\0\0\x6cmvhd\0\0\0\0" + struct.pack(">I", seconds) + b"\0" * 20
    path = tmp_path / "quay.mp4"
    path.write_bytes(b"\0\0\0\x18ftypmp42" + b"\0" * 12 + header + b"\xa9xyz\0\x12\x15\xc7+21.4567+105.6449+930/")
    shot = read(path)
    assert (shot.lat, shot.lon, shot.altitude) == (21.4567, 105.6449, 930)
    assert shot.taken == datetime(2026, 12, 23, 14, 0)  # 7h giờ quốc tế là 14h ở Việt Nam


@pytest.mark.parametrize("data", [b"\xff\xd8\xff\xda", jpeg(b"II*\0" + b"\xff" * 30), jpeg(b"")])
def test_photo_without_usable_info_gives_nothing_instead_of_failing(tmp_path, data):
    path = tmp_path / "anh.jpg"
    path.write_bytes(data)
    shot = read(path)
    assert (shot.lat, shot.lon, shot.taken) == (None, None, None)


def test_other_files_are_refused(tmp_path):
    path = tmp_path / "ghi-chu.txt"
    path.write_text("không phải ảnh", encoding="utf-8")
    with pytest.raises(ValueError, match="JPEG"):
        read(path)
