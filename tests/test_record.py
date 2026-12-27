import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_investigate import GOOD, LOW, MAP, NEAR, PAGES, ROUTES, TRIP, TWIN, FakeAI, offline, price  # noqa: F401

from neo_timeline import record, roads
from neo_timeline.ai import AIError, Assistant
from neo_timeline.places import MOUNTAIN, Place


READY = (None, PAGES.get, lambda lat, lon: 777, None, lambda place, cache: MAP if place.id == "gan" else None, Path("data"))


class Scripted(Assistant):
    """Assistant thật, chỉ thay lượt gọi ra ngoài bằng AI giả của bộ thử điều tra."""

    def __init__(self, cache, found=GOOD, broken="", blocked=(), unpriced=""):
        super().__init__(cache)
        self.fake, self.broken, self.blocked, self.unpriced = FakeAI(found), broken, blocked, unpriced

    def _call(self, prompt, schema, web, images):
        if self.broken and self.broken in prompt:
            raise AIError("quá tải")
        if self.unpriced:
            self.guess(0.01, self.unpriced)
        return self.fake.ask(prompt, schema, web=web, images=images), 0.01, {"nghi": "Trời lạnh nên chờ nhau."}


@pytest.fixture
def saved(tmp_path):
    folder, data = tmp_path / "vu", tmp_path / "data"
    folder.mkdir()
    for number, text in enumerate(TRIP, 1):
        (folder / f"{number:02d}.txt").write_text(text, encoding="utf-8")
    (data / "weather").mkdir(parents=True), (data / "roads").mkdir()
    (data / "weather" / "2026-12-23.json").write_text("{}", encoding="utf-8"), (data / "roads" / "21.000_105.500.json").write_text("{}", encoding="utf-8")
    return folder, data


def go(folder, data, tmp_path, monkeypatch, **more):
    monkeypatch.setattr(record.Tape.__init__, "__defaults__", READY)
    ai = Scripted(tmp_path / "ai", **more)
    return record.run(folder, date(2026, 12, 24), [NEAR, TWIN, LOW], data, ai, say=lambda _: None)


def kept(folder):
    return json.loads((folder / "ho_so" / "thiet_lap.json").read_text(encoding="utf-8"))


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


def test_stored_sources_from_a_banned_site_are_hidden_from_this_case_only(saved, tmp_path, monkeypatch):
    folder, data = saved
    (folder / "04.txt").write_text("có bậc thang đá", encoding="utf-8")
    trail = "từ bãi xe leo bậc thang đá xanh lên đền trên, chiều sang hang sâu"
    for url, text in (("https://ve.cam.vn/gia", PAGES["https://gan.vn"]), ("https://cam.vn/ke", trail)):
        monkeypatch.setitem(PAGES, url, text)
    story_page = {"cau_trich": trail, "url": "https://cam.vn/ke"}
    monkeypatch.setattr(FakeAI, "signs", [story_page | {"noi": "gan", "muc": "khớp rõ", "giai_thich": ""}])
    monkeypatch.setattr(FakeAI, "inside", [story_page | {"ten": "Đền Trên"}])
    monkeypatch.setattr(FakeAI, "tours", [story_page | {"diem": ["đền trên", "hang sâu"]}])
    go(folder, data, tmp_path, monkeypatch, found=[price("Núi Gần", 60000, "người lớn 60.000 đồng một lượt", "https://ve.cam.vn/gia")])
    before = json.loads((data / record.SHELF).read_text(encoding="utf-8"))
    banned = {key: rows for key, entry in before.items() if (rows := [r for r in entry["nguon"] if "cam.vn" in r["url"]])}
    assert {key.split("|")[0] for key in banned} >= {NEAR.spot, "ben_trong", "lich_trinh"} and len(banned) == 4  # đủ cả bốn ngăn của kho
    for entry in before.values():
        entry["so_lan"] = record.sources.PATIENCE  # các vụ trước đã tra đủ, nên không cấm thì chỉ dùng kho
    (data / record.SHELF).write_text(json.dumps(before), encoding="utf-8")
    for name in ("signs", "inside", "tours"):
        monkeypatch.setattr(FakeAI, name, [])

    def again(number, *blocked):
        monkeypatch.setattr(record.Tape.__init__, "__defaults__", READY)
        ai = Scripted(tmp_path / f"ai_{number}", blocked=blocked)
        dossier, text = record.run(folder, date(2026, 12, 24), [NEAR, TWIN, LOW], data, ai, say=lambda _: None)
        return dossier, text + "".join(prompt for prompt, *_ in ai.fake.prompts)

    dossier, seen = again(1, "cam.vn")
    assert "cam.vn" not in seen + (folder / "ho_so" / "mang.json").read_text(encoding="utf-8")
    assert "gan" in dossier.searched and "gan" in dossier.leads[-1].searched and "gan" in dossier.inside and dossier.toured_rows
    assert json.loads((data / record.SHELF).read_text(encoding="utf-8")) == before  # vụ có cấm dùng kho riêng, bắt đầu từ trống
    own = record.shelf_path(data, ["cam.vn"]).read_text(encoding="utf-8")
    assert "cam.vn" not in own and json.loads(own)[NEAR.spot]["so_lan"] == 1 and "https://gan.vn" in own
    dossier, seen = again(2)  # vụ sau không cấm thì vẫn dùng lại được nguồn cũ
    assert "https://ve.cam.vn/gia" in seen and "https://cam.vn/ke" in seen and "gan" not in dossier.searched


