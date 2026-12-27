import copy
import json
import re
from datetime import date
from types import SimpleNamespace

import pytest

from neo_timeline import causes, places, recheck, roads, trip, weather
from neo_timeline.ai import AIError, Assistant
from neo_timeline.investigate import Dossier, _research, investigate, look_at, read_text, report
from neo_timeline.places import MOUNTAIN, TOWN, Place
from neo_timeline.story import AFTER, DURING, GUESS, Tour, label
from neo_timeline.webcheck import _public, quoted

NEAR = Place("gan", "Núi Gần", 21.1, 105.4, 1000, MOUNTAIN, 1)
TWIN = Place("doi", "Núi Đôi", 21.2, 105.4, 1000, MOUNTAIN, 1)
LOW = Place("thap", "Phố Thấp", 21.0, 105.6, 10, TOWN, 1)
ROUTES = {"gan": (40, 1.0), "doi": (45, 1.0), "thap": (20, 0.5)}
PAGES = {
    "https://gan.vn": "bảng giá vé tham quan núi gần: người lớn 60.000 đồng một lượt",
    "https://doi.vn": "giá vé núi đôi: người lớn 50.000 đồng một lượt",
    "https://bac.vn": "lối lên đền ở núi gần có bậc thang đá xanh",
}
NOTHING = dict.fromkeys(
    ["cau_hoi", "ngay", "tu", "den", "do_cao", "lanh", "suong_mu", "mua", "xuat_phat", "ve", "di_cung", "quay_ve", "xe_di", "chua_toi"]
) | {"da_toi": [], "dung_lai": [], "dau_hieu": [], "khac": []}


def scene(luc, viec, *ma, **more):
    return {
        "phan": DURING, "luc": luc, "o_dau": "không rõ", "ai": "cả nhóm", "viec": viec, "vi_sao": "", "trang_thai": "",
        "chac": "có khả năng", "dua_vao": list(ma), "co_the_khac": "",
    } | more


def offer(name, lat, lon=105.4):
    return {"ten": name, "lat": lat, "lon": lon, "loai": "nui"}


def mark(line, points):
    """Điểm mà người chấm giả cho một dòng `a) cách trả lời`."""
    letter, option = line.strip().split(") ", 1)
    return {"cach": letter, "can_cu": ["K1", "K99"], "phan_tram": next(x for word, x in points.items() if word in option)}


class FakeAI:
    """Trả lời theo kịch bản, và ghi lại mọi câu lệnh để kiểm AI được thấy những gì."""

    cost, calls = 0.0, 0
    guesses: list = []  # mỗi agent đoán một nơi, theo thứ tự
    cross: list = []
    signs: list = []  # kết quả tra các dấu hiệu
    proposed: list = []  # nơi AI đề xuất cho mỗi dấu hiệu
    rarity = "một phần hai mươi tới một phần năm"  # AI cho rằng bao nhiêu phần số nơi có dấu hiệu đó
    tours: list = []  # lịch trình thường gặp tra được
    level = "khớp rõ"  # người chấm thấy nguồn hợp với dấu hiệu tới đâu
    audits: list = []  # lời chê của người soát truyện về Núi Gần, mỗi lần soát một danh sách
    scenes: list = []  # các cảnh AI kể, để trống thì dùng bản mặc định
    ratings: dict = {}  # điểm cho từng cách trả lời, theo một mẩu chữ có trong câu còn bỏ ngỏ
    inside: list = []  # điều tra được về bên trong nơi đến
    album: dict = {}
    names: list = []  # tên riêng đọc được trên biển
    spoken: list = []  # nơi mà lời kể gọi tên
    split: dict = {"tra": [], "hoi_lai": "", "cach_doc": ""}  # điều khác nhau giữa hai nơi khớp gần như nhau
    whole: list = []  # nơi AI đề xuất khi xét mọi manh mối cùng lúc

    def __init__(self, found):
        self.found, self.prompts = found, []

    def agent(self, number):
        helper = copy.copy(self)
        helper.number = number
        return helper

    def ask(self, prompt, schema, *, web=False, images=()):
        self.prompts.append((prompt, web, len(images)))
        keys = schema["properties"].keys()
        if "gia_thuyet" in keys:
            guess = self.guesses[self.number]
            if isinstance(guess, Exception):
                raise guess
            return {"gia_thuyet": [guess], "can_tra": {"manh_moi": "K3", "cau_hoi": "Giá vé thật?"}}
        if "chong" in keys:
            good, fake = {"ma": ["K2"], "ly_do": "lệch độ cao", "nang": "yếu"}, {"ma": ["K99"], "ly_do": "bịa", "nang": "mạnh"}
            return {"chong": [good, fake], "con_thieu": "ảnh ở cổng", "can_tra": None}
        if "van_de" in keys:
            return {"van_de": self.audits.pop(0) if self.audits and "[gan]" in prompt else []}
        if "ten_rieng" in keys:
            return {"ten_rieng": self.names}
        if "noi_nhau" in keys:
            return self.album
        if "khu" in keys:
            return {"khu": self.inside}
        if "tra_loi" in keys:
            blocks = [b.splitlines() for b in re.split(r"\n(?=\d+\. )", prompt.split("Câu hỏi:\n")[1].split("\n\n")[0])]
            found = [(b, points) for b in blocks for word, points in self.ratings.items() if word in b[0]]
            return {"tra_loi": [{"so": int(b[0].split(".")[0]), "lua_chon": [mark(o, points) for o in b[1:]]} for b, points in found]}
        if "xet" in keys:
            return {"xet": self.cross}
        if "do_cao" in keys:
            text = prompt.split("<manh_moi_moi>\n")[1].split("\n</manh_moi_moi>")[0]
            return NOTHING | {"da_toi": [s for s in self.spoken if s["cau"] in text]} | READINGS[text]
        if "manh_moi" in keys and "Xét RIÊNG" in prompt:
            asked = re.findall(r"^- ([KA]\d+): ", prompt.split("Xét RIÊNG")[1], re.M)
            return {"manh_moi": [{"ma": code, "ti_le": self.rarity, "noi": self.proposed} for code in asked]}
        if "suy_luan" in keys:
            return {"suy_luan": "đi về phía bắc", "noi": self.whole}
        if "hoi_lai" in keys:
            return self.split
        if "lich_trinh" in keys:
            return {"lich_trinh": self.tours}
        if "gia_ve" in keys:
            return {"gia_ve": [r for place, r in self.found if place in prompt]}
        if "ap_dung" in str(schema):
            graded = {"ap_dung": "đúng nơi này", "loai": "chính thức", "nam": None, "muc": self.level}
            return {"cham": [{"ma": f"S{i}"} | graded for i in range(1, 9)]}
        if "ket_qua" in keys:
            return {"ket_qua": self.signs}
        if "dien_bien" in keys:
            told = [scene("12h", "rời trường", "K1"), scene("15h", "gặp người lạ", "K99")]
            if "sáng nay" in prompt:  # AI hiểu nhầm: đặt chuyện sáng hôm sau lên trước lúc đi
                told = [scene("9h", "ngủ dậy", "K4"), scene("12h", "rời trường", "K1")]
            told = self.scenes or told
            return {"dien_bien": copy.deepcopy(told), "tom_tat": "Đi rồi về", "yeu_to": [], "diem_yeu": "không rõ"}
        why = {"ten": "chờ đủ người", "thuong_gap": "hay gặp", "can_cu": [{"ma": "K1", "luc": None, "muc": "ủng hộ"}]}
        chain = [{"viec": "đi nhóm", "ma": ["K1"]}, {"viec": "chờ nhau", "ma": []}, {"viec": "tới trễ", "ma": ["K1"]}]
        return {
            "cau_hoi": [{"hoi": "Sao 12h mới đi?", "luc": None, "nguyen_nhan": [why]}],
            "chuoi": [{"buoc": chain}, {"buoc": [{"viec": "bịa", "ma": ["K99"]}, {"viec": "bịa tiếp", "ma": []}]}],
        }


