from neo_timeline.causes import AFTER, UNKNOWN, rank


def cause(name, code, level="ủng hộ mạnh", when=None, common="thỉnh thoảng"):
    return {"ten": name, "thuong_gap": common, "can_cu": [{"ma": code, "muc": level, "luc": when}]}


def test_evidence_after_the_event_counts_less_and_is_marked():
    before, after, unknown = rank(
        "2026-12-23T12:00",
        [cause("thức khuya", "K1", when="2026-12-23T01:00"), cause("hay dậy muộn", "K2", when="2026-12-24T09:00")],
        {"K1", "K2"},
    )
    assert before.name == "thức khuya" and before.chance > after.chance
    assert after.note == AFTER and unknown.name == UNKNOWN


def test_cause_without_known_evidence_is_dropped_and_unknown_always_remains():
    causes = rank("2026-12-23T12:00", [cause("bịa ra", "K9")], {"K1"})
    assert [c.name for c in causes] == [UNKNOWN] and causes[0].chance == 1


def test_chances_add_up_and_bad_times_do_not_crash():
    causes = rank("không rõ", [cause("a", "K1", when="sáng nay"), cause("b", "K1", "chống lại")], {"K1"})
    assert abs(sum(c.chance for c in causes) - 1) < 1e-9


def test_numbers_worked_out_by_the_machine_weigh_less_than_testimony():
    said, computed, _ = rank("2026-12-23T12:00", [cause("có người kể", "K1"), cause("máy tự tính", "M1")], {"K1", "M1"})
    assert said.name == "có người kể" and said.chance > computed.chance
