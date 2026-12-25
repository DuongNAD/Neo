"""Những câu máy phải tự hỏi khi lời kể bỏ ngỏ."""

from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest

from neo_timeline import battery, causes, story, trip
from neo_timeline.places import Place
from neo_timeline.webcheck import plain

LAKE = Place("ho", "Hồ", 21.0, 105.8, 10, "thị trấn, thành phố", 1)


def asked(told=(), **raw):
    case = trip.build_case({"ngay": date(2026, 1, 5), "tu": 10, "den": 20, **raw}, Path("."))
    layout = SimpleNamespace(climbs=[], told=list(told))
    return {q.text: q.options for q in story.questions(SimpleNamespace(case=case, maps={"ho": layout}, facts=[], mentions=[]), LAKE)}


@pytest.mark.parametrize("company, options", [
    ({}, ["đi một mình", "hai người", "từ ba người trở lên"]),
    ({"di_cung": {"it_nhat": 2}}, ["hai người", "từ ba người trở lên"]),
    ({"di_cung": {"nguoi": 2}}, None),
])
def test_group_size_is_weighed_unless_it_was_told(company, options):
    assert asked(**company).get("Chuyến này có mấy người đi, tính cả người kể?") == options


def test_visiting_order_is_weighed_when_two_places_are_named():
    question = "Các chỗ được kể tên, họ ghé theo thứ tự nào?"
    assert asked(["Quán", "Chợ"])[question] == [
        "Quán, rồi tới Chợ", "Chợ, rồi tới Quán",
        "Quán trước, rồi Chợ, sau đó quay lại Quán", "Chợ trước, rồi Quán, sau đó quay lại Chợ",
    ]
    assert len(asked(["Quán", "Chợ", "Đền"])[question]) == 7
    assert question not in asked(["Quán"])


def facts(*texts):
    return [SimpleNamespace(id=f"K{n}", text=text) for n, text in enumerate(texts, 1)]


@pytest.mark.parametrize("told, wanted, unwanted", [
    (["xe máy điện"], "Xe điện có được sạc giữa chuyến không?", "Họ để xe sạc bao lâu?"),
    (["xe máy điện", "ghé đó sạc xe"], "Họ để xe sạc bao lâu?", "Xe điện có được sạc giữa chuyến không?"),
])
def test_battery_is_asked_about_only_for_electric_vehicles(told, wanted, unwanted):
    case = trip.build_case({"ngay": date(2026, 1, 5), "tu": 10, "den": 20}, Path("."))
    dossier = SimpleNamespace(case=case, maps={}, facts=facts(*told), mentions=[])
    texts = [q.text for q in story.questions(dossier, LAKE)]
    assert wanted in texts and unwanted not in texts
    assert "ít nhất 76 km" in " ".join(battery.lines(dossier, 38))
    assert not battery.lines(SimpleNamespace(facts=facts("xe máy")), 38)


def test_battery_sources_must_really_contain_the_quote():
    rows = [{"cau_trich": "Xe chạy thật ngoài đường được khoảng 70 km cho mỗi lần sạc đầy pin", "url": "a"}, {"cau_trich": "Xe chạy thật ngoài đường được khoảng 200 km cho mỗi lần sạc đầy pin", "url": "a"}]
    dossier = SimpleNamespace(facts=facts("xe máy điện"), log=[])
    ai = SimpleNamespace(ask=lambda *a, **k: {"dong": rows})
    kept = battery.look_up(dossier, ["Chợ"], ai, lambda url: plain("Bài đo: Xe chạy thật ngoài đường được khoảng 70 km cho mỗi lần sạc đầy pin."))
    assert [text for text, _ in kept] == ['pin xe điện: "Xe chạy thật ngoài đường được khoảng 70 km cho mỗi lần sạc đầy pin"']


def test_versions_of_the_day_come_from_the_questions_that_change_its_shape(monkeypatch):
    who, order, food = (story.Question(t, [], fork=f) for t, f in (("Mấy người?", True), ("Thứ tự?", True), ("Ăn gì?", False)))
    monkeypatch.setattr(story, "questions", lambda dossier, place: [who, order, food])

    def ranked(**odds):
        return [causes.Cause(name, chance, []) for name, chance in odds.items()] + [causes.Cause(causes.UNKNOWN, 0.1, [])]

    guesses = {"ho": [("G1", "Mấy người?", ranked(hai=0.6, một=0.3)), ("G2", "Thứ tự?", ranked(xuôi=0.8, ngược=0.1)), ("G3", "Ăn gì?", ranked(phở=0.9))]}
    found = story.variants(SimpleNamespace(guesses=guesses), LAKE)
    assert [(v.name, round(v.chance, 2)) for v in found] == [("hai; xuôi", 0.48), ("một; xuôi", 0.24), ("hai; ngược", 0.06)]


@pytest.mark.parametrize("told, wanted", [
    ("xe hết điện, phải nhờ bạn đến cứu", True),
    ("thủng lốp giữa đường", True),
    ("dừng chụp ảnh", False),
])
def test_how_everyone_got_home_is_asked_when_the_vehicle_stopped_working(told, wanted):
    case = trip.build_case({"ngay": date(2026, 1, 5), "tu": 10, "den": 20}, Path("."))
    texts = [q.text for q in story.questions(SimpleNamespace(case=case, maps={}, facts=facts(told), mentions=[]), LAKE)]
    assert ("Lúc xe không chạy tiếp được, mọi người về bằng cách nào?" in texts) == wanted


def test_a_breakdown_costs_more_time_than_a_photo_stop():
    assert trip._pause("xe hết điện, phải nhờ bạn đến cứu") > trip._pause("dừng lại chụp ảnh") == trip._pause("đổi lái vì buốt tay")


def test_how_far_a_short_charge_can_go_is_worked_out_by_code():
    text = " ".join(battery.lines(SimpleNamespace(facts=facts("xe máy điện", "ghé đó để sạc xe do hết điện")), 40))
    assert "1 tiếng thêm khoảng 5–10 km" in text and "phải cắm 4–8 tiếng" in text
    assert "thêm khoảng" not in " ".join(battery.lines(SimpleNamespace(facts=facts("ô tô điện", "ghé đó để sạc xe do hết điện")), 40))
