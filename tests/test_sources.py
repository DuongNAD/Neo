from types import SimpleNamespace

import pytest

from neo_timeline import sources, tickets
from neo_timeline.places import MOUNTAIN, Place
from neo_timeline.sources import Source, price_in_quote, tally, unseen

HILL = Place("gan", "Núi Gần", 21.1, 105.4, 1000, MOUNTAIN, 1)
PAID = tickets.Payment("260k gồm 10k 1 xe", 260_000, vehicles=2, parking=10_000)
GOOD, POOR = ("đúng nơi này", "chính thức", 2026), ("cùng khu nhưng là điểm khác", "cá nhân", 2019)
PAPER = ("đúng nơi này", "báo chí", None)


def page(url, price, *votes, rounds=(0,), text=None):
    return Source("gan", url, f"vé {price} đồng", (price,), text or f"{url} nói vé {price} đồng", set(rounds), list(votes))


def test_better_source_weighs_more():
    good, poor = page("a", 60_000, GOOD), page("b", 40_000, POOR)
    assert good.weight(2026) == 1 and poor.weight(2026) < 0.05
    _, trust = tally([good, poor], 2026)
    assert tickets.fit(PAID, (40_000, 60_000), trust["gan"]) > 0.7


def test_many_weak_pages_repeating_one_price_cannot_outweigh_everything():
    said = [page(f"b{i}", 40_000, ("đúng nơi này", "trang du lịch", 2026)) for i in range(20)]
    _, trust = tally([page("a", 60_000, GOOD), *said], 2026)
    assert trust["gan"][40_000] <= 1 and trust["gan"][60_000] == 1


def test_one_more_page_hardly_moves_a_well_supported_price():
    vote = ("đúng nơi này", "báo chí", 2026)
    few, more = ([page(f"b{i}", 60_000, vote) for i in range(n)] for n in (3, 4))
    fits = [tickets.fit(PAID, (60_000,), tally(rows, 2026)[1]["gan"]) for rows in (few, more)]
    assert abs(fits[0] - fits[1]) < 0.01


def test_copied_page_shares_one_vote():
    text = "theo ban quản lý thì giá vé tham quan áp dụng cho người lớn là vé 60000 đồng một lượt trong cả năm nay"
    rows = [page(url, 60_000, ("đúng nơi này", "cá nhân", 2026), text=text) for url in ("a", "b")]
    sources._mark_copies(rows)
    assert rows[1].copy_of == "a" and tally(rows, 2026)[1]["gan"][60_000] == pytest.approx(0.4)


def test_prices_seen_only_once_mean_more_are_missing():
    once = [page(f"p{i}", 10_000 * i, rounds=(0,)) for i in (1, 2, 3)]
    assert unseen(once) == 3 and unseen([page("p", 60_000, rounds=(0, 1))]) == 0


def test_search_is_widened_when_prices_look_incomplete():
    asked = []

    class AI:
        def agent(self, number):
            return self

        def ask(self, prompt, schema, *, web=False, images=()):
            if not web:
                return {"cham": []}
            asked.append(prompt)
            price = 10_000 * len(asked)
            return {"gia_ve": [{"url": f"https://a.vn/{price}", "cau_trich": f"vé người lớn {price} đồng", "nguoi_lon": [price]}]}

    found, searched = sources.survey([HILL], 2026, AI(), lambda url: f"vé người lớn {url.split('/')[-1]} đồng", [])
    assert len(asked) == len(sources.ANGLES) and len(found) == len(asked) and searched == {"gan"}


def test_shelf_replaces_the_search_once_a_place_was_searched_enough():
    class AI:
        def agent(self, number):
            return self

        def ask(self, prompt, schema, *, web=False, images=()):
            assert not web, "nơi đã tra đủ thì không được lên mạng nữa"
            return {"cham": []}

    row = sources.to_row(page("https://a.vn", 60_000, rounds=(0, 1)))
    found, searched = sources.survey([HILL], 2026, AI(), None, [], lambda key: {"so_lan": sources.ENOUGH, "nguon": [row]})
    assert [s.prices for s in found] == [(60_000,)] and searched == set()


def test_year_must_be_written_on_the_page():
    ai = SimpleNamespace(agent=lambda n: ai, ask=lambda *a, **k: {"cham": [{"ma": "S1", "ap_dung": "đúng nơi này", "loai": "báo chí", "nam": 2025}]})
    bare, dated = page("a", 60_000), page("a", 60_000, text="giá năm 2025: vé 60000 đồng")
    for source, year in ((bare, None), (dated, 2025)):
        sources.judge([source], {"gan": "Núi Gần"}, ai, [])
        assert {v[2] for v in source.votes} == {year}


@pytest.mark.parametrize(
    ("amount", "quote", "expected"),
    [
        (60000, "người lớn 60.000đ", True), (60000, "vé 60k một người", True), (60000, "vé 160.000đ", False),
        (0, "miễn phí vé vào cửa", True), (0, "vé 50.000đ", False),
    ],
)
def test_price_must_be_written_in_the_quote(amount, quote, expected):
    assert price_in_quote(amount, quote) is expected


def sign(url, *levels, votes=(GOOD,), place="gan"):
    return Source(place, url, f"câu trích {url}", (), url, votes=list(votes) * len(levels), levels=list(levels))


def test_weak_page_barely_moves_a_sign_and_the_best_page_moves_it_a_third():
    weak, strong = sign("a", 0.02, 0.02, 0.02, votes=[POOR]), sign("b", 0.9, 0.9, 0.9)
    assert sources.sign_fits([weak], 2026, {})["gan"] > 0.45
    assert sources.sign_fits([strong], 2026, {})["gan"] == pytest.approx(0.95 / 1.5)
    assert sources.sign_fits([strong], 2026, {"gan": 0.1})["gan"] == pytest.approx(0.55 / 1.5)


def test_judge_who_is_unsure_lowers_the_weight_instead_of_the_level():
    sure, unsure = (sources.sign_fits([sign("a", *v, votes=[PAPER])], 2026, {})["gan"] for v in ([0.9, 0.9, 0.9], [0.9, 0.9, None]))
    assert 0.55 < unsure < sure and sources.sign_fits([sign("a", None)], 2026, {}) == {}


def test_many_pages_about_a_famous_place_do_not_beat_one_good_page_about_a_quiet_one():
    famous, quiet = [sign(url, 0.9, votes=[PAPER]) for url in "abcdef"], [sign("g", 0.9, place="xa")]
    fits = sources.sign_fits([*famous, *quiet], 2026, {"gan": 0.01, "xa": 0.01})
    assert fits["gan"] == fits["xa"] and fits["xa"] > 20 * 0.01


def test_two_quotes_from_one_page_count_as_one_source():
    once, twice = sign("a", 0.9), sign("a", 0.9)
    twice.quote = "một câu khác cùng trang"
    assert sources.sign_fits([once, twice], 2026, {}) == sources.sign_fits([once], 2026, {})
