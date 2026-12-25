from types import SimpleNamespace

import pytest

from neo_timeline import investigate, propose, sitemap
from neo_timeline.ai import AIError
from neo_timeline.places import MOUNTAIN, TOWN, Place
from neo_timeline.sources import Source

LAKE = Place("tam-coc", "Tam Cốc", 20.2177, 105.9295, 2, MOUNTAIN, 5)


def lead(code="K1"):
    return SimpleNamespace(fact=SimpleNamespace(id=code, text="chèo thuyền bằng chân"), hint="", shares=[], offers=[], guesses=[])


def offer(name, lat, lon):
    return {"ten": name, "lat": lat, "lon": lon, "loai": "nui"}


class Raters:
    def __init__(self, *answers):
        self.answers = answers

    def agent(self, number):
        return SimpleNamespace(ask=lambda prompt, schema: self.reply(number))

    def reply(self, number):
        if isinstance(answer := self.answers[number - 1], Exception):
            raise answer
        return {"manh_moi": answer}


DOSSIER = SimpleNamespace(listing=lambda: "K1", log=[])


def test_rarity_is_averaged_and_one_failure_does_not_stop_the_rest():
    told, few, some = lead(), "dưới một phần hai mươi", "một phần hai mươi tới một phần năm"
    ai = Raters([{"ma": "K1", "ti_le": few, "noi": []}], AIError("hết giờ"), [{"ma": "K1", "ti_le": some, "noi": []}, {"ma": "K9", "ti_le": some, "noi": []}])
    propose.ask(DOSSIER, [told], "xuất phát từ A", 3, [1, 2, 3], ai)
    assert propose.share(told) == pytest.approx((0.025 * 0.1) ** 0.5) and propose.telling(told) and len(DOSSIER.log) == 1


def test_offers_are_matched_to_known_places_but_neighbours_stay_apart():
    told = lead()
    told.offers = [offer("Hang Múa", 20.230, 105.936), offer("Tam Cốc - Bích Động", 20.216, 105.937), offer("Tam Cốc", 20.22, 105.93), offer("ngoài khơi", 1, 1)]
    added = propose.settle([told], [LAKE], lambda lat, lon: 7)
    assert [p.name for p in added] == ["Hang Múa"] and added[0].elevation == 7
    assert told.guesses == ["tam-coc", added[0].id] and not sitemap.same_spot(LAKE, added[0])


def test_one_place_remembered_at_two_spots_is_still_one_place():
    told = lead()
    told.offers = [offer("Suối Voi, Lộc Tiên", 16.28, 107.95), offer("Suối Voi (Phú Lộc)", 16.24, 107.97), offer("Suối Mơ", 16.25, 107.96)]
    added = propose.settle([told], [], lambda lat, lon: 0)
    assert [p.name for p in added] == ["Suối Voi, Lộc Tiên", "Suối Mơ"] and told.guesses[0] == added[0].id


def test_evidence_goes_to_the_place_it_names():
    cave = Place("mua", "Hang Múa", 20.23, 105.936, 20, MOUNTAIN, 3)
    town = Place("nb", "Ninh Bình", 20.25, 105.97, 5, TOWN, 3)
    slug, own = "https://a.vn/review-hang-mua-ninh-binh", "https://a.vn/tam-coc"
    told = SimpleNamespace(sources=[
        Source("tam-coc", slug, "vượt qua gần 500 bậc đá", ()), Source("mua", slug, "vượt qua gần 500 bậc đá", ()),
        Source("tam-coc", own, "từ Hang Múa về Tam Cốc 5 km", ()), Source("tam-coc", "https://a.vn/1", "có nhiều bậc đá", ()),
    ])
    investigate._rehome(told, [LAKE, cave, town])
    assert [(s.place, s.url) for s in told.sources] == [("mua", slug), ("tam-coc", own), ("tam-coc", "https://a.vn/1")]


def test_a_clue_nobody_rated_is_not_called_rare():
    assert propose.share(lead()) is None and not propose.telling(lead())


def test_one_place_under_several_generic_names_is_not_split():
    def spot(name, lat):
        return Place(name, name, lat, 106.8, 1, MOUNTAIN, 3)

    village, field = spot("Làng muối Lý Nhơn", 10.45), spot("Cánh đồng muối Lý Nhơn", 10.47)
    assert sitemap.same_spot(village, field)
    assert not sitemap.same_spot(spot("Làng Vân", 10.45), spot("Khu Vân", 10.50))  # chỉ còn một chữ thì chưa đủ để gộp
    assert not sitemap.same_spot(village, spot("Khu du lịch sinh thái Vàm Sát", 10.47))


def test_a_guess_from_every_clue_at_once_is_bounded_and_can_skip_one_person():
    def said(*names):
        return {"suy_luan": "đi về phía nam", "noi": [offer(*n) | {"khop": ["K1", "K2", "K3"][: 3 - i]} for i, n in enumerate(names)]}

    lake, far = ("Tam Cốc", 20.22, 105.93), ("Nhà thờ Đá", 20.09, 106.08)
    hunches, added = propose.link([said(lake, far), said(lake, lake), said(far, ("ngoài khơi", 1, 1))], [LAKE], lambda lat, lon: 3)
    assert [p.name for p in added] == ["Nhà thờ Đá"] and [list(h.picks) for h in hunches] == [["tam-coc", added[0].id], ["tam-coc"], [added[0].id]]
    whole = propose.hunch(hunches)
    assert propose.UNSAID < whole["hop"][added[0].id] < whole["hop"]["tam-coc"] < 0.9 and whole["khac"] == propose.UNSAID
    assert propose.hunch(hunches, skip=2)["hop"]["tam-coc"] == pytest.approx(0.9)
    assert propose.hunch([]) is None


def test_two_places_explaining_the_same_clues_share_the_vote_whatever_order_they_were_named_in():
    votes = propose._shares({"noi-tieng": {"K1", "K2"}, "it-nguoi-biet": {"K1", "K2"}, "kem": {"K1"}})
    assert votes["noi-tieng"] == votes["it-nguoi-biet"] == 0.75 and votes["kem"] == pytest.approx(1 / 3)
    assert propose._shares({"a": {"K1", "K2"}, "b": {"K1"}}) == {"a": 1, "b": 0.5}


def test_the_combining_prompt_hides_what_the_machine_already_thinks():
    facts = [SimpleNamespace(id=i, text=t) for i, t in (("K1", "chèo bằng chân"), ("T1", "Tam Cốc: có thuyền"), ("G1", "có lẽ là Tam Cốc"))]
    heard, log = [], []

    def reply(prompt, schema):
        heard.append(prompt)
        if len(heard) == 1:
            raise AIError("quá tải")
        return {"suy_luan": "", "noi": []}

    dossier = SimpleNamespace(facts=facts, line=lambda f: f.text, log=log)
    ai = SimpleNamespace(agent=lambda number: SimpleNamespace(ask=reply))
    assert len(propose.together(dossier, "xuất phát từ A", 3, ", đi bằng xe đạp", [1, 2, 3], ai)) == 2 and len(log) == 1
    assert "K1: chèo bằng chân" in heard[0] and "Tam Cốc" not in heard[0] and "đi bằng xe đạp" in heard[0]
