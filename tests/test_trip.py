from datetime import date, datetime

import pytest

from neo_timeline import factors, media, roads, trip, weather
from neo_timeline.core import Contradiction
from neo_timeline.places import Place, elevation_fit
from neo_timeline.trip import read_case, report, solve

MOUNTAIN = "núi, khu du lịch"
NEAR = Place("gan", "Núi Gần", 21.1, 105.4, 1000, MOUNTAIN, 1)
TWIN = Place("doi", "Núi Đôi", 21.2, 105.4, 1000, MOUNTAIN, 1)
LOW = Place("thap", "Phố Thấp", 21.0, 105.6, 10, "thị trấn, thành phố", 1)
FAR = Place("xa", "Núi Xa", 21.8, 106.9, 1000, MOUNTAIN, 1)
ROUTES = {"gan": (40, 1.0), "doi": (45, 1.0), "thap": (20, 0.5), "xa": (220, 3.3)}

CASE = """
ngay = 2026-12-23
tu = 12
den = 18
loi_ke = ["đi cùng bạn"]
[do_cao]
met = 1000
cau = "1000 m"
[suong_mu]
cau = "nhiều sương mù"
[xuat_phat]
cau = "từ trường, 1 đến 1 tiếng rưỡi"
gio_di = [1, 1.5]
noi = [{ ten = "Trường", lat = 21.0, lon = 105.5 }]
"""


def day_of(humidity):
    return [weather.Hour(h, 12, humidity, 0, 100, 3) for h in range(24)]


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    """Không test nào được gọi ra mạng."""
    humid = {"gan": 99, "doi": 70, "thap": 70, "xa": 99}
    monkeypatch.setattr(weather, "load", lambda day, places, cache: {p.id: day_of(humid[p.id]) for p in places})
    monkeypatch.setattr(roads, "load", lambda lat, lon, places, cache: {p.id: ROUTES[p.id] for p in places})


def write(tmp_path, text=CASE):
    path = tmp_path / "vu.toml"
    path.write_text(text, encoding="utf-8")
    return read_case(path)


def test_finds_the_place_that_fits_every_clue(tmp_path):
    answer = solve(write(tmp_path), [NEAR, TWIN, LOW, FAR], tmp_path)
    assert answer.places[0][0] == NEAR


def test_place_too_far_to_return_in_time_is_excluded_even_if_everything_else_fits(tmp_path):
    answer = solve(write(tmp_path), [NEAR, FAR], tmp_path)
    assert FAR not in dict(answer.places)


def test_nowhere_reachable_is_reported_as_contradiction(tmp_path):
    with pytest.raises(Contradiction):
        solve(write(tmp_path), [FAR], tmp_path)


def test_observation_from_photo_shifts_the_answer(tmp_path):
    seen = '[[quan_sat]]\nten = "ảnh"\ncau = "đền trên núi"\nhop = { doi = 0.9 }\nkhac = 0.001\n'
    before = dict(solve(write(tmp_path), [NEAR, TWIN], tmp_path).places)[TWIN]
    after = dict(solve(write(tmp_path, CASE + seen), [NEAR, TWIN], tmp_path).places)[TWIN]
    assert after > before


def test_observation_can_point_to_a_kind_of_place(tmp_path):
    shop = '[[quan_sat]]\nten = "quán"\ncau = "mì ly 25k"\nhop_loai = { "núi, khu du lịch" = 0.9 }\nkhac = 0.2\n'
    town = Place("thap", "Phố Cao", 21.0, 105.6, 1000, "thị trấn, thành phố", 1)
    before = dict(solve(write(tmp_path), [NEAR, TWIN, town], tmp_path).places)
    after = dict(solve(write(tmp_path, CASE + shop), [NEAR, TWIN, town], tmp_path).places)
    assert after[town] < before[town]
    assert after[NEAR] / after[TWIN] == pytest.approx(before[NEAR] / before[TWIN])


