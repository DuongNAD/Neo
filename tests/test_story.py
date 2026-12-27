from types import SimpleNamespace

import pytest

from neo_timeline import causes, investigate, story
from neo_timeline.ai import AIError
from neo_timeline.webcheck import plain

PLACE = SimpleNamespace(id="gan", name="Núi Gần", spot="gan")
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


# --- Lịch trình của người khác --------------------------------------------------------------

BRIDGE, TUNNEL, BASE, HERE = "Cầu Hiền Lương", "Địa đạo Vịnh Mốc", "Khe Sanh", "ở nơi đến"
DAY = f"8h tới {BRIDGE}. 10h tới {TUNNEL}. 14h tới {BASE}."


def looked_up(*rows, start="Đà Nẵng"):
    """Hồ sơ thật, đã tra lịch trình cho Núi Gần. Mỗi hàng là (chữ trên trang, các điểm mà AI trả về) và thành một dòng T."""
    dossier = investigate.Dossier(case=SimpleNamespace(starts=[SimpleNamespace(name=start, lat=16.4, lon=107.6)]))
    dossier.add("K", "trời tối mịt mới về")
    dossier.add("K", "trưa ăn bún bò, có một chú xin tiền")
    pages = {f"trang {n}": plain(page) for n, (page, _) in enumerate(rows)}
    found = [{"diem": names, "cau_trich": page, "url": url} for (page, names), url in zip(rows, pages)]
    story.tour(dossier, PLACE, SimpleNamespace(ask=lambda *a, **k: {"lich_trinh": found}), lambda text: None, pages.get)
    assert len(dossier.tours) == len(rows)
    dossier.add("M", "tới nơi lúc 10:00")
    dossier.add("G", "ăn ở đâu")
    dossier.add("T", "khu này có nhà trưng bày")  # tả một nơi, không phải lịch trình
    return dossier


@pytest.mark.parametrize("page, order", [
    (DAY, [BRIDGE, TUNNEL, BASE]),
    (f"{BASE} và {TUNNEL} là hai điểm được hỏi nhiều.{' Nên mang theo nước và mũ.' * 9} {DAY}", [BRIDGE, TUNNEL, BASE]),  # mở bài nhắc trước
    ("Giá đã gồm thuế. Sáng thăm Hội An, chiều tới Huế.", ["Hội An", "Huế"]),  # "thuế" không phải là Huế
    ("8h thăm Khe Sanh Combat Base, 11h ra Chợ Khe Sanh, 14h dạo phố Khe Sanh.", ["Khe Sanh Combat Base", "Chợ Khe Sanh", "Khe Sanh"]),
    ("8h tới Cầu Hiền Lương, 10h tới V ịnh Mốc.", ["Cầu Hiền Lương", "Vịnh Mốc"]),  # thẻ in đậm giữa chữ để lại dấu cách
])
def test_only_the_order_told_by_the_page_is_claimed(page, order):
    assert f": {' → '.join(order)}." in looked_up((page, order)).listing("gan")
    dossier = looked_up((page, order[::-1]))  # AI trả về ngược với trang
    text = dossier.listing("gan")
    assert "→" not in text and "chưa rõ thứ tự" in text and all(name in text for name in order)
    assert list(dossier.tours[0].stops) == sorted(order, key=plain)  # thứ tự của AI không còn ở đâu để ai dùng nhầm


@pytest.mark.parametrize("page", [
    f"Tour {BASE}: 9h tới {TUNNEL}, 14h tới {BASE}.",  # tựa bài gọi tên điểm cuối trước
    f"Tour {BASE} khởi hành từ sáng: tới {TUNNEL}, rồi tới {BASE}.",
    f"Sáng tới {BASE}, trưa tới {TUNNEL}, chiều về lại {BASE}.",
])
def test_a_page_that_can_be_read_two_ways_tells_no_order(page):
    for listed in ([BASE, TUNNEL], [TUNNEL, BASE]):
        assert "→" not in looked_up((page, listed)).listing("gan")


def test_a_quote_cut_short_cannot_vouch_for_an_order_the_page_does_not_tell():
    """Đoạn "Khe Sanh: 9h tới Địa đạo" cắt từ tựa bài kể ngược với cả ngày. Chỗ chỉ có ngoài câu trích thì không được nhận."""
    dossier = investigate.Dossier(case=SimpleNamespace(starts=[SimpleNamespace(name="Đà Nẵng", lat=16.4, lon=107.6)]))
    page, quote = f"Tour {BASE}: 9h tới {TUNNEL}, 14h tới {BASE}. Xem thêm: {BRIDGE}.", f"Tour {BASE}: 9h tới {TUNNEL}"
    row = {"diem": [BASE, TUNNEL, BRIDGE], "cau_trich": quote, "url": "trang"}
    assert story._tour_stops(row["diem"], quote) == ((BASE, TUNNEL), True)
    story.tour(dossier, PLACE, SimpleNamespace(ask=lambda *a, **k: {"lich_trinh": [row]}), lambda text: None, lambda url: plain(page))
    [found] = dossier.tours
    assert not found.ordered and set(found.stops) == {BASE, TUNNEL} and "→" not in dossier.listing("gan")


