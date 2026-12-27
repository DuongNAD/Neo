import itertools
import json
import math
import random
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from neo_timeline import cli
from neo_timeline.chronicle import axis, movement, notebook, timeline

EXAMPLES = Path(__file__).parents[2] / "examples"
DEMO = EXAMPLES / "di-chuyen.json"
TRACE = {"source": "Journal", "quote": "demo", "locator": "L1", "verification": "so bản gốc"}


def run(data, branch=0, excluded=()):
    header, views, _ = timeline.build(data, excluded)
    return movement.assess(data, header, views[branch])


def test_movement_and_text_check(monkeypatch, capsys):
    data = notebook.read(DEMO)
    html = (EXAMPLES / "so-khao-cuu.html").read_text(encoding="utf-8")
    sample = re.search(r'<script type="application/json" id="movement-sample">(.*?)</script>', html, re.DOTALL)[1]
    assert json.loads(sample) == data
    baseline = timeline.build(data)
    trip, issue = run(data)
    assert not issue and trip.available == 60
    direct, c, d, e = trip.tests
    assert [r.minimum for r in trip.tests] == [38, 52, 81, None]
    assert [r.status for r in trip.tests] == ["possible", "possible", "ruled_out", "unknown"]
    assert (c.legs, c.refs) == ((21, 21), ("M1", "M3", "M2"))
    assert axis.interval(c.low, c.high, "minute") == "2026-12-10 08:21 – 2026-12-10 08:39"
    assert direct.low is d.low is e.low is None
    assert "bán kính" in e.reason
    assert baseline == timeline.build(data)
    monkeypatch.setattr(sys, "argv", ["neo", "timeline", str(DEMO), "--toc-do", "45",
                                      "--doi-chieu", "SoTram", str(EXAMPLES / "so-tram.txt")])
    cli.main()
    text = capsys.readouterr().out
    assert "Khớp 5" in text and "08:27 – 2026-12-10 08:33" in text
    assert notebook.read(DEMO) == data
    data["speed"] = 20
    assert run(data)[0].tests[1].status == "ruled_out"


def test_bounds_are_not_independent_and_conflict_keeps_its_sources():
    data = notebook.read(DEMO)
    a, b, *_ = data["records"]
    a.update(high="2026-12-10 09:00")
    b.update(low="2026-12-10 08:20", high="2026-12-10 09:20")
    data["links"] = [{**TRACE, "id": "L1", "from": "M1", "to": "M2", "kind": "gap", "gap": 20}]
    trip, _ = run(data)
    assert trip.available == 80
    assert trip.tests[0].minimum == 38 and trip.tests[0].status == "ruled_out"
    assert "L1" in trip.tests[0].refs and "L1" in trip.tests[1].refs
    assert run(data, excluded={"L1"})[0].tests[0].status == "possible"


def test_stay_can_precede_observation_and_unrelated_conflict_is_isolated():
    data = notebook.read(DEMO)
    c = data["records"][2]
    c.update(low="2026-12-10 08:39", high="2026-12-10 08:39")
    data["records"][3].update(high="2026-12-10 08:09")
    trip, _ = run(data)
    assert trip.tests[1].status == "possible" and trip.tests[2].status == "unknown"
    c.update(stay=19)
    assert run(data)[0].tests[1].status == "ruled_out"


def test_only_use_checked_evidence_or_explicit_branch_assumptions():
    data = notebook.read(DEMO)
    c = data["records"][2]
    del c["verification"]
    assert run(data)[0].tests[1].status == "unknown"
    c.update(scenario="Ghé C", basis="M1 M2")
    assert "M3" not in {x.via for x in run(data)[0].tests}
    assert run(data, branch=1)[0].tests[1].status == "possible"
    assert "M2" in run(data, excluded={"M2"})[1]
    assert len(timeline.build(data, {"M2"})[1]) == 1


@pytest.mark.parametrize("key,value", [("speed", 0), ("speed", ""), ("speed", "1e3"), ("lat", 90.1),
                                       ("lon", "-181"), ("radius", None), ("radius", -1), ("low", "")])
def test_incomplete_or_unusable_endpoints_do_not_rule_out_candidates(key, value):
    data = notebook.read(DEMO)
    (data if key == "speed" else data["records"][0])[key] = value
    trip, issue = run(data)
    assert trip is None and issue


