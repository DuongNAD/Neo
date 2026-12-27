import itertools
import json
import random
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from neo_timeline import cli
from neo_timeline.chronicle import axis, logic, notebook, timeline

EXAMPLES = Path(__file__).parents[2] / "examples"
DEMO = EXAMPLES / "kien-k7.json"
TRACE = {"source": "S", "locator": "L1", "quote": "test", "verification": "so bản gốc"}


def test_optional_drafts_do_not_become_facts():
    assert "Chưa có mốc" in timeline.report({"version": 1})
    data = notebook.read(DEMO)
    _, views, issues = timeline.build(data)
    assert len(views) == 3 and "M7" in issues[0]
    for v in views:
        assert "M7" not in v.rows
    assert "M6" not in views[0].rows and "M6" not in views[2].rows
    assert "M6" in views[1].rows
    del data["records"][3]["verification"]
    _, views, issues = timeline.build(data)
    assert [v.name for v in views] == ["", "Đi thẳng"]
    assert any("Qua trạm C" in x for x in issues)


@pytest.mark.parametrize("basis", ["", "   ", ",", "M7", "M6", "M4 L6", "X"])
def test_missing_or_circular_support_blocks_whole_branch(basis):
    data = notebook.read(DEMO)
    data["records"][5]["basis"] = basis
    assert [v.name for v in timeline.build(data)[1]] == ["", "Đi thẳng"]


def test_branch_inference_and_discriminating_evidence(monkeypatch, capsys):
    data = notebook.read(DEMO)
    _, views, _ = timeline.build(data)
    assert [v.name for v in views] == ["", "Qua trạm C", "Đi thẳng"]
    for code, expected in (("M2", [("08:05", "08:15"), ("08:05", "08:10"), ("08:10", "08:15")]),
                           ("M5", [("08:40", "08:55"), ("08:50", "08:55"), ("08:40", "08:45")])):
        for v, pair in zip(views, expected, strict=True):
            w = v.analysis.windows[code]
            assert tuple(axis.show(n, "minute")[-5:] for n in (w.low, w.high)) == pair
    code, early, late = timeline.distinguish(views)
    assert code == "M5" and early.name == "Đi thẳng" and late.name == "Qua trạm C"
    assert "L6" in early.analysis.windows["M5"].upper_refs
    monkeypatch.setattr(sys, "argv", ["neo", "timeline", str(DEMO)])
    cli.main()
    assert capsys.readouterr().out.strip() == timeline.report(data)


@pytest.mark.parametrize("minute,consistent", [("08:52", ["Qua trạm C"]), ("08:47", []), ("08:43", ["Đi thẳng"])])
def test_new_observation_can_rule_out_one_or_both_routes(minute, consistent):
    data = notebook.read(DEMO)
    time = "2026-10-14 " + minute
    data["records"][4].update(low=time, high=time)
    _, views, _ = timeline.build(data)
    assert not views[0].analysis.conflicts
    assert [v.name for v in views[1:] if not v.analysis.conflicts] == consistent
    assert not timeline.distinguish(views)


def test_unworkable_branch_is_flagged_and_cannot_change_baseline():
    data = notebook.read(DEMO)
    data["links"][-1].update(minimum=60, maximum=75)
    _, views, _ = timeline.build(data)
    assert not views[0].analysis.conflicts and not views[1].analysis.conflicts
    assert "L6" in views[2].analysis.conflicts[0].refs
    assert timeline.distinguish(views) is None
    assert "MÂU THUẪN" in timeline.report(data)


def test_original_text_mismatch_withdraws_bounds_and_dependent_hypotheses(tmp_path):
    path = tmp_path / "source.txt"
    data = notebook.read(DEMO)
    path.write_text("08:00 quét xuất K7\n", encoding="utf-8")
    assert "08:05" in timeline.report(data, "Nhật ký A", path)
    path.write_text("08:00 quét xuất K8\n", encoding="utf-8")
    out = timeline.report(data, "Nhật ký A", path)
    main, alternatives = out.split("PHƯƠNG ÁN", 1)
    assert "Không khớp 1" in out and "08:05" not in main and "[L1]" not in out
    # Vẫn suy ngược được mốc này qua trạm C nếu chấp nhận giả thuyết nhận diện.
    assert "08:05" in alternatives and "M2, M4, L3, L4" in alternatives
    assert "Chưa dựng phương án Qua trạm C" in timeline.report(data, "Camera C", path)
    with pytest.raises(ValueError, match="source"):
        timeline.report(data, "Nhật ký A")


@pytest.mark.parametrize("unit,start,result", [
    ("minute", "2024-02-29 23:59", "2024-03-01 00:00"),
    ("minute", "0001-01-01T00:00", "0001-01-01 00:01"),
    ("day", "2024-02-28", "2024-02-29"),
    ("year", "-1", "1"),
])
def test_crossing_boundaries(unit, start, result):
    data = {"version": 1, "unit": unit, "records": [
        {"id": "A", "low": start, "high": start, **TRACE}, {"id": "B", **TRACE}],
        "links": [{"id": "AB", "from": "A", "to": "B", "kind": "range", "minimum": 1, **TRACE}]}
    w = timeline.build(data)[1][0].analysis.windows["B"]
    assert axis.show(w.low, unit) == result and w.high is None
    data["links"][0].update(minimum=None, maximum=1)
    w = timeline.build(data)[1][0].analysis.windows["B"]
    assert axis.show(w.high, unit) == result and w.low == axis.moment(start, unit, "A")


