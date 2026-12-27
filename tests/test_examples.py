import json
import runpy
import sys
from pathlib import Path

import pytest
from test_simulate import PLACES, offline  # noqa: F401

from neo_timeline import grade, record, simulate, trip

EXAMPLES = Path(__file__).parents[1] / "examples"
scoring = runpy.run_path(str(EXAMPLES / "cham_noi.py"))
compare = scoring["compare"]
paired = runpy.run_path(str(EXAMPLES / "kiem_dinh.py"))["paired"]


def test_answer_template_can_be_graded():
    template = EXAMPLES / "dap_an_mau.toml"
    assert len(grade.read_truth(template)) == 4
    answers = grade.read_answers(template)
    report = "### Kịch bản 1: Demo\n- Chuyến này có mấy người đi, tính cả người kể? [G1]\n  - 80%: hai người"
    assert grade.trust(report, answers)[0]["cho"] == 0.8


def test_score_checks_the_archived_report(tmp_path):
    keep = tmp_path / record.FOLDER
    keep.mkdir()
    text = "Bản gốc\n"
    settings = {"bao_cao": record._print(record._body(text)), "xac_suat": {"a": 1}}
    (keep / "thiet_lap.json").write_text(json.dumps(settings), encoding="utf-8")
    report = keep / "ket_qua.md"
    report.write_text(text, encoding="utf-8")
    assert scoring["read"](tmp_path) == settings
    report.write_text("Bản khác", encoding="utf-8")
    with pytest.raises(ValueError, match="báo cáo khác"):
        scoring["read"](tmp_path)


def test_top_three_and_80_percent_are_different():
    assert compare({"a": 0.94, "b": 0.06}, "b") == (False, True, False, 1)
    assert compare({"b": 0.3, "a": 0.5, "c": 0.2}, "b") == (False, True, True, 2)
    assert compare({"a": 1}, "a") == (True, True, True, 1)


def test_short_archive_cannot_rule_out_unseen_truth():
    partial = {"a": 0.2, "b": 0.15, "c": 0.12, "d": 0.1}
    assert compare(partial, "d") == (False, False, True, 4)
    assert compare(partial, "e") == (False, False, None, 4)
    with pytest.raises(ValueError):
        compare({"a": 0.9, "b": 0.15}, "a")


def test_the_whole_ranking_settles_what_four_places_cannot(tmp_path, monkeypatch, capsys):
    chances = {"a": 0.2, "b": 0.19, "c": 0.18, "d": 0.17, "e": 0.14, "f": 0.12}
    old = {"bao_cao": record._print(["Báo cáo"]), "ma_nguon": "m", "model": "x", "nghi": "low", "xac_suat": {k: chances[k] for k in "abcd"}}
    new = old | {"bang_day_du": [{"id": k, "ten": k.upper(), "lat": 21.0, "lon": 105.0, "p": p} for k, p in chances.items()]}
    for name, settings in (("cu", old), ("moi", new)):
        keep = tmp_path / name / record.FOLDER
        keep.mkdir(parents=True)
        (keep / "thiet_lap.json").write_text(json.dumps(settings), encoding="utf-8")
        (keep / "ket_qua.md").write_text("Báo cáo", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["cham_noi.py", "--vu", str(tmp_path / "cu"), "e", "--vu", str(tmp_path / "moi"), "e"])
    scoring["main"]()
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].endswith("nhóm 80% chưa xác định | cỡ nhóm >4") and lines[1].endswith("nhóm 80% có | cỡ nhóm 5")
    assert "trong nhóm 80% 1–2/2" in lines[2]
    with pytest.raises(ValueError, match="thiếu dòng"):
        compare({k: chances[k] for k in "abcde"}, "e", True)  # bảng đủ mọi nơi mà không cộng đủ 1 là hồ sơ hỏng


@pytest.mark.parametrize("even", [True, False])
def test_same_trips_except_for_missing_destination(tmp_path, monkeypatch, even):
    drawn, seen = [], []
    make, solve = simulate.make_trip, trip.solve

    def draw(*args):
        made = make(*args)
        if made:
            drawn.append(made)
        return made

    def watch(case, pool, folder):
        if len(pool) < len(PLACES):
            seen.append((case, set(PLACES) - set(pool)))
        return solve(case, pool, folder)

    monkeypatch.setattr(simulate, "make_trip", draw)
    monkeypatch.setattr(trip, "solve", watch)
    result = paired(PLACES, tmp_path, 4, 3, even)
    assert len(result["bỏ nơi thật"]) == 4
    assert not any(row["in80"] for row in result["bỏ nơi thật"])
    assert drawn[:4] == drawn[4:]
    assert seen == [(case, {truth}) for case, truth in drawn[:4]]
