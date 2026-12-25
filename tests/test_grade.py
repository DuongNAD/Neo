import pytest

from neo_timeline import grade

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
