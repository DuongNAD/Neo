import random
import runpy
import sys
from datetime import date
from pathlib import Path

import pytest

from neo_timeline import clarify, cli, places, record, roads, simulate, trip, weather
from neo_timeline.core import Result
from neo_timeline.places import MOUNTAIN, SEA, TOWN, Place

EXAMPLES = Path(__file__).parents[1] / "examples"
study = runpy.run_path(str(EXAMPLES / "hoi_mot_cau.py"))
HOME = trip.Start("Nhà", 21.0, 105.5)
SCHOOL = trip.Start("Trường", 21.01, 105.6)
A, B, C, D, E = [
    Place(str(i), f"Đích {i}", 21.1 + i / 10, 105.7, 100, kind, 1)
    for i, kind in enumerate((TOWN, TOWN, MOUNTAIN, SEA, SEA))
]
DRY, WET = [weather.Hour(9, 20, 80, r, 0, 3) for r in (0.0, 0.5)]


def answer(rows, hours=None, rain=False):
    starts = list(dict.fromkeys(s for _, s, _, _ in rows if s))
    case = trip.build_case({"ngay": date(2026, 1, 15), "tu": 8, "den": 18}, Path("."))
    case.starts = starts
    if rain:
        case.clues["mua"] = {"cau": "có mưa"}
    result = Result(sorted(((trip.Option(p, s, km), prob) for p, s, km, prob in rows), key=lambda r: -r[1]))
    questions = clarify.by_bits(case, result, hours or {})
    return trip.Answer(case, result, trip.by_place(result), questions, hours or {})


def pair():
    return answer([(A, HOME, 40, 0.6), (B, HOME, 70, 0.4)])


def test_more_bits_need_not_make_the_best_decision():
    result = answer([
        (A, HOME, 30, 0.40), (B, HOME, 75, 0.35), (C, HOME, 40, 0.12),
        (D, HOME, 34, 0.08), (E, HOME, 33, 0.05),
    ])
    policies = study["policies"](result)
    assert policies["bit"].question.key == "loai"
    chosen = policies["hạng 1"]
    assert chosen.question.key == "km"
    assert chosen.gain == pytest.approx(0.9 * (0.4 + 0.35) + 0.05 * 0.4 - 0.4)
    assert chosen.gain > policies["bit"].gain


def test_joint_probabilities_are_added_by_destination_before_taking_the_maximum():
    result = answer([(A, HOME, 40, 0.3), (A, SCHOOL, 42, 0.3), (B, SCHOOL, 41, 0.4)])
    plan = clarify.best(clarify.plans(result))
    assert plan.question.key == "di"
    assert plan.gain == pytest.approx(0.3 + 0.36 - 0.6)
    assert dict(plan.replies["Nhà"].places)[A] == pytest.approx(0.3 / 0.34)
    assert dict(plan.replies["Trường"].places)[B] == pytest.approx(0.36 / 0.66)
    assert result.places == [(A, 0.6), (B, 0.4)]


def test_no_artificial_weather_signal_or_repeat_question():
    rows = [(A, HOME, 25, 0.5), (B, HOME, 25, 0.5)]
    full = {A.id: [WET], B.id: [DRY]}
    plan = clarify.best(clarify.plans(answer(rows, full)))
    assert plan.question.key == "mua" and plan.gain == pytest.approx(0.4)
    for hours, told in ((full, True), ({A.id: [WET]}, False), ({**full, B.id: [None]}, False)):
        result = answer(rows, hours, told)
        assert all("mưa" not in text for text, _ in result.questions)
        assert clarify.best(clarify.plans(result)) is None


def test_no_region_shortcut_and_no_distance_without_start():
    baden = Place("den", "Núi Bà Đen", 11.3824, 106.1701, 967, MOUNTAIN, 1)
    result = answer([(baden, None, 0, 0.5), (C, None, 0, 0.5)])
    assert {q.question.key for q in clarify.plans(result)} == {"loai"}
    assert clarify.best(clarify.plans(result)) is None


