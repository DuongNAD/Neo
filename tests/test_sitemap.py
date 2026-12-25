import json
import urllib.error

import pytest
from test_investigate import MAP

from neo_timeline import sitemap
from neo_timeline.places import MOUNTAIN, Place

HILL = Place("gan", "Núi Gần", 21.1, 105.4, 1000, MOUNTAIN, 1)


def ground(lat, lon):
    return 1000 if abs(lat - 21.1) < 0.001 else 1090


@pytest.fixture
def layout():
    return sitemap.build(HILL, MAP, ground)


def test_parking_is_the_hub_and_climbs_are_sorted_by_distance(layout):
    assert layout.hub.kind == sitemap.PARKING and layout.hub.high == 1000
    assert [w.spot.name for w in layout.climbs] == ["Đền Trên", "Đền Xa"] and [w.spot.name for w in layout.food] == ["Quán Ngon"]
    near, far = layout.climbs
    assert near.metres == pytest.approx(334, abs=3) and near.steps == pytest.approx(near.metres) and near.measured
    assert near.climb(layout.hub) == (90, 100) and far.climb(layout.hub) == (90, 200)
    assert near.minutes(layout.hub)[0] < far.minutes(layout.hub)[0] and near.minutes(layout.hub, True)[1] < near.minutes(layout.hub)[1]


def test_what_the_map_implies_is_put_into_words(layout):
    text = "\n".join(sitemap.worked_out(layout, 1000, [(1.0, 1), (5.0, 3)]))
    assert "(bắc và nam) của bãi xe" in text and "phải xuống lại bãi xe" in text
    assert "chỉ leo Đền Trên rồi ăn uống" in text and "phần giờ dư phải có việc khác" in text
    assert "khoảng 75% số diễn biến" in text and "có thể là độ cao ở bãi xe" in text
    assert "độ cao" not in "\n".join(sitemap.worked_out(layout, 1200, []))
    assert "Quán Ngon [chỗ ăn]" in sitemap.seen_on_map(layout)[0]


def test_spot_without_a_path_is_only_estimated():
    lost = {"khu": [*MAP["khu"], {"ten": "Am Hoang", "loai": "di tích", "lat": 21.11, "lon": 105.41, "cao": None}], "duong": MAP["duong"]}
    walk = next(w for w in sitemap.build(HILL, lost, ground).walks if w.spot.name == "Am Hoang")
    assert not walk.measured and walk.metres > 1500


def test_temple_next_to_a_peak_is_one_spot_and_empty_map_gives_nothing():
    peak = {"ten": "Đỉnh Trên", "loai": sitemap.PEAK, "lat": 21.1031, "lon": 105.4, "cao": 1150}
    spots = sitemap.build(HILL, MAP | {"khu": [*MAP["khu"], peak]}, ground).spots
    assert [sitemap.title(s) for s in spots if "Trên" in s.name] == ["Đền Trên (Đỉnh Trên)"]
    assert next(s for s in spots if s.name == "Đền Trên").high == 1150
    assert sitemap.build(HILL, None, ground) is None and sitemap.build(HILL, {"khu": [], "duong": []}, ground) is None


def test_drawing_shows_every_spot_and_scene_number(layout):
    picture = sitemap.draw(layout, {"bãi xe": [1, 3], "Đền Xa": [2]}, "Núi <Gần>")
    assert all(name in picture for name in ("bãi xe", "Đền Trên", "Đền Xa", "Núi &lt;Gần&gt;", "OpenStreetMap", ">3</text>"))


def test_map_is_trimmed_cached_and_a_busy_server_is_not_fatal(tmp_path, monkeypatch):
    raw = {"elements": [
        {"type": "way", "center": {"lat": 1.0, "lon": 2.0}, "tags": {"amenity": "parking"}},
        {"type": "node", "lat": 1.0, "lon": 2.0, "tags": {"amenity": "bank", "name": "Ngân hàng"}},
        {"type": "node", "lat": 1.0, "lon": 2.0, "tags": {"natural": "peak", "name": "Đỉnh", "ele": "1226"}},
        {"type": "way", "geometry": [{"lat": 1.0, "lon": 2.0}], "tags": {"highway": "steps"}},
    ]}
    calls = []

    class Reply:
        def __enter__(self): return self
        def __exit__(self, *_): return None
        def read(self, *_): return json.dumps(raw).encode()

    def answer(request, timeout):
        calls.append(request.full_url)
        if len(calls) < 3:
            raise urllib.error.URLError("quá tải")
        return Reply()

    monkeypatch.setattr(sitemap.urllib.request, "urlopen", answer)
    monkeypatch.setattr(sitemap.time, "sleep", lambda _: None)
    found = sitemap.fetch(HILL, tmp_path)
    assert [(k["loai"], k["cao"]) for k in found["khu"]] == [("bãi xe", None), ("đỉnh núi", 1226)] and found["duong"][0]["loai"] == "steps"
    assert sitemap.fetch(HILL, tmp_path) == found and len(calls) == 3
    monkeypatch.setattr(sitemap, "TRIES", [(sitemap.MAIN, 0)])
    calls.clear()
    assert sitemap.fetch(HILL, tmp_path / "moi") is None


def test_crowded_town_keeps_only_places_the_teller_named_and_sights(monkeypatch):
    shops = [{"ten": f"Quán {n}", "loai": sitemap.FOOD, "lat": HILL.lat + n / 1e5, "lon": HILL.lon, "cao": None} for n in range(sitemap.CROWDED)]
    named = [{"ten": t, "loai": sitemap.FOOD, "lat": HILL.lat + 0.004, "lon": HILL.lon, "cao": None} for t in ("Nhà hàng Lục Thủy", "Vincom Center Bà Triệu", "Phở Bà Triệu")]
    layout = sitemap.build(HILL, MAP | {"khu": [*MAP["khu"], *shops, *named]}, ground, ["Cà phê Lục Thuỷ, Lê Thái Tổ", "Vincom Bà Triệu"])
    assert {w.spot.name for w in layout.food} == {"Nhà hàng Lục Thủy", "Vincom Center Bà Triệu"}
    assert layout.told == ["Nhà hàng Lục Thủy", "Vincom Center Bà Triệu"]
    picture = sitemap.draw(layout, {"Nhà hàng Lục Thủy": [2], "Vincom Center Bà Triệu": [3]}, "Phố")
    assert "Vincom Center Bà Triệu" in picture and "Đền Xa" not in picture  # chỗ câu chuyện không nhắc thì không vẽ


def test_labels_of_places_next_to_each_other_do_not_overlap():
    taken, boxes = [(90, 90, 110, 110), (95, 95, 115, 115)], []
    for x, y in [(100, 100), (105, 105)]:
        low, right = sitemap._free_place(x, y, 80, 38, taken, (0, 0, 400, 400))
        left = x + 16 if right else x - 96
        boxes.append((left, low - 8, left + 80, low + 30))
        taken.append(boxes[-1])
    (a, b, c, d), (e, f, g, h) = boxes
    assert c <= e or g <= a or d <= f or h <= b


def test_a_spot_at_sea_level_has_a_height_of_zero_not_a_missing_one():
    beach = {"khu": [k | {"cao": None} for k in MAP["khu"]], "duong": MAP["duong"]}
    layout = sitemap.build(HILL, beach, lambda lat, lon: 0)
    assert layout.hub.low == layout.hub.high == 0
    assert sitemap.build(HILL, beach, lambda lat, lon: None) is not None  # không tra được độ cao thì vẫn vẽ được
