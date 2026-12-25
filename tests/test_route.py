from dataclasses import dataclass

import pytest

from neo_timeline import route
from neo_timeline.core import Clue, infer
from neo_timeline.places import MOUNTAIN, TOWN, Place


@dataclass(frozen=True)
class Home:
    lat: float = 20.0
    lon: float = 105.0


@dataclass(frozen=True)
class Trip:
    place: Place
    start: Home
    hours: float
    slow: float = 1.0


def spot(name, lat, hours, lon=105.0, kind=MOUNTAIN):
    return Trip(Place(name, name, lat, lon, 100, kind, 1), Home(), hours)


BOATS, STEPS, FAR = spot("bến thuyền", 20.8, 1.8), spot("núi đá", 20.85, 1.9), spot("chùa xa", 20.8, 2.0, lon=105.5)
OTHERS = [spot(f"nơi {n}", 20.2 + n / 50, 0.5 + n / 20, lon=104.7) for n in range(12)]
ALL = [BOATS, STEPS, FAR, *OTHERS]


def solve(told, options=ALL, room=lambda count, extra: 1.0, ends=(), known=lambda name, o: True):
    """`told`: tên manh mối -> các nơi có đúng điều đó. Nơi khác thì gần như chắc là không có."""
    clues = [Clue(name, name, lambda o, p=places: 0.8 if o in p else 0.03, 0.1) for name, places in told.items()]
    result = infer({o: 1.0 for o in options}, clues)
    plans = route.widen(result, options, lambda name, o: result.fit[o][name], lambda o: room, list(told), set(ends), known)
    result = infer({o: plans[o].gain if o in plans else 1.0 for o in options}, clues)
    return route.rank(result, plans), result, plans


def test_two_rare_clues_from_two_places_point_to_a_route_through_both():
    routes, _, plans = solve({"chèo thuyền bằng chân": [BOATS], "500 bậc đá": [STEPS]})
    seen = dict(route.visited(routes))
    assert set(routes[0].places) == {BOATS.place, STEPS.place} and routes[0].unknown == 0
    assert seen[BOATS.place] > 0.55 and seen[STEPS.place] > 0.55 > 5 * seen.get(FAR.place, 0)
    where = plans[STEPS].seen["chèo thuyền bằng chân"]
    assert max(where, key=where.get) == BOATS.place
    apart = solve({"chèo thuyền bằng chân": [BOATS], "500 bậc đá": [STEPS]}, room=lambda count, extra: float(count == 1))[2]
    assert plans[STEPS].slips["chèo thuyền bằng chân"] < 0.8 * apart[STEPS].slips["chèo thuyền bằng chân"]


def test_no_stop_is_added_when_one_place_explains_everything():
    routes, _, _ = solve({"chèo thuyền bằng chân": [BOATS], "500 bậc đá": [BOATS]})
    assert routes[0].places == (BOATS.place,) and sum(r.chance for r in routes) == pytest.approx(1)


def test_a_second_stop_needs_time():
    told = {"chèo thuyền bằng chân": [BOATS], "500 bậc đá": [STEPS]}
    routes, _, plans = solve(told, room=lambda count, extra: float(count == 1))
    assert all(len(r.places) + r.unknown == 1 for r in routes) and all(p.gain == pytest.approx(1) for p in plans.values())


def test_a_clue_no_known_place_explains_calls_for_an_unnamed_stop():
    routes, _, _ = solve({"chèo thuyền bằng chân": [BOATS], "suối lạnh": OTHERS})
    assert any(r.unknown for r in routes if BOATS.place in r.places) and route.ELSEWHERE in " ".join(r.name for r in routes)


def test_a_place_nobody_looked_up_cannot_explain_a_mismatch():
    told = {"500 bậc đá": [STEPS], "vé 400k": [BOATS]}
    _, _, free = solve(told)
    _, _, strict = solve(told, known=lambda name, o: name != "vé 400k" or o != BOATS)
    assert strict[STEPS].slips["vé 400k"] > free[STEPS].slips["vé 400k"] and strict[STEPS].gain < free[STEPS].gain


def test_the_first_stop_does_not_have_to_be_the_farthest_one():
    told = {"chỗ đầu tiên có bậc đá": [BOATS], "suối lạnh": [STEPS]}
    assert route.AT_ONE_END.search("chỗ đầu tiên mình leo bậc đá") and not route.AT_ONE_END.search("lần đầu tiên mình leo núi")
    routes, _, plans = solve(told, ends=["chỗ đầu tiên có bậc đá"])
    assert {BOATS.place, STEPS.place} in [set(r.places) for r in routes[:3]]
    where = plans[STEPS].seen["chỗ đầu tiên có bậc đá"]
    assert where[BOATS.place] > 0.4 > 10 * max(where.get(o.place, 0) for o in OTHERS)


def test_streets_around_the_starting_point_are_not_a_stop():
    town = spot("phố nhà", 20.01, 0.05, kind=TOWN)
    routes, _, _ = solve({"chèo thuyền bằng chân": [BOATS], "có chợ": [town]}, options=[*ALL, town])
    assert all(town.place not in r.others for r in routes)
