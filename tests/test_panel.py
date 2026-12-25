from neo_timeline import panel
from neo_timeline.places import MOUNTAIN, TOWN, Place
from neo_timeline.recheck import _numbers

TOP = Place("ba-vi-dinh", "Ba Vì (khu đền trên đỉnh)", 21.06, 105.36, 1115, MOUNTAIN, 3)
FAR = Place("khac", "Phố Khác", 21.07, 105.38, 20, TOWN, 1)


def test_place_is_matched_by_name_even_when_the_coordinates_are_a_little_off():
    assert panel.settle({"ten": "Vườn quốc gia Ba Vì", "lat": 21.15, "lon": 105.40}, [FAR, TOP]) == TOP
    assert panel.settle({"ten": "Ba Vì", "lat": 16.0, "lon": 108.0}, [FAR, TOP]) is None
    assert panel.settle({"ten": "Quán ven đường", "lat": 21.071, "lon": 105.381}, [FAR, TOP]) in (FAR, TOP)


def test_question_wanted_by_most_agents_is_looked_up_first():
    asked = [{"manh_moi": m, "cau_hoi": f"{m}{i}"} for i, m in enumerate(["A1", "K7", "K7", "M2", "A1", "K7"])]
    chosen = panel.best_questions(panel.Panel(questions=asked), {"A1", "K7", "K9"})
    assert [q["cau_hoi"] for q in chosen] == ["K71", "A10"]


def test_same_amount_written_differently_counts_as_one_number():
    assert _numbers("60k") == _numbers("60.000đ") == _numbers("60 nghìn") and _numbers("5.000đ") != _numbers("10k")
    assert _numbers("vé 60k theo T11") == _numbers("60k")
