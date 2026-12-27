import hashlib
import json
import sys

import pytest

from neo_timeline import ai, cli, grade, story

REPORT = """# Tôi đã đi đâu?
| Núi Gần | 80% |
### Kịch bản 1: Núi Gần, 80%
1. **13h, bãi xe**: Bốn người ăn mì ở quán.
2. **15h, bãi xe**: Cả nhóm cùng leo.

Câu chuyện có hợp lý không: **liền mạch**.
- nhỏ (AI): hai người ngồi lại chờ
### Kịch bản 2: Núi Đôi, 20%
1. **13h**: Hai người ngồi lại chờ.
## Tại sao? (suy đoán)
- dậy muộn nên chưa ăn: 60%
## Căn cứ
- K1: về lúc 18h
"""
TRUTH = [{"ma": m, "loai": "việc", "noi_dung": t} for m, t in (("an", "ăn mì ở quán"), ("tach", "nhóm tách đôi"), ("doi", "chưa ăn vì dậy muộn"))]


class Judges:
    def __init__(self, *sheets):
        self.sheets = sheets

    def ask(self, prompt, schema):
        return self.sheets[(int(prompt.split("số ")[1][0]) - 1) % len(self.sheets)]  # chín người, chia đều cho các phiếu


def sheet(against=(), **marks):
    return {"cham": [{"ma": k, "muc": level, "cau": quote} for k, (level, quote) in marks.items()], "noi_trai": [{"cau": c, "trai_voi": "x"} for c in against]}


def test_only_the_top_story_and_the_reasons_are_graded():
    story = grade.told(REPORT)
    assert "Bốn người ăn mì" in story and "dậy muộn" in story
    assert not any(x in story for x in ("ngồi lại chờ", "K1", "| Núi Gần"))


def test_score_is_the_average_of_the_judges_and_a_mark_without_a_real_quote_is_silence():
    said = (grade.SAID, "Bốn người ăn mì ở quán.")
    rows, against = grade.grade(REPORT, TRUTH, Judges(
        sheet(["Cả nhóm cùng leo."], an=said, tach=(grade.SAID, "hai người ngồi lại chờ"), doi=(grade.SAID, "dậy muộn nên chưa ăn")),
        sheet(["cả nhóm cùng leo", "câu bịa"], an=said, tach=(grade.WRONG, "Cả nhóm cùng leo."), doi=(grade.MAYBE, "dậy muộn nên chưa ăn")),
        sheet(an=(grade.SILENT, ""), tach=(grade.WRONG, "Cả nhóm cùng leo."), doi=(grade.SILENT, "")),
    ))
    assert [r["muc"] for r in rows] == [grade.SAID, grade.WRONG, grade.SILENT]  # ba ý kiến khác nhau thì lấy mức khắt khe
    assert [r["diem"] for r in rows] == pytest.approx([2 / 3, 0, 1 / 2])
    assert len(against) == 1 and grade.score(rows) == pytest.approx(7 / 18)
    text = grade.report(rows, against)
    assert "Điểm: 39% của 3 sự việc" in text and "Số câu trong chuyện trái sự thật: 1" in text and "9 người chấm khác ý nhau ở 3/3" in text


def test_answer_file_must_be_complete(tmp_path):
    with pytest.raises(ValueError, match="chưa có"):
        grade.read_truth(tmp_path / "dap_an.toml")
    (tmp_path / "dap_an.toml").write_text('[[su_viec]]\nma = "a"\nnoi_dung = "x"\n', encoding="utf-8")
    with pytest.raises(ValueError, match="su_viec"):
        grade.read_truth(tmp_path / "dap_an.toml")


ASKED = """### Kịch bản 1: Hồ, 100%

- "xe hết điện": chuyện này xảy ra ở chiều nào? [G1] Chưa ngã ngũ, hai cách đầu chưa hơn nhau rõ.
  - 50%: chỉ lúc về [K1, M2]
  - 40%: chỉ lúc đi [K1]
  - 10%: lý do khác, chưa biết
- Họ ghé theo thứ tự nào? [G2]
  - 80%: quán, rồi chợ [K2]
  - 5%: chợ, rồi quán
  - 15%: lý do khác, chưa biết
"""


