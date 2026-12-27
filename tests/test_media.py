import struct
import sys
from datetime import datetime

import pytest

from neo_timeline import cli
from neo_timeline.chronicle import captures, notebook, timeline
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


def clock_photo(offset=None, modified=False):
    stamp = b"2026:12:23 23:59:09\0"
    main = b"II*\0" + struct.pack("<IH", 8, 1)
    if modified:
        return jpeg(main + struct.pack("<HHIII", 0x0132, 2, len(stamp), 26, 0) + stamp)
    detail = main + struct.pack("<HHIIIH", 0x8769, 4, 1, 26, 0, 1 if offset is None else 2)
    start = 44 if offset is None else 56
    detail += struct.pack("<HHII", 0x9003, 2, len(stamp), start)
    zone = b""
    if offset is not None:
        zone = offset.encode("ascii") + b"\0"
        detail += struct.pack("<HHII", 0x9011, 2, len(zone), start + len(stamp))
    return jpeg(detail + b"\0" * 4 + stamp + zone)


def test_zone_and_photo_clock_handling(tmp_path):
    photo = tmp_path / "ngoai-troi.jpg"
    photo.write_bytes(clock_photo())
    row = captures.read([photo])["records"][0]
    assert "23:59:09" in row["quote"] and "low" not in row and "Thiếu múi" in row["note"]
    row = captures.read([photo], "+07:00")["records"][0]
    assert (row["low"], row["high"]) == ("2026-12-23 23:59", "2026-12-24 00:00")
    photo.write_bytes(clock_photo("+04:30"))
    row = captures.read([photo], "+07:00")["records"][0]
    assert "photoOffset" not in row and "+04:30" in row["quote"]
    assert (row["low"], row["high"]) == ("2026-12-24 02:29", "2026-12-24 02:30")
    photo.write_bytes(clock_photo("+04:77"))
    row = captures.read([photo], "+07:00")["records"][0]
    assert "low" not in row and "không hợp lệ" in row["note"]
    photo.write_bytes(clock_photo(modified=True))
    row = captures.read([photo], "+07:00")["records"][0]
    assert row["locator"] == "ModifyDate" and "low" not in row


def test_unusable_and_duplicate_sources(tmp_path):
    a, b = tmp_path / "a.jpg", tmp_path / "b.jpg"
    a.write_bytes(jpeg(b""))
    b.write_bytes(a.read_bytes())
    assert not timeline.build(captures.read([a]))[1][0].rows
    with pytest.raises(ValueError, match="tên nguồn"):
        captures.read([a, a])
    with pytest.raises(ValueError, match="trùng nội dung"):
        captures.read([a, b])
    with pytest.raises(ValueError, match="múi giờ"):
        captures.read([a], "+14:01")
    with pytest.raises(ValueError, match="200"):
        captures.read([a] * 201)


def test_cli_photo_export_recheck_and_no_overwrite(tmp_path, monkeypatch, capsys):
    photo = tmp_path / "mau.jpg"
    target = tmp_path / "phieu.json"
    photo.write_bytes(jpeg(tiff()))
    monkeypatch.setattr(sys, "argv", ["neo", "timeline", "--media", str(photo), "--mui-gio-anh=+07:00",
                                      "--xuat-phieu", str(target)])
    cli.main()
    assert "14:05 – 2026-12-23 14:06" in capsys.readouterr().out
    data = notebook.read(target)
    row = data["records"][0]
    assert "radius" not in row and "routeRole" not in row and row["source"] == photo.name
    assert str(tmp_path) not in target.read_text(encoding="utf-8")
    initial = target.read_bytes()
    with pytest.raises(SystemExit):
        cli.main()
    assert target.read_bytes() == initial
    monkeypatch.setattr(sys, "argv", ["neo", "timeline", str(target), "--doi-chieu", photo.name, str(photo)])
    cli.main()
    assert "Khớp 1" in capsys.readouterr().out
    photo.write_bytes(photo.read_bytes() + b"changed")
    cli.main()
    text = capsys.readouterr().out
    assert "Không khớp 1" in text and "Chưa có mốc" in text


@pytest.mark.parametrize("key,value", [("lat", 0), ("lon", None), ("quote", "thay thế"), ("locator", "L1"),
                                       ("photoOffset", "-03:00"), ("verification", "đã đọc"),
                                       ("low", "2026-12-23 14:04"), ("high", "2026-12-23 14:07")])
def test_rechecking_changed_media_excludes_dependent_branch(tmp_path, key, value):
    file = tmp_path / "thu.heic"
    file.write_bytes(b"\0\0\0\x18ftypheic" + b"Exif\0\0" + tiff(">"))
    data = captures.read([file], "+07:00")
    data["records"].append({"id": "S", "scenario": "Có mặt tại A", "basis": "M1"})
    before = timeline.report(data, documents=[(file.name, file)])
    assert "PHƯƠNG ÁN · Có mặt tại A" in before
    data["records"][0][key] = value
    after = timeline.report(data, documents=[(file.name, file)])
    assert "PHƯƠNG ÁN · Có mặt tại A" not in after and "Không khớp 1" in after


@pytest.mark.parametrize("version", [0, 1])
def test_video_container_clock_and_invalid_headers(tmp_path, version):
    path = tmp_path / "phim.mov"
    prefix = b"\0\0\0\x18ftypmp42" + b"\0" * 12 + b"moov" + b"\0\0\0\x6cmvhd" + bytes([version, 0, 0, 0])
    seconds = int((datetime(2026, 12, 23, 7, 0) - datetime(1904, 1, 1)).total_seconds())
    path.write_bytes(prefix + struct.pack(">Q" if version else ">I", seconds))
    row = captures.read([path], "-05:00")["records"][0]
    assert row["locator"] == "mvhd" and "giờ quay" in row["note"]
    assert row["low"] == row["high"] == "2026-12-23 14:00"
    path.write_bytes(prefix + b"\xff\xff")
    assert not read(path).taken
    if version:
        path.write_bytes(prefix + b"\xff" * 8)
        assert not read(path).taken