@pytest.mark.parametrize(("km", "index"), [(49.9, 0), (50, 1), (99.9, 1), (100, 2)])
def test_distance_bins_do_not_overlap(km, index):
    assert clarify.labels(trip.Option(A, HOME, km), None)["km"] == clarify.DISTANCES[index]


def test_no_question_when_even_a_surprise_would_leave_the_same_winner(monkeypatch, capsys):
    result = answer([(A, HOME, 30, 0.97), (C, HOME, 72, 0.03)])
    monkeypatch.setattr("builtins.input", lambda _: pytest.fail("không cần hỏi"))
    clarify.interactive(result)
    assert "Giữ bảng gốc" in capsys.readouterr().out


def test_bit_mode_can_ask_when_the_winner_is_fixed(monkeypatch, capsys):
    result = answer([(A, HOME, 30, 0.97), (C, HOME, 72, 0.03)])
    assert clarify.best(clarify.plans(result)) is None
    monkeypatch.setattr("builtins.input", lambda _: "2")
    clarify.interactive(result, prefer_bits=True)
    text = capsys.readouterr().out
    assert "Đã chọn" in text and f"1. {A.name}" in text


def test_bootstrap_retains_sizes_and_is_repeatable():
    interval = study["interval"]
    assert interval([[1], [0, 0, 0]], 100) == (25, 25, 25)
    groups = [[-1, 0, 1], [-1, 0, 1]]
    delta, lo, hi = interval(groups, 200)
    assert lo < delta == 0 < hi
    assert interval(groups, 200) == (delta, lo, hi)


def test_two_modes_cannot_be_requested_together(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["neo", "solve", "vu.toml", "--hoi", "--hoi-bit"])
    with pytest.raises(SystemExit) as error:
        cli.main()
    assert error.value.code == 2
    assert "--hoi-bit" in capsys.readouterr().err


def test_mixture_of_all_possible_replies_recovers_original_distribution():
    rng = random.Random(19)
    for _ in range(40):
        rows = [(p, s, rng.uniform(30, 120), rng.random()) for p in (A, B, C, D) for s in (HOME, SCHOOL)]
        total = sum(row[-1] for row in rows)
        result = answer([(p, s, km, w / total) for p, s, km, w in rows], {p.id: [rng.choice([DRY, WET])] for p in (A, B, C, D)})
        for plan in clarify.plans(result):
            replies = list(plan.replies.values())
            assert sum(r.probability for r in replies) == pytest.approx(1)
            for r in replies:
                assert sum(p for _, p in r.places) == pytest.approx(1)
                assert all(p > 0 for _, p in r.places)
            for place, prior in result.places:
                assert sum(r.probability * dict(r.places)[place] for r in replies) == pytest.approx(prior)


@pytest.mark.parametrize("raw", ["0", "", None, "3"])
def test_skipping_eof_and_unrepresented_response_keep_initial_ranking(monkeypatch, capsys, raw):
    def respond(_):
        if raw is None:
            raise EOFError
        return raw

    monkeypatch.setattr("builtins.input", respond)
    clarify.interactive(pair())
    text = capsys.readouterr().out
    assert "Giữ bảng gốc" in text and f"1. {A.name} (60.0%)" in text
    assert ("Không phương án nào khớp" in text) is (raw == "3")