def test_how_far_the_percentages_can_be_trusted():
    answers = [{"cau": "xe hết điện", "dung": "chỉ lúc về"}, {"cau": "ghé theo thứ tự", "dung": grade.OUTSIDE}, {"cau": "câu không được hỏi", "dung": "có"}]
    rows = grade.trust(ASKED, answers)
    assert [(r["cho"], r["tin"]) for r in rows] == [(0.5, 0.5), (0.15, 0.8)]
    assert "đúng 1/2 lần (50%), trong khi máy tự tin trung bình 65%" in grade.trust_report(rows)
    renamed = grade.trust(ASKED, [{"cau": "xe hết điện", "dung": ["tên mới của cách này", "chỉ lúc đi"]}])
    assert (renamed[0]["dung"], renamed[0]["cho"]) == ("chỉ lúc đi", 0.4)
    with pytest.raises(ValueError, match="không phải một cách trả lời"):
        grade.trust(ASKED, [{"cau": "xe hết điện", "dung": "cả hai lúc"}])


class Deaf:
    """AI không được phép bị hỏi: mọi lượt gọi là một lỗi của mã nguồn."""

    def ask(self, prompt, schema):
        raise AssertionError("đã gọi AI trong khi không có gì để chấm")


def test_the_nine_judges_are_asked_exactly_what_the_published_scores_were_asked():
    """Đổi một chữ trong câu hỏi là các điểm đã công bố ở docs/cham-diem.md hết so được với điểm mới."""
    asked = []

    class Ear:
        def ask(self, prompt, schema):
            asked.append((prompt, schema))
            return {"cham": [], "noi_trai": []}

    grade.grade(REPORT, TRUTH, Ear())
    sheet = json.dumps(sorted(prompt for prompt, _ in asked), ensure_ascii=False) + json.dumps(asked[0][1], ensure_ascii=False, sort_keys=True)
    assert hashlib.sha256(sheet.encode()).hexdigest() == "83b3334fbfbae470a7658727387933817a5950b036963ecb15b50047fb4fc9ab"
    assert (len(asked), len({prompt for prompt, _ in asked})) == (9, 9)  # chín câu khác nhau, nếu không thì kho lưu trả về một câu trả lời cho cả chín
    assert (grade.MODEL, grade.EFFORT, grade.JUDGES) == ("claude-sonnet-5-6", "low", 9)


def test_the_arithmetic_of_the_nine_judges():
    said, half, none, wrong = (grade.SAID, "Bốn người ăn mì"), (grade.MAYBE, "Bốn người ăn mì"), (grade.SILENT, ""), (grade.WRONG, "Cả nhóm cùng leo")
    marks = {"an": [said] * 4 + [half] * 3 + [none, wrong], "tach": [said] * 4 + [half] * 4 + [none], "doi": [wrong] * 3 + [none] * 3 + [said] * 3}
    against = [["Cả nhóm cùng leo"]] * 3 + [["Bốn người ăn mì"]] * 2 + [[]] * 4  # ba người cùng nói thì tính, hai thì chưa
    rows, kept = grade.grade(REPORT, TRUTH, Judges(*(sheet(against[n], **{k: v[n] for k, v in marks.items()}) for n in range(9))))
    assert [r["diem"] for r in rows] == pytest.approx([5.5 / 9, 6 / 9, 3 / 9])
    assert [r["muc"] for r in rows] == [grade.SAID, grade.MAYBE, grade.WRONG]  # bằng phiếu thì lấy mức khắt khe
    assert grade.score(rows) == pytest.approx(14.5 / 27)
    assert [(a["cau"], len(a["ai"])) for a in kept] == [("Cả nhóm cùng leo", 3)]