def test_home_is_not_a_stop():
    """Đi từ nhà rồi về nhà: giữ nhà lại thì vừa thừa một chỗ ghé, vừa không kiểm được thứ tự."""
    dossier = looked_up((f"Hue - {BRIDGE} - {TUNNEL} - Hue", ["Hue", BRIDGE, TUNNEL, "Hue"]), start="Huế")
    assert f": {BRIDGE} → {TUNNEL}." in dossier.listing("gan") and story._others(dossier, PLACE) == [BRIDGE, TUNNEL]


def test_the_storyteller_is_told_which_itineraries_have_no_order():
    rules = story._many_stops(looked_up((DAY, [BRIDGE, TUNNEL, BASE]), (DAY, [BASE, BRIDGE])), PLACE)
    assert "T2 chưa rõ thứ tự" in rules and "T1 chưa rõ" not in rules
    assert "theo thứ tự nào" not in story._many_stops(looked_up((DAY, [BASE, BRIDGE])), PLACE)


def test_itineraries_of_one_place_are_not_lent_to_another():
    dossier, far = looked_up((DAY, [BRIDGE, TUNNEL])), SimpleNamespace(id="xa", name="Bà Nà")
    assert story._others(dossier, PLACE) == [BRIDGE, TUNNEL]
    assert story._others(dossier, far) == [] and story._many_stops(dossier, far) == ""


def scene(where, codes, chac=story.SURE, viec="Có lẽ họ dừng lại xem một vòng"):
    return {"phan": story.DURING, "luc": "10:00–11:00", "o_dau": where, "ai": "hai người", "viec": viec, "vi_sao": "", "trang_thai": "",
            "co_the_khac": "", "chac": chac, "dua_vao": codes.split()}


def written(dossier, *scenes):
    """Mức chắc của từng cảnh AI viết, sau khi mã nguồn đã soát. Cảnh về nhà luôn có ở cuối, và thuật lại K1."""
    back = scene(story.BACK, "K1", viec="Trời tối mịt họ mới về")
    dossier.stories["gan"] = story._clean(dossier, PLACE, {"dien_bien": [*scenes, back], "yeu_to": [], "tom_tat": "Đi rồi về"})
    return [s["chac"] for s in dossier.stories["gan"]["dien_bien"]][: len(scenes)]


@pytest.mark.parametrize("said", [story.SURE, story.LIKELY])
@pytest.mark.parametrize("codes", ["T1", "T1 M1", "T1 G1", "T1 T2", "T1 K1", "M1 G1"])
def test_a_stop_known_only_from_an_itinerary_is_a_guess(codes, said):
    """K1 nói lúc ra về, T2 chỉ tả một nơi: cả hai không cho biết họ đã ghé cầu. Ca cuối thì AI quên ghi mã lịch trình."""
    assert written(looked_up((DAY, [BRIDGE, TUNNEL])), scene(BRIDGE, codes, said)) == [story.GUESS]


def test_what_was_told_about_the_very_stop_keeps_its_label():
    dossier = looked_up((DAY, [BRIDGE, TUNNEL, BASE]))
    dossier.add("A", "ảnh cho thấy: đường hầm hẹp, tường đất")
    lunch = scene(BRIDGE, "T1 K2", viec="Buổi trưa họ ăn bún bò gần cầu, một chú tới xin tiền")
    photo = scene(TUNNEL, "T1 A1 K2", story.LIKELY, "Ăn xong họ xuống đường hầm hẹp, chụp bức tường đất")
    after = scene(BASE, "T1 K2 A1", viec="Ăn trưa và xem hầm xong, họ tới đây")  # chỉ nhắc lại hai cảnh trước
    assert written(dossier, lunch, photo, after) == [story.SURE, story.LIKELY, story.GUESS]
    dossier.add("K", "đoàn khoảng 20 người")  # đúng ở mọi chỗ nên không nói gì về riêng chỗ nào
    assert written(dossier, scene(BRIDGE, "T1 K3", viec="Đoàn xuống xem cầu"), scene(TUNNEL, "T1 K3", viec="Đoàn đi tiếp")) == [story.GUESS] * 2


