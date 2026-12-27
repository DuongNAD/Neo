import json
import re
import runpy
import sys
from copy import deepcopy
from datetime import date, timedelta
from pathlib import Path

import pytest

from neo_timeline import cli
from neo_timeline.chronicle import audit, notebook, scoring, timeline, wood
from neo_timeline.chronicle.lunations import day_name

ROOT = Path(__file__).parents[2]
EX = ROOT / "examples"
ROUND = EX / "phan-bien-1288"
CASE = runpy.run_path(str(EX / "doi_su_1288.py"))
DATA = notebook.read(ROUND / "ho-so-v2.json")
SHEET = notebook.read(ROUND / "de-v2.json")
TALLY = notebook.read(EX / "diem-phan-bien-1288.json")
WOOD = notebook.read(EX / "dong-ma-ngua.json")


def test_round_two_inputs_and_prompt_are_separate_and_repeatable():
    files, packet = runpy.run_path(str(EX / "phan_bien_1288.py"))["build"]()
    assert all(notebook.read(ROUND / k) == v for k, v in files.items())
    assert packet == (ROUND / "Neo-1288-AI-v2.md").read_text(encoding="utf-8")
    assert [json.loads(s) for s in re.findall(r"```json\n(.*?)\n```", packet, re.DOTALL)] == list(files.values())
    assert files["phieu-v2.json"]["input"] != notebook.read(EX / "phieu-trong-1288.json")["input"]
    assert len(files["phieu-v2.json"]["answers"]) == 13
    original = ROOT / "data/quyen5.wikitext"
    if original.exists():
        assert "Khớp 23 · Không khớp 0" in timeline.report(DATA, documents=[("TT5", original)])


def test_calendar_redacts_input_and_hidden_month_constraints():
    masked = CASE["dossier"]({"AN4"})
    assert not any(r.get("source") == "AN4" for r in masked["records"] + masked["links"])
    assert "16/04" not in masked["notes"]
    row = next(r for r in masked["records"] if r["id"] == "T1")
    assert (row["low"], row["high"]) == ("1288-04-15", "1288-04-17")
    dates = CASE["battle_dates"]
    for hidden in [(), ("TT5",), ("F9",)]:
        assert dates(hidden) == [(date(1288, 4, 16), 8)]
    assert dates(["AN4"]) == [(date(1288, 4, d), 8) for d in range(15, 18)]
    assert dates(["AN4"], fixed_cycle=True) == [(date(1288, 4, 16), 8)]
    assert dates(["AN4", "TT5"], fixed_cycle=True) == [(date(1288, 4, 16), n) for n in (7, 8, 9)]
    assert dates(["AN4", "F9"], fixed_cycle=True) == dates(["AN4"])
    assert dates(["TT5", "F9"], fixed_cycle=True) is None
    assert len({d for d, _ in dates(["AN4", "TT5"])}) == 32
    assert "08/04, 09/04, 10/04" in CASE["sensitivity_report"]()


def test_cycle_anchor_is_independent_of_campaign():
    assert day_name(date(2019, 1, 27)) == "甲子"
    assert day_name(date(2019, 1, 27) - timedelta(days=60)) == "甲子"
    assert day_name(date(1288, 4, 15)) == "辛卯"
    assert day_name(date(1288, 4, 16)) == "壬辰"


def test_family_removal_preserves_scope_and_explicit_prior_exclusion():
    snapshot = deepcopy(DATA)
    _, views, _ = timeline.build(DATA, excluded={"T1"})
    groups = {tuple(names): (removed, trial) for names, removed, trial in timeline.family_trials(DATA, views, {"T1"})}
    assert ("AN4", "AN_SK") in groups and ("INA", "Kimura") in groups
    removed, trial = groups[("Y129", "Y131", "Y15", "Y166", "Y209")]
    assert {"B0", "Y1", "Y4", "GY6", "L3"} <= removed
    assert "F1" in trial[""].rows and "T1" not in trial[""].rows and "B0" not in trial[""].rows
    assert set(trial) == {""}
    assert snapshot == DATA