def test_unknown_start_is_kept_open_and_becomes_a_question(tmp_path):
    two = CASE.replace('lon = 105.5 }]', 'lon = 105.5 }, { ten = "Nhà", lat = 21.0, lon = 105.6 }]')
    answer = solve(write(tmp_path, two), [NEAR, TWIN], tmp_path)
    assert sum(p for _, p in answer.places) == pytest.approx(1)
    assert dict(answer.questions)["Bạn xuất phát từ đâu?"] == pytest.approx(1)


def test_report_keeps_several_cases_and_flags_a_clue_nothing_fits(tmp_path):
    text = report(solve(write(tmp_path), [TWIN, LOW], tmp_path))
    assert "TRƯỜNG HỢP 1: Núi Đôi" in text
    assert "CẢNH BÁO: không trường hợp nào ở trên khớp với sương mù" in text
    assert "[lời kể] đi cùng bạn" in text


def test_scenarios_are_compared_side_by_side(tmp_path):
    case = write(tmp_path, CASE + '[truong_hop]\n"nhanh" = { toc_do = "nhanh" }\n"xa hơn" = { gio_di = [1.5, 2] }\n')
    text = trip.compare_scenarios(case, [NEAR, TWIN, LOW], tmp_path)
    assert "nơi | nhanh | xa hơn" in text


@pytest.mark.parametrize("change", ["mau_ao = 1\n" + CASE, CASE.replace("den = 18", "den = 9")])
def test_rejects_bad_case(tmp_path, change):
    with pytest.raises(ValueError):
        write(tmp_path, change)


def test_mountain_accepts_any_height_between_foot_and_top_but_town_does_not():
    around = (100, 200, 1200)
    mountain = Place("a", "", 0, 0, 1200, MOUNTAIN, 1, around)
    town = Place("b", "", 0, 0, 1200, "thị trấn, thành phố", 1, around)
    assert elevation_fit(mountain, 700) == pytest.approx(0.3, abs=1e-3)
    assert elevation_fit(town, 700) < 0.01


def test_future_day_is_refused():
    with pytest.raises(ValueError, match="chưa tới"):
        real_load(date(2030, 1, 1), [NEAR], None, today=date(2026, 12, 24))


real_load = weather.load


def test_missing_weather_hour_outside_the_trip_does_not_remove_the_place(tmp_path, monkeypatch):
    broken = [None, *day_of(99)[1:]]
    monkeypatch.setattr(weather, "load", lambda day, places, cache: {p.id: broken for p in places})
    assert solve(write(tmp_path), [NEAR, TWIN], tmp_path).places[0][0] == NEAR
    monkeypatch.setattr(weather, "load", lambda day, places, cache: {p.id: broken if p == TWIN else [None] * 24 for p in places})
    answer = solve(write(tmp_path), [NEAR, TWIN], tmp_path)
    assert answer.dropped == [NEAR] and "Bỏ vì thiếu số liệu thời tiết: Núi Gần" in report(answer)


def test_optional_weather_failure_does_not_stop_the_answer(tmp_path, monkeypatch):
    def offline_now(day, places, cache):
        raise OSError("mất mạng")

    monkeypatch.setattr(weather, "load", offline_now)
    no_weather = CASE.replace('[suong_mu]\ncau = "nhiều sương mù"\n', "")
    assert solve(write(tmp_path, no_weather), [NEAR, TWIN], tmp_path).places
    with pytest.raises(OSError):
        solve(write(tmp_path), [NEAR, TWIN], tmp_path)


@pytest.mark.parametrize(
    "bad",
    [
        '[[quan_sat]]\nten = "ảnh"\ncau = "x"\nkhac = 0.2\nhop_loai = { "núi" = 0.9 }\n',
        '[[quan_sat]]\nten = "ảnh"\ncau = "x"\n',
        '[ve]\ncau = "vé"\ntong = 260000\ngui_xe = 20000\n',
    ],
)
def test_wrong_names_inside_a_section_are_refused_not_ignored(tmp_path, bad):
    with pytest.raises(ValueError):
        write(tmp_path, CASE + bad)


