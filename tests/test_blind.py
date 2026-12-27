"""Thử với nguồn cài sẵn, AI giả và hồ sơ tại máy. Không cần tài khoản hay mạng."""

import json
import urllib.error
from dataclasses import replace
from datetime import date
from types import SimpleNamespace

import pytest
from test_gemini import SCHEMA, assistant
from test_investigate import LOW, NEAR, TWIN, offline, scene  # noqa: F401
from test_record import READY, Scripted
from test_record import saved as saved_case

from neo_timeline import grade, investigate, record, story, webcheck
from neo_timeline.ai import AIError, Assistant

DAY = date(2026, 12, 24)
saved = saved_case


@pytest.mark.parametrize("bad", [
    "## Tại sao?\n- Cả nhóm dậy muộn.",
    "### Kịch bản 2: Hồ\nĐi thăm hồ.\n## Chuỗi nguyên nhân\n- Trời mưa.",
    "### Kịch bản 1: Hồ\n\n### Kịch bản 2: Chợ\nĐi chợ.",
    "### Kịch bản 1: Hồ\n   \n## Tại sao?\nCả nhóm đi muộn.",
    "### Kịch bản 1: Hồ\n![Sơ đồ](x.svg)\nKhung giờ và địa hình\n- Đến lúc 8h [M1]\n**Trước chuyến đi**",
    "### Kịch bản 1: Hồ\n- Ai đi? [G1]\n  - 50%: hai người",
    "### Kịch bản 1: Hồ\nYếu tố làm kịch bản thay đổi:\n- Vé đắt [K1]",
])
def test_no_story_is_detected_before_any_judge_is_called(bad):
    assert not grade.told(bad)
    with pytest.raises(grade.NoStory, match="kịch bản 1"):
        grade.grade(bad, [], SimpleNamespace(ask=lambda *args: pytest.fail("không được gọi AI")))


def test_blocked_tape_also_filters_old_rows_and_already_opened_pages():
    banned = "https://m.BLOG.vn./bai"
    good = "https://other.vn/bai"
    store = {"k": {"so_lan": 3, "nguon": [{"url": banned, "trang": "đáp án"}, {"url": good}]}}
    tape = record.Tape(store=store, open_page=lambda url: "nội dung")
    assert tape.page(banned) and tape.shelf("k") == store["k"]
    tape.refuse([webcheck.domain("https://WWW.blog.VN./bai")])
    assert tape.page(banned) is None and tape.page("https://blog.vn/new") is None
    assert tape.shelf("k") == {"so_lan": 0, "nguon": [{"url": good}]}
    assert "đáp án" not in str(tape.kept) and len(store["k"]["nguon"]) == 2
    assert tape.page(good) and tape.page("https://notblog.vn")


def test_redirect_is_checked_before_resolving_the_destination(monkeypatch):
    monkeypatch.setattr(webcheck, "_public", lambda url: pytest.fail("không được phân giải trang bị chặn"))
    block = ("blog.vn",)
    assert webcheck.page_text("https://blog.vn", blocked=block) is None
    with pytest.raises(urllib.error.URLError, match="chuyển hướng"):
        webcheck._PublicOnly(block).redirect_request(None, None, 302, "", {}, "https://m.blog.vn./secret")


def test_cache_separates_search_policies_in_both_directions(tmp_path, monkeypatch):
    ai = Assistant(tmp_path)
    calls = []

    def respond(*args):
        calls.append(ai.blocked)
        return {"lượt": len(calls)}, 0.01, {}

    monkeypatch.setattr(ai, "_call", respond)
    plain = ai.key("q", {}, False, ())
    for block, expected in [((), 1), (("a.vn", "b.vn"), 2), (("b.vn", "a.vn", "b.vn"), 2), (("a.vn",), 3), ((), 1)]:
        ai.blocked = block
        assert ai.ask("q", {}, web=True)["lượt"] == expected
        assert ai.key("q", {}, False, ()) == plain
    assert len(calls) == 3
    assert record.shelf_path(tmp_path, ["a.vn", "b.vn"]) == record.shelf_path(tmp_path, ["b.vn", "a.vn", "a.vn"])


