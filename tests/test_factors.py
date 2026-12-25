from datetime import date

import pytest

from neo_timeline.factors import Conditions, interval, live_through, plausibility, recall_spread, share, sunset

PACES = {1.0: 0.25, 1.3: 0.5, 1.6: 0.25}


def test_round_numbers_are_trusted_less():
    assert recall_spread(1000) > recall_spread(900) > recall_spread(953)


def test_sunset_near_hanoi():
    assert sunset(date(2026, 12, 23), 21.0, 105.5) == pytest.approx(17 + 20 / 60, abs=0.15)
    assert sunset(date(2026, 6, 21), 21.0, 105.5) == pytest.approx(18 + 41 / 60, abs=0.15)


def test_every_day_fits_the_window_and_leaves_time_to_stay():
    for day in live_through(1, 12, 18, (1, 1.5), PACES):
        assert day.depart < day.arrive < day.leave < day.home
        assert day.leave - day.arrive >= 0.5


def test_place_too_far_has_no_possible_day():
    assert live_through(4, 12, 18, None, PACES) == []


def test_told_travel_time_separates_near_from_far():
    def score(hours):
        return plausibility(live_through(hours, 12, 18, (1, 1.5), PACES))

    assert score(1) > 0.6 > score(2) and score(1) > 3 * score(0.2)


def test_fog_slows_the_road_and_moves_arrival_later():
    clear, foggy = live_through(1, 12, 18, None, PACES), live_through(1, 12, 18, None, PACES, Conditions(fog=1))
    assert interval(foggy, lambda d: d.arrive)[1] > interval(clear, lambda d: d.arrive)[1]


def test_people_avoid_leaving_a_mountain_after_dark():
    def late(conditions):
        return share(live_through(0.5, 12, 19, None, PACES, conditions), lambda d: d.leave > 17.6)

    assert late(Conditions(dark=17.3, mountain=True)) < late(Conditions(dark=17.3, mountain=False))


def test_mishaps_stay_unlikely_without_evidence():
    assert 0.03 < share(live_through(1, 12, 18, (1, 1.5), PACES), lambda d: d.mishap) < 0.2


def test_a_group_waits_for_each_other_so_it_arrives_later():
    alone, group = (live_through(1, 12, 18, None, PACES, Conditions(people=n)) for n in (1, 4))
    assert interval(group, lambda d: d.arrive)[1] > interval(alone, lambda d: d.arrive)[1]
    assert Conditions(people=2).wait < Conditions(people=4).wait


def test_told_stops_shorten_the_stay():
    def stay(conditions):
        return interval(live_through(1, 12, 18, None, PACES, conditions), lambda d: d.leave - d.arrive)[0]

    assert stay(Conditions(told_stops=(0.25, 0.25))) < stay(Conditions())


def test_cold_and_fog_suggest_stops_only_until_someone_tells():
    guessed = Conditions(fog=1, warmest=12, vehicles=2).stops
    assert len(guessed) == 2 and all(chance < 1 for chance, _ in guessed)
    assert Conditions(fog=1, warmest=12, vehicles=2, told_stops=(0.25,)).stops == [(1.0, 0.25)]


def test_still_on_the_road_at_a_told_hour_speaks_against_near_places():
    def fit(hours, **more):
        return plausibility(live_through(hours, 8, 18, None, PACES, **more))

    late = {"still": ((11, False, 1.0),)}
    assert fit(0.5, **late) < 0.1 < fit(0.5, still=((11, False, 0.6),)) < 0.5 * fit(0.5) and fit(3, **late) > 0.9 * fit(3)
    assert all(day.arrive >= 11 for day in live_through(0.5, 8, 18, None, PACES, **late))  # la cà dọc đường thì tới muộn hơn
    assert fit(0.5, still=((1.5, True, 1.0),)) < 0.6 * fit(0.5)  # "chạy một tiếng rưỡi thì thấy..."