READINGS = {
    "hôm qua đi chơi 12h đến 18h, từ trường": {
        "ngay": "2026-12-23", "tu": 12, "den": 18,
        "xuat_phat": {"cau": "từ trường", "gio_di": None, "noi": [{"ten": "Trường", "lat": 21.0, "lon": 105.5}]},
    },
    "cao 1000 m": {"do_cao": {"met": 1000, "cau": "cao 1000 m"}, "lanh": {"cau": "câu này không hề có"}},
    "thực ra 300 m": {"do_cao": {"met": 300, "cau": "300 m"}},
    "2 xe hết 260k": {
        "ve": {"cau": "2 xe hết 260k", "tong": 260000, "xe": 2, "gui_xe": 10000},
        "khac": [{"cau": "2 xe", "luc": None}],
        "dau_hieu": [{"cau": "hết 260k", "goi_y": "đắt", "loai_noi": {"nui": "hợp", "bien": "hợp", "thi_tran": "khó hợp"}}],
    },
    "có bậc thang đá": {
        "dau_hieu": [{"cau": "có bậc thang đá", "goi_y": "lối lên đền", "loai_noi": {"nui": "hợp", "bien": "hợp", "thi_tran": "khó hợp"}}],
    },
    "ăn mì trên đó, mì ly 25k. Có cây cầu đỏ": {
        "dau_hieu": [
            {"cau": text, "goi_y": "", "loai_noi": {"nui": "không rõ", "bien": "không rõ", "thi_tran": "không rõ"}}
            for text in ("mì ly 25k", "ăn mì trên đó", "Có cây cầu đỏ")
        ],
    },
    "sáng nay 9h mới dậy": {"khac": [{"cau": "sáng nay 9h mới dậy", "luc": "2026-12-24T09:00"}]},
}


def price(place, amount, quote, url):
    return place, {"url": url, "cau_trich": quote, "nguoi_lon": [amount]}


GOOD = [
    price("Núi Gần", 60000, "người lớn 60.000 đồng một lượt", "https://gan.vn"),
    price("Núi Đôi", 50000, "người lớn 50.000 đồng một lượt", "https://doi.vn"),
]


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    calm = [weather.Hour(h, 12, 70, 0, 100, 3) for h in range(24)]
    monkeypatch.setattr(weather, "load", lambda day, places, cache: {p.id: calm for p in places})
    monkeypatch.setattr(roads, "load", lambda lat, lon, places, cache: {p.id: ROUTES[p.id] for p in places})


def run(tmp_path, texts, found=GOOD, agents=0, chart=lambda place: None, fake=FakeAI, **ready):
    for number, text in enumerate(texts, 1):
        (tmp_path / f"{number:02d}.txt").write_text(text, encoding="utf-8")
    fake = fake(found)
    vars(fake).update(ready)
    dossier = investigate(
        tmp_path, date(2026, 12, 24), [NEAR, TWIN, LOW], tmp_path, fake, say=lambda _: None, open_page=PAGES.get, agents=agents,
        height=lambda lat, lon: 1000, chart=chart,
    )
    return dossier, fake


TRIP = ["hôm qua đi chơi 12h đến 18h, từ trường", "cao 1000 m", "2 xe hết 260k"]


def test_finds_place_and_number_of_people_from_raw_clues(tmp_path):
    dossier, fake = run(tmp_path, TRIP)
    assert dossier.answer.places[0][0] == NEAR
    text = report(dossier, fake)
    assert "tiền vé khớp với 4 người" in text and "Sao 12h mới đi?" in text


def test_clues_arrive_one_at_a_time_and_later_ones_are_not_leaked(tmp_path):
    dossier, fake = run(tmp_path, TRIP)
    assert "260k" not in fake.prompts[0][0] and "260k" not in fake.prompts[1][0]
    assert [line.split(":")[0] for line in dossier.history[:3]] == ["sau 01.txt", "sau 02.txt", "sau 03.txt"]


def test_quote_not_in_the_testimony_is_dropped(tmp_path):
    dossier, _ = run(tmp_path, TRIP)
    assert "lanh" not in dossier.raw and any("không có nguyên văn" in line for line in dossier.log)


def test_web_result_without_a_real_quote_changes_nothing(tmp_path):
    lie = [price("Núi Đôi", 60000, "núi đôi người lớn 60.000 đồng", "https://doi.vn"), price("Núi Gần", 60000, "x" * 20, "https://khong.co")]
    dossier, _ = run(tmp_path, TRIP, lie)
    assert dossier.fares == [] and dossier.case.prices == {} and sum(line.startswith("loại,") for line in dossier.log) >= 2


def test_place_with_only_unusable_quotes_is_searched_again_once(tmp_path):
    lie = [{"noi": "gan", "muc": "hợp", "cau_trich": "x" * 20, "url": "https://khong.co", "giai_thich": ""}]
    dossier, fake = run(tmp_path, [*TRIP[:2], "có bậc thang đá"], signs=lie, proposed=[offer("Núi Gần", 21.1)])
    searches = [p for p, web, _ in fake.prompts if web and "Manh mối cần đối chiếu" in p]
    assert len(searches) == 2 and "https://khong.co" not in searches[0] and "https://khong.co" in searches[1]


def test_price_search_never_mentions_the_clue(tmp_path):
    _, fake = run(tmp_path, TRIP)
    searches = [p for p, web, _ in fake.prompts if web]
    assert searches and [(w, p) for p in searches for w in ("260k", "260.000", "260000", "60.000", "2 xe hết") if w in p] == []


def test_sign_sources_are_judged_and_pull_only_part_of_the_way(tmp_path):
    seen = [{"noi": "gan", "muc": "khớp rõ", "cau_trich": "có bậc thang đá xanh", "url": "https://bac.vn", "giai_thich": ""}]
    dossier, _ = run(tmp_path, [*TRIP[:2], "có bậc thang đá"], signs=seen)
    assert dossier.leads[0].sources[0].levels == [0.9] * 3 and dossier.answer.places[0][0] == NEAR
    fit = dossier.case.observations[0]["hop"]
    usual = dossier.case.observations[0]["hop_loai"][MOUNTAIN]
    assert list(fit) == ["gan"] and 1.5 * usual < fit["gan"] < (usual + 0.9) / 2 + 1e-9
    assert "Chất lượng nguồn của các dấu hiệu" in report(dossier, SimpleNamespace(calls=0, cost=0.0))