@pytest.mark.parametrize("unit,value", [
    ("minute", "2026-02-29 00:00"), ("minute", "2000-01-01 24:00"),
    ("minute", "2026-01-01"), ("day", "0000-01-01"), ("year", 0), ("day", True),
    ("minute", "2026-01-01 12:60"), ("hour", 2000),
])
def test_invalid_dates_are_not_normalized(unit, value):
    with pytest.raises(ValueError):
        timeline.build({"version": 1, "unit": unit, "start": value})


def test_scope_only_highlights_gaps_no_invented_events():
    w = [logic.Window(-1, -1), logic.Window(-2, 3), logic.Window(2, 2)]
    assert list(axis.gaps(w, -3, 3)) == [(-3, -2), (1, 1), (3, 3)]
    assert list(axis.gaps(w)) == [(1, 1)]
    assert list(axis.gaps([], -1, 1)) == [(-1, 1)]
    d = notebook.read(DEMO)
    before = timeline.build(d)[1][0].analysis
    d["start"] = "2026-10-14 08:52"
    assert before == timeline.build(d)[1][0].analysis
    d["end"] = "2026-10-13 01:00"
    with pytest.raises(ValueError):
        timeline.build(d)


def test_interval_inference_vs_exhaustive_schedules():
    rng = random.Random(1243)
    for _ in range(300):
        lo, hi = sorted(rng.choices(range(4), k=2))
        left, right = sorted(rng.choices(range(4), k=2))
        span = rng.randrange(1, 8)
        result = logic.solve({k: (1, 8) for k in "ABC"}, [
            ("L1", "A", "B", (lo, hi)), ("L2", "B", "C", (left, right)), ("L3", "A", "C", span)])
        valid = [(a, b, c) for a, b, c in itertools.product(range(1, 9), repeat=3)
                 if lo <= b-a <= hi and left <= c-b <= right and c-a == span]
        assert bool(result.conflicts) == (not valid)
        if valid:
            for side, extreme in (("low", min), ("high", max)):
                sample = tuple(getattr(result.windows[k], side) for k in "ABC")
                assert sample == tuple(map(extreme, zip(*valid))) and sample in valid


@pytest.mark.skipif(not shutil.which("node"), reason="cần Node để so JS")
def test_js_dates_bounds_provenance_and_branches():
    html = (EXAMPLES / "so-khao-cuu.html").read_text(encoding="utf-8")
    embedded = re.search(r'<script type="application/json" id="parcel-sample">(.*?)</script>', html, re.DOTALL)[1]
    assert json.loads(embedded) == notebook.read(DEMO)
    scripts = re.findall(r'<script(?: id="logic")?>(.*?)</script>', html, re.DOTALL)
    assert len(scripts) == 2
    subprocess.run(["node", "--check"], input="\n".join(scripts), encoding="utf-8", check=True)
    rng = random.Random(1289)
    cases = [notebook.read(DEMO)]
    for i in range(120):
        data = notebook.read(DEMO)
        link = rng.choice([0, 1, 3, 4, 5])
        a, b = sorted(rng.choices(range(60), k=2))
        data["links"][link].update(minimum=a, maximum=b)
        if i % 3 == 0:
            del data["records"][i % 5]["verification"]
        cases.append(data)
    script = scripts[0] + r"""
const cases=JSON.parse(require("fs").readFileSync(0,"utf8"));
for(const [v,w] of [["2024-02-29 23:59","2024-03-01 00:00"],["0001-01-01 00:00","0001-01-01 00:01"]]){
  if(stamp(point(v,"minute")+1,"minute")!==w)throw Error(v);
}
if(!Number.isNaN(point("2026-02-29","day")))throw Error("date");
if(scenarios(cases[0],new Set(["M4"])).views.length!==2)throw Error("excluded");
if(!inspect(scenarios(cases[0]).views[2]).proof.get("M5").has("L6"))throw Error("proof");
console.log(JSON.stringify(cases.map(c=>{
  const {views}=scenarios(validate(c));
  return [distinguish(views)?.x.id??null,views.map(v=>{
    const r=inspect(v);
    return [v.name,Object.fromEntries(r.bounds),holes(r.bounds,point(c.start,c.unit),point(c.end,c.unit))];
  })];
})));
"""
    js = subprocess.run(["node", "-e", script], input=json.dumps(cases), encoding="utf-8", capture_output=True, check=True)
    for case, (question, profiles) in zip(cases, json.loads(js.stdout), strict=True):
        header, views, _ = timeline.build(case)
        expected = timeline.distinguish(views)
        assert question == (expected[0] if expected else None)
        for view, (name, windows, holes) in zip(views, profiles, strict=True):
            assert view.name == name
            assert windows == {k: [w.low, w.high] for k, w in view.analysis.windows.items()}
            assert holes == [list(gap) for gap in axis.gaps(view.analysis.windows.values(), header["start"], header["end"])]
