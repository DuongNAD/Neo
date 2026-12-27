import runpy
import sys
from dataclasses import replace
from math import fsum
from pathlib import Path

import pytest
from test_clarify import EXAMPLES, HOME, SCHOOL, A, B, C, answer

from neo_timeline import clarify, cli, compass, simulate, trip

NORTH = replace(A, lat=HOME.lat + 1, lon=HOME.lon)
SOUTH = replace(B, lat=HOME.lat - 1, lon=HOME.lon)
WEST = replace(C, lat=HOME.lat, lon=HOME.lon - 1)
NEAR = replace(C, lat=HOME.lat, lon=HOME.lon + 0.01)


def two_directions():
    return answer([(NORTH, HOME, 120, 0.6), (SOUTH, HOME, 120, 0.4)])


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(EXAMPLES))
    return runpy.run_path(str(EXAMPLES / "hoi_huong.py"))


def test_bearing_is_clockwise_from_north_and_ignores_nearby_destinations():
    assert compass.bearing(HOME, NORTH) == pytest.approx(0)
    assert compass.bearing(HOME, SOUTH) == pytest.approx(180)
    assert compass.bearing(HOME, NEAR) is None
    origin = trip.Start("Gốc", 0, 179.5)
    assert compass.bearing(origin, replace(A, lat=0, lon=-179.5)) == pytest.approx(90)
    assert compass.bearing(origin, replace(A, lat=0, lon=178.5)) == pytest.approx(270)


@pytest.mark.parametrize("spread", [22.5, 45, 90])
def test_all_eight_directions_share_the_circle(spread):
    for angle in range(-360, 361):
        row = compass.replies(angle, spread)
        assert tuple(row) == compass.LABELS
        assert min(row.values()) >= compass.GUESS / 8
        assert fsum(row.values()) == pytest.approx(1)
    assert compass.replies(359, spread) == compass.replies(-1, spread)
    west, east = ("Tây", "Đông") if spread == 90 else ("Tây Bắc", "Đông Bắc")
    assert compass.replies(359, spread)[west] > compass.replies(359, spread)[east]


def test_noise_and_boundaries():
    row = compass.replies(0)
    assert row["Bắc"] == pytest.approx(0.9 / 2 + 0.1 / 8)
    assert row["Tây Bắc"] == row["Đông Bắc"] == pytest.approx(0.9 / 4 + 0.1 / 8)
    assert row["Nam"] == pytest.approx(0.1 / 8)
    edge = compass.replies(22.5, 22.5)
    assert edge["Bắc"] == edge["Đông Bắc"]
    for angle, spread in [(float("nan"), 45), (0, 0), (0, 91)]:
        with pytest.raises(ValueError):
            compass.replies(angle, spread)


def test_direction_changes_only_distant_places_and_preserves_expected_mass():
    result = answer([(NORTH, HOME, 120, 0.5), (SOUTH, HOME, 120, 0.3), (NEAR, HOME, 2, 0.2)])
    plan = clarify.direction(result)
    assert plan.gain > 0 and plan.replies["Nam"].places[0][0] == SOUTH
    assert not plan.replies["Tây"].supported
    assert plan.replies["Tây"].places == result.places
    assert clarify.evaluate(result, plan.question) == plan
    assert fsum(rev.probability for rev in plan.replies.values()) == pytest.approx(1)
    for rev in plan.replies.values():
        assert dict(rev.places)[NEAR] == pytest.approx(0.2)
        assert fsum(p for _, p in rev.places) == pytest.approx(1)
    for place, prior in result.places:
        assert fsum(r.probability * dict(r.places)[place] for r in plan.replies.values()) == pytest.approx(prior)


def test_needs_unique_start_and_at_least_one_far_place(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: pytest.fail("không được hỏi"))
    for rows in (
        [(NORTH, None, 0, 1.0)],
        [(NORTH, HOME, 120, 0.5), (SOUTH, SCHOOL, 120, 0.5)],
        [(NEAR, HOME, 2, 1.0)],
    ):
        result = answer(rows)
        assert clarify.direction(result) is None
        clarify.interactive(result, ask_direction=True)
        assert "điểm xuất phát" in capsys.readouterr().out
    result = answer([(NORTH, HOME, 120, 1.0)])
    assert clarify.direction(result).gain == pytest.approx(0)
    clarify.interactive(result, ask_direction=True)
    assert "Giữ bảng gốc" in capsys.readouterr().out


def test_other_policies_never_ask_for_a_bearing():
    result = two_directions()
    assert clarify.direction(result).gain > 0
    assert clarify.best(clarify.plans(result)) is None
    assert clarify.most_bits(result, clarify.plans(result)) is None
    assert not result.questions or all("hướng" not in q for q, _ in result.questions)


def test_study_preserves_denominator_for_skip_unknown_angle_and_absent_truth(study, monkeypatch, tmp_path):
    result = two_directions()
    plan = clarify.direction(result)
    for params in study["SETTINGS"].values():
        branches = list(study["outcomes"](result.places, plan, 0, *params))
        assert fsum(w for w, _, _ in branches) == pytest.approx(1.0)
        assert branches[0] == (params[-1], result.places, False)
    monkeypatch.setattr(simulate, "observed", lambda *args: {})
    near = study["compare"](result, NEAR, tmp_path)
    assert near["hướng"]["gần"] == 1 and near["hướng"]["ngoài"] == 0
    rows = study["compare"](result, WEST, tmp_path)
    assert all(row["n"] == 1 and row["đúng"] == row["ba"] == 0 for row in rows.values())
    assert rows["hướng"]["ngoài"] > 0
    right = study["compare"](result, SOUTH, tmp_path)
    assert right["hướng"]["đúng"] == pytest.approx(0.8 * (0.9 + 3 * 0.1 / 8))
    assert right["bỏ nửa"]["đúng"] == pytest.approx(right["hướng"]["đúng"] * 0.5 / 0.8)


@pytest.mark.parametrize("reply", ["7", ""])
def test_cli_reuses_exact_direction_without_showing_destinations_first(tmp_path, monkeypatch, capsys, reply):
    monkeypatch.chdir(tmp_path)
    Path("data").mkdir()
    Path("data/places_vn.txt").touch()
    regular = replace(two_directions(), pruned=1)
    expanded = answer([(NORTH, HOME, 120, 0.5), (SOUTH, HOME, 120, 0.3), (WEST, HOME, 120, 0.2)])
    events = []

    def solve(case, candidates, cache, *, full_pool=False):
        events.append("mở" if full_pool else "thường")
        return expanded if full_pool else regular

    def choose(prompt):
        events.append("hỏi")
        printed = capsys.readouterr().out
        assert "7. Tây" in printed and all(p.name not in printed for p in (NORTH, SOUTH, WEST))
        return reply

    monkeypatch.setattr(trip, "solve", solve)
    monkeypatch.setattr("builtins.input", choose)
    monkeypatch.setattr(sys, "argv", ["neo", "solve", str(EXAMPLES / "hoi_lai.toml"), "--hoi-huong", "--mo-rong"])
    cli.main()
    output = capsys.readouterr().out
    if reply:
        assert events == ["thường", "hỏi", "mở"]
        assert "cùng dùng câu trả lời “Tây”" in output and "Có thêm phương án khớp" in output
        assert f"1. {WEST.name} (ngoài bảng" in output
    else:
        assert events == ["thường", "hỏi"]
        assert "bỏ qua" in output and f"1. {NORTH.name}" in output