def test_weak_sign_is_reported_as_not_enough_evidence(tmp_path, monkeypatch):
    monkeypatch.setattr(FakeAI, "level", "hợp")
    seen = [{"noi": "gan", "muc": "hợp", "cau_trich": "có bậc thang đá xanh", "url": "https://bac.vn", "giai_thich": ""}]
    dossier, _ = run(tmp_path, [*TRIP[:2], "có bậc thang đá"], signs=seen)
    seen = dossier.case.observations[0]
    seen["hop"]["gan"] = 1.3 * seen["hop_loai"][MOUNTAIN]
    answer = trip.solve(dossier.case, [NEAR, TWIN, LOW], tmp_path)
    assert any(line.startswith("chưa đủ căn cứ: dấu hiệu") for line in trip.matches(answer, NEAR))


def test_place_ruled_out_after_it_was_searched_does_not_break_the_run(tmp_path, monkeypatch):
    seen = [{"noi": p, "muc": "hợp", "cau_trich": "có bậc thang đá xanh", "url": "https://bac.vn", "giai_thich": ""} for p in ("gan", "doi")]
    solve = trip.solve

    def drop_twin(case, candidates, cache):
        """Khi mọi manh mối đã vào hồ sơ thì Núi Đôi bị loại hẳn."""
        answer = solve(case, candidates, cache)
        if case.prices and sum("hop" in s for s in case.observations):
            answer.places = [(p, x) for p, x in answer.places if p.id != "doi"]
            answer.routes = [r for r in answer.routes if all(p.id != "doi" for p in r.places)]
        return answer

    monkeypatch.setattr(trip, "solve", drop_twin)
    dossier, _ = run(tmp_path, [*TRIP[:2], "có bậc thang đá", TRIP[2]], signs=seen, proposed=[offer("Núi Gần", 21.1), offer("Núi Đôi", 21.2)])
    assert {s.place for s in dossier.leads[0].sources} == {"gan", "doi"} and dossier.answer.places[0][0] == NEAR
    assert "Núi Đôi" not in report(dossier, SimpleNamespace(calls=0, cost=0.0)).split("Chất lượng nguồn của các dấu hiệu")[1].split("##")[0]


def test_two_pieces_of_one_sentence_are_one_sign(tmp_path):
    dossier, _ = run(tmp_path, [*TRIP[:2], "ăn mì trên đó, mì ly 25k. Có cây cầu đỏ"])
    assert [lead.fact.text for lead in dossier.leads] == ["ăn mì trên đó, mì ly 25k.", "Có cây cầu đỏ"]


def test_conflicting_statement_is_kept_next_to_the_first_one(tmp_path):
    dossier, _ = run(tmp_path, [*TRIP, "thực ra 300 m"])
    assert dossier.raw["do_cao"]["met"] == 1000 and dossier.more[0][1]["met"] == 300
    assert dossier.answer.places[0][0] == NEAR


def test_story_step_without_a_real_basis_is_removed(tmp_path):
    dossier, _ = run(tmp_path, TRIP)
    assert [s["viec"] for s in dossier.stories["gan"]["dien_bien"]] == ["rời trường"]


def test_what_happened_after_the_trip_cannot_come_before_it(tmp_path):
    dossier, fake = run(tmp_path, [*TRIP, "sáng nay 9h mới dậy"])
    assert "K4: sáng nay 9h mới dậy (xảy ra 24/12/2026 09:00, SAU chuyến đi)" in dossier.listing()
    assert [s["viec"] for s in dossier.stories["gan"]["dien_bien"]] == ["rời trường"]
    assert "Chưa giúp được gì, nên xem lại: K4." in report(dossier, fake)


def test_pieces_of_one_sentence_count_as_one_basis(tmp_path):
    dossier, _ = run(tmp_path, TRIP)
    assert len(dossier.leads) == 1 and dossier.leads[0].ticket  # không đi tra lại mẩu "hết 260k"
    assert [f.text for f in dossier.facts if f.id[0] == "K"] == ["từ trường", "cao 1000 m", "2 xe hết 260k"]


def test_group_size_from_the_ticket_is_used_for_waiting_too(tmp_path):
    dossier, fake = run(tmp_path, TRIP)
    assert "đi 4 người nên thường phải chờ nhau" in report(dossier, fake)


def test_chain_links_without_a_basis_are_marked_as_guesses(tmp_path):
    dossier, fake = run(tmp_path, TRIP)
    assert len(dossier.chains) == 1
    assert "đi nhóm [K1] → chờ nhau (suy đoán) → tới trễ [K1]" in report(dossier, fake)


def test_web_calls_never_carry_images(tmp_path):
    _, fake = run(tmp_path, TRIP)
    assert all(not (web and images) for _, web, images in fake.prompts)
    with pytest.raises(ValueError):
        Assistant(tmp_path).ask("x", {}, web=True, images=[tmp_path / "a.jpg"])


def test_assistant_caches_answers_and_reports_failure(tmp_path):
    calls = []

    def fake_run(command, **kwargs):
        calls.append(command)
        thought = {"type": "assistant", "message": {"content": [{"type": "thinking", "thinking": "Vé 60 nghìn thì ra 4 người."}]}}
        good = {"type": "result", "structured_output": {"a": 1}, "total_cost_usd": 0.01, "is_error": False}
        events = [{"type": "system"}, thought, good] if len(calls) == 1 else [{"type": "result", "is_error": True, "subtype": "hỏng"}]
        return SimpleNamespace(stdout="\n".join(map(json.dumps, events)), stderr="")

    ai = Assistant(tmp_path, run=fake_run)
    assert ai.ask("hỏi", {}) == ai.ask("hỏi", {}) == {"a": 1} and len(calls) == 1
    assert [e["nghi"] for e in ai.journal] == ["Vé 60 nghìn thì ra 4 người."] * 2  # lấy lại từ bộ nhớ vẫn còn phần suy nghĩ
    assert calls[0][calls[0].index("--tools") + 1] == ""
    with pytest.raises(AIError):
        ai.ask("câu khác", {})
    assert "hỏng" in ai.journal[-1]["loi"]


def test_searching_stops_early_so_the_story_can_still_be_told(tmp_path):
    good = {"type": "result", "structured_output": {"a": 1}, "total_cost_usd": 3.0, "is_error": False}
    ai = Assistant(tmp_path, run=lambda command, **kwargs: SimpleNamespace(stdout=json.dumps(good), stderr=""))
    ai.reserve = 0.4
    ai.ask("tra", {}, web=True)
    with pytest.raises(AIError, match="để dành"):
        ai.ask("tra nữa", {}, web=True)
    assert ai.ask("kể", {}) == {"a": 1}
    with pytest.raises(AIError, match="đã dùng hết"):
        ai.ask("kể nữa", {})