def test_place_id_that_does_not_exist_is_refused(tmp_path):
    seen = '[[quan_sat]]\nten = "ảnh"\ncau = "x"\nkhac = 0.2\nhop = { "khong-co" = 0.9 }\n'
    with pytest.raises(ValueError, match="khong-co"):
        solve(write(tmp_path, CASE + seen), [NEAR, TWIN], tmp_path)


def test_unknown_price_is_reported_as_unknown_not_as_mismatch(tmp_path):
    text = report(solve(write(tmp_path, CASE + '[ve]\ncau = "vé 60k"\ntong = 60000\n'), [NEAR, TWIN], tmp_path))
    assert "chưa biết: tiền vé" in text and "khớp với tiền vé" not in text


def test_only_photos_from_that_day_and_away_from_home_place_the_trip(tmp_path):
    def shot(name, lat, day):
        return media.Shot(name, lat, 105.4, None, datetime(2026, 12, day, 14))

    case = write(tmp_path)
    case.shots = [shot("cũ", TWIN.lat, 1), shot("ở nhà", 21.0, 23), shot("trên núi", NEAR.lat, 23)]
    case.starts = [trip.Start("Trường", 21.0, 105.4)]
    assert [s.path for s in trip._shots_there(case)] == ["trên núi"]


def test_second_height_is_weighed_next_to_the_first(tmp_path):
    case = write(tmp_path)
    case.more = [("do_cao", {"met": 10, "cau": "thực ra 10 m"})]
    names = [c.name for c in trip.clues(case, {})]
    assert "độ cao" in names and "độ cao, lời khác (2)" in names


def test_told_hours_are_read_within_the_trip():
    assert trip.told_hour("12h đến vincom thay đồ", 10, 20) == (12, True)
    assert trip.told_hour("khoảng 1h ra hồ chụp ảnh", 10, 20) == (13, False)
    assert trip.told_hour("từ 2h đến 4h ở hồ", 10, 20) == (14, False)
    assert trip.told_hour("3h sáng mới ngủ", 10, 13) is None and trip.told_hour("đến hồ chụp ảnh", 10, 20) is None


def test_a_told_hour_bounds_arrival_and_leaving_unless_it_cannot_fit():
    from types import SimpleNamespace as Bag

    days = [factors.Day(10, a, b, 20, "", 1.0) for a in (10.5, 11.5, 12, 13.5) for b in (13, 17, 18.5)]
    case, place = Bag(seen_at={"ho": [(12.0, True), (14.0, False)]}), Bag(id="ho")
    kept = trip.heard(case, place, days)
    assert factors.interval(kept, lambda d: d.arrive) == (11.5, 12) and factors.interval(kept, lambda d: d.leave)[0] == 17
    assert trip.heard(Bag(seen_at={}), place, days) is days and trip.heard(Bag(seen_at={"ho": [(19.9, True)]}), place, days) is days


def test_parts_of_the_day_stand_in_for_missing_hours():
    assert trip.told_parts("Sáng thuê một chiếc xe rồi đi, chiều về lại khách sạn") == {"tu": "sáng", "den": "chiều"}
    assert trip.told_parts("sáng sớm xe đón ở khách sạn, tối mới về") == {"tu": "sáng sớm", "den": "tối"}
    assert trip.told_parts("trưa ăn cơm chiên cạnh biển") == trip.told_parts("lúc về trời lạnh") == {}
    days = [factors.live_through(1, 8, 17, None, trip.PACES, vague=v) for v in ((False, False), (True, True))]
    narrow, wide = (factors.interval(d, lambda x: x.depart) for d in days)
    assert wide[1] - wide[0] > 2 * (narrow[1] - narrow[0])


def test_a_bicycle_takes_longer_and_reaches_less(tmp_path):
    case = write(tmp_path)
    places = [NEAR, LOW]
    by_car = {o.place.id: o for o in trip.prior(case, places, tmp_path)}
    case.ride = "xe đạp"
    by_bike = {o.place.id: o for o in trip.prior(case, places, tmp_path)}
    for name, option in by_bike.items():
        assert option.hours == pytest.approx(option.km / 20) and option.hours > by_car[name].hours
        assert option.slow == pytest.approx(option.hours / by_car[name].hours)


