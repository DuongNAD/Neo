"""Ba lỗi suy rộng đã gặp ở các ca lịch sử. Mỗi bài có một phát biểu hẹp được phép và một phát biểu rộng bị chặn."""

import json
import random
import re
import shutil
import subprocess
import sys
from copy import deepcopy
from datetime import datetime, timedelta
from itertools import product
from pathlib import Path

import pytest

from neo_timeline import cli
from neo_timeline.chronicle import clocks, counts, logic, notebook, origins, sky, timeline

EXAMPLES = Path(__file__).parents[2] / "examples"
SQUARE = notebook.read(EXAMPLES / "thien-an-mon-1989.json")
RIVER = notebook.read(EXAMPLES / "bach-dang-1288.json")
FORT = notebook.read(EXAMPLES / "dien-bien-phu.json")


def views(data):
    return timeline.build(data)[1]


def pick(data, start):
    return next(v for v in views(data) if v.name.startswith(start))


def record(code, low, high, **more):
    return {"id": code, "source": code, "locator": "L1", "quote": code, "verification": "thử",
            "low": low, "high": high} | more


# Đồng hồ của từng nguồn


def test_a_free_clock_matches_trying_every_shift():
    rng = random.Random(1989)
    for _ in range(150):
        bounds = {}
        for key in "abcd":
            low = rng.randint(1, 9)
            bounds[key] = (low, low + rng.randint(0, 2))
        links = [("L1", "a", "b", "not_after"), ("L2", "c", "d", rng.choice([None, 0, 1])), ("L3", "a", "d", "not_after")]
        clocked = {"a": "s", "d": "s"}

        def fits(shift, bounds=bounds, links=links, clocked=clocked):
            moved = {k: (lo + shift, hi + shift) if k in clocked else (lo, hi) for k, (lo, hi) in bounds.items()}
            return not logic.solve({k: tuple(logic.civil(n) for n in w) for k, w in moved.items()}, links).conflicts

        possible = [n for n in range(-30, 31) if fits(n)]
        result = logic.solve(bounds, links, clocks=clocked)
        if result.conflicts:
            assert not possible
            continue
        low, high = result.offsets["s"]
        assert possible == [n for n in range(-30, 31) if (low is None or n >= low) and (high is None or n <= high)]


def test_without_clocks_the_solver_is_unchanged():
    bounds = {"a": (1, 4), "b": (2, 2)}
    plain = logic.solve(bounds, [("L", "a", "b", None)])
    assert plain.offsets == {} and plain.windows["a"].high == 1


def test_one_clock_can_explain_a_gap_but_not_a_gap_inside_the_same_witness():
    both = {d.sources: d for d in clocks.drifts(views(SQUARE), "B")}
    fang = next(d for names, d in both.items() if "Phương Chính · 1999" in names)
    # Hẹp: hai lời kể khớp nếu đồng hồ của Phương Chính chậm ít nhất 30 phút.
    assert fang.span[0] == 30 and fang.widen == 30
    report = next(d for names, d in both.items() if "Trần Hy Đồng · 30/6/1989" in names)
    assert report.span[1] == -30
    # Rộng: D gán hai giờ của cùng một nhân chứng làm một, nên không đồng hồ nào cứu được.
    inside = next(d for d in clocks.drifts(views(SQUARE), "D") if "Phương Chính · 1999" in d.sources)
    assert inside.span is None and inside.widen == 45


def test_every_shift_inside_the_span_really_fits_and_the_next_one_does_not():
    for data in (SQUARE, FORT, RIVER):
        for view in views(data):
            for d in clocks.drifts([views(data)[0], view], view.name):
                if d.span is None:
                    continue
                for edge, outward in ((d.span[0], -1), (d.span[1], 1)):
                    if edge is None:
                        continue
                    for shift, fits in ((edge, True), (edge + outward, False)):
                        moved = clocks.shifted(view, d.members, shift)
                        assert bool(notebook.analyze(moved, view.links)[0].conflicts) is not fits, (view.name, d, shift)


def test_a_shift_shared_by_every_source_is_never_seen():
    base = views(RIVER)[0]
    everyone = clocks.drift(base, list(base.rows))
    assert everyone == (None, None)
    for days in (-400, -1, 1, 60, 5000):
        assert not notebook.analyze(clocks.shifted(base, list(base.rows), days), base.links)[0].conflicts


# Giờ báo tin và giờ xảy ra