def test_a_verdict_leaning_on_one_page_gets_a_second_source(tmp_path, monkeypatch):
    monkeypatch.setitem(PAGES, "https://nam.vn", "đường lên núi gần lát bậc thang đá xanh từ cổng")
    row = {"noi": "gan", "muc": "khớp rõ", "giai_thich": ""}
    first = row | {"cau_trich": "có bậc thang đá xanh", "url": "https://bac.vn"}
    other = row | {"cau_trich": "lát bậc thang đá xanh từ cổng", "url": "https://nam.vn"}

    class Searcher(FakeAI):
        def ask(self, prompt, schema, **more):
            found = super().ask(prompt, schema, **more)
            return {"ket_qua": [other]} if "nguồn độc lập" in prompt else found

    texts = [*TRIP[:1], "có bậc thang đá"]
    monkeypatch.setattr("neo_timeline.investigate.LEAN", 1.0)
    (tmp_path / "a").mkdir(), (tmp_path / "b").mkdir()
    alone, fake = run(tmp_path / "a", texts, fake=Searcher, signs=[first], rarity="chỉ một hai nơi trong cả vùng")
    assert not any("nguồn độc lập" in p for p, *_ in fake.prompts)
    monkeypatch.setattr("neo_timeline.investigate.LEAN", 0.01)
    backed, fake = run(tmp_path / "b", texts, fake=Searcher, signs=[first], rarity="chỉ một hai nơi trong cả vùng")
    asked = [p for p, *_ in fake.prompts if "nguồn độc lập" in p]
    assert len(asked) == 1 and "https://bac.vn" in asked[0] and "Núi Đôi" in asked[0]
    assert {s.url for lead in backed.leads for s in lead.sources} == {"https://bac.vn", "https://nam.vn"}
    assert backed.wobble < alone.wobble


def test_searches_running_at_the_same_time_are_counted_before_they_are_paid(tmp_path):
    inner = []

    def fake_run(command, **kwargs):
        if len(inner) < 1:  # trong lúc lượt đầu đang chạy thì có lượt thứ hai xin tra
            inner.append("chờ")
            with pytest.raises(AIError, match="để dành"):
                ai.ask("tra thứ hai", {}, web=True)
        return SimpleNamespace(stdout=json.dumps({"type": "result", "structured_output": {"a": 1}, "total_cost_usd": 0.1, "is_error": False}), stderr="")

    ai = Assistant(tmp_path, total=1.0, run=fake_run)
    ai.reserve = 0.75
    ai.ask("tra", {}, web=True)
    assert ai.calls == 1 and inner


def test_report_is_still_written_when_the_last_steps_fail(tmp_path):
    class Broke(FakeAI):
        def ask(self, prompt, schema, *, web=False, images=()):
            if {"chuoi", "xet"} & set(schema["properties"]):
                raise AIError("đã dùng hết 5 USD")
            return super().ask(prompt, schema, web=web, images=images)

    dossier, fake = run(tmp_path, TRIP, fake=Broke)
    text = report(dossier, fake)
    assert "Báo cáo còn thiếu:** phần hỏi tại sao" in text and "phần đối chiếu bằng chứng" in text and "### Kịch bản 1" in text


def test_quote_check_and_private_addresses():
    assert quoted("Người lớn  60.000 đồng", "vé người lớn 60.000 đồng") and not quoted("vé", "vé")
    assert not _public("http://127.0.0.1/") and not _public("file:///etc/passwd")


def test_label_says_what_a_step_rests_on():
    assert [label(b) for b in (["K1"], ["A1"], ["K1", "T2"], ["K1", "M3"], ["K1", "G1"])] == [
        "lời kể", "ảnh", "tra được", "suy đoán", "suy đoán",
    ]


def test_new_place_gets_its_height_looked_up_and_duplicates_are_skipped():
    found = places.add_new(
        [NEAR], [{"ten": "Mới", "lat": 21.5, "lon": 105.0}, {"ten": "Trùng", "lat": 21.101, "lon": 105.4}, {"ten": "Ngoài", "lat": 48, "lon": 2}],
        height=lambda lat, lon: 777,
    )
    assert [(p.name, p.elevation) for p in found] == [("Mới", 777)]


def idea(name, lat, lon, **more):
    return {"ten": name, "lat": lat, "lon": lon, "loai": "nui", "vi_sao": "hợp", "dua_vao": ["K1"], "nghi_sai": []} | more


def test_agents_guess_blindly_and_votes_do_not_change_the_odds(tmp_path):
    (tmp_path / "a").mkdir(), (tmp_path / "b").mkdir()
    alone, _ = run(tmp_path / "a", TRIP)
    wrong = [idea("Phố Thấp", 21.0, 105.6)] * 3  # cả nhóm cùng sai như nhau
    group, fake = run(tmp_path / "b", TRIP, agents=3, guesses=wrong)
    assert group.group.votes() == {"Phố Thấp": 3}
    assert group.answer.places[0][0] == alone.answer.places[0][0] == NEAR
    blind = [p for p, _, _ in fake.prompts if "thám tử trong nhóm" in p]
    assert len(blind) == 3 and len(set(blind)) == 3 and not any("60.000" in p or "%" in p for p in blind)
    text = report(group, fake)
    assert "Phố Thấp 3/3" in text and "lệch độ cao" in text and "bịa" not in text.split("Phản biện")[1].split("##")[0]


def test_one_failing_agent_does_not_stop_the_others(tmp_path):
    group, fake = run(tmp_path, TRIP, agents=2, guesses=[AIError("quá tải"), idea("Núi Gần", 21.1, 105.4)])
    assert group.group.votes() == {"Núi Gần": 1} and "quá tải" in report(group, fake)


def test_doubted_evidence_needs_a_real_opposing_line(tmp_path):
    base = {"kieu": "nhớ nhầm", "giai_thich": "lệch nhau"}
    cross = [
        base | {"ma": "K2", "doi_chieu": ["K3"], "co_the_la": "khoảng 777 m"},
        base | {"ma": "K1", "doi_chieu": ["K99"], "co_the_la": None},
        base | {"ma": "K1", "doi_chieu": ["K1"], "co_the_la": None},
    ]
    dossier, fake = run(tmp_path, TRIP, cross=cross)
    assert [d["ma"] for d in dossier.doubts] == ["K2"] and dossier.doubts[0]["tu_tinh"]
    assert "## Kiểm lại bằng chứng" in report(dossier, fake)


def flaw(level, steps, codes=()):
    return {"noi": "gan", "buoc": steps, "ma": list(codes), "nang": level, "noi_dung": "đi một mình thì đổi lái với ai", "sua": "thêm người ngồi sau"}


def test_story_with_a_contradiction_is_rewritten_once_and_the_better_one_kept(tmp_path):
    dossier, fake = run(tmp_path, TRIP, audits=[[flaw("mâu thuẫn", [1])], []])
    drafts = [p for p, _, _ in fake.prompts if "nơi đến đúng là Núi Gần, hãy kể" in p]
    assert len(drafts) == 2 and "đổi lái với ai" in drafts[1] and "đổi lái với ai" not in drafts[0]
    assert not any(i.by == "AI" for i in dossier.issues["gan"])


