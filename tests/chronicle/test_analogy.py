import itertools
import json
import random
import re
import runpy
import shutil
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path

import pytest

from neo_timeline import cli
from neo_timeline.chronicle import analogy, axis, logs, notebook, timeline

EXAMPLES = Path(__file__).parents[2] / "examples"
SAMPLE = EXAMPLES / "nhap-kho.json"
LOGS = sorted(EXAMPLES.glob("nhat-ky-H0*.txt"))
FORM = EXAMPLES / "so-khao-cuu.html"


def predict(data, excluded=()):
    base = timeline.build(data, excluded)[1][0]
    return analogy.propose(data, base)


def example(old="ABCD", current="AD", start=2000, step=10):
    records = []
    for code, labels, year in (("P", old, 100), ("Q", current, start)):
        for i, stage in enumerate(labels):
            moment = year + step*i
            records.append({"id": f"{code}{i}", "track": code, "stage": stage, "title": stage,
                            "low": moment, "high": moment, "source": code, "locator": f"L{i+1}",
                            "quote": stage, "verification": "đã kiểm trong mẫu"})
    return {"version": 1, "target": "Q", "records": records}


def test_no_implicit_suggestions_or_cross_contamination():
    data = notebook.read(SAMPLE)
    before = json.dumps(data)
    proposals, issues = predict(data)
    assert not issues and [p.track for p in proposals] == ["H01", "H02"]
    assert [[s.stage for s in p.steps] for p in proposals] == [["Chụp ảnh", "Đóng hộp"], ["Đối chiếu biên bản"]]
    assert [[axis.show(s.estimate, "minute")[-5:] for s in p.steps] for p in proposals] == [
        ["10:30", "11:00"], ["11:08"]]
    assert proposals[0].steps[0].refs == ("M8", "M9", "M1", "M2", "M3", "M4")
    assert json.dumps(data) == before
    del data["target"]
    assert predict(data) == ([], [])
    assert "Nếu lặp lại" not in timeline.report(data)


def test_original_source_excluded_and_other_track_preserved():
    data = notebook.read(SAMPLE)
    proposals, issues = predict(data, {"M2"})
    assert [p.track for p in proposals] == ["H02"]
    assert "M2" in issues[0]
    assert predict(data, {"M8"})[0] == []
    data["records"][1].pop("verification")
    assert predict(data)[0] == proposals


def test_input_order_ignored_and_manual_hypothesis_never_becomes_an_anchor():
    data = example("ABCDE", "ACE")
    expected = predict(data)[0]
    assert [s.stage for s in expected[0].steps] == ["B", "D"]
    data["records"].append({"id": "X", "scenario": "Dự đoán", "track": "Q",
                            "stage": "X", "basis": "Q0", "low": 2005, "high": 2005})
    random.Random(103).shuffle(data["records"])
    assert predict(data)[0] == expected


@pytest.mark.parametrize("old,current", [
    ("ABCD", "ACBD"), ("ABCD", "XB"), ("ABBD", "ABD"), ("ABCD", "ABCD"),
    ("ABC", "BD"), ("ABC", "A"), ("A", "ABC"), ("ABC", "XX"),
])
def test_no_guess_wrong_order_ambiguous_missing_or_no_extra_steps(old, current):
    proposals, issues = predict(example(old, current))
    assert not proposals and issues


def test_no_future_information_no_overlap_and_no_conflict():
    assert not predict(example(start=90))[0]
    assert not predict(example(start=130))[0]
    assert not predict(example(step=1))[0]
    data = example()
    data["records"][0]["high"] = 110
    assert not predict(data)[0]
    data["records"][0]["high"] = 99
    assert not predict(data)[0]
    data["records"][0].pop("high")
    assert not predict(data)[0]


def test_reference_must_not_derive_its_dates_from_target():
    data = example()
    del data["records"][0]["low"], data["records"][0]["high"]
    data["links"] = [{"id": "L", "from": "P0", "to": "Q0", "kind": "gap", "gap": 1900,
                      "source": "S", "locator": "L1", "quote": "1900", "verification": "đã đối chiếu"}]
    proposals, issues = predict(data)
    assert not proposals and "phụ thuộc" in issues[0]


def test_bounded_dates_and_rounding_do_not_invent_point_predictions():
    data = example("ABC", "AC")
    data["records"][1]["high"] = 111
    step = predict(data)[0][0].steps[0]
    assert (step.low, step.high, step.estimate) == (2001, 2009, None)
    data = example("ABC", "AC")
    data["records"][1].update(low=101, high=101)
    data["records"][-1].update(low=2002, high=2002)
    step = predict(data)[0][0].steps[0]
    assert (step.low, step.high, step.estimate) == (2001, 2001, None)


def test_year_zero_skipped():
    data = example("ABC", "AC")
    for r, t in zip(data["records"], [-20, -15, -10, -2, 3], strict=True):
        r.update(low=t, high=t)
    step = predict(data)[0][0].steps[0]
    assert (step.low, step.estimate, step.high) == (-1, 1, 2)


def test_unique_match_against_all_embeddings():
    for n in range(1, 6):
        for middle in itertools.product("AB", repeat=n):
            seq = ["X", *middle, "Y"]
            for size in range(1, n + 1):
                for pattern in itertools.product("AB", repeat=size):
                    hits = [idx for idx in itertools.combinations(range(1, n + 1), size)
                            if tuple(seq[i] for i in idx) == pattern]
                    labels = ["X", *pattern, "Y"]
                    left = analogy._positions(labels, seq)
                    right = analogy._positions(labels[::-1], seq[::-1])
                    assert bool(hits) == (left is not None)
                    if hits:
                        assert (len(hits) == 1) == (left == [len(seq)-1-k for k in right[::-1]])