def test_a_report_time_is_only_an_upper_bound():
    data = {"version": 1, "unit": "minute", "records": [
        record("E", "1954-05-07 17:30", "1954-05-07 17:30", timeOf="report"),
        record("S", "1954-05-07 16:20", "1954-05-07 16:20")],
        "links": [{"id": "L", "from": "E", "to": "S", "kind": "same", "source": "x", "locator": "x", "quote": "x", "verification": "x"}]}
    window = views(data)[0].analysis.windows["E"]
    assert window.low == window.high
    data["records"][0]["timeOf"] = "event"
    assert views(data)[0].analysis.conflicts
    data["records"][0]["timeOf"] = "guess"
    with pytest.raises(ValueError, match="timeOf"):
        notebook.parse(data)


# Cùng giờ chưa phải cùng một việc


def test_same_time_between_different_places_or_people_is_not_the_same_event():
    text = timeline.report(SQUARE)
    warned = [line for line in text.splitlines() if "chưa chắc cùng một việc" in line]
    assert any("F1 = C1" in line and "nơi" in line for line in warned)
    assert any("F3 = P1" in line and "nơi" in line for line in warned)
    assert not any("R1" in line for line in warned)


def test_one_label_at_two_times_is_two_events():
    data = {"version": 1, "unit": "day", "records": [
        record("A", "1288-01-10", "1288-01-10", stage="đón lương"),
        record("B", "1288-04-09", "1288-04-09", stage="đón lương"),
        record("C", "1288-04-09", "1288-04-10", stage="đón lương")]}
    lines = timeline.repeated(views(data)[0], "day")
    assert len(lines) == 2 and all("A" in line for line in lines)
    assert not timeline.repeated(views(notebook.read(EXAMPLES / "kien-k7.json"))[0], "minute")


# Nhiều bài báo từ một nhân chứng


def unlabelled(data):
    data = deepcopy(data)
    for row in data["records"]:
        row.pop("family", None)
    return data


def test_a_news_story_retelling_a_witness_is_suspected_but_not_merged():
    base = views(unlabelled(SQUARE))[0]
    pairs = {frozenset(s.codes): s.why for s in origins.suspects(base)}
    assert any({"F1", "L1"} <= codes for codes in pairs)
    groups = timeline.families(base)
    assert groups["F1"] != groups["L1"], "chỉ nêu để người đọc duyệt, không tự gộp"
    assert not any({"F1", "C1"} <= codes for codes in pairs)


def test_volumes_of_one_book_and_a_shared_quote_are_suspected():
    base = views(unlabelled(RIVER))[0]
    pairs = [s.codes for s in origins.suspects(base)]
    assert any({"Y4", "B0"} <= set(c) for c in pairs)
    twin = {"version": 1, "records": [record("A", 1954, 1954), record("B", 1954, 1954)]}
    for row in twin["records"]:
        row["quote"] = "quân ta đã chiếm sở chỉ huy và bắt toàn bộ bộ tham mưu"
    assert len(origins.suspects(views(twin)[0])) == 1
    twin["records"][1]["quote"] = "đoàn xe tới kho lúc trời đã tối hẳn"
    assert not origins.suspects(views(twin)[0])


def test_two_identical_short_quotes_are_suspected_but_one_is_not():
    data = {"version": 1, "records": [record(k, 1954, 1954, quote=q) for k, q in (("A", "16 giờ"), ("B", "16 giờ"))]}
    assert not origins.suspects(views(data)[0])
    data["records"] += [record(k, 1954, 1954, source=s, quote="17 giờ") for k, s in (("A2", "A"), ("B2", "B"))]
    assert [set(s.codes) for s in origins.suspects(views(data)[0])] == [{"A", "B", "A2", "B2"}]


def test_two_reports_that_only_share_a_date_are_not_suspected():
    assert not origins.suspects(views(FORT)[0])


def test_groups_already_declared_are_not_reported_again():
    assert not any({"F1", "L1"} <= set(s.codes) for s in origins.suspects(views(SQUARE)[0]))


# Số liệu theo phạm vi


def toll(code, low=None, high=None, **more):
    row = {"id": code, "source": code, "locator": "tr. 1", "quote": code, "verification": "thử",
           "who": "dân thường", "place": "Bắc Kinh", "start": 1989, "end": 1989, **more}
    return row | {k: v for k, v in (("atLeast", low), ("atMost", high)) if v is not None}


def compared(*rows):
    header, _, _ = notebook.parse({"version": 1, "counts": list(rows)})
    return counts.report(header["counts"], "year")


def test_numbers_with_different_scopes_are_not_compared_or_added():
    text = "\n".join(compared(toll("N1", 200, 300), toll("N2", 1000, None, who="dân thường và quân nhân")))
    assert "không so trực tiếp" in text and "đối tượng" in text and "[CONFLICT]" not in text