def test_complaint_that_points_at_nothing_is_ignored(tmp_path):
    dossier, fake = run(tmp_path, TRIP, audits=[[flaw("mâu thuẫn", [9], ["K99"])]])
    assert not any(i.by == "AI" for i in dossier.issues["gan"])
    assert "Câu chuyện có hợp lý không" in report(dossier, fake)


def test_later_events_may_only_appear_after_the_trip(tmp_path):
    told = [scene("9h hôm sau", "ngủ dậy muộn", "K4", phan=AFTER), scene("12h", "rời trường", "K1")]
    dossier, _ = run(tmp_path, [*TRIP, "sáng nay 9h mới dậy"], scenes=told)
    assert [s["viec"] for s in dossier.stories["gan"]["dien_bien"]] == ["rời trường", "ngủ dậy muộn"]


MAP = {
    "khu": [
        {"ten": "", "loai": "bãi xe", "lat": 21.1, "lon": 105.4, "cao": None},
        {"ten": "Đền Trên", "loai": "đền, chùa, nhà thờ", "lat": 21.103, "lon": 105.4, "cao": 1100},
        {"ten": "Đền Xa", "loai": "đền, chùa, nhà thờ", "lat": 21.094, "lon": 105.4, "cao": 1200},
        {"ten": "Quán Ngon", "loai": "chỗ ăn", "lat": 21.1002, "lon": 105.4, "cao": None},
    ],
    "duong": [
        {"loai": "steps", "diem": [[21.1, 105.4], [21.103, 105.4]]},
        {"loai": "steps", "diem": [[21.1, 105.4], [21.097, 105.401], [21.094, 105.4]]},
    ],
}


def only_near(place):
    return MAP if place.id == "gan" else None


def test_map_of_the_place_raises_questions_that_become_marked_guesses(tmp_path):
    ratings = {"đi cùng nhau": {"luôn đi cùng": 10, "một số người ở lại chờ": 70, "ngay từ đầu": 5}, "ăn gì chưa": {"chưa ăn": 40, "ăn nhẹ": 35, "đủ bữa": 20}}
    told = [scene("14h", "leo đền đầu", "K1", "G1", o_dau="Đền Trên", ai="cả nhóm 4 người", chac="gần như chắc"),
            scene("15h", "leo tiếp", "M1", "G1", o_dau="Đền Xa", ai="2 người", chac="gần như chắc")]
    dossier, fake = run(tmp_path, TRIP, chart=only_near, ratings=ratings, scenes=told)
    guess = next(f for f in dossier.facts if f.id == "G1")
    assert guess.place == "gan" and "một số người ở lại chờ còn số khác đi tiếp khu nữa (59%)" in guess.text and "chưa biết (18%)" in guess.text
    assert "CHƯA NGÃ NGŨ" not in guess.text and dossier.guesses["gan"][0][2][0].basis == ["K1"]  # mã bịa K99 bị bỏ
    assert [s["chac"] for s in dossier.stories["gan"]["dien_bien"]] == ["gần như chắc", "có khả năng"]  # cảnh sau không có lời kể hay ảnh
    assert not any("người" in i.text for i in dossier.issues["gan"])  # 2 trong 4 người đi tiếp không phải là mâu thuẫn
    text = report(dossier, fake)
    story = text.split("### Kịch bản 1")[1].split("### Kịch bản 2")[0]
    assert "- Tới nơi khoảng" in story and "- Chỗ dừng chân đầu tiên là bãi xe" in story and "chỗ ăn gần nhất là Quán Ngon" in story  # khung do mã nguồn ghi
    assert "phải xuống lại bãi xe" in text and "so_do_gan.svg" in text and "[suy đoán]" not in text
    assert "K1" in text.split("Mỗi manh mối dùng vào việc gì")[1]


def test_facts_about_another_place_are_kept_out_of_a_story(tmp_path):
    _, fake = run(tmp_path, TRIP, chart=only_near)
    prompts = {name: next(p for p, _, _ in fake.prompts if f"nơi đến đúng là {name}" in p and "kể lại theo từng cảnh" in p) for name in ("Núi Gần", "Núi Đôi")}
    assert "Đền Trên" in prompts["Núi Gần"] and "Đền Trên" not in prompts["Núi Đôi"] and "Núi Gần:" not in prompts["Núi Đôi"]
    assert "theo lời kể, cả chuyến từ 12h đến 18h" in prompts["Núi Đôi"] and "ăn trưa" in prompts["Núi Đôi"]


def test_inside_search_keeps_only_real_quotes_and_never_mentions_the_clues(tmp_path):
    rows = [
        {"ten": "Đền Trên", "cau_trich": "lối lên đền ở núi gần có bậc thang đá xanh", "url": "https://bac.vn"},
        {"ten": "Đền Xa", "cau_trich": "câu này trang không hề có", "url": "https://bac.vn"},
    ]
    dossier, fake = run(tmp_path, TRIP, chart=only_near, inside=rows)
    assert [f.text for f in dossier.facts if f.id[0] == "T" and f.source == "https://bac.vn"] == [f'Núi Gần, Đền Trên: "{rows[0]["cau_trich"]}"']
    search = next(p for p, web, _ in fake.prompts if web and "bên trong khu" in p)
    assert "Đền Xa" in search and not any(word in search for word in ("260", "trường", "12h"))


def test_photos_in_a_row_are_read_together_and_count_as_one_lead(tmp_path):
    for number in (4, 5, 6):
        (tmp_path / f"{number:02d}.webp").write_bytes(bytes([number]))
    shot = {"canh": "bậc đá", "khu": "cổng hoặc lối lên", "chu": ["ĐỀN"], "nguoi": 3, "xe": 2, "suong": "dày", "dang_lam": "đứng"}
    album = {
        "anh": [shot | {"so": 1}, shot | {"so": 2, "suong": "nhẹ"}, shot | {"so": 9}], "noi_nhau": [{"anh": [1, 2], "y": "sương tan dần"}, {"anh": [9], "y": "bịa"}],
        "nhom_it_nhat": {"so": 4, "vi_sao": "3 người và người cầm máy"}, "dac_diem_rieng": ["cột cờ"],
        "loai_noi": {"nui": "hợp", "bien": "khó hợp", "thi_tran": "khó hợp"},
    }
    dossier, fake = run(tmp_path, TRIP[:2], album=album)
    assert [n for _, _, n in fake.prompts if n] == [3]
    told = [f.text for f in dossier.facts if f.id[0] == "A"]
    assert len(told) == 5 and "sương dày" in told[0] and told[2] == "đặt A1, A2 cạnh nhau: sương tan dần"
    assert len(dossier.leads) == 1 and dossier.fog_seen and trip.headcount(dossier.case, NEAR) == (4, False)