NEO = """# Tôi đã đi đâu?

| Nơi xa nhất của chuyến đi | Xác suất |
|---|---|
| Núi Gần (700 m) | 80% |

### Kịch bản 1: Núi Gần, 80%

Bản khả dĩ nhất, khoảng 60%, giả định: đi bốn người.

Bốn người đi xe máy tới Núi Gần, dọc đường nghe hỏi leo mấy \\"quả\\".

![Sơ đồ Núi Gần, số đen là thứ tự cảnh](so_do_gan.svg)

Khung giờ và địa hình do máy tính ra, mọi cảnh phải nằm trong khung này:

- Tới nơi khoảng 13:00–13:30. [M3]

**Trong chuyến đi**

1. **13:00–13:30, bãi xe, bốn người**: Bốn người ăn mì ở quán dưới chân núi. Vì sao: Cả nhóm dậy muộn. Cũng có thể: Họ mang cơm nắm theo. [gần như chắc; suy đoán: K1, M3]
2. **15:00–16:00, bờ suối, bốn người**: Cả nhóm ghé suối rửa chân rồi mới về. [chỉ là đoán; suy đoán: G1]

Những chỗ lời kể không nói rõ, máy cân các khả năng:

- Ai trả tiền ăn? [G1]
  - 60%: chia đều cho cả nhóm

Yếu tố làm kịch bản thay đổi:

- Thời tiết: chiều có thể mưa [G1]

Câu chuyện có hợp lý không: **liền mạch**.

Điểm yếu nhất: chưa rõ giờ về.

Mức khớp với từng manh mối:

- giờ tới: khớp

### Kịch bản 2: Núi Đôi, 20%

1. **13:00–13:30, chợ, hai người**: Hai người ngồi lại chờ. [có khả năng; suy đoán: K1]

## Tại sao? (suy đoán, không phải điều đã biết)

- dậy muộn nên chưa ăn: 60%
"""
DIRECT = """# Hỏi thẳng AI, không qua Neo

| Nơi | Khả năng |
|---|---|
| Núi Gần | 33% |
| Núi Đôi | 20% |

### Kịch bản 1: Núi Gần (xã Gần)

- **Khoảng 7:00–8:00**, nhà: Bốn người soạn đồ rồi đi xe máy (đồ mang theo là đoán). Vì: muốn về trong ngày.
- **Khoảng 13:00**, quán dưới chân núi: Cả nhóm ăn mì. Vì: đã quá trưa.

## Tại sao

- Đi Chủ nhật vì cả nhóm được nghỉ.
"""


def without_scenes(*parts):
    """Báo cáo của Neo mà kịch bản 1 chỉ còn những phần này, các phần sau nó giữ nguyên."""
    head, _, rest = NEO.partition("### Kịch bản 1: Núi Gần, 80%\n")
    return head + "".join(parts) + "\n### Kịch bản 2" + rest.partition("\n### Kịch bản 2")[2]


NAME = "### Kịch bản 1: Núi Gần, 80%\n"


@pytest.mark.parametrize("report", [
    "", "# Tôi đã đi đâu?\n\n## Tại sao?\n\n- dậy muộn nên chưa ăn: 60%\n",
    without_scenes(),  # hết tiền trước khi kể nơi đứng đầu: vẫn còn kịch bản 2 và phần lý do
    without_scenes(NAME),
    without_scenes(NAME, "\n![Sơ đồ Núi Gần](so_do_gan.svg)\n\nKhung giờ và địa hình do máy tính ra, mọi cảnh phải nằm trong khung này:\n\n- Tới nơi khoảng 13:00–13:30. [M3]\n"),
    without_scenes(NAME, "\nNhững chỗ lời kể không nói rõ, máy cân các khả năng:\n\n- Ai trả tiền? [G1]\n  - 60%: chia đều\n\nCâu chuyện có hợp lý không: **liền mạch**.\n"),
])
def test_a_report_without_its_main_story_is_refused_not_scored(report, tmp_path):
    assert grade.told(report) == ""
    assert grade.scenario(report) == ""
    with pytest.raises(grade.NoStory, match="không có câu chuyện để chấm"):
        grade.grade(report, TRUTH, Deaf())
    with pytest.raises(grade.NoStory, match="không có câu chuyện để chấm"):
        grade.claims(report, tmp_path, [], Deaf())


