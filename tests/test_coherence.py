from datetime import date
from types import SimpleNamespace

import pytest

from neo_timeline import coherence, trip
from neo_timeline.places import MOUNTAIN, Place

HILL = Place("gan", "Núi Gần", 21.1, 105.4, 1000, MOUNTAIN, 1)
RAW = {"ngay": date(2026, 12, 23), "tu": 12, "den": 18, "ve": {"cau": "vé 260k", "tong": 260000, "xe": 2, "gui_xe": 10000}}
FACTS = {"K1": "đi 2 xe", "K2": "vé 260k", "K9": "sáng hôm sau dậy muộn"}


def look(*steps, prices=(60_000,), stops=()):
    case = trip.build_case(RAW, None)
    case.prices, case.stops = {"gan": prices}, list(stops)
    story = {"yeu_to": [], "dien_bien": [{"luc": luc, "viec": viec, "dua_vao": ma.split()} for luc, viec, ma in steps]}
    return coherence.inspect(story, SimpleNamespace(case=case), HILL, FACTS, {"K9"})


def test_sound_story_has_no_issue_and_next_morning_is_not_out_of_range():
    issues = look(("11:45–12:30", "4 người đi 2 xe", "K1"), ("13:30–14:00", "mua vé", "K2"), ("9h hôm sau", "dậy muộn", "K9"))
    assert issues == [] and coherence.verdict(issues) == "liền mạch"


@pytest.mark.parametrize(
    "steps, expected",
    [
        ([("15h", "về", "K1"), ("13h", "tới nơi", "K2")], "trước cảnh"),
        ([("8h", "rời nhà", "K1 K2")], "ngoài khoảng"),
        ([("12h", "hai người đi 2 xe", "K1 K2")], "4 người"),
        ([("12h", "đi", "K1 K2"), ("16h", "về", "K1")], "không rõ làm gì"),
        ([("12h", "đi", "K1")], "chưa nhắc tới"),
    ],
)
def test_each_kind_of_flaw_is_found(steps, expected):
    assert any(expected in issue.text for issue in look(*steps))


def test_money_nobody_can_explain_is_pointed_out():
    assert any("260.000đ" in i.text and i.basis == ["K2"] for i in look(("12h", "đi", "K1 K2"), prices=(0,)))


def test_swapping_drivers_means_someone_rode_pillion():
    case = trip.build_case({k: v for k, v in RAW.items()}, None)
    case.prices = {}
    assert trip.headcount(case, HILL) == (2, False)
    case.stops = ["lạnh nên phải đổi lái"]
    assert trip.headcount(case, HILL) == (3, False)
    case.prices = {"gan": (60_000,)}
    assert trip.headcount(case, HILL) == (4, True)


def test_clock_reads_the_usual_ways_of_writing_time():
    assert coherence.clock("khoảng 11:45–12:30") == (11.75, 12.5) and coherence.clock("9h30") == (9.5, 9.5)
    assert coherence.clock("lúc ở lại 1.8–3.5 tiếng") is None


def test_group_may_split_only_when_the_branches_add_up():
    whole = ("12h", "4 người đi 2 xe, trả vé", "K1 K2")
    assert not any("người" in i.text for i in look(whole, ("13h", "2 người chờ, 2 người leo", "K1")))
    assert any("không nói rõ nhóm tách" in i.text for i in look(("12h", "đi 2 xe, trả vé", "K1 K2"), ("13h", "2 người chờ", "K1")))
    assert any("6" in i.text for i in look(("12h", "6 người đi", "K1 K2")))