def test_a_name_read_on_a_sign_is_its_own_lead_and_pulls_hard(tmp_path, monkeypatch):
    monkeypatch.setattr(FakeAI, "rarity", "hơn một nửa")  # AI cho là nơi nào cũng có, nhưng tên riêng thì vẫn phải tra
    (tmp_path / "04.webp").write_bytes(b"4")
    (tmp_path / "05.webp").write_bytes(b"5")
    shot = {"canh": "cổng", "khu": "cổng hoặc lối lên", "nguoi": 0, "xe": 0, "suong": "nhẹ", "dang_lam": ""}
    album = {
        "anh": [shot | {"so": 1, "chu": ["LỄ GIỖ THÁNH ĐÁ XANH"]}, shot | {"so": 2, "chu": ["COI CHỪNG TRƠN"]}], "noi_nhau": [],
        "nhom_it_nhat": {"so": 1, "vi_sao": ""}, "dac_diem_rieng": ["băng rôn giỗ Thánh Đá Xanh", "tượng lạ"], "loai_noi": {"nui": "hợp", "bien": "hợp", "thi_tran": "hợp"},
    }
    names = [
        {"chu": "LỄ GIỖ THÁNH ĐÁ XANH", "ten": "THÁNH ĐÁ XANH", "la": "vị thần, nhân vật được thờ"},
        {"chu": "bịa", "ten": "Đỉnh Bịa", "la": "địa danh"},  # tên không có trong ảnh thì bỏ
    ]
    quote = {"noi": "gan", "muc": "khớp rõ", "cau_trich": "lối lên đền ở núi gần có bậc thang đá xanh", "url": "https://bac.vn", "giai_thich": ""}
    dossier, _ = run(tmp_path, TRIP[:2], album=album, names=names, signs=[quote])
    sign, rest = [x for x in dossier.leads if x.named], [x for x in dossier.leads if not x.named]
    assert len(sign) == len(rest) == 1 and "Bịa" not in sign[0].fact.text
    assert rest[0].fact.text == 'tượng lạ; chữ "COI CHỪNG TRƠN"'
    fits = {o["ten"]: o for o in dossier.case.observations}
    assert fits[sign[0].name]["hop"]["gan"] > 3 * fits[sign[0].name]["khac"] and not rest[0].sources


def named(name, quote, lat, lon, role="đã tới đó"):
    return {"cau": quote, "ten": name, "lat": lat, "lon": lon, "loai": "nui", "la": role}


@pytest.mark.parametrize("role, higher", [("đã tới đó", True), ("nói là không tới", False)])
def test_place_named_by_the_teller_counts_only_when_they_say_they_went(tmp_path, monkeypatch, role, higher):
    text = "bọn mình lên núi gần chụp ảnh"
    monkeypatch.setitem(READINGS, text, {})
    (tmp_path / "a").mkdir(), (tmp_path / "b").mkdir()
    before, _ = run(tmp_path / "a", TRIP[:2])
    after, _ = run(tmp_path / "b", [*TRIP[:2], text], spoken=[named("Núi Gần", "lên núi gần", 0, 0, role)])
    chance = [dict((p.id, w) for p, w in d.answer.places)["gan"] for d in (before, after)]
    assert (chance[1] > chance[0] + 0.05) == higher


def test_named_place_missing_from_the_list_is_added_and_nearby_names_are_the_same_trip(tmp_path, monkeypatch):
    text = "hồ gươm, quán cafe lục thuỷ, trọ ở chợ xa"
    monkeypatch.setitem(READINGS, text, {})
    monkeypatch.setattr(roads, "load", lambda lat, lon, places, cache: {p.id: ROUTES.get(p.id, (38, 1.0)) for p in places})
    seen = [named("Hồ Gươm", "hồ gươm", 21.029, 105.852), named("Cafe Lục Thuỷ", "quán cafe lục thuỷ", 21.031, 105.851), named("Lạc", "hồ gươm", 60, 5), named("Chợ Xa", "trọ ở chợ xa", 21, 105.5, "nơi xuất phát hoặc nơi ở")]
    dossier, fake = run(tmp_path, [TRIP[0], text], spoken=seen)
    top, chance = dossier.answer.places[0]
    assert top.name == "Hồ Gươm" and chance > 0.8 and not any("Lục" in p.name for p, _ in dossier.answer.places)
    assert dossier.toured == ["Hồ Gươm", "Cafe Lục Thuỷ"] and "trọ ở chợ xa" in dossier.listing()
    assert not any("cho TỪNG nơi" in p for p, _, _ in fake.prompts)  # chỉ còn một nơi thì không có gì để so



def test_a_named_stop_on_the_way_does_not_argue_against_the_destination(tmp_path, monkeypatch):
    lunch, lake = "11h ăn phở ở khu đô thị an khánh", "2h vào cafe cạnh hồ gươm"
    for text in (lunch, lake):
        monkeypatch.setitem(READINGS, text, {})
    monkeypatch.setattr(roads, "load", lambda lat, lon, places, cache: {p.id: ROUTES.get(p.id, (38, 1.0)) for p in places})
    seen = [named("Khu đô thị An Khánh", lunch, 21.0, 105.72), named("Hồ Gươm", lake, 21.029, 105.852)]
    dossier, _ = run(tmp_path, [TRIP[0], lunch, lake], spoken=seen)
    top, chance = dossier.answer.places[0]
    assert top.name == "Hồ Gươm" and chance > 0.8
    assert next(c for c in dossier.checks if c.quote == lunch).verdict not in (recheck.LOOK, recheck.BAD)


def test_untouched_food_in_a_photo_is_recorded_and_unclear_things_are_not(tmp_path):
    (tmp_path / "a.jpg").write_bytes(b"x")
    state = [{"vat": "xôi", "dau_hieu": "thìa sạch", "muc": "còn nguyên"}, {"vat": "ly soda", "dau_hieu": "nước trong", "muc": "không rõ"}]
    seen = {"thay": ["bàn đen"], "trang_thai": state, "chu_tren_anh": [], "dac_diem_rieng": [], "loai_noi": {}, "troi": {"suong_mu": False}}
    dossier = Dossier()
    look_at(tmp_path / "a.jpg", dossier, SimpleNamespace(ask=lambda prompt, schema, images: seen))
    assert [f.text for f in dossier.facts][-1] == "trạng thái lúc chụp: xôi còn nguyên (thìa sạch)"


def test_a_malformed_date_from_the_reader_is_skipped(tmp_path):
    (tmp_path / "a.txt").write_text("đăng ảnh luôn", encoding="utf-8")
    dossier = Dossier()
    answer = copy.deepcopy(NOTHING) | {"cau_hoi": "{null}", "ngay": "hôm nay", "khac": [{"cau": "đăng ảnh luôn", "luc": None}]}
    read_text(tmp_path / "a.txt", date(2026, 1, 5), [], dossier, SimpleNamespace(ask=lambda prompt, schema: answer))
    assert "{null}" not in str(dossier.question) and "ngay" not in dossier.raw and [f.text for f in dossier.facts] == ["đăng ảnh luôn"]