def test_gemini_does_not_search_if_filter_is_missing(tmp_path):
    for provider in ("gemini", "claude"):
        ai, sent = assistant(tmp_path, [], NEO_TIM_MANG=provider)
        ai.blocked = ("blog.vn",)
        with pytest.raises(AIError):
            ai.ask("tra", SCHEMA, web=True)
        assert not sent and not ai.searcher.asked


def test_blocked_run_uses_private_shelf_and_replays_without_ordinary_cache(saved, tmp_path, monkeypatch):
    folder, data = saved
    normal = data / record.SHELF
    normal.parent.mkdir()
    normal.write_text("ngăn thường không được đụng đến", encoding="utf-8")
    monkeypatch.setattr(record.Tape.__init__, "__defaults__", READY)
    ai = Scripted(tmp_path / "ai")
    ai.blocked = ("gan.vn",)
    dossier, _ = record.run(folder, DAY, [NEAR, TWIN, LOW], data, ai, say=lambda _: None)
    assert all(s.url != "https://gan.vn" for s in dossier.fares)
    assert normal.read_text(encoding="utf-8") == "ngăn thường không được đụng đến"
    assert record.shelf_path(data, ai.blocked).is_file()
    monkeypatch.setattr(Assistant, "_call", None)
    old, new, diff = record.replay(folder)
    assert diff == [] and old["chan"] == ["gan.vn"]
    assert record.ranking(old) == (new, True)


def test_full_ranking_survives_save_and_tail_changes_are_visible(saved, tmp_path, monkeypatch):
    folder, data = saved
    places = [replace(NEAR, id=k, name=k) for k in "ABCDEF"]
    scores = [0.27, 0.20, 0.18, 0.13, 0.12, 0.10]
    dossier = SimpleNamespace(case=SimpleNamespace(day=DAY, starts=[]), maps={}, log=[], wobble=0,
                              answer=SimpleNamespace(places=list(zip(places, scores))))
    keep = folder / record.FOLDER
    record.save(keep, folder, DAY, places, data, Assistant(tmp_path), 0, record.Tape(), dossier, "Báo cáo")
    monkeypatch.setattr(investigate, "investigate", lambda *args: dossier)
    monkeypatch.setattr(investigate, "report", lambda *args: "Báo cáo")
    old, new, diff = record.replay(folder)
    assert not diff and len(old["xac_suat"]) == 4 and new["E"] == 0.12
    assert record.ranking(old) == (new, True)
    dossier.answer.places[-2:] = [(places[4], 0.115), (places[5], 0.105)]
    assert record.replay(folder)[2] == ["Thứ tự hoặc xác suất địa điểm đã thay đổi."]
    old["bang_day_du"][4]["ten"] = "tên sửa"
    with pytest.raises(ValueError, match="dấu kiểm tra"):
        record.ranking(old)
    del old["bang_day_du"], old["dau_bang"], old["chan"]
    (keep / "thiet_lap.json").write_text(json.dumps(old), encoding="utf-8")
    assert not record.replay(folder)[2]  # bản cũ chỉ kiểm được bốn hạng đầu


def test_repeat_keeps_fifth_place_and_does_not_treat_a_truncated_row_as_zero(tmp_path, monkeypatch):
    def rows(ids, values):
        return [(SimpleNamespace(id=i, name=i), x) for i, x in zip(ids, values, strict=True)]

    answers = iter([rows("ABCDEF", [.27, .20, .18, .13, .12, .10]), rows("EABFDC", [.75, .09, .06, .05, .03, .02])])

    def run(*args):
        return SimpleNamespace(answer=SimpleNamespace(places=next(answers)), leads=[], searched=set()), "ok"

    monkeypatch.setattr(record, "run", run)
    report, _ = record.repeat(tmp_path, DAY, [], tmp_path, Assistant, 2, say=lambda _: None)
    assert "| 1 | 12.0%" in report and "E trung bình 43.5%" in report
    partial = [({"A": .1}, True, 1, 0), ({"E": 1.0}, True, 1, 0)]
    report = record.spread_report(partial, {"A": "A", "E": "E"})
    assert "không rõ" in report and "chưa đo được" in report and "trung bình" not in report


