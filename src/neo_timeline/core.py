"""Lõi suy luận: xếp hạng các khả năng theo manh mối, và nói rõ vì sao.

Không phụ thuộc vào loại câu hỏi: khả năng có thể là một nơi, một năm hay bất cứ gì.
Mỗi manh mối cho biết nó hợp với từng khả năng tới đâu, từ 0 (không thể) đến 1.
"""

from collections import defaultdict
from collections.abc import Callable, Hashable, Mapping
from dataclasses import dataclass, field
from math import log2

# Một câu nói sai trông "hợp" tới mức nào với một khả năng bất kỳ. Ví dụ độ cao kể nhầm có thể
# rơi vào bất cứ đâu trong khoảng 0–3000 m, còn khoảng được coi là hợp chỉ rộng vài trăm mét.
NOISE = 0.15


@dataclass(frozen=True)
class Clue:
    name: str
    quote: str  # lời kể hoặc câu gốc, giữ nguyên văn
    fit: Callable[[Hashable], float]
    # Khả năng manh mối sai (nhớ nhầm, chép sai). Bằng 0 nghĩa là chắc chắn:
    # khả năng nào không hợp sẽ bị loại hẳn.
    p_wrong: float = 0.05
    noise: float = NOISE  # câu nói sai trông hợp tới mức nào; điều hiếm thì nói nhầm cũng khó trúng


@dataclass
class Result:
    ranking: list[tuple[Hashable, float]]  # (khả năng, xác suất), cao trước
    excluded: dict[Hashable, str] = field(default_factory=dict)  # bị loại -> manh mối nào loại
    support: dict[Hashable, dict[str, float]] = field(default_factory=dict)
    # Mức khớp tuyệt đối 0–1. Cần riêng, vì `support` chỉ so các khả năng với nhau:
    # một manh mối không hợp với khả năng nào vẫn có support gần 1.
    fit: dict[Hashable, dict[str, float]] = field(default_factory=dict)
    noise: dict[str, float] = field(default_factory=dict)  # phần của `support` do manh mối sai mà có

    def credible(self, mass: float = 0.8) -> list[Hashable]:
        """Nhóm nhỏ nhất gồm các khả năng cao nhất có tổng xác suất đạt `mass`."""
        chosen, total = [], 0.0
        for option, probability in self.ranking:
            if total >= mass - 1e-12:
                break
            chosen.append(option)
            total += probability
        return chosen


class Contradiction(ValueError):
    """Các manh mối chắc chắn không để lại khả năng nào."""


def infer(prior: Mapping[Hashable, float], clues: list[Clue]) -> Result:
    """Tính xác suất của từng khả năng sau khi xét mọi manh mối.

    Manh mối có thể sai được pha loãng: với xác suất `p_wrong` nó không mang thông tin gì,
    nên một manh mối sai làm giảm điểm chứ không loại oan đáp án đúng.
    `support[khả năng][manh mối]` lớn hơn 1 là ủng hộ, nhỏ hơn 1 là chống lại.
    """
    if not prior or any(w < 0 for w in prior.values()) or sum(prior.values()) <= 0:
        raise ValueError("cần ít nhất một khả năng có trọng số dương")
    names = [clue.name for clue in clues]
    if len(set(names)) != len(names):
        raise ValueError("tên manh mối bị trùng")

    total = sum(prior.values())
    weight = {option: w / total for option, w in prior.items() if w > 0}
    excluded: dict[Hashable, str] = {}
    support: dict[Hashable, dict[str, float]] = {option: {} for option in weight}
    raw_fit: dict[Hashable, dict[str, float]] = {option: {} for option in weight}
    noise: dict[str, float] = {}

    # Manh mối chắc chắn xét trước, để phần còn lại chỉ so các khả năng còn sống.
    for clue in sorted(clues, key=lambda c: c.p_wrong > 0):
        fits = {option: clue.fit(option) for option in weight if option not in excluded}
        if any(not 0 <= f <= 1 for f in fits.values()):
            raise ValueError(f"manh mối '{clue.name}' cho giá trị ngoài khoảng 0–1")
        if clue.p_wrong == 0:
            excluded.update({option: clue.name for option, f in fits.items() if f == 0})
            fits = {option: f for option, f in fits.items() if f > 0}
            if not fits:
                raise Contradiction(f"manh mối '{clue.name}' loại hết các khả năng còn lại")
        alive = sum(weight[o] for o in fits)
        average = sum(weight[o] * f for o, f in fits.items()) / alive
        if average == 0:  # không khả năng nào hợp: manh mối không phân biệt được gì
            support_values = dict.fromkeys(fits, 1.0)
        else:
            slip = clue.p_wrong * max(average, clue.noise)
            usual = (1 - clue.p_wrong) * average + slip
            support_values = {o: ((1 - clue.p_wrong) * f + slip) / usual for o, f in fits.items()}
            noise[clue.name] = slip / usual
        for option, value in support_values.items():
            support[option][clue.name] = value
            raw_fit[option][clue.name] = fits[option]

    score = {}
    for option in weight:
        if option not in excluded:
            score[option] = weight[option]
            for value in support[option].values():
                score[option] *= value
    total = sum(score.values())
    ranking = sorted(((o, s / total) for o, s in score.items()), key=lambda x: -x[1])
    return Result(ranking, excluded, {o: support[o] for o in score}, {o: raw_fit[o] for o in score}, noise)


def doubt(result: Result, name: str, slips: Mapping[Hashable, Mapping[str, float]] = {}) -> float:
    """Khả năng manh mối này sai, xét theo tất cả manh mối còn lại.

    Mỗi khả năng giải thích manh mối theo hai cách: nó đúng, hoặc nó là nhầm lẫn. Nơi đứng đầu
    càng không hợp với manh mối thì phần "nhầm lẫn" càng phải gánh nhiều. `slips` cho sẵn phần này ở những khả
    năng mà manh mối còn có thể đúng nhờ một chỗ khác.
    """
    if name not in result.noise:  # manh mối chắc chắn, hoặc không nơi nào hợp với nó
        return float(all(result.fit[option][name] == 0 for option, _ in result.ranking))
    own = {option: result.noise[name] / result.support[option][name] for option, _ in result.ranking}
    return sum(p * slips.get(option, {}).get(name, own[option]) for option, p in result.ranking)


def next_questions(
    result: Result, questions: Mapping[str, Callable[[Hashable], str]]
) -> list[tuple[str, float]]:
    """Xếp các câu có thể hỏi tiếp theo số bit thông tin trung bình thu được.

    Mỗi câu hỏi chia các khả năng thành nhóm theo câu trả lời. Câu chia càng đều
    (tính theo xác suất hiện tại) thì càng đáng hỏi; câu mà mọi khả năng trả lời
    giống nhau được 0 bit và không cần hỏi.
    """
    gains = []
    for question, answer in questions.items():
        groups: dict[str, float] = defaultdict(float)
        for option, probability in result.ranking:
            groups[answer(option)] += probability
        gains.append((question, -sum(p * log2(p) for p in groups.values() if p > 0) + 0.0))
    return sorted(gains, key=lambda x: -x[1])
