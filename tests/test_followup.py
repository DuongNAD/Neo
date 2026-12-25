import sys
from types import SimpleNamespace

from neo_timeline import cli, followup, places, record, story

HILL = SimpleNamespace(id="nui")


def scene(luc, chac, *ma, o_dau="ở nơi đến", phan=story.DURING):
    return {"luc": luc, "chac": chac, "dua_vao": list(ma), "o_dau": o_dau, "phan": phan}


def dossier(*scenes, begin=8, end=18, told=()):
    facts = [SimpleNamespace(id="K1", text="uống nước ở\nquán"), SimpleNamespace(id="K2", text="xe hỏng gần nhà")]
    return SimpleNamespace(
        stories={"nui": {"dien_bien": list(scenes)}}, case=SimpleNamespace(begin=begin, end=end), facts=facts,
        guesses={"nui": [("G1", "", []), ("G10", "", [])]}, maps={"nui": SimpleNamespace(told=list(told))},
        answer=SimpleNamespace(places=[(HILL, 1.0)], routes=[]), split=None,
    )


MORNING_IS_BLANK = [
    scene("06:00–08:00", story.GUESS, "G10", phan=story.BEFORE),
    scene("08:00–09:00", story.LIKELY, "M1", o_dau=story.OUT),
    scene("09:00–13:00", story.GUESS, "G10", "G1"),
    scene("13:00–14:00", story.SURE, "A1", "K1", o_dau="Quán Lá"),
    scene("14:00–17:00", story.LIKELY, "M2"),
    scene("17:00–18:00", story.SURE, "K2", o_dau=story.BACK),
]


def test_the_question_is_about_the_longest_stretch_nobody_told():
    found = followup.stretches(dossier(*MORNING_IS_BLANK, told=["Quán Lá"]), HILL)
    assert found[0].question.startswith("Từ lúc bắt đầu đi (khoảng 8h) đến lúc ở Quán Lá, bạn")
    assert found[0].settles == ["G1", "G10"] and found[0].blur > found[1].blur
    assert 'Từ lúc ở Quán Lá đến lúc "xe hỏng gần nhà", bạn' in found[1].question


def test_a_place_the_teller_never_named_is_not_put_into_the_question():
    first = followup.best(dossier(*MORNING_IS_BLANK))
    assert "Quán Lá" not in first.question and 'đến lúc "uống nước ở quán"' in first.question


def test_with_nothing_sure_only_the_time_at_the_destination_is_asked():
    vague = [scene("08:00–10:00", story.LIKELY, "M1", o_dau=story.OUT), scene("10:00–16:00", story.LIKELY, "G1"), scene("16:00–18:00", story.LIKELY, "M1", o_dau=story.BACK)]
    assert followup.best(dossier(*vague)).question.startswith("Từ lúc tới nơi đến lúc bắt đầu về, bạn")


def test_one_sentence_covering_both_ends_is_not_quoted_twice():
    day = [scene("08:00–08:30", story.SURE, "K1"), scene("08:30–10:00", story.LIKELY, "M1"), scene("10:00–18:00", story.SURE, "K1")]
    asked = followup.best(dossier(*day)).question
    assert asked.startswith('Từ lúc mở đầu đến lúc kết thúc quãng "uống nước ở quán", bạn') and asked.count("uống nước") == 1


def test_a_clear_day_needs_no_question():
    clear = dossier(scene("08:00–12:00", story.SURE, "K1"), scene("12:00–12:30", story.LIKELY, "M1"), scene("12:30–18:00", story.SURE, "K2"))
    assert followup.best(clear) is None and followup.lines(clear) == []


def test_the_answer_becomes_the_next_clue(tmp_path, monkeypatch, capsys):
    report = "\n".join(["# Đi đâu?", "> trích khác", *followup.lines(dossier(*MORNING_IS_BLANK)), "", "## Căn cứ", "> không phải câu hỏi"])
    (tmp_path / "ket_qua.md").write_text(report, encoding="utf-8")
    (tmp_path / "09.jpg").write_bytes(b"")
    question = followup.read(report)
    assert question == followup.best(dossier(*MORNING_IS_BLANK)).question
    monkeypatch.setattr(sys, "argv", ["neo", "answer", str(tmp_path)])
    cli.main()
    assert question in capsys.readouterr().out and not (tmp_path / "10.txt").exists()
    monkeypatch.setattr(sys, "argv", ["neo", "answer", str(tmp_path), " 9h ghé chợ "])
    cli.main()
    assert (tmp_path / "10.txt").read_text(encoding="utf-8") == f'Trả lời câu hỏi lại "{question}":\n9h ghé chợ\n'


def test_investigate_ends_by_asking_the_question(tmp_path, monkeypatch, capsys):
    text = "\n".join(followup.lines(dossier(*MORNING_IS_BLANK)))
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data").mkdir()
    (tmp_path / "data/places_vn.txt").write_text("", encoding="utf-8")
    monkeypatch.setattr(places, "load", lambda path: [])
    monkeypatch.setattr(record, "run", lambda *args: (None, text))
    (tmp_path / "vu").mkdir()
    monkeypatch.setattr(sys, "argv", ["neo", "investigate", "vu"])
    cli.main()
    assert f"Câu đáng hỏi lại nhất: {followup.read(text)}" in capsys.readouterr().out
    assert (tmp_path / "vu/ket_qua.md").read_text(encoding="utf-8") == text
