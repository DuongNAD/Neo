import pytest

from neo_timeline import roads, stress, trip, weather, weigh
from neo_timeline.core import Clue, doubt, infer
from neo_timeline.places import MOUNTAIN, TOWN, Place

NEAR = Place("gan", "Núi Gần", 21.1, 105.4, 1000, MOUNTAIN, 1)
TWIN = Place("doi", "Núi Đôi", 21.2, 105.4, 1000, MOUNTAIN, 1)
TOWNS = [Place(f"pho{i}", f"Phố {i}", 21.0, 105.5 + i / 50, 10, TOWN, 1) for i in range(8)]
PLACES = [NEAR, TWIN, *TOWNS]
RAW = {
    "ngay": __import__("datetime").date(2026, 12, 23), "tu": 12, "den": 18,
    "do_cao": {"met": 1000, "cau": "1000 m"},
    "lanh": {"cau": "lạnh"},
    "xuat_phat": {"cau": "1 tiếng", "gio_di": [1, 1.5], "noi": [{"ten": "Trường", "lat": 21.0, "lon": 105.5}]},
    "ve": {"cau": "vé 260k", "tong": 260000, "xe": 2, "gui_xe": 10000},
}


@pytest.fixture
def scale(monkeypatch, tmp_path):
    cold = [weather.Hour(h, 10, 70, 0, 50, 3) for h in range(24)]
    monkeypatch.setattr(weather, "load", lambda day, places, cache: {p.id: cold for p in places})
    monkeypatch.setattr(roads, "load", lambda lat, lon, places, cache: {p.id: (40, 0.9) for p in places})
    case = trip.build_case(RAW, tmp_path)
    case.prices = {"gan": (60_000,), "doi": (50_000,)}
    return weigh.Scale(trip.solve(case, PLACES, tmp_path), PLACES, tmp_path)


def test_useful_clue_outweighs_one_that_fits_everywhere(scale):
    rows = {w.name: w for w in weigh.weigh(scale)}
    assert rows["tiền vé"].lost > 0.2 > abs(rows["lạnh"].lost)
    assert rows["tiền vé"].without in (NEAR, TWIN)


def test_smallest_set_leaves_out_clues_that_do_not_help(scale):
    chosen, chance = weigh.fewest(scale)
    assert chance >= weigh.ENOUGH and "lạnh" not in chosen and "tiền vé" in chosen


def test_walk_narrows_down_as_clues_arrive(scale):
    left = [step.left for step in weigh.walk(scale, ["độ cao", "tiền vé"])]
    assert left[1] < left[0] < len(PLACES)


def test_clue_that_contradicts_the_others_is_doubted():
    clues = [Clue(f"đúng {i}", "", {"a": 0.9, "b": 0.05}.get) for i in range(3)]
    clues.append(Clue("sai", "", {"a": 0.01, "b": 0.9}.get))
    result = infer({"a": 1, "b": 1}, clues)
    assert result.ranking[0][0] == "a"
    assert doubt(result, "sai") > weigh.SUSPICIOUS > doubt(result, "đúng 0")


def test_planted_lies_never_touch_the_real_case(scale, tmp_path):
    case = scale.answer.case
    trials = stress.run(case, NEAR, PLACES, tmp_path)
    assert len(trials) == 11 and case.more == [] and case.clues["do_cao"]["met"] == 1000
    assert not any(t.fooled for t in trials if t.mode == "thêm")