def test_leaving_a_city_makes_its_own_streets_an_unlikely_destination(tmp_path):
    case, city = write(tmp_path), Place("tt", "Thị Trấn Trường", 21.0, 105.5, 10, "thị trấn, thành phố", 1)
    ROUTES["tt"] = (1, 0.1)
    try:
        def share(start):
            case.starts = [trip.Start(start, 21.0, 105.5)]
            weights = {o.place.id: w for o, w in trip.prior(case, [NEAR, city], tmp_path).items()}
            return weights["tt"], weights["gan"]

        address, town = share("Trường"), share("Thị trấn Trường")
        assert town[0] == pytest.approx(address[0] * trip.IN_CITY) and town[1] == address[1]
    finally:
        del ROUTES["tt"]


def test_places_close_together_are_added_up_as_one_area():
    def spot(name, lat):
        return Place(name, name, lat, 105.0, 10, MOUNTAIN, 1)

    ranked = [(spot("lẻ", 20.0), 0.3), (spot("a", 21.0), 0.25), (spot("b", 21.05), 0.25), (spot("c", 21.2), 0.2)]
    found = trip.areas(trip.Answer(None, None, ranked, []))
    assert [([p.name for p in near], round(x, 2)) for near, x in found] == [(["a", "b"], 0.5), (["lẻ"], 0.3), (["c"], 0.2)]


def test_a_bus_is_slower_than_a_car_but_faster_than_a_bicycle():
    from types import SimpleNamespace

    from neo_timeline import trip

    lines = [trip.pace_line(SimpleNamespace(ride=ride)) for ride in ("xe buýt", "xe đạp", "ô tô", "")]
    assert lines == [", đi bằng xe buýt nên chừng 28–45 km/h", ", đi bằng xe đạp nên chừng 12–20 km/h", ", đi bằng ô tô", ""]


@pytest.mark.parametrize(
    ("told", "begin", "end", "guessed"),
    [
        ({"tu": 9}, 9, 18, {"den"}), ({"tu": 17}, 17, 21, {"den"}), ({"den": 17}, 8, 17, {"tu"}), ({"den": 10}, 6, 10, {"tu"}),
        ({"quay_ve": 15.5}, 8, None, {"tu"}), ({}, 8, 18, {"tu", "den"}), ({"tu": 9, "den": 12}, 9, 12, set()),
    ],
)
def test_hours_nobody_told_are_filled_in_and_marked(told, begin, end, guessed):
    raw = {"ngay": date(2016, 5, 1), **told}
    filled = trip.fill_hours(raw)
    assert (filled["tu"], filled.get("den")) == (begin, end) and set(filled.get("buoi", {})) == guessed
    assert set(raw) == {"ngay", *told} and trip.timed(filled)


def test_an_untold_return_time_does_not_rule_out_a_far_place_but_a_told_one_does():
    from neo_timeline.factors import UNTOLD_ERROR, live_through, plausibility

    paces = {0.8: 0.25, 1.0: 0.5, 1.25: 0.25}
    told, untold = (plausibility(live_through(5, 9, 18, None, paces, vague=(0, error))) for error in (0, UNTOLD_ERROR))
    near = plausibility(live_through(1, 9, 18, None, paces, vague=(0, UNTOLD_ERROR)))
    assert told < 0.25 < untold < near


@pytest.mark.parametrize(
    ("text", "told"),
    [
        ("chạy 2h mới tới Tam Đảo", None), ("đi xe máy khoảng 2h30 thì tới nơi", None), ("leo mất 3h", None), ("ngồi 2h liền", None),
        ("khoảng 2h tới Tam Đảo", (14, True)), ("đến 2h mới tới Tam Đảo", (14, True)), ("đi 11h trưa", (11, False)),
        ("chạy 2h, 12h30 tới Tam Đảo", (12.5, True)), ("đi lúc 1h", (13, False)),
    ],
)
def test_how_long_the_ride_took_is_not_read_as_a_time_of_day(text, told):
    assert trip.told_hour(text, 10, 20) == told
