from types import SimpleNamespace

import pytest

from neo_timeline import apart, followup
from neo_timeline.places import Place

DEN = Place("den", "Núi Bà Đen", 11.38, 106.17, 967, "núi, khu du lịch", 1)
CHAN = Place("chan", "Núi Chứa Chan", 10.94, 107.39, 800, "núi, khu du lịch", 1)
FOOT = Place("chan-chua", "Chùa dưới chân núi", 11.39, 106.18, 60, "núi, khu du lịch", 1)


def answer(*places, together=0.0):
    routes = [SimpleNamespace(places=[places[0][0], places[1][0]], chance=together)] if together else []
    return SimpleNamespace(places=list(places), routes=routes)


def test_only_two_distant_places_that_do_not_fit_one_day_are_rivals():
    assert apart.rivals(answer((DEN, 0.6), (CHAN, 0.4)))[:2] == (DEN, CHAN)
    assert apart.rivals(answer((DEN, 0.5), (FOOT, 0.3), (CHAN, 0.2)))[:2] == (DEN, CHAN)  # chỗ sát bên không phải đối thủ
    assert apart.rivals(answer((DEN, 0.95), (CHAN, 0.05))) is None
    assert apart.rivals(answer((DEN, 0.6), (CHAN, 0.4), together=0.3)) is None  # ghé cả hai trong một ngày


def test_a_close_race_is_said_out_loud_at_the_top():
    assert "Chưa ngã ngũ" in "".join(apart.warning(answer((DEN, 0.65), (CHAN, 0.35))))
    assert apart.warning(answer((DEN, 0.85), (CHAN, 0.15))) == []


@pytest.mark.parametrize(
    ("question", "kept"),
    [("Bạn đổi xe ở đâu, rồi đi qua những thị trấn nào?", True), ("Có phải bạn leo Bà Đen không?", False)],
)
def test_the_question_never_names_a_place_the_machine_is_guessing(question, kept):
    facts = [SimpleNamespace(id="K1", text="leo theo cột điện"), SimpleNamespace(id="T1", text="Núi Bà Đen: có cột điện")]
    dossier = SimpleNamespace(facts=facts, line=lambda f: f.text, log=[])
    heard = []

    def reply(prompt, schema):
        heard.append(prompt)
        checks = [{"ma": "K1", "cau_hoi": "Có bao nhiêu cột điện?"}, {"ma": "T1", "cau_hoi": "bịa mã"}, {"ma": "K1", "cau_hoi": " "}]
        return {"tra": checks, "hoi_lai": question, "cach_doc": "Qua Biên Hoà thì nghiêng về nơi thứ hai."}

    pair = apart.rivals(answer((DEN, 0.65), (CHAN, 0.35)))
    found, checks = apart.ask(dossier, pair, ["K1"], SimpleNamespace(ask=reply))
    assert bool(found.question) is kept and checks == [("K1", "Có bao nhiêu cột điện?")]
    assert "T1" not in heard[0] and "65%" not in heard[0]  # không cho thấy máy đang nghiêng về đâu
    dossier.split, dossier.answer, dossier.stories = found, answer((DEN, 0.65), (CHAN, 0.35)), {}
    text = "\n".join(followup.lines(dossier)) if kept else ""
    assert followup.read(text) == (question if kept else "")
    dossier.answer = answer((CHAN, 0.97), (DEN, 0.03))
    assert apart.lines(dossier) == []  # tách được rồi thì thôi hỏi
