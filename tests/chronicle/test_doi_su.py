import json
import re
import runpy
import shutil
import subprocess
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import pytest

from neo_timeline.chronicle import notebook, timeline
from neo_timeline.chronicle.lunations import Mark, fit

ROOT = Path(__file__).parents[2]
EXAMPLES = ROOT / "examples"
CASE = runpy.run_path(str(EXAMPLES / "doi_su_1288.py"))
AN = CASE["AN"]


@pytest.mark.parametrize("args", [(-1, 1, None), (1, None, None), (0, 0, "甲子"), (0, 31, None),
                                  (2, 3, "甲丑"), (False, 1, "甲子")])
def test_mark_validation(args):
    with pytest.raises(ValueError):
        Mark(*args)


def test_day_thirty_and_cycle_wrap():
    assert len(fit(1, [Mark(0, 30, None)])) == 60
    c, = fit(1, [Mark(0, 1, "癸亥"), Mark(0, 30, None)])
    assert c.name(0, 2) == "甲子" and c.name(0, 31) is None
    assert c.day(Mark(0, None, "甲子")) == 2
    assert c.day(Mark(0, 3, "甲子")) is None
    assert c.offset(Mark(0, None, "甲子"), 0) == 1
    with pytest.raises(ValueError, match="ngoài"):
        fit(1, [Mark(1, 3, "甲子")])


def test_recover_battle_day_and_measure_sensitivity():
    recover = CASE["recover"]
    fits, days = recover()
    assert len(fits) == 4 and days == [8]
    assert {c.lengths[2] for c in fits} == {29}
    assert {c.name(5, 8) for c in fits} == {"壬辰"}
    assert all(recover(AN[:i] + AN[i+1:])[1] == [8] for i in range(len(AN)))
    assert recover(AN[:-2])[1] == [7, 8, 9]
    assert not fit(6, (*AN, Mark(2, 30, None)))
    assert not fit(6, CASE["SK"])
    assert CASE["variant_conflicts"]() == [(0, 4, 7)]
    assert CASE["bounds"](CASE["FAN"], fits) == {"low": "1288-04-16", "high": "1288-04-16"}


def test_masked_inference_uses_no_vietnamese_annals_or_modern_summaries():
    view, checks = CASE["held_out"]()
    assert {row["source"] for row in (view.rows | view.links).values() if row.get("source")} == {
        "AN4", "Y15", "Y209", "Y166", "F9"}
    assert all(not k.startswith(("T", "W")) for k in view.rows)
    assert len(checks) == 12
    assert Counter(state for _, state, _, _ in checks) == {"cùng ngày": 3, "có sự việc": 1, "thiếu": 8}
    assert {k for k, state, _, _ in checks if state != "thiếu"} == {"T1", "T4", "T5", "T9"}
    assert not view.analysis.conflicts
    trial, weaker = CASE["held_out"](AN[:-2])
    assert not {"A3", "A4"} & trial.rows.keys()
    # Đổi độ dài hai tháng làm thay đổi số ngày trong tháng ba, trong khi
    # vị trí ngày Nhâm Thìn so với mốc đầu năm vẫn giữ nguyên.
    w = trial.analysis.windows["B0"]
    assert w.low == w.high == date(1288, 4, 16).toordinal()
    assert sum(state == "cùng ngày" for _, state, _, _ in weaker) == 3


def test_data_and_form_match_and_no_unwarranted_dates():
    data = CASE["dossier"]()
    assert notebook.read(EXAMPLES / "bach-dang-1288.json") == data
    html = (EXAMPLES / "so-khao-cuu.html").read_text(encoding="utf-8")
    assert json.loads(re.search(r'id="river-sample">(.*?)</script>', html, re.DOTALL)[1]) == data
    header, views, issues = timeline.build(data)
    assert not issues and not any(v.analysis.conflicts for v in views)
    assert views[0].analysis.windows["B0"].high is None
    for k in ["W2", "W3"]:
        assert views[-1].analysis.windows[k].low is None
    assert {v.analysis.windows["B0"].low for v in views[1:]} == {date(1288, 4, 16).toordinal()}
    masked, _ = CASE["held_out"]()
    for v, n in [(views[-1], 8), (masked, 6)]:
        assert CASE["coverage"](v, header["start"], header["end"])[:2] == (n, 30)
    assert {(a, b) for _, a, b, *_ in CASE["bridges"](views[-1])} == {
        ("A4", "B0"), ("Y6", "Y7"), ("T6", "T11")}
    assert not any(track == "Ô Mã Nhi" for track, *_ in CASE["bridges"](masked))
    assert "16/04" in timeline.report(data)
    assert "Theo hành trạng · 1288-04-16" in timeline.report(data, omit_sources=["T1"])
    original = ROOT / "data/quyen5.wikitext"
    if original.exists():
        assert "Khớp 17 · Không khớp 0" in timeline.report(data, documents=[("TT5", original)])


@pytest.mark.skipif(not shutil.which("node"), reason="cần Node để chạy tương tác")
def test_comparison_days_match_solver_and_filters_restore_data():
    page = (EXAMPLES / "ba-nguon-1288.html").read_text(encoding="utf-8")
    payload = json.loads(re.search(r'id="data">(.*?)</script>', page, re.DOTALL)[1])
    assert len(payload["items"]) == 16
    assert not set(re.findall(r"\[([A-Z][A-Z0-9]*)\]", page)) - payload["refs"].keys()
    program = r"""
const elements={}, assert=require("node:assert/strict");
function elStub(){
  return {children:[],append(x){this.children.push(x)},setAttribute(k,v){this[k]=v},replaceChildren(){this.children=[]}};
}
const document={createElement:elStub,getElementById(id){return elements[id]??=elStub()}};
document.getElementById('data').textContent=require("fs").readFileSync(0,'utf8');
""" + re.search(r"<script>(.*?)</script>", page, re.DOTALL)[1] + """
function markers(){
 assert.equal($("strip").children.length,30);
 return $("strip").children.flatMap((x,i)=>x.className?[i]:[]);
}
const all=markers();
$("strip").children[19].onclick();
$("mask").onclick();
assert.equal(chosen,19);
const hidden=markers();
$("restore").onclick();
assert.deepEqual(markers(),all);
for(const b of $("filters").children){
 b.onclick();assert.equal($("table").children.length,items.filter(x=>b.value==="tất cả"||x[2]===b.value).length);
}
console.log(JSON.stringify([all,hidden]));
"""
    result = subprocess.run(["node", "-e", program], input=json.dumps(payload), encoding="utf-8", capture_output=True, check=True)
    main = timeline.build(CASE["dossier"]())[1][-1]
    for actual, trial in zip(json.loads(result.stdout), [main, CASE["held_out"]()[0]], strict=True):
        start = date(1288, 4, 6)
        expected = {(date.fromordinal(w.low) - start).days for w in trial.analysis.windows.values()
                    if w.low is not None and w.low == w.high and start <= date.fromordinal(w.low) < start + timedelta(days=30)}
        assert actual == sorted(expected)
