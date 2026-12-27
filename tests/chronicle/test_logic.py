import itertools
import random

import pytest

from neo_timeline.chronicle import logic


def test_no_year_zero():
    assert logic.ordinal(1) - logic.ordinal(-1) == 1
    assert logic.civil(logic.ordinal(-500)) == -500
    with pytest.raises(ValueError, match="năm 0"):
        logic.ordinal(0)


def test_bounds_can_cross_era_without_inventing_the_year_zero():
    result = logic.solve({"A": (-2, -1), "B": (None, None), "C": (None, None)}, [
        ("AB", "A", "B", 2), ("BC", "B", "C", None),
    ])
    assert result.windows["B"] == logic.Window(1, 2, ("A", "AB"), ("A", "AB"))
    assert result.windows["C"] == logic.Window(2, None, ("A", "AB", "BC"), ())


def test_exact_gap_reverses_and_does_not_apply_to_unknowns():
    bounds = {"A": (None, None), "B": (None, None), "C": (1294, 1294), "D": (None, None)}
    out = logic.solve(bounds, [("AB", "A", "B", 0), ("BC", "B", "C", 1)])
    assert out.windows["A"].low == out.windows["A"].high == 1293
    assert out.windows["D"] == logic.Window(None, None)


def test_negative_cycle_with_no_dates_does_not_poison_another_group():
    bounds = {"A": (None, None), "B": (None, None), "C": (None, None), "D": (100, 100)}
    out = logic.solve(bounds, [("L1", "A", "B", None), ("L2", "B", "C", None), ("L3", "C", "A", 0)])
    assert set(out.conflicts[0].refs) == {"L1", "L2", "L3"}
    assert list(out.windows) == ["D"] and out.windows["D"].low == 100


def test_conflict_names_only_the_conflicting_evidence_not_the_tail():
    bounds = {"A": (1200, 1200), "B": (1199, 1199), "C": (None, None), "D": (200, 190)}
    out = logic.solve(bounds, [("earlier", "A", "B", None), ("tail", "B", "C", 1)])
    assert {frozenset(c.refs) for c in out.conflicts} == {frozenset({"A", "B", "earlier"}), frozenset({"D"})}
    assert not out.windows


def test_dangling_link_does_not_silently_create_a_fact():
    with pytest.raises(ValueError, match="trỏ tới"):
        logic.solve({"A": (1200, 1200)}, [("L1", "A", "X", 0)])


def test_graph_solver_matches_exhaustive_search_for_small_networks():
    rng = random.Random(20261226)
    years = [-2, -1, 1, 2, 3]
    keys = "ABC"
    for _ in range(300):
        bounds = {k: tuple(sorted(rng.choices(years, k=2))) for k in keys}
        pairs = [("A", "B"), ("B", "C"), *([("A", "C")] if rng.random() < 0.5 else [])]
        links = [(f"L{i}", *rng.sample(pair, 2), rng.choice([None, 0, 1, 2])) for i, pair in enumerate(pairs)]
        possibilities = []
        for values in itertools.product(years, repeat=3):
            proposed = dict(zip(keys, values, strict=True))
            if not all(lo <= proposed[k] <= hi for k, (lo, hi) in bounds.items()):
                continue
            if all(proposed[a] < proposed[b] if n is None else years.index(proposed[b]) - years.index(proposed[a]) == n
                   for _, a, b, n in links):
                possibilities.append(proposed)
        result = logic.solve(bounds, links)
        assert bool(result.conflicts) == (not possibilities)
        if possibilities:
            for k in keys:
                choices = [p[k] for p in possibilities]
                assert (result.windows[k].low, result.windows[k].high) == (min(choices), max(choices))
