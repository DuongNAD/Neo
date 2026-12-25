from types import SimpleNamespace

import pytest

from neo_timeline import causes, story
from neo_timeline.ai import AIError

PLACE = SimpleNamespace(id="gan", name="Núi Gần")
OPTIONS = ["ăn khi tới", "ăn lúc về", "ăn trên đường"]


class Dossier:
    """Vừa đủ để cân các câu bỏ ngỏ."""

    def __init__(self):
        self.facts = [SimpleNamespace(id="K1", place="", text="ăn mì"), SimpleNamespace(id="K2", place="xa", text="nơi khác")]
        self.guesses, self.log, self.answer = {}, [], None

    def listing(self, place, guesses=True):
        return "K1: ăn mì"

    def add(self, kind, text, place=""):
        self.facts.append(SimpleNamespace(id=f"{kind}1", place=place, text=text))
        return self.facts[-1]


class Raters:
    """Mỗi người chấm có một bảng điểm riêng theo tên cách trả lời; người không có bảng thì lỗi."""

    def __init__(self, *sheets):
        self.sheets, self.first = sheets, []

    def ask(self, prompt, schema):
        number = int(prompt.split("độc lập số ")[1].split(",")[0])
        if number > len(self.sheets):
            raise AIError("quá tải")
        lines = [line.strip().split(") ", 1) for line in prompt.split("Câu hỏi:\n")[1].split("\n\n")[0].splitlines()[1:]]
        self.first.append(lines[0][1])
        points = self.sheets[number - 1]
        return {"tra_loi": [{"so": 1, "lua_chon": [{"cach": k, "can_cu": ["K1", "K2", "K9"], "phan_tram": points[o]} for k, o in lines if o in points]}]}


@pytest.fixture
def one_question(monkeypatch):
    monkeypatch.setattr(story, "questions", lambda dossier, place: [story.Question("Họ ăn lúc nào?", OPTIONS)])


def points(*numbers):
    return dict(zip(OPTIONS, numbers))


def toward_even(*chances):
    """Phần trăm của người chấm hay quá tự tin, nên được kéo bớt về mức chia đều."""
    return [story.BLEND * x + (1 - story.BLEND) / len(chances) for x in chances]


def test_the_odds_are_the_average_of_independent_raters(one_question):
    dossier, ai = Dossier(), Raters(points(60, 20, 10), points(40, 40, 10), points(50, 30, 10))
    story.guess(dossier, [PLACE], ai, raters=3)
    _, _, ranked = dossier.guesses["gan"][0]
    assert [c.name for c in ranked] == [*OPTIONS, causes.UNKNOWN]
    assert [c.chance for c in ranked] == pytest.approx(toward_even(0.5, 0.3, 0.1, 0.1))
    assert ranked[0].basis == ["K1"]  # K2 thuộc nơi khác, K9 không có thật
    assert sorted(ai.first) == sorted(OPTIONS)  # mỗi cách đứng đầu danh sách đúng một lần


def test_two_close_answers_are_reported_as_not_settled(one_question):
    dossier = Dossier()
    story.guess(dossier, [PLACE], Raters(points(55, 30, 5), points(45, 36, 5)), raters=2)
    assert story.OPEN in dossier.facts[-1].text and story.unsettled(dossier.guesses["gan"][0][2])
    clear = [causes.Cause("a", 0.6, []), causes.Cause("b", 0.3, []), causes.Cause(causes.UNKNOWN, 0.1, [])]
    assert not story.unsettled(clear)


def test_a_failed_or_incomplete_sheet_is_left_out_and_the_unknown_is_never_zero(one_question):
    dossier = Dossier()
    story.guess(dossier, [PLACE], Raters(points(80, 60, 60), {"ăn khi tới": 100}), raters=3)
    _, _, ranked = dossier.guesses["gan"][0]
    assert [c.chance for c in ranked] == pytest.approx(toward_even(0.38, 0.285, 0.285, 0.05))  # cộng quá 100 thì thu lại, vẫn chừa phần chưa biết
    assert "1/3 người chấm" in dossier.log[0]


def test_answers_cover_every_order_of_two_climbs_without_overlap():
    assert story._climbs(["A"]) == ["chỉ lên A", "không leo lên khu nào"]
    assert story._climbs(["A", "B"]) == ["chỉ lên A", "chỉ lên B", "lên A trước, xuống rồi lên B", "lên B trước, xuống rồi lên A", "không leo lên khu nào"]
    assert len(story._climbs(["A", "B", "C"])) == 6