def test_cli_does_not_show_candidates_before_the_reply_or_write_it(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    Path("data").mkdir()
    Path("data/places_vn.txt").touch()
    monkeypatch.setattr(places, "load", lambda p: [A, B])
    monkeypatch.setattr(trip, "solve", lambda *args: pair())
    replies = iter(["-1", "không rõ", "2"])
    seen = []

    def respond(prompt):
        seen.append(capsys.readouterr().out)
        return next(replies)

    monkeypatch.setattr("builtins.input", respond)
    monkeypatch.setattr(sys, "argv", ["neo", "solve", str(EXAMPLES / "hoi_lai.toml"), "--hoi"])
    with record.offline():
        cli.main()
    assert "đường bộ" in seen[0].lower() and "Đích" not in "".join(seen)
    assert len(seen) == 3 and "0 đến 3" in seen[-1]
    text = capsys.readouterr().out
    assert f"1. {B.name} (40.0% → 92.3%)" in text and "bằng chứng độc lập" in text
    assert list(Path("data").iterdir()) == [Path("data/places_vn.txt")]


def test_stability_requires_the_same_winner_and_two_high_scores():
    assert clarify.stable([(A, 0.8)], [(A, 0.81)])
    assert not clarify.stable([(A, 0.81)], [(B, 0.83)])
    assert not clarify.stable([(A, 0.79)], [(A, 0.9)])
    assert not clarify.stable([(A, 0.9)], [(A, 0.79)])


def test_filter_trace_follows_destinations_even_with_multiple_origins():
    a1, a2, b, c, d = (trip.Option(p, s) for p, s in ((A, HOME), (A, SCHOOL), (B, HOME), (C, HOME), (D, HOME)))
    removed = trip._removed([A, B, C, D, E], [a1, a2, b, c, d], [a2, c, d], [a2], [C])
    assert removed == {B.id: "không kịp đi về", C.id: "thiếu thời tiết", D.id: "ngoài nhóm 99,5%", E.id: "trước khi tính đường"}


def test_scoring_counts_corrected_harmed_and_skipped_on_same_denominator():
    result = pair()
    plan = clarify.best(clarify.plans(result))
    score = study["score"]
    fixed = score(result.places, plan, {"km": clarify.DISTANCES[1]}, B, 0.1)
    harmed = score(result.places, plan, {"km": clarify.DISTANCES[0]}, A, 0.1)
    assert fixed["đúng"] == fixed["sửa"] == pytest.approx(0.8 * 0.9)
    assert fixed["cao sai"] == fixed["ngoài"] == pytest.approx(0.8 * 0.05)
    assert harmed["hỏng"] == pytest.approx(0.8 * 0.05)
    assert harmed["đúng"] + harmed["hỏng"] == pytest.approx(1)
    assert score(result.places, plan, {}, A, 0.1)["đúng"] == 1
    assert score(result.places, None, {}, A, 0.1)["hỏi"] == 0


def test_pairing_does_not_feed_the_hidden_truth_to_the_solver(tmp_path, monkeypatch):
    monkeypatch.setattr(roads, "load", lambda lat, lon, pool, cache: {p.id: (35 + 25 * int(p.id), 1.0) for p in pool})
    monkeypatch.setattr(weather, "load", lambda day, pool, cache: {p.id: [DRY] * 24 for p in pool})
    monkeypatch.setattr(simulate, "STARTS", [HOME])
    calls, solve = [], trip.solve

    def watch(case, pool, data):
        calls.append((case, set(pool)))
        return solve(case, pool, data)

    monkeypatch.setattr(trip, "solve", watch)
    with record.offline():
        tables, paired = study["run"]([A, B, C, D, E], tmp_path, 4, 9, False)
    assert len(paired) == 4
    for i, name in enumerate(("bit", "gốc")):
        expected = tables[False, 0.1, "hạng 1"]["đúng"] - tables[False, 0.1, name]["đúng"]
        assert sum(d[i] for d in paired) == pytest.approx(expected)
    assert len(calls) == 8
    for (case, all_places), (same, reduced) in zip(calls[::2], calls[1::2], strict=True):
        assert case is same and len(all_places - reduced) == 1
    for error in study["ERRORS"]:
        for method in study["METHODS"]:
            assert tables[False, error, method]["n"] == tables[True, error, method]["n"] == 4
            assert tables[True, error, method]["đúng"] == tables[True, error, method]["ba"] == 0
            assert tables[True, error, method]["cao sai"] == tables[True, error, method]["cao"]


def test_missing_offline_data_and_empty_generator_cannot_silently_pass(tmp_path, monkeypatch):
    with record.offline(), pytest.raises(record.NotRecorded):
        study["run"]([A, B], tmp_path, 1, 9, False)
    monkeypatch.setattr(simulate, "make_trip", lambda *a: None)
    with pytest.raises(ValueError, match="0/1 chuyến"):
        study["run"]([], tmp_path, 1, 9, False)