def test_a_place_that_lost_a_source_to_a_ban_is_looked_up_again_and_the_store_is_not_touched():
    bad, good = {"url": "https://m.cam.vn/a"}, {"url": "https://khongcam.vn/a"}
    store = {"lẫn": {"so_lan": 3, "nguon": [bad, good]}, "chỉ trang cấm": {"so_lan": 3, "nguon": [bad]}, "tra không ra": {"so_lan": 2, "nguon": []}}
    tape = record.Tape(store=store)
    tape.refuse(["cam.vn"])
    assert [tape.shelf(key) for key in (*store, "chưa tra")] == [{"so_lan": n, "nguon": rows} for n, rows in ((0, [good]), (0, []), (2, []), (0, []))]
    assert store["lẫn"]["nguon"] == [bad, good] and store["chỉ trang cấm"] == {"so_lan": 3, "nguon": [bad]}


def test_runs_with_a_ban_are_replayed_from_new_records_and_from_old_ones(saved, tmp_path, monkeypatch):
    folder, data = saved
    go(folder, data, tmp_path, monkeypatch, blocked=("cam.vn",))
    assert kept(folder)["chan"] == ["cam.vn"] and record.replay(folder)[2] == []
    now = Assistant.key
    with monkeypatch.context() as past:  # mã cũ không đưa danh sách cấm vào khoá, và không ghi ba mục mới
        past.setattr(Assistant, "key", lambda self, *asked: now(SimpleNamespace(model=self.model, effort=self.effort, blocked=()), *asked))
        go(folder, data, tmp_path / "khac", monkeypatch, blocked=("cam.vn",))
    old = {k: v for k, v in kept(folder).items() if k not in ("chan", "bang_day_du", "dau_bang")}
    (folder / "ho_so" / "thiet_lap.json").write_text(json.dumps(old), encoding="utf-8")
    assert record.replay(folder)[2] == []


def test_the_record_keeps_every_place_in_order_and_unrounded(saved, tmp_path, monkeypatch):
    folder, data = saved
    hills = [Place(f"nui-{n}", f"Núi {n}", 21.1 + n / 20, 105.2, 900 + 30 * n, MOUNTAIN, 1) for n in range(6)]
    for hill in hills:
        monkeypatch.setitem(ROUTES, hill.id, (42, 1.0))
    monkeypatch.setattr(record.Tape.__init__, "__defaults__", READY)
    dossier, _ = record.run(folder, date(2026, 12, 24), [NEAR, TWIN, LOW, *hills], data, Scripted(tmp_path / "ai"), say=lambda _: None)
    settings = kept(folder)
    table = settings["bang_day_du"]
    assert table == [{"id": p.id, "ten": p.name, "lat": p.lat, "lon": p.lon, "p": x} for p, x in dossier.answer.places]
    chances = [row["p"] for row in table]
    assert len(table) > 6 and chances == sorted(chances, reverse=True) and sum(chances) == pytest.approx(1, abs=1e-12)
    assert list(settings["xac_suat"].items()) == [(row["id"], row["p"]) for row in table[:4]]
    _, new, changed = record.replay(folder)
    assert changed == [] and new == {row["id"]: row["p"] for row in table}