def test_both_report_formats_keep_their_story():
    assert "Bốn người ăn mì" in grade.told(NEO) and "dậy muộn nên chưa ăn" in grade.told(NEO) and "Hai người ngồi lại" not in grade.told(NEO)
    assert "Cả nhóm ăn mì" in grade.told(DIRECT) and "được nghỉ" in grade.told(DIRECT) and "33%" not in grade.told(DIRECT)
    # Tách ý thì chỉ lấy điều kịch bản 1 kể là đã xảy ra, không lấy cách khác, câu bỏ ngỏ, lời soát hay phần lý do.
    story = grade.scenario(NEO)
    assert "Vì sao: Cả nhóm dậy muộn. [gần như chắc]" in story and "rồi mới về. [chỉ là đoán]" in story and "Tới nơi khoảng 13:00" in story
    assert not any(x in story for x in ("suy đoán", "cơm nắm", "Sơ đồ", "chia đều", "chiều có thể mưa", "liền mạch", "giờ về", "khớp", "dậy muộn nên"))
    assert grade.scenario(DIRECT) == DIRECT[DIRECT.index("### Kịch bản 1"):DIRECT.index("## Tại sao")].strip()


CLUES = ["Hôm đó bọn mình bốn người đi xe máy.", "Đi một mình"]
FACTS = """[[su_viec]]
ma = "an"
loai = "việc"
noi_dung = "Bốn người ăn mì ở quán dưới chân núi."

[[su_viec]]
ma = "suoi"
loai = "việc"
noi_dung = "Không ai ghé suối, leo xong là về thẳng."

[[su_viec]]
ma = "xe"
loai = "việc"
noi_dung = "đi xe máy"
"""


@pytest.fixture
def case(tmp_path):
    (tmp_path / "dap_an.toml").write_text(FACTS, encoding="utf-8")
    return tmp_path


class Readers:
    """AI giả: một danh sách ý, rồi mỗi người đối chiếu một bảng riêng."""

    def __init__(self, items, *sheets):
        self.items, self.sheets, self.asked = items, sheets, []

    def ask(self, prompt, schema):
        self.asked.append(prompt)
        if schema == grade.SPLIT:
            return {"cac_y": [{"loai": "việc", "y": y, "cau": quote} for y, quote in self.items]}
        return {"xet": self.sheets[(int(prompt.split("số ")[1][0]) - 1) % len(self.sheets)]}


def mark(code, verdict=grade.UNCHECKED, fact="", clue="", manner=grade.STATED):
    return {"ma": code, "manh_moi": clue, "cach_noi": manner, "su_that": fact, "ket_luan": verdict}


EATING = ("Nhóm ăn mì ở quán.", "Bốn người ăn mì ở quán dưới chân núi")
ATE, STREAM = "ăn mì ở quán dưới chân núi", "Không ai ghé suối"


def test_one_fixed_list_of_claims_is_checked_by_three_separate_judges(case):
    readers = Readers([EATING, ("Nhóm  ăn mì ở quán", "Bốn người ăn mì ở quán"), ("Nhóm dậy muộn.", "Cả nhóm dậy muộn")], [mark("Y1", grade.RIGHT, ATE)])
    found = grade.claims(NEO, case, CLUES, readers)
    split, *checks = readers.asked
    assert "Bốn người ăn mì" in split and not any(x in split for x in ("Không ai ghé suối", "Hôm đó bọn mình"))  # người tách ý không được thấy đáp án
    assert len(set(checks)) == len(checks) == 3  # câu hỏi giống hệt nhau thì kho lưu trả về cùng một phiếu
    assert len({c.split("số ", 1)[1][1:] for c in checks}) == 1 and all(x in checks[0] for x in ("- suoi: Không ai ghé suối", CLUES[0], "- Y2 (việc): Nhóm dậy muộn."))
    assert [(r["ma"], r["y"]) for r in found["cac_y"]] == [("Y1", "Nhóm ăn mì ở quán."), ("Y2", "Nhóm dậy muộn.")]  # ý ghi hai lần chỉ tính một
    assert found["nguoi_cham"] == grade.CHECKERS == 3 and json.loads(json.dumps(found)) == found


