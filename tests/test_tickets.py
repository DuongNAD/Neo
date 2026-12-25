from dataclasses import replace

import pytest

from neo_timeline.places import _spots
from neo_timeline.tickets import CROWDED, MATCH, MISMATCH, UNKNOWN, Payment, explain, fit, prices, read

PAID = Payment("260k gồm 10k 1 xe", 260_000, vehicles=2, parking=10_000)


def test_number_of_people_follows_from_the_total():
    assert PAID.groups((60_000,)) == [(4, 60_000)]
    assert "4 người × 60.000đ + 2 xe × 10.000đ = 260.000đ" in explain(PAID, (60_000,))


def test_three_on_a_motorbike_is_kept_but_scores_lower():
    assert PAID.groups((40_000,)) == [(6, 40_000)]
    assert fit(PAID, (40_000,)) == CROWDED < MATCH
    assert "chở quá" in explain(PAID, (40_000,))
    assert PAID.groups((30_000,)) == []  # 8 người trên 2 xe máy


def test_finding_more_prices_does_not_make_a_place_fit_by_luck():
    one, many = fit(PAID, (60_000,)), fit(PAID, (0, 30_000, 60_000))
    assert one == MATCH and MISMATCH < many < MATCH / 2
    assert fit(PAID, (60_000, 60_000)) == MATCH and PAID.groups((60_000, 60_000)) == [(4, 60_000)]
    assert "chỉ 1/3 nguồn giá khớp" in explain(PAID, (0, 30_000, 60_000))


def test_known_number_of_people_leaves_one_way_to_split():
    four = replace(PAID, people=4)
    assert fit(four, (60_000,)) == MATCH
    assert fit(four, (40_000,)) == MISMATCH
    assert "với 4 người" in explain(four, (40_000,))


def test_free_entry_does_not_match_and_unknown_price_is_not_a_mismatch():
    assert fit(PAID, (0,)) == MISMATCH < fit(PAID, None) == UNKNOWN < fit(PAID, (60_000,)) == MATCH


def test_every_listed_price_belongs_to_a_known_spot():
    assert set(prices()) <= {s["id"] for s in _spots()}


def test_total_smaller_than_parking_is_refused():
    with pytest.raises(ValueError):
        read({"cau": "", "tong": 20_000, "xe": 2, "gui_xe": 10_000})
