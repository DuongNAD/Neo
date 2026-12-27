import json
import random
import re
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from neo_timeline import cli
from neo_timeline.chronicle import notebook

EXAMPLES = Path(__file__).parents[2] / "examples"
SAMPLE = EXAMPLES / "nhat-hieu.json"
FORM = EXAMPLES / "so-khao-cuu.html"
LAYERS = EXAMPLES / "lop-dat.json"


def test_whole_questionnaire_is_optional_and_blanks_are_not_zero():
    assert "Chưa đủ dữ kiện" in notebook.report({"version": 1})
    data = {"version": 1, "title": " ", "records": [{"id": "M1", "low": " ", "high": None}], "links": [{"id": "L1"}]}
    out = notebook.report(data)
    assert "chưa xác định năm" in out and "giữ ở dạng nháp" in out
    assert "thiếu căn cứ truy vết" in out and "MÂU THUẪN" not in out


@pytest.mark.parametrize("kind", ["related", "copy", "above", "supports", "challenges"])
def test_connections_are_not_time_constraints(kind):
    data = {"version": 1, "records": [{"id": "A", "low": -200, "high": -200}, {"id": "B"}],
            "links": [{"id": "L", "kind": kind, "from": "A", "to": "B"}]}
    out = notebook.report(data)
    assert "200 TCN" in out and "chưa xác định năm" in out


def test_assumptions_can_be_removed_individually():
    header, rows, links = notebook.parse(notebook.read(SAMPLE))
    assert header["hypothesis"]
    for skip in ("L2", "L4"):
        analysis, _ = notebook.analyze(rows, {k: v for k, v in links.items() if k != skip})
        assert analysis.windows["M4"].low == analysis.windows["M4"].high == 1268
        assert skip not in analysis.windows["M4"].lower_refs
    links["L2"]["gap"] = 41
    result, _ = notebook.analyze(rows, links)
    assert set(result.conflicts[0].refs) == {"L1", "L2", "L3", "L4", "M1", "M5"}
    assert not result.windows


def test_artefact_can_only_bound_deposition_if_the_association_holds():
    _, rows, links = notebook.parse(notebook.read(LAYERS))
    result, _ = notebook.analyze(rows, links)
    assert notebook.describe(result.windows["M2"]) == "65 TCN – 30 TCN"
    del links["L1"]
    result, _ = notebook.analyze(rows, links)
    assert notebook.describe(result.windows["M2"]) == "muộn nhất 30 TCN"
    del links["L2"]
    result, _ = notebook.analyze(rows, links)
    assert notebook.describe(result.windows["M2"]) == "chưa xác định năm"


def test_not_after_allows_a_same_year_finding():
    _, rows, links = notebook.parse(notebook.read(LAYERS))
    rows["M1"]["low"] = rows["M1"]["high"] = -30
    result, _ = notebook.analyze(rows, links)
    assert notebook.describe(result.windows["M2"]) == "30 TCN"
    links["L1"]["kind"] = "before"
    assert notebook.analyze(rows, links)[0].conflicts


def test_two_dates_in_one_source_are_not_independent():
    out = notebook.report(notebook.read(SAMPLE))
    assert "Chung nguồn" in out and "CẦN DUYỆT · ghi 壬辰, tính theo năm 1268 là 戊辰" in out
    assert "MÂU THUẪN" not in out


@pytest.mark.parametrize("invalid", [
    {"version": True}, {"version": 2}, {"version": 1, "other": "extra"},
    {"version": 1, "records": [{"id": "M1", "low": 0}]},
    {"version": 1, "records": [{"id": "M1", "high": True}]},
    {"version": 1, "records": [{"id": "M1", "cycle": "甲丑"}]},
    {"version": 1, "records": [{"id": "M1", "cycle": "x"}]},
    {"version": 1, "records": [{"id": "M1"}], "links": [{"id": "M1"}]},
    {"version": 1, "links": [{"id": "L1", "from": "M1"}]},
    {"version": 1, "links": [{"id": "L1", "kind": "gap", "gap": -1}]},
    {"version": 1, "links": [{"id": "L1", "kind": "wrong"}]},
    {"version": 1, "records": [{"id": "M1"}], "links": [{"id": "L1", "kind": "same", "from": "M1", "to": "M1"}]},
])
def test_invalid_data_is_never_silently_repaired(invalid):
    with pytest.raises(ValueError):
        notebook.report(invalid)


def test_duplicate_fields_not_overwritten(tmp_path):
    p = tmp_path / "x.json"
    p.write_text('{"version":1,"title":"a","title":"b"}', encoding="utf-8")
    with pytest.raises(ValueError, match="lặp"):
        notebook.read(p)


def test_missing_gap_is_not_same_year():
    data = {"version": 1, "records": [{"id": "A", "low": 100}, {"id": "B"}],
            "links": [{"id": "L", "kind": "gap", "from": "A", "to": "B", "gap": ""}]}
    assert "giữ ở dạng nháp" in notebook.report(data)
    assert "chưa xác định năm" in notebook.report(data)
    data["links"][0]["gap"] = 0
    assert notebook.report(data).count("sớm nhất 100") == 2


