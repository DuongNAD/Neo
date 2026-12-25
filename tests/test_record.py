import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_investigate import GOOD, LOW, MAP, NEAR, PAGES, TRIP, TWIN, FakeAI, offline  # noqa: F401

from neo_timeline import record, roads
from neo_timeline.ai import AIError, Assistant


READY = (None, PAGES.get, lambda lat, lon: 777, None, lambda place, cache: MAP if place.id == "gan" else None, Path("data"))


class Scripted(Assistant):
    """Assistant thật, chỉ thay lượt gọi ra ngoài bằng AI giả của bộ thử điều tra."""

    def __init__(self, cache, found=GOOD, broken=""):
        super().__init__(cache)
        self.fake, self.broken = FakeAI(found), broken

    def _call(self, prompt, schema, web, images):
        if self.broken and self.broken in prompt:
            raise AIError("quá tải")
        return self.fake.ask(prompt, schema, web=web, images=images), 0.01, {"nghi": "Trời lạnh nên chờ nhau."}


@pytest.fixture
def saved(tmp_path):
    folder, data = tmp_path / "vu", tmp_path / "data"
    folder.mkdir()
    for number, text in enumerate(TRIP, 1):
        (folder / f"{number:02d}.txt").write_text(text, encoding="utf-8")
    (data / "weather").mkdir(parents=True), (data / "roads").mkdir()
    (data / "weather" / "2026-12-23.json").write_text("{}"), (data / "roads" / "21.000_105.500.json").write_text("{}")
    return folder, data


def go(folder, data, tmp_path, monkeypatch, **more):
    monkeypatch.setattr(record.Tape.__init__, "__defaults__", READY)
    ai = Scripted(tmp_path / "ai", **more)
    return record.run(folder, date(2026, 12, 24), [NEAR, TWIN, LOW], data, ai, say=lambda _: None)


def test_replay_gives_the_same_report_without_asking_anyone(saved, tmp_path, monkeypatch):
    folder, data = saved
    dossier, _ = go(folder, data, tmp_path, monkeypatch)
    monkeypatch.setattr(record.Tape.__init__, "__defaults__", (None, None, None, None, None, None))  # đụng tới mạng là hỏng ngay
    monkeypatch.setattr(Assistant, "_call", None)
    old, new, changed = record.replay(folder)
    assert changed == [] and new == old["xac_suat"] == {p.id: x for p, x in dossier.answer.places[:4]}


def test_thoughts_are_kept_in_order_even_when_the_run_stops_halfway(saved, tmp_path, monkeypatch):
    folder, data = saved
    go(folder, data, tmp_path, monkeypatch)
    text = (folder / "suy_nghi.md").read_text(encoding="utf-8")
    assert "> Trời lạnh nên chờ nhau." in text and text == (folder / "ho_so" / "suy_nghi.md").read_text(encoding="utf-8")
    assert text.index("## Manh mối 1/") < text.index("### Lượt 1") < text.index("## Dựng kịch bản") and "sau vòng cuối: còn phải nghi" in text
    (folder / "suy_nghi.md").unlink()
    with pytest.raises(AIError):
        go(folder, data, tmp_path / "khac", monkeypatch, broken="Đọc manh mối mới")
    assert "**Hỏng:** quá tải" in (folder / "suy_nghi.md").read_text(encoding="utf-8")


def test_failed_ai_call_is_replayed_as_a_failure(saved, tmp_path, monkeypatch):
    folder, data = saved
    go(folder, data, tmp_path, monkeypatch, broken="báo chí, ưu tiên")
    assert record.replay(folder)[2] == []


def test_changed_clue_or_missing_answer_is_reported_instead_of_guessed(saved, tmp_path, monkeypatch):
    folder, data = saved
    go(folder, data, tmp_path, monkeypatch)
    answers = folder / "ho_so" / "ai.json"
    kept = answers.read_text(encoding="utf-8")
    answers.write_text(json.dumps(dict(list(json.loads(kept).items())[1:])), encoding="utf-8")
    with pytest.raises(record.NotRecorded, match="câu trả lời"):
        record.replay(folder)
    answers.write_text(kept, encoding="utf-8")
    (folder / "02.txt").write_text("cao 900 m", encoding="utf-8")
    with pytest.raises(record.NotRecorded, match="manh mối đã đổi"):
        record.replay(folder)


def test_spread_is_judged_against_the_allowed_three_points():
    def table(*chances):
        rows = [({"a": x, "b": 1 - x}, number >= 3, 5, 0.5) for number, x in enumerate(chances)]
        return record.spread_report(rows, {"a": "A", "b": "B"}).splitlines()[-2:]

    everything, settled = table(0.60, 0.80, 0.90, 0.80, 0.82)
    assert "(5)" in everything and "CHƯA đạt" in everything and "(2)" in settled and ": đạt" in settled
    assert "chưa đo được" in table(0.80, 0.81, 0.82)[1]


