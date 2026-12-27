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
CASE = EXAMPLES / "dien-bien-phu.json"
PAGE = EXAMPLES / "so-khao-cuu.html"


def readable(view):
    w = view.analysis.windows["M0"]
    return axis.interval(w.low, w.high, "minute")


def test_time_of_report_is_only_an_upper_bound():
    sample = re.search(r'<script type="application/json" id="history-sample">(.*?)</script>',
                       PAGE.read_text(encoding="utf-8"), re.DOTALL)[1]
    data = notebook.read(CASE)
    assert json.loads(sample) == data
    header, views, issues = timeline.build(data)
    assert not issues and header["focus"] == "M0"
    assert [readable(v) for v in views[:4]] == [
        "muộn nhất 1954-05-07 17:30", "1954-05-07 16:20", "1954-05-07 17:30",
        "1954-05-07 16:30 – 1954-05-07 17:30"]
    assert {"L4", "L5", "M3", "M7"} <= set(views[-1].analysis.conflicts[0].refs)
    assert "M0" not in views[-1].analysis.windows
    text = timeline.report(data)
    assert "16:20 hoặc 1954-05-07 16:30 – 1954-05-07 17:30" in text
    assert "16:20 – 1954-05-07 17:30" not in text
    assert "mâu thuẫn, tạm bỏ phương án" in text


def test_remove_one_source_and_its_assumptions():
    data = notebook.read(CASE)
    # Bỏ hai đoạn từ cùng thông báo. Không được giữ mốc 16:20 hay phương án gộp.
    _, views, issues = timeline.build(data, {"M3", "M5"})
    assert len(issues) == 3
    assert [v.name for v in views] == ["", "Theo bảo tàng", "Theo thứ tự tiếp cận"]
    assert "16:20" not in "\n".join(timeline.focus_report(views, "M0", "minute"))
    # Bỏ căn cứ xác định giờ báo cáo. Hai giờ độc lập về mặt toán học vẫn giữ nguyên.
    _, views, _ = timeline.build(data, {"M6"})
    assert readable(views[0]) == "chưa rõ thời điểm"
    assert readable(views[3]) == "sớm nhất 1954-05-07 16:30"
    assert readable(views[1]) == "1954-05-07 16:20"


def test_missing_or_conflicting_focus_never_presented_as_dated():
    data = notebook.read(CASE)
    _, views, _ = timeline.build(data, {"M0"})
    assert "chưa có trong khung gốc" in timeline.focus_report(views, "M0", "minute")[0]
    data["links"] = [data["links"][0], *data["links"][-2:]]
    summary = timeline.focus_report(timeline.build(data)[1], "M0", "minute")
    assert "mâu thuẫn" in summary[-1] and not any("Nếu một trong" in s for s in summary)


def test_select_a_different_event_on_the_cli(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["neo", "timeline", str(EXAMPLES / "kien-k7.json"), "--moc", "M5"])
    cli.main()
    result = capsys.readouterr().out
    assert "MỐC CẦN DỰNG · M5" in result
    assert "08:45 hoặc 2026-10-14 08:50" in result


def test_withdrawal_by_reference_with_duplicate_sources_and_no_mutation(monkeypatch, capsys):
    data = notebook.read(CASE)
    monkeypatch.setattr(sys, "argv", ["neo", "timeline", str(CASE), "--tam-bo-nguon", "M3"])
    cli.main()
    result = capsys.readouterr().out
    assert "[M3, M5]" in result and "16:20" not in result
    assert "16:30 – 1954-05-07 17:30" in result
    assert timeline.report(data, omit_sources=["M5", "M3"]) == result.strip()
    assert "16:20" in timeline.report(data)
    assert data == notebook.read(CASE)
    assert "M0 chưa có trong khung gốc" in timeline.report(data, omit_sources=["M3", "L0"])
    with pytest.raises(ValueError, match="tên nguồn"):
        timeline.report(data, omit_sources=["X"])


@pytest.mark.parametrize("pairs,expected", [
    ([], []), ([(None, -3), (-2, -1), (1, 4)], [(None, 4)]),
    ([(None, -2), (1, None)], [(None, -2), (1, None)]),
    ([(1, None), (None, -1), (12, 12)], [(None, None)]),
    ([(7, 12), (2, 4), (3, 5), (8, 9)], [(2, 5), (7, 12)]),
    ([(5, None), (None, 2), (None, None)], [(None, None)]),
])
def test_union_respects_gaps_open_ends_and_absence_of_year_zero(pairs, expected):
    assert axis.union(logic.Window(*p) for p in pairs) == expected


def random_intervals():
    rng = random.Random(1954)
    for _ in range(250):
        spans = []
        for _ in range(rng.randint(0, 8)):
            a, b = sorted(rng.choices([*range(-10, 0), *range(1, 11)], k=2))
            spans.append((rng.choice([None, a, a, a]), rng.choice([None, b, b, b])))
        yield spans


def test_union_matches_exact_years_without_inventing_dates():
    def years(intervals):
        return {y for y in range(-20, 21) if y and any(
            (lo is None or lo <= y) and (hi is None or hi >= y) for lo, hi in intervals)}

    for pairs in random_intervals():
        result = axis.union(logic.Window(*p) for p in pairs)
        assert years(pairs) == years(result)


@pytest.mark.skipif(not shutil.which("node"), reason="cần Node để so JS")
def test_js_and_python_profiles_match():
    script = re.search(r'<script id="logic">(.*?)</script>', PAGE.read_text(encoding="utf-8"), re.DOTALL)[1] + """
const [book,spans]=JSON.parse(require("fs").readFileSync(0,"utf8"));
const {views}=scenarios(validate(book)), profile=focusProfile(views,book.focus);
console.log(JSON.stringify([profile.base,profile.trials.map(t=>t.window),profile.periods,spans.map(unionWindows)]));
"""
    data, spans = notebook.read(CASE), list(random_intervals())
    result = subprocess.run(["node", "-e", script], input=json.dumps([data, spans]),
                            encoding="utf-8", capture_output=True, check=True)
    base, trials, periods, unions = json.loads(result.stdout)
    _, views, _ = timeline.build(data)
    expected = [v.analysis.windows["M0"] for v in views[:-1]]
    assert [base, *trials] == [[w.low, w.high] for w in expected] + [None]
    assert periods == [list(p) for p in axis.union(expected[1:])]
    for sample, answer in zip(spans, unions, strict=True):
        assert answer == [list(p) for p in axis.union(logic.Window(*s) for s in sample)]