def test_judges_see_how_sure_each_report_is_of_its_place(case):
    """Bản hỏi thẳng chỉ ghi phần trăm ở bảng đầu trang, mà thiếu nó thì không biết nơi đến là khẳng định hay đoán."""
    for report, title in ((NEO, "### Kịch bản 1: Núi Gần, 80%\n"), (DIRECT, "### Kịch bản 1: Núi Gần (xã Gần), 33%\n")):
        readers = Readers([("Nơi đến là Núi Gần.", title.rpartition(",")[0])], [mark("Y1", manner=grade.SUPPOSED)])
        found = grade.claims(report, case, CLUES, readers)
        assert all(title in prompt for prompt in readers.asked[1:]) and found["doan"]["tong"] == 1 and found["loi_cham"]["cau"] == 0


def test_new_claims_are_counted_by_how_the_report_says_them(case):
    items = [
        EATING, ("Nhóm ghé suối.", "Cả nhóm ghé suối rửa chân rồi mới về"), ("Nhóm có bốn người.", "Bốn người đi xe máy tới Núi Gần"),
        ("Nhóm dậy muộn.", "Vì sao: Cả nhóm dậy muộn"), ("Nơi đến là Núi Gần.", "Kịch bản 1: Núi Gần, 80%"),
    ]
    sheet = [
        mark("Y1", grade.RIGHT, ATE), mark("Y2", grade.FALSE, STREAM), mark("Y3", clue="bọn mình bốn người đi xe máy"),
        mark("Y4", manner=grade.SUPPOSED), mark("Y5"),
    ]
    found = grade.claims(NEO, case, CLUES, Readers(items, sheet))
    assert (found["tong"], found["lap_lai"], found["moi"]) == (5, 1, 4)
    assert found["khang_dinh"] == {"tong": 2, "dung": 1, "trai": 0, "khong_kiem_duoc": 1}
    # Cảnh ghé suối được báo cáo ghi là chỉ đoán, nên không ai chấm nó thành khẳng định được.
    assert found["doan"] == {"tong": 2, "dung": 0, "trai": 1, "khong_kiem_duoc": 1}
    assert found["cac_y"][1]["cach_noi"] == grade.SUPPOSED and found["cac_y"][1]["phieu"][0]["cach_noi"] == grade.STATED
    assert found["cac_y"][1]["su_that"] == "Không ai ghé suối, leo xong là về thẳng."  # trọn sự việc, dù phiếu chỉ chép một đoạn
    assert found["cac_y"][2]["manh_moi"] == "bọn mình bốn người đi xe máy"
    text = grade.claims_report(found)
    assert "Kịch bản 1 có 5 ý: 1 ý chỉ nhắc lại manh mối, 4 ý mới." in text
    assert "| báo cáo khẳng định | 2 | 1 | 0 | 1 |" in text and "| báo cáo chỉ đoán | 2 | 0 | 1 | 1 |" in text
    assert "trái sự thật 0/2 (0%), và nếu mọi ý không kiểm được đều sai thì 1/2 (50%)" in text
    assert text.index("Các ý mới trái sự thật:") < text.index("(đoán) Nhóm ghé suối.") < text.index("Các ý mới đúng:") < text.index("(khẳng định) Nhóm ăn mì")
    assert "Nhóm có bốn người" not in text and "Lỗi của bài chấm" not in text


@pytest.mark.parametrize("verdict", [grade.RIGHT, grade.FALSE])
@pytest.mark.parametrize("fact, backed", [
    (ATE, True), ("an: Bốn người ăn mì", True), ("đi xe máy", True), ("xe: đi xe máy", True),
    ("", False), ("mì", False), ("chân núi", False), ("nhóm ăn phở ở thị trấn", False),  # bịa, để trống, hoặc quá ngắn để làm chứng
    ("dưới chân núi. Không ai ghé suối", False),  # ghép hai sự việc
])
def test_a_verdict_needs_a_fact_that_exists(case, verdict, fact, backed):
    found = grade.claims(NEO, case, CLUES, Readers([EATING], [mark("Y1", verdict, fact)]))
    assert found["cac_y"][0]["ket_luan"] == (verdict if backed else grade.UNCHECKED)
    assert bool(found["cac_y"][0]["su_that"]) == backed and found["loi_cham"]["su_that"] == (0 if backed else 3)
    assert found["khang_dinh"]["khong_kiem_duoc"] == (not backed)