def test_tour_requires_names_in_quote_and_does_not_prove_the_person_went_there():
    dossier = investigate.Dossier(case=SimpleNamespace(starts=[NEAR]))
    quote = "8h đi Hồ Sen, 10h tới Chợ Vải."
    row = {"url": "https://tour.vn", "cau_trich": quote, "diem": ["Chợ Vải", "Hồ Sen", "Bến Đò"]}
    ai = SimpleNamespace(ask=lambda *args, **kwargs: {"lich_trinh": [row]})
    story.tour(dossier, NEAR, ai, lambda _: None, lambda _: webcheck.plain(quote + " Bến Đò."))
    assert "→" not in dossier.listing(NEAR.id) and "chưa rõ thứ tự" in dossier.listing(NEAR.id)
    assert set(story._others(dossier, NEAR)) == {"Hồ Sen", "Chợ Vải"} and not story._others(dossier, TWIN)
    assert not story._many_stops(dossier, TWIN)
    dossier.add("M", "giờ phù hợp")
    dossier.add("K", "tôi đã ghé chợ")
    draft = {"tom_tat": "", "yeu_to": [], "dien_bien": [
        scene("9h", "Đi chợ", *basis, chac=story.SURE) for basis in [("T1",), ("T1", "M1"), ("K1",)]
    ]}
    dossier.stories[NEAR.id] = story._clean(dossier, NEAR, draft)
    assert [s["chac"] for s in draft["dien_bien"]] == [story.GUESS, story.GUESS, story.SURE]
    assert "chỉ là đoán; suy đoán: T1" in "\n".join(story.lines(dossier, NEAR))
    assert story._tour_stops(["Hồ Sen", "Chợ Vải"], quote) == (("Hồ Sen", "Chợ Vải"), True)
    assert not story._tour_stops(["Hồ Sen", "Chợ Vải"], quote + " Quay lại Hồ Sen.")[1]
    assert story._tour_stops(["Huế"], "Giá đã gồm thuế.")[0] == ()


def test_ambiguous_or_empty_answer_does_not_get_a_score():
    report = "### Kịch bản 1: Hồ\nĐi chơi.\n- Ăn ở đâu? [G1]\n  - 50%: quán\n- Ngủ ở đâu? [G2]\n"
    with pytest.raises(ValueError, match="nhiều câu"):
        grade.trust(report, [{"cau": "ở đâu", "dung": "quán"}])
    with pytest.raises(ValueError, match="không có lựa chọn"):
        grade.trust(report, [{"cau": "ngủ ở đâu", "dung": grade.OUTSIDE}])


@pytest.mark.parametrize("bad", [
    [{"id": "a", "p": .7}, {"id": "a", "p": .3}],
    [{"id": "a", "p": .4}, {"id": "b", "p": .6}],
    [{"id": "a", "p": .8}],
    [{"id": "a", "p": float("nan")}],
    [{"id": "a", "p": True}],
])
def test_invalid_complete_ranking_is_rejected(bad):
    with pytest.raises(ValueError):
        record.ranking({"xac_suat": {x["id"]: x["p"] for x in bad}, "bang_day_du": bad})


def test_no_zero_price_when_gemini_model_or_usage_is_unknown(tmp_path):
    from test_gemini import GOOD, google

    from neo_timeline import ai, gemini

    replies = [google(GOOD), google(GOOD)]
    del replies[1]["usage"]
    client, _ = assistant(tmp_path, replies, NEO_GEMINI_MODEL="model-ngoai")
    client.agent(0).ask("một", SCHEMA)
    highest = max(x[0] for x in gemini.PRICES.values())
    assert client.cost == pytest.approx(highest)
    client.ask("hai", SCHEMA)
    assert client.cost == pytest.approx(highest + ai.TALK_COST)
    assert "không báo số token" in ai.guessed_cost(client) and "chưa biết giá" in ai.guessed_cost(client)
