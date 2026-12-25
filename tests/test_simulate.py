import random

import pytest

from neo_timeline import roads, simulate, weather
from neo_timeline.places import MOUNTAIN, Place

PLACES = [Place(f"p{i}", f"Nơi {i}", 21.0 + i / 10, 105.4, 100 * i, MOUNTAIN, 1) for i in range(1, 9)]


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    day = [weather.Hour(h, 12, 80, 0, 50, 3) for h in range(24)]
    monkeypatch.setattr(weather, "load", lambda d, places, cache: {p.id: day for p in places})
    monkeypatch.setattr(roads, "load", lambda lat, lon, places, cache: {p.id: (30, 0.8) for p in places})
    monkeypatch.setattr(simulate, "STARTS", simulate.STARTS[:1])


def test_same_seed_gives_same_scores_and_every_setup_sees_every_trip(tmp_path):
    first = simulate.run(PLACES, tmp_path, 5, seed=3)
    assert first == simulate.run(PLACES, tmp_path, 5, seed=3)
    assert {len(rows) for rows in first.values()} == {5}
    assert "5 chuyến đi giả lập" in simulate.report(first)


def test_case_does_not_leak_the_answer(tmp_path):
    made = None
    rng = random.Random(1)
    while made is None:
        made = simulate.make_trip(rng, PLACES, tmp_path)
    case, truth = made
    shown = repr((case.clues, case.starts, case.told, case.observations))
    assert truth.id not in shown and truth.name not in shown


def test_score_counts_the_smallest_group_reaching_80_percent():
    a, b, c = PLACES[:3]
    row = simulate._score([(a, 0.5), (b, 0.35), (c, 0.15)], b)
    assert (row["top1"], row["top3"], row["in80"], row["size80"]) == (False, True, True, 2)