def test_the_same_scope_with_disjoint_numbers_is_a_conflict():
    assert any(line.startswith("  [CONFLICT]") for line in compared(toll("N1", 700000, 700000), toll("N2", 170000, 170000)))
    assert not any("[CONFLICT]" in line for line in compared(toll("N1", 200, None), toll("N2", 1000, None)))


def test_a_part_is_inside_its_total_and_cannot_exceed_it():
    part = toll("N2", 36, 36, who="sinh viên", within="N1")
    text = "\n".join(compared(toll("N1", 200, 300), part))
    assert "nằm trong N1" in text and "không cộng" in text and "[CONFLICT]" not in text
    assert "[CONFLICT]" in "\n".join(compared(toll("N1", 20, 30), part))
    for bad in (part | {"within": "N9"}, part | {"within": "N2"}, part | {"atLeast": -1}, part | {"atLeast": 40, "atMost": 2}):
        with pytest.raises(ValueError):
            compared(toll("N1", 200, 300), bad)
    with pytest.raises(ValueError, match="vòng"):
        compared(toll("N1", 200, 300, within="N2"), part)


def test_a_scope_left_blank_is_reported_as_unknown():
    text = "\n".join(compared(toll("N1", 5, 5), toll("N2", 9, 9, place="")))
    assert "chưa ghi nơi" in text and "[CONFLICT]" not in text


def test_the_square_case_separates_the_two_death_tolls():
    text = timeline.report(SQUARE)
    assert "SỐ LIỆU THEO PHẠM VI" in text
    assert re.search(r"N1 ↔ N3 · không so trực tiếp · khác .*khoảng thời gian", text)
    assert "nằm trong N1" in text


# Mốc thiên văn độc lập với lời kể


def test_new_moons_match_published_times():
    # Meeus, Astronomical Algorithms, ví dụ 49.a: 18/02/1977 lúc 03:37 TD. Và 30/12/2024 lúc 22:27 UT.
    for near, known in ((datetime(1977, 2, 15), datetime(1977, 2, 18, 3, 37)), (datetime(2024, 12, 28), datetime(2024, 12, 30, 22, 27))):
        assert abs(sky.new_moon(near) - known) < timedelta(minutes=5)


def test_the_third_month_of_1288_begins_at_a_new_moon():
    # 09/04/1288 Julius là 16/04 Gregorius kéo ngược, mùng 8, nên mùng 1 là 09/04.
    first = datetime(1288, 4, 9)
    local = sky.new_moon(first) + timedelta(hours=7)
    assert abs(local - (first + timedelta(hours=12))) < timedelta(days=1)


def test_sunrise_in_beijing_uses_the_clock_in_force_in_1989():
    rise = sky.sunrise(datetime(1989, 6, 4), 39.9, 116.4, hours=9)
    assert abs(rise - datetime(1989, 6, 4, 5, 47)) < timedelta(minutes=4)


# Lệnh và phiếu trên trình duyệt


def test_the_clock_trial_is_printed_on_request(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["neo", "timeline", str(EXAMPLES / "thien-an-mon-1989.json"), "--thu-dong-ho"])
    cli.main()
    out = capsys.readouterr().out
    assert "THỬ LỆCH ĐỒNG HỒ" in out and "không phát hiện được" in out
    monkeypatch.setattr(sys, "argv", ["neo", "timeline", str(EXAMPLES / "thien-an-mon-1989.json")])
    cli.main()
    assert "THỬ LỆCH ĐỒNG HỒ" not in capsys.readouterr().out


@pytest.mark.skipif(not shutil.which("node"), reason="cần Node để so JS")
def test_the_browser_form_reads_the_new_fields_the_same_way():
    html = (EXAMPLES / "so-khao-cuu.html").read_text(encoding="utf-8")
    script = re.findall(r'<script id="logic">(.*?)</script>', html, re.DOTALL)[0]
    cases = [SQUARE]
    for kind, code in product(("report", "event"), ("F1", "C1", "L1")):
        data = deepcopy(SQUARE)
        next(r for r in data["records"] if r["id"] == code)["timeOf"] = kind
        cases.append(data)
    script += r"""
const cases=JSON.parse(require("fs").readFileSync(0,"utf8"));
console.log(JSON.stringify(cases.map(c=>scenarios(validate(c)).views.map(v=>[v.name,[...inspect(v).bounds].sort()]))));
"""
    out = subprocess.run(["node", "-e", script], input=json.dumps(cases), encoding="utf-8", capture_output=True, check=True)
    for case, found in zip(cases, json.loads(out.stdout), strict=True):
        for view, (name, bounds) in zip(views(case), found, strict=True):
            assert name == view.name
            assert bounds == [[k, [w.low, w.high]] for k, w in sorted(view.analysis.windows.items())]