def test_missing_duplicate_and_invalid_roles():
    data = notebook.read(DEMO)
    data["records"][0]["routeRole"] = "arrive"
    assert "đúng một" in run(data)[1]
    data["records"][0]["routeRole"] = "foo"
    with pytest.raises(ValueError, match="vai trò"):
        run(data)
    assert run({"version": 1}) == (None, "")
    assert "theo phút" in run({"version": 1, "records": [{"id": "A", "routeRole": "depart"}]})[1]


def test_dateline_radius_and_antipodes():
    data = notebook.read(DEMO)
    a, b, c, *_ = data["records"]
    a.update(lat=0, lon=-179.99, radius=0)
    b.update(lat=0, lon=179.99, radius=0)
    c.update(stay="0.4")
    trip, _ = run(data)
    assert trip.tests[0].minimum == 5 and trip.tests[1].status == "unknown"
    a.update(radius=3000)
    assert run(data)[0].tests[0].minimum == 0
    a.update(radius=0, lon=0)
    b.update(lon=180)
    assert run(data)[0].tests[0].minimum == 40031


def samples():
    rng = random.Random(217)
    for _ in range(150):
        a, b, c = notebook.read(DEMO)["records"][:3]
        intervals = [(0, 4), (5, 12), sorted(rng.choices(range(13), k=2))]
        for item, (lo, hi) in zip([a, b, c], intervals, strict=True):
            item.update(low=f"2026-12-10 08:{lo:02}", high=f"2026-12-10 08:{hi:02}",
                        lat=0, lon=rng.randint(0, 55) / 1000, radius=rng.choice([0, 50, 250]))
        c.update(stay=rng.randint(0, 4))
        link = {**TRACE, "id": "L1", "from": "M1", "to": "M2", "kind": "range",
                "minimum": rng.randint(1, 4), "maximum": rng.randint(5, 12)}
        yield {"version": 1, "unit": "minute", "records": [a, b, c], "links": [link],
               "speed": rng.choice([30, 60, 90])}, intervals


def test_windows_against_direct_enumeration_on_equator():
    base = axis.moment("2026-12-10 08:00", "minute", "giờ")
    outcomes = set()
    for data, intervals in samples():
        a, b, c = data["records"]
        rule = data["links"][0]

        def minutes(x, y, speed=data["speed"]):
            km = 6371 * math.radians(abs(x["lon"] - y["lon"])) - (x["radius"] + y["radius"]) / 1000
            return 60 * max(km, 0) / speed

        # X nằm ở đâu đó trong lần dừng. Kiểm trực tiếp cả ba thời điểm trên lưới phút.
        first, second = minutes(a, c), minutes(c, b)
        feasible = [z for x, y, z in itertools.product(*(range(lo, hi + 1) for lo, hi in intervals))
                    if rule["minimum"] <= y - x <= rule["maximum"]
                    and x + first <= z <= y - second
                    and y - x >= max(minutes(a, b), first + second) + c["stay"]]
        test = run(data)[0].tests[1]
        outcomes.add(test.status)
        assert test.status == ("possible" if feasible else "ruled_out")
        if feasible:
            assert (test.low, test.high) == (base + min(feasible), base + max(feasible))
    assert outcomes == {"possible", "ruled_out"}


@pytest.mark.skipif(not shutil.which("node"), reason="cần Node để so JS")
def test_javascript_and_python_agree_on_all_route_windows():
    html = (EXAMPLES / "so-khao-cuu.html").read_text(encoding="utf-8")
    script = re.search(r'<script id="logic">(.*?)</script>', html, re.DOTALL)[1] + """
const cases=JSON.parse(require("fs").readFileSync(0,"utf8"));
console.log(JSON.stringify(cases.map(c=>journey(c,scenarios(validate(c)).views[0]).tests.map(
  t=>[t.via,t.status,t.minimum,t.legs,t.low,t.high]))));
"""
    cases = [notebook.read(DEMO)] + [c for c, _ in samples()]
    for speed in [20, "45", 30.5]:
        cases.append({**notebook.read(DEMO), "speed": speed})
    js = subprocess.run(["node", "-e", script], input=json.dumps(cases), encoding="utf-8", capture_output=True, check=True)
    for case, expected in zip(cases, json.loads(js.stdout), strict=True):
        trip, _ = run(case)
        assert [[x.via, x.status, x.minimum, list(x.legs), x.low, x.high] for x in trip.tests] == expected