def test_two_things_told_about_one_place_are_not_forced_into_one_visit(tmp_path, monkeypatch):
    changed, snack, water = "12h30 đến Núi Gần thay quần áo", "ghé núi gần ăn bún", "dừng mua nước dọc đường"
    for text in (changed, snack, water):
        monkeypatch.setitem(READINGS, text, {"dung_lai": [{"cau": text}]})
    seen = [named("Núi Gần", changed, 21.1, 105.4), named("Núi Gan", snack, 21.1, 105.4)]
    dossier, fake = run(tmp_path, [TRIP[0], changed, snack, water], spoken=seen, ratings={
        "thuộc lần ghé nào": {"cùng lần": 20, "sớm hơn": 10, "muộn hơn": 60}, "ở chiều nào": {"chỉ lúc đi": 40, "chỉ lúc về": 30, "cả lúc": 10, "không phải": 5},
    })
    road = next(f.text for f in dossier.facts if "lần dừng dọc đường" in f.text and f.place == "gan")
    assert "có 1 lần dừng" in road  # hai việc kia làm khi đã ở nơi đến, nên không cộng vào giờ chạy xe
    linked = next(f.text for f in dossier.facts if "được kể ở" in f.text and f.place == "gan")
    assert "K2" in linked and "K3" in linked and "đừng gộp" in linked
    asked = [q for _, q, _ in dossier.guesses["gan"]]
    assert f'"{snack}": việc ở Núi Gần này thuộc lần ghé nào?' in asked
    assert [q for q in asked if "ở chiều nào" in q] == [f'"{water}": trên đường, chuyện này xảy ra ở chiều nào?']


def test_a_told_hour_and_a_breakdown_both_shape_the_day(tmp_path, monkeypatch):
    there, broke = "12h30 đến Núi Gần thay quần áo", "xe chết máy lúc gần về tới nhà"
    monkeypatch.setitem(READINGS, there, {})
    monkeypatch.setitem(READINGS, broke, {"dau_hieu": [{"cau": broke, "goi_y": "xe hỏng", "loai_noi": dict.fromkeys(("nui", "bien", "thi_tran"), "không rõ")}]})
    seen = [named("Núi Gần", there, 21.1, 105.4)]

    def lines(name, *clues):
        dossier, _ = run(tmp_path / name, [TRIP[0], *clues], spoken=seen)
        return [f.text for f in dossier.facts if f.place == "gan" and f.id[0] == "M"]

    (tmp_path / "a").mkdir(), (tmp_path / "b").mkdir()
    calm, hard = lines("a", there), lines("b", there, broke)  # AI không xếp chuyện chết máy vào các lần dừng
    assert not any("lần dừng dọc đường" in x for x in calm) and any("có 1 lần dừng" in x and "60 phút" in x for x in hard)


def test_a_blocked_site_is_refused_to_the_ai_and_to_the_page_check(tmp_path):
    from neo_timeline import webcheck

    assert webcheck.within("https://blog.vi-du.vn/bai", ["vi-du.vn"]) and not webcheck.within("https://khong-vi-du.vn/bai", ["vi-du.vn"])
    sent = []
    good = {"type": "result", "structured_output": {}, "total_cost_usd": 0.0}

    def fake_run(command, **kwargs):
        sent.append(command)
        return SimpleNamespace(stdout=json.dumps(good), stderr="")

    ai = Assistant(tmp_path, run=fake_run)
    ai.blocked = ("vi-du.vn",)
    ai.ask("tra", {}, web=True), ai.ask("nghĩ", {})
    assert "WebFetch(domain:vi-du.vn)" in sent[0] and "--disallowedTools" not in sent[1]


def test_a_trip_told_only_by_parts_of_the_day_is_still_rebuilt(tmp_path, monkeypatch):
    vague, later = "Hôm qua sáng tôi đi từ Nhà, chiều về", "thật ra 9h tôi mới đi"
    base = {k: v for k, v in READINGS[TRIP[0]].items() if k not in ("tu", "den")}
    monkeypatch.setitem(READINGS, vague, base)
    monkeypatch.setitem(READINGS, later, {"tu": 9})
    (tmp_path / "a").mkdir(), (tmp_path / "b").mkdir()
    dossier, _ = run(tmp_path / "a", [vague])
    assert (dossier.case.begin, dossier.case.end, dossier.case.vague) == (8, 17, {"tu": "sáng", "den": "chiều"})
    assert any('lúc đi là "sáng"' in f.text for f in dossier.facts)
    dossier, _ = run(tmp_path / "b", [vague, later])
    assert (dossier.case.begin, dossier.case.vague) == (9, {"den": "chiều"})


def test_the_hour_of_turning_back_is_enough_when_nobody_told_the_hour_of_coming_home(tmp_path, monkeypatch):
    told = "8h tôi đi từ Trường, 3 rưỡi chiều thì bắt đầu quay về"
    base = {k: v for k, v in READINGS[TRIP[0]].items() if k not in ("tu", "den")}
    monkeypatch.setitem(READINGS, told, base | {"tu": 8, "quay_ve": 15.5})
    monkeypatch.setitem(READINGS, "7h tối về tới nhà", {"den": 19})
    monkeypatch.setitem(READINGS, "4h sáng quay về", {"quay_ve": 4})
    [(tmp_path / name).mkdir() for name in "abc"]
    dossier, fake = run(tmp_path / "a", [told])
    assert dossier.case.open_end and 16 <= dossier.case.end <= 18  # 40 km thì mất chừng một tiếng
    assert "15:30 bắt đầu quay về" in report(dossier, fake).splitlines()[2]
    assert any("rời đi khoảng 15:15–15:45" in f.text for f in dossier.facts) and any("không nói giờ về tới nơi" in f.text for f in dossier.facts)
    dossier, _ = run(tmp_path / "b", [told, "7h tối về tới nhà"])
    assert (dossier.case.end, dossier.case.open_end, dossier.case.turn) == (19, False, 15.5)
    dossier, _ = run(tmp_path / "c", [TRIP[0], "4h sáng quay về"])
    assert dossier.case.turn is None and any("bỏ giờ bắt đầu quay về" in line for line in dossier.log)


def test_an_empty_answer_written_as_text_does_not_replace_the_question():
    from neo_timeline.investigate import BLANK

    assert all(BLANK.fullmatch(text) for text in ("", "{null}", "null", '{"value": null}'))
    assert not any(BLANK.fullmatch(text) for text in ("Tôi đã đi đâu?", "nullo"))


def test_a_time_still_on_the_way_is_kept_without_hiding_the_sign_in_the_same_sentence(tmp_path, monkeypatch):
    told, sign = "chạy một tiếng thì rẽ vào đường có trâu", {"cau": "đường có trâu", "goi_y": "đồng quê", "loai_noi": {"nui": "hợp", "bien": "hợp", "thi_tran": "khó hợp"}}
    monkeypatch.setitem(READINGS, told, {"chua_toi": {"cau": told, "gio": None, "da_di": 1, "chac": "kể rõ"}, "dau_hieu": [sign]})
    late = "17h45 vẫn đang đi"
    monkeypatch.setitem(READINGS, late, {"chua_toi": {"cau": late, "gio": 17.75, "da_di": None, "chac": "suy ra"}})
    dossier, _ = run(tmp_path, [TRIP[0], told, late])
    assert [s["da_di"] for s in dossier.case.still] == [1] and any("không dùng mốc" in line and late in line for line in dossier.log)
    assert any(lead.fact.text == told for lead in dossier.leads)
    assert any("sau 1 tiếng đi vẫn chưa tới nơi" in f.text for f in dossier.facts)