def test_a_place_slipping_to_rank_five_is_not_measured_as_a_fall_to_zero(tmp_path, monkeypatch):
    rounds = [  # nơi "x" đứng thứ tư, rồi thứ năm với 12%, rồi lại thứ tư
        {"a": 0.30, "b": 0.28, "c": 0.28, "x": 0.14},
        {"d": 0.25, "e": 0.24, "f": 0.23, "g": 0.16, "x": 0.12},
        {"h": 0.25, "i": 0.24, "j": 0.22, "x": 0.15, "k": 0.14},
    ]

    def run(*args):
        places = [(SimpleNamespace(id=id_, name=id_.upper()), chance) for id_, chance in rounds.pop(0).items()]
        return SimpleNamespace(searched=set(), leads=[], answer=SimpleNamespace(places=places)), "báo cáo"

    monkeypatch.setattr(record, "run", run)
    table, _ = record.repeat(tmp_path, date(2026, 12, 24), [], tmp_path, Assistant, 3, say=lambda _: None)
    lines = table.splitlines()
    assert lines[0].startswith("| Lượt | X |") and [line.split(" | ")[1] for line in lines[2:5]] == ["14.0%", "12.0%", "15.0%"]
    assert "X trung bình 13.7%, lượt xa nhất cách trung bình 1.7 điểm phần trăm" in lines[-1] and lines[-1].endswith(": đạt.")


def test_a_record_that_kept_only_four_places_says_unknown_instead_of_zero():
    whole, cut = {"a": 0.5, "b": 0.2, "c": 0.15, "d": 0.1, "e": 0.05}, {"b": 0.15, "c": 0.14, "d": 0.13, "e": 0.12}
    names = {key: key.upper() for key in whole}
    lines = record.spread_report([(whole, True, 5, 0.5), (cut, True, 5, 0.5)], names).splitlines()
    assert lines[2].startswith("| 1 | 50.0% | 20.0% |") and lines[3].startswith("| 2 | không rõ | 15.0% |")
    assert all("1/2 lượt không rõ A được bao nhiêu, nên chưa đo được độ lệch" in line for line in lines[-2:])
    lines = record.spread_report([(whole, True, 5, 0.5), ({"b": 0.6, "c": 0.4}, True, 5, 0.5)], names).splitlines()
    assert lines[3].startswith("| 2 | 60.0% |") and "| 0.0% |" in lines[3]  # bảng này đủ mọi nơi, nên vắng mặt đúng là 0%


def test_an_estimated_cost_is_marked_everywhere_it_is_shown(saved, tmp_path, monkeypatch):
    folder, data = saved
    monkeypatch.setattr(record.Tape.__init__, "__defaults__", READY)
    why, said = "chưa biết giá của gemini-la nên tính theo giá cao nhất trong bảng giá", []
    table, text = record.repeat(
        folder, date(2026, 12, 24), [NEAR, TWIN, LOW], data, lambda cache: Scripted(cache, unpriced=why), 2, say=said.append
    )
    [line] = [line for line in text.splitlines() if line.startswith(record.COST_LINE)]
    assert f"USD là ước tính vì {why}." in line and table.endswith(f"\nCột USD có phần chỉ là ước tính, vì {why}.")
    assert sum(why in message for message in said) == 2 and why in (folder / "suy_nghi.md").read_text(encoding="utf-8")
    assert record.replay(folder)[2] == []
    table, text = record.repeat(folder, date(2026, 12, 24), [NEAR, TWIN, LOW], data, Scripted, 2, say=said.append)
    assert "ước tính vì" not in text and "ước tính" not in table and text.splitlines()[-1].endswith(" USD theo giá API.")
