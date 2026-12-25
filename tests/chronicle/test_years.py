import pytest

from neo_timeline.chronicle.canchi import can_chi, is_valid_can_chi, parse_number
from neo_timeline.chronicle.years import read_years


def years(*lines):
    return [(row.year, row.status) for row in read_years("\n".join(lines))]


@pytest.mark.parametrize("year, expected", [(1226, "丙戌"), (1257, "丁巳"), (1288, "戊子")])
def test_can_chi(year, expected):
    assert can_chi(year) == expected


def test_only_60_pairs_are_valid():
    assert is_valid_can_chi("甲子")
    assert not is_valid_can_chi("甲丑")


@pytest.mark.parametrize(
    "text, expected",
    [("元", 1), ("九", 9), ("十", 10), ("十一", 11), ("二十", 20), ("二十一", 21)],
)
def test_parse_number(text, expected):
    assert parse_number(text) == expected


def test_reads_first_headings_of_volume_5():
    assert years("丙戌建中二年春正月", "丁亥三年試三教子", "戊子四年春正月") == [
        (1226, "ok"),
        (1227, "ok"),
        (1228, "ok"),
    ]


def test_era_name_starting_with_a_digit_character():
    assert years("壬子元豊二年春正月") == [(1252, "ok")]


def test_wrong_can_chi_is_flagged_and_does_not_shift_later_years():
    # Wikisource ghi 丁卯 (1267) ở chỗ phải là 乙卯 (1255)
    assert years("壬子元豊二年", "癸丑三年", "甲寅四年", "丁卯五年", "丙辰六年") == [
        (1252, "ok"),
        (1253, "ok"),
        (1254, "ok"),
        (1255, "review"),
        (1256, "ok"),
    ]


def test_missing_heading_is_flagged():
    assert years("丙戌建中二年", "戊子四年") == [(1226, "ok"), (1228, "review")]


def test_no_agreement_gives_no_year():
    # niên hiệu cho 1230, thứ tự cho 1227, can chi không khớp năm nào
    assert years("丙戌建中二年", "甲子六年") == [(1226, "ok"), (None, "review")]


def test_can_chi_of_a_day_is_not_a_heading():
    assert years("九月，庚辰，朔，日食。", "二月，甲辰，朔，靖國大王") == []