def test_copy_chain_is_removed_together_but_not_an_unrelated_source():
    trace = {"locator": "L1", "quote": "text", "verification": "ok"}
    case = {"version": 1,
            "records": [{"id": c, "source": c, **trace} for c in "ABCD"],
            "links": [{"id": a+b, "kind": "copy", "from": a, "to": b, "source": "index", **trace}
                      for a, b in ("AB", "BC")]}
    _, views, _ = timeline.build(case)
    names, removed, trial = next(timeline.family_trials(case, views))
    assert names == ["A", "B", "C"] and removed == set("ABC")
    assert list(trial[""].rows) == ["D"] and not trial[""].links


def test_labels_distinguish_assumed_time_from_source_text(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["neo", "timeline", str(ROUND / "ho-so-v2.json"), "--thu-bo-nhom"])
    cli.main()
    text = capsys.readouterr().out
    assert "Bỏ AN4 + AN_SK" in text and "mất căn cứ dựng phương án" in text
    for label in ("FACT", "HYPOTHESIS", "INFERENCE", "UNKNOWN"):
        assert f"  [{label}]" in text or f"[{label}] Đoạn" in text
    assert "[CONFLICT] MÂU THUẪN" in timeline.report(notebook.read(EX / "dien-bien-phu.json"))


def test_low_score_suggests_declared_counter_without_fabricating_rating():
    ballot = notebook.read(ROUND / "phieu-v2.json") | {"reviewer": "unit test"}
    answer = ballot["answers"]["R02"]
    answer["support"] = ["GY6"]
    answer["marks"]["T3"] = [4, ["GY6"], "thử giới hạn một nhóm"]
    report = scoring.evaluate(DATA, SHEET, [ballot])["results"]
    assert report["R02"]["weak"] == ["T3"]
    assert report["R02"]["challenge"] == SHEET["questions"][1]["alternative"]
    assert "challenge" not in report["R03"] and report["R02"]["T"]["n"] == 0


def test_audit_unequal_tables_are_not_averaged(monkeypatch, capsys):
    a, b = [audit.check(table) for table in TALLY["tables"]]
    assert [v["mean"] for v in a["stats"].values()] == [78, 83]
    assert "9/10" in a["flags"][0]
    assert [round(v["mean"], 1) for v in b["stats"].values()] == [61.1, 81.8]
    assert [f.split()[0] for f in b["flags"]] == ["E07", "E09a"]
    monkeypatch.setattr(sys, "argv", ["neo", "audit", str(EX / "diem-phan-bien-1288.json")])
    cli.main()
    assert "trung vị 85" in capsys.readouterr().out


def test_audit_detects_changed_total_and_invalid_levels():
    data = deepcopy(TALLY["tables"][1])
    data["rows"][0]["T"] = 1
    assert "E01" in audit.check(data)["flags"][0]
    data["rows"][0]["points"][0] = True
    with pytest.raises(ValueError):
        audit.check(data)


def test_wood_disjoint_ranges_lag_and_no_year_zero(monkeypatch, capsys):
    assert wood.compare([[1200, 1270], [1290, 1300]], 1288).startswith("hạn ở khoảng trống")
    assert wood.compare([[-1, -1]], 1, min_lag=1) == "chứa hạn"
    assert wood.compare([[1280, 1400]], 1288, min_lag=9) == "muộn hơn hạn"
    monkeypatch.setattr(sys, "argv", ["neo", "chronicle", "wood", str(EX / "dong-ma-ngua.json"), "--nam", "1288"])
    cli.main()
    lines = capsys.readouterr().out.splitlines()
    assert lines[3].count("muộn hơn hạn") == 1 and lines[4].count("muộn hơn hạn") == 2
    data = deepcopy(WOOD)
    data["samples"].append(data["samples"][1])
    with pytest.raises(ValueError, match="trùng"):
        wood.report(data, 1288)


@pytest.mark.parametrize("bad", [[], [[0, 20]], [[100, 99]], [[True, 3]], [[1]], "1280-1400"])
def test_wood_rejects_invalid_input(bad):
    with pytest.raises(ValueError):
        wood.compare(bad, 1288)
