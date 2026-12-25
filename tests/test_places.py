import pytest

from neo_timeline import places
from neo_timeline.places import MOUNTAIN, SEA, TOWN, distance_km, load


def test_every_spot_has_a_known_kind_and_a_position_in_vietnam():
    spots = places._spots()
    assert len({s["id"] for s in spots}) == len(spots) == 48
    for spot in spots:
        assert spot["kind"] in {MOUNTAIN, TOWN, SEA} and None not in spot
        assert 8 < float(spot["lat"]) < 24 and 102 < float(spot["lon"]) < 110
        assert 0 <= int(spot["elevation"]) < 3200


def row(id_, name, lat, lon, code, dem):
    cells = [""] * 19
    cells[0], cells[1], cells[4], cells[5], cells[7], cells[16] = map(str, (id_, name, lat, lon, code, dem))
    return "\t".join(cells)


def test_load_drops_town_next_to_a_spot_and_collects_heights_around(tmp_path):
    rows = [
        row(1, "Ngay cạnh Tam Đảo", 21.457, 105.645, "PPLA2", 900),
        row(2, "Thị trấn xa", 21.0, 107.5, "PPLA2", 50),
        row(3, "Đồi gần thị trấn", 21.01, 107.5, "HLL", 300),
        row(4, "Không có độ cao", 21.0, 107.6, "PPLA2", -9999),
    ]
    path = tmp_path / "vn.txt"
    path.write_text("\n".join(rows), encoding="utf-8")
    found = {p.name: p for p in load(path)}
    assert "Ngay cạnh Tam Đảo" not in found and "Không có độ cao" not in found
    assert found["Thị trấn xa"].nearby == (50, 300)
    assert found["Tam Đảo"].kind == MOUNTAIN


def test_distance_between_hanoi_and_saigon():
    assert distance_km(21.03, 105.85, 10.78, 106.70) == pytest.approx(1143, abs=10)
