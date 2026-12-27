"""Độ lệch đồng hồ Titanic. Kiểm phép suy giờ, không dùng độ khớp để xác nhận lời khai."""

import runpy
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from neo_timeline.chronicle import notebook, sky, timeline

CASE = runpy.run_path(str(Path(__file__).parents[2] / "examples" / "thu_titanic.py"))
NOON = datetime(1912, 4, 14, 12)


def test_local_noon_matches_the_offset_the_californians_captain_gave():
    """Lord khai kinh độ 47°25′ T và lệch 1 giờ 50 phút. Tàu này không nằm trong phép tính cho Titanic."""
    behind = NOON - sky.noon(NOON, -(47 + 25 / 60), hours=-5)
    assert abs(behind - timedelta(hours=1, minutes=50)) < timedelta(minutes=1)


def test_sun_record_covers_noon_between_the_two_reported_positions():
    row = next(r for r in notebook.read(CASE["FILE"])["records"] if r["id"] == "S1")
    low, high = (datetime.strptime(row[k], "%Y-%m-%d %H:%M") for k in ("low", "high"))
    east, west = (sky.noon(NOON, -(d + 50 / 60), hours=-5) for d in (43, 45))
    assert low <= east < west <= high
    assert east - low < timedelta(minutes=1) and high - west < timedelta(minutes=1)


@pytest.mark.parametrize("name,span", [("", (72, 149)), ("A", (92, 113)), ("B", (102, 124)),
                                       ("C", (72, 116)), ("D", (121, 134)), ("E", (116, 125))])
def test_each_account_allows_its_own_offset(name, span):
    assert CASE["ahead"](CASE["load"](), [name] if name else []) == span


def test_neither_official_figure_survives_the_sun_and_none_fits_every_account():
    views = CASE["load"]()
    spans = {n: CASE["ahead"](views, [n]) for n in "ABCDE"}
    fails = {who: "".join(n for n, (low, high) in spans.items() if not low <= m <= high) for who, m in CASE["CLAIMS"].items()}
    assert fails == {"Báo cáo Mỹ": "BDE", "Báo cáo Anh": "DE", "Bride nhìn đồng hồ": "ACD", "Halpern": "AC"}


def test_without_the_sun_the_testimony_stays_split():
    views = CASE["load"]()
    memory = {("A", "B", "C"): (102, 113)}
    assert dict(CASE["together"](views)) == memory | {("B", "C", "E"): (116, 116), ("B", "D", "E"): (121, 124)}
    assert dict(CASE["together"](views, "E")) == memory | {("B", "D"): (121, 124)}


@pytest.mark.parametrize("extra,span", [(4, None), (5, (116, 123))])
def test_all_five_accounts_agree_only_with_five_more_minutes(extra, span):
    assert dict(CASE["together"](CASE["load"](extra))).get(tuple("ABCDE")) == span


def test_setting_the_clock_back_swaps_which_ship_is_wrong():
    found = dict(CASE["together"](CASE["load"](back=23)))
    assert found[("B", "C", "E")] == (116, 124) and found[("D",)] == (144, 157)


def test_unknown_ship_is_flagged_as_not_yet_the_titanic():
    _, views, issues = timeline.build(notebook.read(CASE["FILE"]))
    assert not issues and views[0].analysis.conflicts
    assert any("K4" in line and "Tàu lạ" in line for v in views for line in timeline.identity(v))


def test_boxhalls_memory_backs_the_modern_figure_only_with_the_wide_collision_time():
    """Giờ va chạm nới tới 23:48 mới cho 35 phút của Boxhall hợp với 2:02. Giữ đúng 23:40 ±2 thì không."""
    strict = CASE["load"](hit="1912-04-14 23:42")
    assert CASE["ahead"](strict, ["B"]) == (102, 118)
    assert dict(CASE["together"](strict))[("D", "E")] == (121, 125)