@pytest.mark.parametrize("quote, real", [
    ("**13:00–13:30, bãi xe, bốn người**: Bốn người ăn mì ở quán", True), ("dọc đường nghe hỏi leo mấy \"quả\"", True), ("nghe hỏi leo mấy quả.", True),
    ("Bốn người ăn phở ở thị trấn", False), ("", False), ("mì", False),  # bịa, để trống, quá ngắn để làm chứng
    ("Hai người ngồi lại chờ.", False), ("Họ mang cơm nắm theo.", False),  # có trong báo cáo, nhưng là của kịch bản 2 và của một cách khác
])
def test_a_verdict_needs_a_claim_that_the_main_story_makes(case, quote, real):
    found = grade.claims(NEO, case, CLUES, Readers([("Nhóm ăn mì.", quote)], [mark("Y1", grade.RIGHT, ATE)]))
    assert found["tong"] == 1 and found["loi_cham"]["cau"] == (not real)
    assert found["khang_dinh"] == {"tong": 1, "dung": int(real), "trai": 0, "khong_kiem_duoc": int(not real)}
    assert ("Lỗi của bài chấm: 1 ý không thấy câu trích" in grade.claims_report(found)) == (not real)


def test_the_majority_decides_and_the_disagreement_is_shown(case):
    items = [EATING, ("Nhóm ghé suối.", "Cả nhóm ghé suối rửa chân"), ("Nhóm dậy muộn.", "Cả nhóm dậy muộn"), ("Nhóm có bốn người.", "Bốn người đi xe máy tới")]
    right, false = (grade.RIGHT, ATE), (grade.FALSE, STREAM)
    again = {"clue": "bốn người đi xe máy"}
    found = grade.claims(NEO, case, CLUES, Readers(
        items,
        [mark("Y1", *right), mark("Y2", *false), mark("Y3", manner=grade.SUPPOSED), mark("Y4", **again)],
        [mark("Y1", *right), mark("Y2", grade.RIGHT, STREAM), mark("Y3", manner=grade.SUPPOSED), mark("Y4", **again)],
        [mark("Y1", *false), mark("Y2"), mark("Y3"), mark("Y4", *right, clue="câu không có trong manh mối"), mark("Y4", **again)],  # chấm hai lần thì lấy lần đầu
    ))
    eating, stream, late, four = found["cac_y"]
    assert (eating["ket_luan"], eating["su_that"]) == (grade.RIGHT, "Bốn người ăn mì ở quán dưới chân núi.")
    assert (stream["ket_luan"], stream["su_that"]) == (grade.UNCHECKED, "")  # ba người ba ý thì chưa kết luận được gì
    assert late["cach_noi"] == grade.SUPPOSED and four["lap_lai"] is True and four["ket_luan"] == grade.UNCHECKED
    assert [v["ket_luan"] for v in eating["phieu"]] == [grade.RIGHT, grade.RIGHT, grade.FALSE]
    assert found["dong_y"] == {"ket_luan": 1, "lap_lai": 3, "cach_noi": 3, "co_so": 3, "co_so_ket_luan": 0}
    assert "3 người đối chiếu cùng kết luận ở 1/4 ý, riêng các ý có người tìm được sự thật để so thì 0/3." in grade.claims_report(found)


def test_repeating_the_clues_must_be_shown_with_a_real_clue(case):
    items = [("Nhóm có bốn người.", "Bốn người đi xe máy tới"), ("Nhóm ăn mì.", "Bốn người ăn mì ở quán"), ("Đi một mình.", "Cả nhóm dậy muộn")]
    found = grade.claims(NEO, case, CLUES, Readers(items, [mark("Y1", clue="bọn mình bốn người"), mark("Y2", clue="bọn mình ăn mì ở quán"), mark("Y3", clue="đi một mình")]))
    assert [r["lap_lai"] for r in found["cac_y"]] == [True, False, True] and (found["lap_lai"], found["moi"]) == (2, 1)
    assert found["loi_cham"]["manh_moi"] == 3 and "3 phiếu chép sai manh mối tính là ý mới" in grade.claims_report(found)