def test_replay_never_goes_online_for_missing_weather(saved, tmp_path, monkeypatch):
    folder, data = saved
    go(folder, data, tmp_path, monkeypatch)
    monkeypatch.setattr(roads, "load", lambda *a: roads.urllib.request.urlopen("https://router.project-osrm.org"))
    with pytest.raises(record.NotRecorded, match="thời tiết hoặc đường đi"):
        record.replay(folder)


def test_repeat_starts_from_scratch_every_time_and_keeps_each_record(saved, tmp_path, monkeypatch):
    folder, data = saved
    monkeypatch.setattr(record.Tape.__init__, "__defaults__", READY)
    made = []

    def new_ai(cache):
        made.append(Scripted(cache))
        return made[-1]

    table, text = record.repeat(folder, date(2026, 12, 24), [NEAR, TWIN, LOW], data, new_ai, 5, say=lambda _: None)
    assert table.count("còn tra thêm") == 3 and table.count("| đủ trong kho") == 2 and table.count(": đạt") == 2
    assert made[0].calls > made[-1].calls > 0 and text == (folder / "ho_so" / "ket_qua.md").read_text(encoding="utf-8")
    for keep in (folder / "ho_so_lap" / "1", folder / "ho_so_lap" / "4", folder / "ho_so"):
        assert record.replay(folder, keep)[2] == []


def test_shelf_grows_between_runs_and_replay_uses_the_shelf_of_that_time(saved, tmp_path, monkeypatch):
    folder, data = saved
    go(folder, data, tmp_path, monkeypatch)
    store = json.loads((data / record.SHELF).read_text(encoding="utf-8"))
    assert store[NEAR.spot]["so_lan"] == 1 and store[NEAR.spot]["nguon"][0]["gia"] == [60000]
    for entry in store.values():
        entry["nguon"] = []
    (data / record.SHELF).write_text(json.dumps(store), encoding="utf-8")
    assert record.replay(folder)[2] == []


def test_sign_sources_are_shelved_per_clue_and_not_searched_again_once_enough(saved, tmp_path, monkeypatch):
    folder, data = saved
    (folder / "03.txt").write_text("có bậc thang đá", encoding="utf-8")
    seen = [{"noi": "gan", "muc": "khớp rõ", "cau_trich": "có bậc thang đá xanh", "url": "https://bac.vn", "giai_thich": ""}]
    monkeypatch.setattr(FakeAI, "signs", seen)
    searches = []
    for number in range(record.sources.ENOUGH + 1):
        monkeypatch.setattr(record.Tape.__init__, "__defaults__", READY)
        ai = Scripted(tmp_path / f"ai{number}")
        dossier, _ = record.run(folder, date(2026, 12, 24), [NEAR, TWIN, LOW], data, ai, say=lambda _: None)
        searches.append(sum(web for _, web, _ in ai.fake.prompts))
        assert [s.url for s in dossier.leads[0].sources] == ["https://bac.vn"] and dossier.leads[0].sources[0].levels == [0.9] * 3
    assert searches[0] > 0 and searches[-1] == 0
    assert record.replay(folder)[2] == []


def test_old_shelf_entry_is_searched_again_but_keeps_its_sources(tmp_path):
    path = tmp_path / "kho.json"
    path.write_text(json.dumps({"a": {"ngay": "2026-01-01", "so_lan": 3, "nguon": [1]}}), encoding="utf-8")
    assert record.load_shelf(path, date(2026, 3, 1))["a"]["so_lan"] == 3
    assert record.load_shelf(path, date(2026, 12, 24))["a"] == {"ngay": "2026-01-01", "so_lan": 0, "nguon": [1]}


def test_two_cases_running_at_once_do_not_erase_each_other(tmp_path):
    path, place = tmp_path / "kho.json", SimpleNamespace(id="p", spot="21,105", name="Núi")
    dossier = SimpleNamespace(answer=SimpleNamespace(places=[(place, 1.0)]), searched={"p"}, fares=[], leads=[], inside={}, toured_rows=None)
    mine = record.load_shelf(path, date(2026, 3, 1))
    path.write_text(json.dumps({"của vụ kia": {"ngay": "2026-03-01", "so_lan": 1, "nguon": []}}), encoding="utf-8")
    record.save_shelf(path, mine, dossier, date(2026, 3, 1))
    assert set(json.loads(path.read_text(encoding="utf-8"))) == {"của vụ kia", "21,105"}


def test_map_and_chart_images_are_kept_with_the_record(saved, tmp_path, monkeypatch):
    folder, data = saved
    chart = data / "ban_do" / "gan" / "so_do.jpg"
    chart.parent.mkdir(parents=True)
    chart.write_bytes(b"anh")
    go(folder, data, tmp_path, monkeypatch)
    assert (folder / "so_do_gan.svg").read_text(encoding="utf-8").startswith("<svg") and (folder / "ho_so" / "ban_do" / "gan" / "so_do.jpg").exists()
    chart.unlink()
    monkeypatch.setattr(record.Tape.__init__, "__defaults__", (None, None, None, None, None, None))
    assert record.replay(folder)[2] == []
