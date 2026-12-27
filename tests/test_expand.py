import runpy
import sys
import urllib.request
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest
from test_clarify import EXAMPLES, HOME, WET, A, B, C, answer, pair

from neo_timeline import clarify, cli, record, roads, simulate, trip, weather

study = runpy.run_path(str(EXAMPLES / "mo_rong.py"))


def sample(tmp_path, **extra):
    return trip.build_case({"ngay": date(2026, 1, 15), "tu": 8, "den": 18, **extra}, tmp_path)


def test_only_low_score_options_come_back_even_below_float_tolerance(tmp_path, monkeypatch):
    tiny = replace(C, weight=1e-14)
    monkeypatch.setattr(weather, "load", lambda *a: {})
    case = sample(tmp_path)
    regular = trip.solve(case, [A, B, tiny], tmp_path)
    expanded = trip.solve(case, [A, B, tiny], tmp_path, full_pool=True)
    assert regular.removed == {tiny.id: "ngoài nhóm 99,5%"} and regular.pruned == 1
    assert expanded.pruned == 0 and not expanded.removed
    assert 0 < dict(expanded.places)[tiny] < 1e-12
    assert "Hạng 3." in clarify.comparison(regular, expanded)


def test_expansion_keeps_time_and_weather_constraints(tmp_path, monkeypatch):
    case = sample(tmp_path, xuat_phat={"cau": "ở nhà"}, mua={"cau": "mưa"})
    case.starts = [HOME]
    monkeypatch.setattr(roads, "load", lambda *a: {A.id: (25, 0.65), B.id: (25, 0.65), C.id: (400, 8)})
    monkeypatch.setattr(weather, "load", lambda *a: {A.id: [WET] * 24, B.id: [None] * 24})
    result = trip.solve(case, [A, B, C], tmp_path, full_pool=True)
    assert result.places == [(A, 1.0)]
    assert result.removed == {B.id: "thiếu thời tiết", C.id: "không kịp đi về"}


def test_larger_pool_does_not_silently_disable_optional_weather(tmp_path, monkeypatch):
    case = sample(tmp_path)
    pool = [A, *(replace(B, id=f"b{n}", weight=1e-6) for n in range(210))]
    calls = []

    def load(day, options, cache):
        calls.append(len(options))
        return {p.id: [WET] * 24 for p in options}

    monkeypatch.setattr(weather, "load", load)
    for full in (False, True):
        assert trip.solve(case, pool, tmp_path, full_pool=full).hours[A.id]
    assert calls == [1, 211]


def test_default_travel_is_computed_once_per_option_at_each_step(tmp_path, monkeypatch):
    case = sample(tmp_path, xuat_phat={"cau": "từ nhà", "gio_di": [0.5, 1.5]}, do_cao={"cau": "núi", "met": 100})
    case.starts = [HOME]
    monkeypatch.setattr(roads, "load", lambda *a: {A.id: (30, 0.8)})
    monkeypatch.setattr(weather, "load", lambda *a: {A.id: [WET] * 24})
    original, calls = trip._days, []

    def count(c, o, hours, told=None):
        calls.append((c.begin, hours is not None))
        return original(c, o, hours, told)

    monkeypatch.setattr(trip, "_days", count)
    for begin in (8, 10):
        trip.solve(replace(case, begin=begin), [A], tmp_path)
    assert calls == [(8, False), (8, True), (10, False), (10, True)]


def test_conflicting_second_road_time_has_a_separate_score(tmp_path, monkeypatch):
    case = sample(tmp_path, xuat_phat={"cau": "từ nhà", "gio_di": [0.5, 1.5]})
    case.starts = [HOME]
    case.more = [("xuat_phat", {"cau": "lần hai", "gio_di": [4, 5]})]
    monkeypatch.setattr(roads, "load", lambda *a: {A.id: (30, 0.8)})
    monkeypatch.setattr(weather, "load", lambda *a: {})
    result = trip.solve(case, [A], tmp_path)
    option, _ = result.result.ranking[0]
    fits = result.result.fit[option]
    assert fits["đường đi"] > fits["đường đi, lời khác (2)"]
    assert fits == {c.name: c.fit(option) for c in trip.clues(case, {})}


def test_same_question_reused_when_an_absent_group_returns():
    regular = pair()
    expanded = answer([(A, HOME, 40, 0.50), (B, HOME, 70, 0.40), (C, HOME, 110, 0.10)])
    plan = clarify.best(clarify.plans(regular))
    label = clarify.DISTANCES[2]
    assert not plan.replies[label].supported
    again = clarify.reapply(expanded, plan)
    assert again.question.key == plan.question.key
    assert again.replies[label].supported and again.replies[label].places[0][0] == C
    text = clarify.comparison(regular, expanded, plan, label)
    assert "Có thêm phương án khớp" in text and "ngoài bảng" in text
    assert "Hạng nhất đổi" in text and regular.places[0][0] == A


def test_cannot_change_a_rain_question_into_a_distance_question():
    rows = [(A, HOME, 45, 0.6), (B, HOME, 45, 0.4)]
    regular = answer(rows, {A.id: [WET], B.id: [replace(WET, rain=0)]})
    expanded = answer([(A, HOME, 45, 0.59), rows[1], (C, HOME, 150, 0.01)], regular.hours)
    plan = clarify.best(clarify.plans(regular))
    assert plan.question.key == "mua"
    assert clarify.reapply(expanded, plan) is None
    assert "thiếu dữ liệu" in clarify.comparison(regular, expanded, plan, "có")


@pytest.mark.parametrize("args", [[], ["--hoi"]])
def test_unavailable_expansion_does_not_use_the_network_or_hide_the_first_result(tmp_path, monkeypatch, capsys, args):
    monkeypatch.chdir(tmp_path)
    Path("data").mkdir()
    Path("data/places_vn.txt").touch()
    calls = []
    real = urllib.request.urlopen

    def solve(case, candidates, cache, *, full_pool=False):
        calls.append(full_pool)
        if full_pool:
            assert urllib.request.urlopen is not real
            raise record.NotRecorded("thiếu địa điểm")
        return replace(pair(), pruned=5)

    monkeypatch.setattr(trip, "solve", solve)
    monkeypatch.setattr("builtins.input", lambda _: "1")
    monkeypatch.setattr(sys, "argv", ["neo", "solve", str(EXAMPLES / "hoi_lai.toml"), "--mo-rong", *args])
    cli.main()
    output = capsys.readouterr().out
    assert "Chưa thể mở rộng" in output and A.name in output
    assert calls == [False, True] and urllib.request.urlopen is real


def test_skip_does_not_reopen(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "")
    clarify.interactive(pair(), compare=lambda *_: pytest.fail("đã bỏ qua"))


def test_scoring_partitions_all_possible_replies(tmp_path, monkeypatch):
    regular = replace(pair(), pruned=1, removed={C.id: "ngoài nhóm 99,5%"})
    expanded = answer([(A, HOME, 40, 0.50), (B, HOME, 70, 0.40), (C, HOME, 110, 0.10)])
    monkeypatch.setattr(simulate, "observed", lambda *a: {"km": clarify.DISTANCES[2]})
    rows = study["compare"](regular, expanded, C, tmp_path)
    assert all(rows[k]["n"] == pytest.approx(1) for k in study["MODES"])
    assert rows["sau"]["có đích"] == 0
    assert rows["sau mở"]["có đích"] == pytest.approx(0.8)
    assert rows["chỉ khi không khớp"]["mở"] == pytest.approx(0.72)
    assert rows["sau mở"]["sửa 1"] == rows["lọc"]["khớp lại"] == pytest.approx(0.72)
