from dataclasses import replace

import pytest

from neo_timeline import recheck, roads, trip, weather, weigh
from neo_timeline.places import MOUNTAIN, TOWN, Place

NEAR = Place("gan", "Núi Gần", 21.1, 105.4, 1100, MOUNTAIN, 1)
TOWNS = [Place(f"pho{i}", f"Phố {i}", 21.0, 105.5 + i / 50, 10, TOWN, 0.2) for i in range(6)]
PLACES = [NEAR, *TOWNS]
RAW = {
    "ngay": __import__("datetime").date(2026, 12, 23), "tu": 12, "den": 18,
    "do_cao": {"met": 1100, "cau": "1100 m"},
    "suong_mu": {"cau": "nhiều sương"},
    "xuat_phat": {"cau": "1 tiếng", "gio_di": [1, 1.5], "noi": [{"ten": "Trường", "lat": 21.0, "lon": 105.5}]},
    "ve": {"cau": "vé 260k", "tong": 260000, "xe": 2, "gui_xe": 10000},
    "quan_sat": [{"ten": "cảnh", "cau": "rừng thông", "hop": {"gan": 0.95}, "khac": 0.05}],
}


@pytest.fixture
def checks(monkeypatch, tmp_path):
    clouds = [weather.Hour(h, 10, 70, 0, 98, 3) for h in range(24)]
    monkeypatch.setattr(weather, "load", lambda day, places, cache: {p.id: clouds for p in places})
    monkeypatch.setattr(roads, "load", lambda lat, lon, places, cache: {p.id: (40, 0.9) for p in places})

    def run(**changes):
        case = trip.build_case(RAW | changes, tmp_path)
        case.prices = {"gan": (60_000,)}
        return case, lambda c=case: {
            r.name: r for r in recheck.check(weigh.Scale(trip.solve(c, PLACES, tmp_path), PLACES, tmp_path))
        }

    return run


def test_false_height_is_caught_and_the_true_one_is_suggested(checks):
    _, solve = checks(do_cao={"met": 2500, "cau": "2500 m"})
    row = solve()["độ cao"]
    assert row.verdict == recheck.BAD and row.trust < 0.5
    assert row.guesses[0].value == 1100 and row.guesses[0].chance > 0.8 and "1100 m" in row.maybe


def test_false_total_is_replaced_by_the_nearest_one_that_adds_up(checks):
    _, solve = checks(ve=RAW["ve"] | {"tong": 400000, "cau": "vé 400k"})
    row = solve()["tiền vé"]
    assert row.verdict == recheck.BAD and row.guesses[0].value == 260_000 and "4 người" in row.guesses[0].text


def test_true_statements_are_trusted_and_confirmed_fog_is_not_blamed(checks):
    case, solve = checks()
    rows = solve()
    assert rows["độ cao"].verdict == recheck.GOOD and rows["độ cao"].trust > 0.9
    assert "mây thấp 98%" in rows["sương mù"].maybe
    assert solve(replace(case, fog_seen=True))["sương mù"].verdict == recheck.SEEN


def test_no_guess_when_the_other_clues_are_too_weak():
    assert recheck._gather([(100 * i * 3, f"{i}", 0.1) for i in range(10)], 100) == []


def test_clue_nobody_could_check_is_not_called_true(checks):
    case, solve = checks()
    assert solve(replace(case, prices={}))["tiền vé"].verdict == recheck.OPEN