def test_an_itinerary_never_weakens_what_the_trip_must_contain():
    """Đường đi và chính nơi đến là do manh mối dẫn tới, nên có lời kể là đủ, kể cả khi AI viện thêm lịch trình."""
    dossier = looked_up((f"{DAY} 16h ngắm cảnh ở Nui Gan Viewpoint.", [BRIDGE, "Nui Gan Viewpoint"]))
    assert written(dossier, *(scene(where, "T1 K1") for where in (story.START, story.OUT, HERE, "Nui Gan Viewpoint"))) == [story.SURE] * 4
    assert written(dossier, scene(HERE, "T1 M1"), scene(HERE, "M1 G1")) == [story.GUESS, story.LIKELY]


@pytest.mark.parametrize("a, b, same", [
    ("Vinh Moc Tunnels", TUNNEL, True), ("Hien Luong Bridge", "Cầu Hiền Lương - sông Bến Hải", True), ("Hanoi", "Hà Nội", True),
    ("Khe Sanh Combat Base", "Sân bay Tà Cơn (căn cứ Khe Sanh)", True),
    ("Ba Vi National Park", "Vườn quốc gia Ba Vì", True), ("Ba Vi National Park", "Tam Dao National Park", False),
    ("Khu Du Lịch Tràng An", "Khu Du Lịch Tam Cốc", False), ("Lunch in Dong Ha", "Hà Đông", False), ("Đại Nội Huế", "Huế", False),
])
def test_a_place_is_recognised_under_its_other_name(a, b, same):
    assert story._alike(a, b) == story._alike(b, a) == same


def test_places_the_clues_point_to_are_not_borrowed(monkeypatch):
    """Khu có trên sơ đồ của nơi đến, hay chỗ ghé mà máy suy ra từ dấu hiệu, thì không phải nhờ lịch trình mới biết."""
    dossier = looked_up((f"8h tới Hien Luong Bridge. 10h tới {TUNNEL}. 14h tới {BASE}.", ["Hien Luong Bridge", TUNNEL, BASE]))
    dossier.maps["gan"] = SimpleNamespace(hub=SimpleNamespace(name="bãi xe"), spots=[SimpleNamespace(name=name) for name in ("bãi xe", TUNNEL)])
    monkeypatch.setattr(story, "stops", lambda dossier, place: [(SimpleNamespace(name=BRIDGE), 0.4)])
    own = [scene("bãi xe", "T1 K1"), scene(TUNNEL, "M1"), scene("Hien Luong Bridge", "M1")]
    assert written(dossier, *own, scene("Hien Luong Bridge", "T1 M1"), scene(BASE, "M1")) == [story.SURE, story.LIKELY, story.LIKELY, story.GUESS, story.GUESS]
    assert story.lent(dossier, PLACE) == [BASE]


def shown(dossier, *scenes):
    written(dossier, *scenes)
    return story.lines(dossier, PLACE)


def test_the_report_counts_the_stops_that_only_itineraries_suggest():
    dossier, title = looked_up((DAY, [BRIDGE, TUNNEL, BASE])), "Những chỗ lời kể không nói rõ, máy cân các khả năng:"
    bridge, tunnel, lunch = scene(BRIDGE, "T1 M1"), scene(TUNNEL, "T1"), scene(BRIDGE, "K2", viec="Buổi trưa họ ăn bún bò, có một chú xin tiền")
    report = shown(dossier, bridge, tunnel, scene(BRIDGE, "T1"), scene(HERE, "T1"), scene(story.UNSURE, "T1"))
    assert report[-3:] == [title, "", f"- {story.LENT}: 2 ({BRIDGE}, {TUNNEL})."]
    assert shown(dossier, bridge, lunch)[-1] == f"- {story.LENT}: 0."  # đã có lời kể cho biết họ ghé cầu
    assert title not in shown(looked_up(), scene(HERE, "K1"))  # không tra lịch trình thì không nhắc tới


def test_an_answer_resting_only_on_itineraries_is_marked_as_a_guess():
    dossier = looked_up((DAY, [BRIDGE, TUNNEL]))
    ranked = [causes.Cause("ghé cầu", 0.6, ["T1", "M1"]), causes.Cause("ở lại", 0.3, ["T1", "K1"]), causes.Cause("về sớm", 0.1, ["M1"])]
    dossier.guesses["gan"] = [("G1", "Buổi chiều đi đâu?", ranked)]
    options = [line for line in shown(dossier, scene(HERE, "K1")) if line.startswith("  - ")]
    assert options == [f"  - 60%: ghé cầu [{story.GUESS}; T1, M1]", "  - 30%: ở lại [T1, K1]", "  - 10%: về sớm [M1]"]


def test_an_itinerary_is_not_presented_as_a_fact_looked_up_about_this_trip():
    report = "\n".join(shown(looked_up((DAY, [BRIDGE, TUNNEL])), scene(BRIDGE, "T1"), scene(HERE, "T2")))
    assert f"[{story.GUESS}; suy đoán: T1]" in report and "; tra được: T2]" in report