def test_text_check_is_scoped_to_exact_source_line_and_quote(tmp_path, monkeypatch, capsys):
    text = tmp_path / "ban.txt"
    text.write_text("第一\n改元紹隆元年。\n", encoding="utf-8-sig")
    data = {"version": 1, "records": [
        {"id": "A", "source": "TT", "quote": "紹隆", "locator": "L2"},
        {"id": "B", "source": "TT", "quote": "紹隆", "locator": "L1"},
        {"id": "C", "source": "TT", "quote": "紹隆", "locator": "L3"},
        {"id": "D", "source": "TT", "quote": "", "locator": "L1"},
        {"id": "E", "source": "OTHER", "quote": "紹隆", "locator": "L2"},
    ]}
    path = tmp_path / "draft.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["neo", "chronicle", "check", str(path), "--text", str(text), "--source", "TT"])
    cli.main()
    report = capsys.readouterr().out
    assert "Khớp 1 · Không khớp 1 · Chưa kiểm được 2" in report
    assert "E L2" not in report
    with pytest.raises(ValueError, match="--source"):
        notebook.report(data, text=text)


def test_hidden_years_and_uniform_shift_are_scored_separately():
    trial = runpy.run_path(str(EXAMPLES / "kiem_nien_dai.py"))["trial"]
    scores = dict(trial(list(range(1226, 1294)), 41))
    assert all(sum(r[k] for k in ("right", "wrong", "unknown", "stopped")) == 14 for r in scores.values())
    assert scores["Bỏ thứ tự"]["unknown"] == 14
    assert scores["Cách một năm"]["right"] == 14
    assert scores["Đổi sai ba mốc"]["stopped"] == 14
    assert scores["Dịch cả chuỗi"]["wrong"] == 14 and not scores["Dịch cả chuỗi"]["conflicts"]


def test_self_contained_form_and_example_match():
    html = FORM.read_text(encoding="utf-8")
    example = re.search(r'<script type="application/json" id="sample">(.*?)</script>', html, re.DOTALL)[1]
    assert json.loads(example) == notebook.read(SAMPLE)
    layers = re.search(r'<script type="application/json" id="layers-sample">(.*?)</script>', html, re.DOTALL)[1]
    assert json.loads(layers) == notebook.read(LAYERS)
    assert " required" not in html and "<script src=" not in html
    assert "fetch(" not in html and "localStorage" not in html


@pytest.mark.skipif(not shutil.which("node"), reason="so chéo mã JS cần Node.js")
def test_form_logic_agrees_with_python_on_random_networks():
    html = FORM.read_text(encoding="utf-8")
    logic = re.search(r'<script id="logic">(.*?)</script>', html, re.DOTALL)[1]
    rng = random.Random(2060893)
    cases = [{"version": 1}, notebook.read(SAMPLE), notebook.read(LAYERS)]
    for _ in range(300):
        keys = "ABCDEFG"[:rng.randrange(2, 8)]
        nodes = [{"id": k, "low": rng.choice([None, None, -5, -1, 2]), "high": rng.choice([None, None, -2, 1, 4])} for k in keys]
        links = []
        for i in range(rng.randrange(9)):
            a, b = rng.sample(keys, 2)
            links.append({"id": f"L{i}", "from": a, "to": b, "kind": rng.choice(list(notebook.RELATIONS)), "gap": rng.choice([None, 0, 1, 4])})
        cases.append({"version": 1, "records": nodes, "links": links})
    script = logic + r"""
const cases=JSON.parse(require("fs").readFileSync(0,"utf8"));
const result=cases.map(c=>{const r=inspect(validate(c));return [Object.fromEntries(r.bounds),r.notices]});
const checks=compareText(cases[1].records,"TT5","\r\n".repeat(14)+"丙戌建中二年\r\n");
if(checks[0][1]!=="Khớp"||checks[1][1]!=="Chưa kiểm được")throw Error("source");
if(compareText(cases[1].records,"TT5","\n".repeat(14)+"abc")[0][1]!=="Không khớp")throw Error("quote");
console.log(JSON.stringify(result));
"""
    result = subprocess.run(["node", "-e", script], input=json.dumps(cases), encoding="utf-8", capture_output=True, check=True)
    for i, (case, (bounds, notices)) in enumerate(zip(cases, json.loads(result.stdout), strict=True)):
        _, rows, links = notebook.parse(case)
        analysis, warnings = notebook.analyze(rows, links)
        assert bounds == {key: [w.low, w.high] for key, w in analysis.windows.items()}
        assert sum("Mâu thuẫn" in n for n in notices) == len(analysis.conflicts)
        assert sum("nháp" in n for n in notices) == len(warnings)
        if i == 1:
            assert len(notices) == 1 and "戊辰" in notices[0]