def test_a_judge_who_skips_a_claim_is_noticed(case):
    found = grade.claims(NEO, case, CLUES, Readers([EATING], [mark("Y1", grade.RIGHT, ATE)], [], [mark("Y9", grade.RIGHT, ATE)]))
    assert found["khang_dinh"] == {"tong": 1, "dung": 0, "trai": 0, "khong_kiem_duoc": 1}
    assert found["loi_cham"] == {"cau": 0, "su_that": 0, "manh_moi": 0, "bo_sot": 2} and "2 phiếu bỏ trống" in grade.claims_report(found)


def test_the_account_of_the_whole_day_is_added_when_it_exists(case):
    assert [f["ma"] for f in grade.read_facts(case)] == ["an", "suoi", "xe"]
    day = "# Cả ngày\n\nGhi theo lời người đi.\n\n1. Rời nhà lúc 6h30,\ntrời còn tối.\n2) Tới bãi xe lúc 9h.\n\n   Gửi xe mất 10 nghìn.\n\nChưa rõ giờ về.\n\n## Nguồn\nbài viết của họ\n"
    (case / "su_that.md").write_text(day, encoding="utf-8")
    assert [(f["ma"], f["noi_dung"]) for f in grade.read_facts(case)[3:]] == [("S1", "Rời nhà lúc 6h30, trời còn tối."), ("S2", "Tới bãi xe lúc 9h. Gửi xe mất 10 nghìn.")]
    readers = Readers([("Nhóm tới lúc 13:00–13:30.", "Tới nơi khoảng 13:00–13:30")], [mark("Y1", grade.FALSE, "Tới bãi xe lúc 9h")])
    assert grade.claims(NEO, str(case), CLUES, readers)["khang_dinh"]["trai"] == 1 and "- S2: Tới bãi xe lúc 9h." in readers.asked[1]
    (case / "su_that.md").write_text("Rời nhà lúc 6h30.\n", encoding="utf-8")
    with pytest.raises(ValueError, match="danh sách đánh số"):  # đọc không ra mà lặng lẽ bỏ qua thì ý nào cũng thành không kiểm được
        grade.claims(NEO, case, CLUES, Deaf())


@pytest.mark.parametrize("where, facts", [
    ('noi_xa_nhat = {ten = "Núi Đôi", lat = 21.1, lon = 105.2}\nda_ghe = [{ten = "Chợ Cũ"}]\n', ["Nơi xa nhất của chuyến đi là Núi Đôi.", "Chuyến đi có ghé Chợ Cũ."]),
    ('[chuyen]\nnoi_xa_nhat = "Núi Đôi"\n', ["Nơi xa nhất của chuyến đi là Núi Đôi."]),  # như examples/dap_an_mau.toml
])
def test_the_true_place_is_a_fact_even_when_no_event_names_it(tmp_path, where, facts):
    (tmp_path / "dap_an.toml").write_text(where + FACTS, encoding="utf-8")
    assert [f["noi_dung"] for f in grade.read_facts(tmp_path)][3:] == facts
    readers = Readers([("Nơi đến là Núi Gần.", "Kịch bản 1: Núi Gần, 80%")], [mark("Y1", grade.FALSE, "Nơi xa nhất của chuyến đi là Núi Đôi")])
    assert grade.claims(NEO, tmp_path, CLUES, readers)["khang_dinh"]["trai"] == 1
    # Đáp án chỉ ghi nơi đến thì cần thêm lời kể cả ngày mới đối chiếu được.
    (tmp_path / "dap_an.toml").write_text(where, encoding="utf-8")
    with pytest.raises(ValueError, match="su_viec"):
        grade.read_facts(tmp_path)
    (tmp_path / "su_that.md").write_text("1. Rời nhà lúc 6h30.\n", encoding="utf-8")
    assert [f["noi_dung"] for f in grade.read_facts(tmp_path)] == facts + ["Rời nhà lúc 6h30."]