def test_import_logs_and_reject_edited_claims(tmp_path):
    raw = logs.read(LOGS)
    assert raw["target"] == "H03"
    assert predict(raw) == predict(notebook.read(SAMPLE))
    raw["records"][1]["high"] = "2026-09-10 08:21"
    assert [p.track for p in predict(raw)[0]] == ["H02"]
    assert "Dữ kiện khác dòng nhật ký" in timeline.report(raw)
    log = tmp_path / "x.txt"
    log.write_text("\ufeff\n2025-02-28 | A | Xuất\n2025-02-28 | B | Nhập", encoding="utf-8")
    raw = logs.read([log])
    assert raw["target"] == "" and raw["records"][0]["locator"] == "L2"
    with pytest.raises(ValueError, match="riêng"):
        logs.read([log, log])


@pytest.mark.parametrize("raw", ["", " \n", "a | b", "2025-02-29 | A | X", "2000 | | Y",
                                  "2000 | A | B\n2001-02-03 | A | C", "1000 | A | B\n"*201])
def test_bad_import_fails_with_no_partial_timeline(raw, tmp_path):
    path = tmp_path / "x.txt"
    path.write_text(raw, encoding="utf-8")
    with pytest.raises(ValueError):
        logs.read([path])


def test_multiple_file_verification_and_cli(monkeypatch, capsys, tmp_path):
    docs = list(zip(("H01", "H02", "H03"), LOGS, strict=True))
    args = ["neo", "timeline", str(SAMPLE)]
    for name, file in docs:
        args.extend(["--doi-chieu", name, str(file)])
    monkeypatch.setattr(sys, "argv", args)
    cli.main()
    result = capsys.readouterr().out
    assert result.count("SHA-256") == 3 and result.count("Nếu lặp lại") == 2
    bad = tmp_path / "wrong.txt"
    bad.write_text("sai", encoding="utf-8")
    data = notebook.read(SAMPLE)
    out = timeline.report(data, documents=[("H01", bad), *docs[1:]])
    assert "Nếu lặp lại trình tự của H01" not in out and "Nếu lặp lại trình tự của H02" in out
    with pytest.raises(ValueError, match="lặp"):
        timeline.report(data, documents=[*docs, docs[0]])
    with pytest.raises(ValueError, match="không có mục"):
        timeline.report(data, documents=[("sai tên", LOGS[0])])
    monkeypatch.setattr(sys, "argv", ["neo", "timeline", "--nhat-ky", *map(str, LOGS), "--luot", "H02"])
    cli.main()
    assert "GIẢ THUYẾT CHO H02" in capsys.readouterr().out


def test_real_cases_hold_out_entire_middle_record():
    bench = runpy.run_path(str(EXAMPLES / "thu_giau_moc.py"))
    for data, hidden in bench["split_cases"]():
        serialized = json.dumps(data)
        assert hidden["source"] not in serialized and hidden["date"] not in serialized
        assert len([r for r in data["records"] if r["track"] == data["target"]]) == 2
        assert all(r["low"] < hidden["date"] for r in data["records"] if r["track"] != data["target"])
    rows = list(bench["evaluate"]())
    assert [r["count"] for r in rows] == [1, 2, 3, 4, 5]
    assert [r["error"] for r in rows] == [2, 8, 3, 2, 11]
    assert [r["midpoint"] for r in rows] == [14, 8, 10, 9, 0]
    assert sum(r["covered"] for r in rows) == 2


@pytest.mark.skipif(not shutil.which("node"), reason="so sánh ngoại tuyến cần Node")
def test_form_and_python_agree_on_alternatives():
    html = FORM.read_text(encoding="utf-8")
    sample = re.search(r'<script type="application/json" id="warehouse-sample">(.*?)</script>', html, re.DOTALL)[1]
    assert json.loads(sample) == notebook.read(SAMPLE)
    logic = re.search(r'<script id="logic">(.*?)</script>', html, re.DOTALL)[1]
    data = [notebook.read(SAMPLE), logs.read(LOGS)]
    rng = random.Random(20261226)
    for _ in range(250):
        middle = "".join(rng.choices("BCD", k=rng.randrange(1, 8)))
        present = "".join(rng.choices("BCD", k=rng.randrange(4)))
        d = example("A"+middle+"Z", "A"+present+"Z", step=rng.randrange(1, 25))
        rng.shuffle(d["records"])
        data.append(d)
    script = logic + r"""
const {data,files}=JSON.parse(require("fs").readFileSync(0,"utf8"));
const imported=fromLogs(files);
if(JSON.stringify(imported.records)!==JSON.stringify(data[1].records))throw Error("journal import");
const result=data.map(c=>{
  const {views}=scenarios(validate(c));
  return byAnalogy(c,views[0]).proposals;
});
console.log(JSON.stringify(result));
"""
    payload = {"data": data, "files": [{"name": path.name, "text": path.read_text(encoding="utf-8")} for path in LOGS]}
    js = subprocess.run(["node", "-e", script], input=json.dumps(payload), encoding="utf-8", capture_output=True, check=False)
    assert js.returncode == 0, js.stderr[:400]
    expected = [[asdict(p) for p in predict(d)[0]] for d in data]
    assert json.loads(js.stdout) == json.loads(json.dumps(expected))