def test_combining_every_clue_lifts_the_named_place_and_is_shown_as_a_guess(tmp_path, monkeypatch):
    (tmp_path / "a").mkdir(), (tmp_path / "b").mkdir()
    plain_run, _ = run(tmp_path / "a", TRIP[:2])
    twin = {"ten": "Núi Đôi", "lat": 21.2, "lon": 105.4, "loai": "nui", "khop": ["K2"]}
    monkeypatch.setattr(FakeAI, "whole", [twin])
    dossier, fake = run(tmp_path / "b", TRIP[:2])
    before, after = (dict((p.id, x) for p, x in d.answer.places) for d in (plain_run, dossier))
    assert after["doi"] > before["doi"] and after["doi"] < 0.97
    text = report(dossier, fake)
    assert "## Ghép mọi manh mối lại (suy đoán của AI)" in text and "Núi Đôi (K2; hiện" in text
    assert "ghép mọi manh mối" not in text.split("## Kiểm lại bằng chứng")[1].split("\n## ")[0]



def test_two_places_that_fit_alike_are_searched_for_what_only_one_of_them_has(tmp_path, monkeypatch):
    from neo_timeline import apart

    told = "có gặp bò sữa"
    monkeypatch.setitem(READINGS, told, {"dau_hieu": [{"cau": told, "goi_y": "trang trại", "loai_noi": {"nui": "hợp", "bien": "khó hợp", "thi_tran": "khó hợp"}}]})
    monkeypatch.setattr(apart, "RIVAL", 0.0001)
    ready = {"split": {"tra": [{"ma": "K3", "cau_hoi": "Ở đâu nuôi bò sữa?"}, {"ma": "K99", "cau_hoi": "bịa"}], "hoi_lai": "Bạn đi qua những xã nào?", "cach_doc": "Tuỳ xã."}}
    dossier, fake = run(tmp_path, [*TRIP[:2], told], **ready)
    pair = dossier.split.pair
    asked = [p for p, web, _ in fake.prompts if web and "Ở đâu nuôi bò sữa?" in p]
    assert len(asked) == 1 and all(f"- {place.id}: " in asked[0] for place in pair[:2])  # tra cho cả hai như nhau
    assert not any("bịa" in p for p, web, _ in fake.prompts if web)
    if apart.rivals(dossier.answer):
        assert "> Bạn đi qua những xã nào?" in report(dossier, fake)


def test_a_town_they_drove_through_tells_the_direction_and_is_not_the_destination(tmp_path, monkeypatch):
    from neo_timeline.investigate import OFF_ROAD, _by_the_road

    (tmp_path / "a").mkdir()
    told = "đổi xe ở chợ xa"
    monkeypatch.setitem(READINGS, told, {})
    seen = named("Chợ Xa", told, 21.05, 105.45, "chỉ đi ngang qua")
    dossier, fake = run(tmp_path / "a", [*TRIP[:2], told], spoken=[seen])
    assert [s["ten"] for s in dossier.passed] == ["Chợ Xa"] and not dossier.toured
    assert not any("Chợ Xa" in p.name for p, _ in dossier.answer.places)
    assert "đi qua K" in report(dossier, fake)

    start = trip.Start("Thành phố", 10.78, 106.70)
    east, west = (places.Place(i, i, lat, lon, 800, places.MOUNTAIN, 1) for i, lat, lon in (("dong", 10.94, 107.39), ("tay", 11.38, 106.17)))
    crossroads = {"ma": "K1", "cau": "đổi xe ở ngã tư", "ten": "Ngã tư", "lat": 10.905, "lon": 106.85}
    [clue] = _by_the_road([crossroads, crossroads | {"lat": 10.95, "lon": 106.82}], [start], [east, west])
    assert clue["hop"] == {"dong": 1.0} and clue["khac"] == OFF_ROAD  # hai chỗ trong một câu là một căn cứ
    assert _by_the_road([crossroads], [], [east, west]) == []  # chưa biết đi từ đâu thì không suy ra được hướng


def test_a_day_trip_without_a_return_time_is_still_worked_out_with_wider_hours(tmp_path, monkeypatch):
    told = "hôm qua đi chơi từ 12h, đi trong ngày rồi về"
    start = READINGS[TRIP[0]]
    monkeypatch.setitem(READINGS, told, {k: v for k, v in start.items() if k != "den"})
    (tmp_path / "a").mkdir()
    dossier, fake = run(tmp_path / "a", [told, *TRIP[1:]])
    assert dossier.answer.places[0][0] == NEAR and "den" not in dossier.raw  # hồ sơ không ghi giờ mà không ai kể
    assert dossier.case.vague == {"den": trip.UNTOLD} and "lúc về không rõ giờ" in report(dossier, fake)

    monkeypatch.setitem(READINGS, "7h tối về tới nhà", {"den": 19})  # kể thêm sau thì dùng giờ thật
    (tmp_path / "b").mkdir()
    later, _ = run(tmp_path / "b", [told, "7h tối về tới nhà"])
    assert (later.case.end, later.case.vague) == (19, {})


def test_a_banned_address_is_never_read_back_to_the_ai(tmp_path):
    prompts = []

    class Asked:
        blocked = ("blog.vn",)

        def ask(self, prompt, schema, **how):
            prompts.append(prompt)
            return {"ket_qua": []}

    dossier, _ = run(tmp_path, TRIP)
    lead = dossier.leads[0]
    for known in ({"https://m.blog.vn/bai-goc", "https://khac.vn/a"}, {"https://blog.vn/bai-goc"}):
        lead.bad = known
        _research(dossier, [({"cau_hoi": "nơi nào có cáp treo"}, lead, [])], Asked(), lambda _: None, lambda url: None)
    assert "đã xem rồi, hãy tìm trang khác: https://khac.vn/a" in prompts[0] and "bai-goc" not in "".join(prompts) and "đã xem rồi" not in prompts[1]


def test_a_reason_that_rests_only_on_other_peoples_itinerary_says_it_is_a_guess(tmp_path):
    dossier, fake = run(tmp_path, TRIP)
    dossier.tours = [Tour("T9", dossier.answer.places[0][0].id, ["Cầu", "Chợ"], True)]
    dossier.whys = [("Sao về muộn?", [causes.Cause("ghé chợ", 0.6, ["T9"]), causes.Cause("tắc đường", 0.4, ["T9", "K1"])])]
    dossier.chains = [[{"viec": "ghé chợ", "ma": ["T9"]}, {"viec": "về muộn", "ma": ["K1"]}, {"viec": "mệt", "ma": []}]]
    text = report(dossier, fake)
    assert f"- ghé chợ: 60% [{GUESS}; T9]" in text and "- tắc đường: 40% [T9, K1]" in text
    assert f"- ghé chợ [{GUESS}; T9] → về muộn [K1] → mệt (suy đoán)" in text