def test_a_story_that_claims_nothing_is_not_a_perfect_story(case):
    readers = Readers([(" ", "Bốn người ăn mì ở quán")])
    found = grade.claims(NEO, case, CLUES, readers)
    assert found["tong"] == 0 and len(readers.asked) == 1 and grade.claims_report(found) == "Không đo được báo cáo nói đúng bao nhiêu: AI không tách được ý nào từ kịch bản 1."
    only_guesses = grade.claims(NEO, case, CLUES, Readers([EATING], [mark("Y1", manner=grade.SUPPOSED)]))
    assert only_guesses["khang_dinh"]["tong"] == 0 and "không đo được, vì báo cáo không khẳng định ý mới nào" in grade.claims_report(only_guesses)


class Office:
    """AI giả cho lệnh `neo grade`: vừa là chín người chấm, vừa là người tách ý và người đối chiếu."""

    made, broken, calls, cost = [], False, 13, 0.25

    def __init__(self, *settings):
        self.made.append(settings)

    def ask(self, prompt, schema):
        if schema == grade.GRADE:
            return sheet(an=(grade.SAID, "Bốn người ăn mì"))
        if self.broken:
            raise ai.AIError("đã dùng hết tiền")
        return Readers([EATING], [mark("Y1", grade.RIGHT, ATE)]).ask(prompt, schema)


@pytest.fixture
def office(case, monkeypatch):
    monkeypatch.setattr(ai, "Assistant", Office)
    monkeypatch.setattr(Office, "made", [])
    monkeypatch.setattr(sys, "argv", ["neo", "grade", str(case)])
    (case / "01.txt").write_text(CLUES[0], encoding="utf-8")
    return case


def test_grade_command_prints_both_directions(office, capsys):
    (office / "ket_qua.md").write_text(NEO, encoding="utf-8")
    cli.main()
    shown, saved = capsys.readouterr().out, (office / "cham_ket_qua.md").read_text(encoding="utf-8")
    assert 0 <= shown.index("Điểm: 33% của 3 sự việc") < shown.index("9 người chấm khác ý nhau") < shown.index("| báo cáo khẳng định | 1 | 1 | 0 | 0 |") < shown.index("13 lượt gọi AI mới")
    assert saved.strip() == shown.partition("\n\n13 lượt gọi")[0]
    assert Office.made == [(cli.DATA / "ai", grade.MODEL, grade.EFFORT)]


def test_grade_command_keeps_the_first_table_when_the_second_fails(office, monkeypatch, capsys):
    monkeypatch.setattr(Office, "broken", True)
    (office / "ket_qua.md").write_text(NEO, encoding="utf-8")
    with pytest.raises(SystemExit) as stop:
        cli.main()
    assert stop.value.code and "đã dùng hết tiền" in capsys.readouterr().err
    assert "Điểm: 33% của 3 sự việc" in (office / "cham_ket_qua.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("report", [None, "", without_scenes()])
def test_grade_command_stops_clearly_when_there_is_no_usable_report(office, monkeypatch, capsys, report):
    monkeypatch.setattr(Office, "ask", Deaf.ask)
    if report is not None:
        (office / "ket_qua.md").write_text(report, encoding="utf-8")
    with pytest.raises(SystemExit) as stop:
        cli.main()
    assert stop.value.code not in (0, None) and "không có câu chuyện để chấm" in capsys.readouterr().err
    assert not (office / "cham_ket_qua.md").exists()


def test_clues_are_the_written_ones_in_order(tmp_path):
    for name, text in (("02.txt", "sau\n"), ("01.TXT", "trước"), ("ket_qua.md", "báo cáo"), ("03.jpg", "ảnh")):
        (tmp_path / name).write_text(text, encoding="utf-8")
    assert grade.read_clues(tmp_path) == ["trước", "sau"]


def test_the_machines_own_count_of_borrowed_stops_is_not_part_of_the_story():
    lines = ["### Kịch bản 1: Núi Trầm, 40%", "", "Cả nhóm leo núi rồi ăn mì.", "", "Những chỗ lời kể không nói rõ, máy cân các khả năng:", "", "- Ăn ở đâu? [G1]", f"- {story.LENT}: 1 (Chùa Trầm)."]
    told = grade.told("\n".join(lines))
    assert "Ăn ở đâu" in told and "Chùa Trầm" not in told  # tên chỗ nằm ở dòng đếm mà được tính là báo cáo có nhắc thì điểm bị cộng oan
