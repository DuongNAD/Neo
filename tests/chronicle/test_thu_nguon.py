"""Bảng số trong docs/thu-nguon-va-dong-ho.txt phải chạy lại ra đúng, và phép cài lỗi không được tự làm lộ đáp án."""

import runpy
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
TRIAL = runpy.run_path(str(ROOT / "examples/thu_nguon_va_dong_ho.py"))
SAVED = (ROOT / "docs/thu-nguon-va-dong-ho.txt").read_text(encoding="utf-8")


@pytest.mark.parametrize("part", [1, 4, 5])
def test_the_saved_table_can_be_reproduced(part):
    assert "\n".join(TRIAL[f"part_{part}"]()) in SAVED


def test_every_layer_of_outside_anchors_keeps_the_true_date():
    """Mức dịch 0 bị loại khỏi phép đếm, nên phải soát riêng rằng ngày thật qua được mọi lớp."""
    counts = [count for _, count, _ in TRIAL["blind_shifts"](3700)]
    assert counts == sorted(counts, reverse=True) and counts[0] == 7400
    assert counts[3] and counts[4] == 0  # cùng ngày trong mùa, khác can chi năm
    globals_ = TRIAL["blind_shifts"].__globals__
    first = globals_["datetime"](1288, 4, 9)
    sky, day = globals_["sky"], globals_["timedelta"]
    assert (sky.new_moon(first) + day(hours=7)).date() == first.date()
    assert sky.sun_longitude(first) < 30 < sky.sun_longitude(first + day(days=29))


def test_two_witnesses_can_never_say_whose_clock_is_wrong():
    assert {TRIAL["witnesses"](2, seed, "cả nhân chứng", "gap") for seed in range(20)} == {"nhiều nghi phạm"}
    assert {TRIAL["witnesses"](3, seed, "cả nhân chứng", "gap") for seed in range(20)} == {"đúng người, đúng mức"}


def test_one_misread_year_is_not_blamed_on_a_clock():
    assert {TRIAL["witnesses"](3, seed, "một mốc", "gap") for seed in range(20)} == {"không đồng hồ nào gỡ được"}
