"""Kiểm tra phép suy thời gian, không dùng độ khớp để xác nhận nội dung lịch sử."""

import runpy
from pathlib import Path

import pytest

from neo_timeline.chronicle import axis, clocks, notebook, timeline

CASE = runpy.run_path(str(Path(__file__).parents[2] / "examples" / "thu_thien_an_mon.py"))


@pytest.mark.parametrize("radius,blocked", [(0, "BCDX"), (15, "BCDX"), (29, "BCDX"),
                                           (30, "DX"), (59, "DX"), (60, "X")])
def test_tolerance_changes_which_readings_can_fit(radius, blocked):
    choices = CASE["trial"](radius)
    assert set(choices) == set("ABCDEX")
    assert {k for k, v in choices.items() if v.analysis.conflicts} == set(blocked)
    assert "H6" in choices["X"].analysis.conflicts[0].refs


def test_first_overlap_is_a_boundary_not_a_known_time():
    w = CASE["trial"](30)["B"].analysis.windows["F1"]
    assert w.low == w.high
    assert axis.show(w.low, "minute") == "1989-06-04 04:30"
    data = notebook.read(CASE["FILE"])
    _, views, issues = timeline.build(data)
    assert not issues
    base = views[0].analysis.windows
    assert axis.show(base["F1"].high, "minute") == "1989-06-04 04:15"
    assert base["F3"].low == base["F2"].low < base["F3"].high < base["P1"].low


def test_dropping_witness_also_removes_news_retelling():
    data = notebook.read(CASE["FILE"])
    _, views, _ = timeline.build(data)
    trials = list(timeline.family_trials(data, views))
    assert len(trials) == 5
    _, removed, surviving = next(item for item in trials if "F1" in item[1])
    assert {"F2", "F3", "L1", "R1", "R2"} <= removed
    assert set(surviving) == {""}
    assert {"M1", "M2", "C1", "A1", "P1"} <= surviving[""].rows.keys()
    _, _, no_report = next(item for item in trials if "C1" in item[1])
    assert {name.split(" · ")[0] for name in no_report} == {"", "D", "E", "X"}


@pytest.mark.parametrize("radius,span", [(9, None), (10, (35, 35)), (15, (30, 40)), (34, (11, 59)), (35, (10, 60))])
def test_square_lights_show_the_two_accounts_half_an_hour_apart(radius, span):
    """Một lần tắt và một lần bật đèn, hai bên ghi khác giờ. Lệch 60 phút chỉ khớp khi nới tới ±35 phút."""
    data = notebook.read(CASE["FILE"].with_name("den-quang-truong-1989.json"))
    for row in data["records"][:2]:
        low, high = (axis.moment(row[k], "minute", row["id"]) for k in ("low", "high"))
        assert high - low == 30
        middle = (low + high) // 2
        row.update(low=axis.show(middle - radius, "minute"), high=axis.show(middle + radius, "minute"))
    _, views, issues = timeline.build(data)
    assert not issues and views[1].analysis.conflicts
    witnesses, paper = clocks.drifts(views, views[1].name)
    assert witnesses.span == span and paper.span == (span and (-span[1], -span[0]))
