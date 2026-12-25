"""Hỏi "tại sao" cho từng mốc, rồi giữ song song vài nguyên nhân có xác suất.

AI đặt câu hỏi, đề xuất nguyên nhân và chỉ ra căn cứ. Mã nguồn tính xác suất và giữ hai luật:
nguyên nhân phải xảy ra trước kết quả, và luôn chừa chỗ cho "lý do khác, chưa biết".
"""

from dataclasses import dataclass
from datetime import datetime

COMMON = {"hay gặp": 3.0, "thỉnh thoảng": 1.0, "hiếm": 0.3}
STRENGTH = {"ủng hộ mạnh": 3.0, "ủng hộ": 1.7, "không liên quan": 1.0, "chống lại": 0.4}
UNKNOWN = "lý do khác, chưa biết"
UNKNOWN_WEIGHT = 2.0
AFTER = "chỉ gợi ý gián tiếp, vì xảy ra sau"


@dataclass
class Cause:
    name: str
    chance: float
    basis: list[str]
    note: str = ""


def _time(text: str | None) -> datetime | None:
    try:
        return datetime.fromisoformat(text) if text else None
    except ValueError:
        return None


def rank(happened: str | None, proposed: list[dict], known: set[str]) -> list[Cause]:
    """Xếp hạng các nguyên nhân. Căn cứ có mã lạ thì bỏ, nguyên nhân không còn căn cứ nào cũng bỏ."""
    moment, weights = _time(happened), []
    for cause in proposed:
        weight, basis, indirect = COMMON[cause["thuong_gap"]], [], True
        for item in cause["can_cu"]:
            if item["ma"] not in known or item["muc"] == "không liên quan":
                continue
            strength, when = STRENGTH[item["muc"]], _time(item["luc"])
            comparable = moment and when and (moment.tzinfo is None) == (when.tzinfo is None)
            if comparable and when > moment:
                strength **= 0.5  # chuyện xảy ra sau không gây ra được, chỉ cho biết thói quen
            else:
                indirect = False
            if item["ma"][0] in "MT":
                strength **= 0.5  # số máy tính ra hay mô tả chung về một nơi không phải lời chứng, và nhiều dòng cùng suy từ một gốc
            weight *= strength
            basis.append(item["ma"])
        if basis:
            weights.append((cause["ten"], weight, basis, AFTER if indirect else ""))
    total = sum(w for _, w, _, _ in weights) + UNKNOWN_WEIGHT
    ranked = [Cause(name, w / total, basis, note) for name, w, basis, note in weights]
    return sorted(ranked, key=lambda c: -c.chance) + [Cause(UNKNOWN, UNKNOWN_WEIGHT / total, [])]
