import json
import sys
from copy import deepcopy
from pathlib import Path

import pytest

from neo_timeline.chronicle import notebook, scoring

EX = Path(__file__).parents[2] / "examples"
DATA = notebook.read(EX / "bach-dang-1288.json")
SHEET = notebook.read(EX / "nhan-dinh-1288.json")
DEMO = notebook.read(EX / "cham-mau-1288.json")


def blank(data, sheet, name="A"):
    questions, _, fingerprint = scoring.prepare(data, sheet)
    return scoring.template(questions, fingerprint) | {"reviewer": name}


def packet(data, refs, **kwargs):
    question = {"id": "X", "claim": "Nhận định thử", "refs": refs, **kwargs}
    sheet = {"rubric": scoring.VERSION, "questions": [question]}
    return sheet, blank(data, sheet)


def full(data, refs, **kwargs):
    sheet, review = packet(data, refs, **kwargs)
    a = review["answers"]["X"]
    a["support"] = refs
    for k in a["marks"]:
        a["marks"][k] = [4, refs, "thử trần"]
    return sheet, review


def test_example_with_missing_and_na_are_distinct():
    assert blank(DATA, SHEET, "") == notebook.read(EX / "phieu-trong-1288.json")
    before = deepcopy(DEMO)
    report = scoring.evaluate(DATA, SHEET, [DEMO])["results"]
    assert DEMO == before
    assert [(v["T"]["median"], v["K"]["median"]) for v in report.values()] == [
        (85, 93), (81, 81), (51, 57), (31, 33), (45, None), (59, None)]
    assert report["BD01"]["reviews"][DEMO["reviewer"]]["K"]["total"] == 60
    assert report["BD05"]["reviews"][DEMO["reviewer"]]["K"] == {
        "low": 31, "high": 51, "known": 80, "total": 100, "score": None, "band": None}
    zero = blank(DATA, SHEET)
    scores = scoring.evaluate(DATA, SHEET, [zero])
    assert "chưa chấm" in scoring.render(scores)
    assert all(v["K"]["n"] == v["T"]["n"] == 0 for v in scores["results"].values())


def test_transitive_copy_and_alias_never_raise_trust():
    refs = ["T1", "F1", "B0", "A4"]
    data = deepcopy(DATA)
    for link, a, b in [("X1", "T1", "F1"), ("X2", "F1", "B0")]:
        data["links"].append({"id": link, "kind": "copy", "from": a, "to": b, "source": "T",
                              "locator": "L1", "quote": "x", "verification": "đã kiểm"})
    next(r for r in data["records"] if r["id"] == "A4")["source"] = " y166 "
    sheet, review = full(data, refs)
    r = scoring.evaluate(data, sheet, [review])["results"]["X"]["reviews"]["A"]
    assert r["groups"] == 1
    assert r["effective"]["T3"][0] == 1 and r["original"]["marks"]["T3"][0] == 4
    assert r["T"]["score"] == 59 and r["K"]["score"] == 100


def test_weak_evidence_and_counter_caps():
    sheet, review = full(DATA, ["T1", "F1", "A4", "B0"])
    a = review["answers"]["X"]
    assert scoring.evaluate(DATA, sheet, [review])["results"]["X"]["T"]["median"] == 100
    a["marks"]["T2"][0] = 1
    assert scoring.evaluate(DATA, sheet, [review])["results"]["X"]["T"]["median"] == 49
    a["marks"]["T2"][0] = 4
    a["support"] = ["T1", "F1", "A4"]
    a["against"] = ["B0"]
    assert scoring.evaluate(DATA, sheet, [review])["results"]["X"]["T"]["median"] == 49


def test_judges_do_not_create_extra_sources_and_blank_is_not_zero():
    sheet, first = full(DATA, ["B0", "T1", "F1"])
    second = deepcopy(first)
    second["reviewer"] = "B"
    third = blank(DATA, sheet, "C")
    second["answers"]["X"]["marks"]["T1"][0] = 1
    second["answers"]["X"]["marks"]["K1"] = None
    report = scoring.evaluate(DATA, sheet, [first, second, third])
    item = report["results"]["X"]
    assert item["T"] == {"median": 92.5, "n": 2, "low": 85, "high": 100}
    assert item["K"]["n"] == 1
    assert item["disagreement"] == ["T", "T1"]
    assert "CẦN ĐỐI CHIẾU" in scoring.render(report)
    with pytest.raises(ValueError, match="trùng"):
        scoring.evaluate(DATA, sheet, [first, first | {"reviewer": " a "}])


def test_hard_conflict_only_for_relevant_component():
    data = notebook.read(EX / "dien-bien-phu.json")
    for code, expected in [("M0", 0), ("M1", 100)]:
        sheet, review = full(data, ["M0", "M1", "M3", "M7"], scenario="Ép hai giờ bắt cùng đúng", scope=[code])
        report = scoring.evaluate(data, sheet, [review])
        assert report["results"]["X"]["K"]["median"] == expected


def test_failed_journey_blocks_only_that_choice():
    data = notebook.read(EX / "di-chuyen.json")
    for code, expected in [("M3", None), ("M4", 0), ("M5", None)]:
        sheet, review = packet(data, ["M1", code, "M2"], via=code)
        assert scoring.evaluate(data, sheet, [review])["results"]["X"]["K"]["median"] == expected


@pytest.mark.parametrize("bad", [True, -1, 5, 2.5, "4", None])
def test_illegal_level_is_not_a_blank(bad):
    record = deepcopy(DEMO)
    record["answers"]["BD01"]["marks"]["K1"][0] = bad
    with pytest.raises(ValueError, match="K1"):
        scoring.evaluate(DATA, SHEET, [record])


def test_wrong_packet_and_invalid_refs():
    with pytest.raises(ValueError, match="phiếu khác"):
        scoring.evaluate(DATA | {"notes": "sửa dữ kiện"}, SHEET, [DEMO])
    sheet = deepcopy(SHEET)
    sheet["questions"][0]["omit"]["T1"] = "né tiêu chí"
    with pytest.raises(ValueError, match="miễn"):
        scoring.prepare(DATA, sheet)
    for bad in ([], ["T11"], ["T1", "T1"], ["nope"]):
        review = deepcopy(DEMO)
        review["answers"]["BD01"]["marks"]["T1"][1] = bad
        with pytest.raises(ValueError):
            scoring.evaluate(DATA, SHEET, [review])


def test_command(tmp_path, monkeypatch, capsys):
    from neo_timeline import cli

    args = ["neo", "assess", str(EX / "bach-dang-1288.json"), str(EX / "nhan-dinh-1288.json")]
    out = tmp_path / "template.json"
    monkeypatch.setattr(sys, "argv", [*args, "--tao-mau", str(out)])
    cli.main()
    assert notebook.read(out) == blank(DATA, SHEET, "")
    capsys.readouterr()
    monkeypatch.setattr(sys, "argv", [*args, str(EX / "cham-mau-1288.json"), "--json"])
    cli.main()
    assert json.loads(capsys.readouterr().out)["results"]["BD01"]["T"]["median"] == 85


def test_text_packet_is_blind_and_matches_frozen_inputs():
    import re
    import runpy

    text = (EX / "Neo-100-AI.md").read_text(encoding="utf-8")
    assert runpy.run_path(str(EX / "goi_cham_ai.py"))["packet"]() == text
    assert DEMO["reviewer"] not in text and "cham-mau-1288" not in text
    sections = re.findall(r"```json\n(.*?)\n```", text, re.DOTALL)
    assert [json.loads(s) for s in sections] == [SHEET, DATA, blank(DATA, SHEET, "")]
