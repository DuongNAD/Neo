"""Một câu hỏi về nơi đến. Cân câu trả lời trên các phương án còn lại của neo solve."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from math import fsum
from typing import TYPE_CHECKING

from . import compass
from .core import next_questions
from .places import MOUNTAIN, RADIUS_KM, SEA, TOWN, Place

if TYPE_CHECKING:
    from collections.abc import Callable

    from .trip import Answer, Case, Option
    from .weather import Hour

ERROR = 0.10  # giả định người trả lời nhầm nhóm, chưa hiệu chỉnh trên chuyến thật
HIGH = 0.80
DISTANCES = ("dưới 50 km", "từ 50 đến dưới 100 km", "từ 100 km trở lên")


def labels(option: Option, hours: list[Hour] | None) -> dict[str, str]:
    """Cùng quy ước cho câu hỏi và phép thử. Thiếu số liệu khác với không mưa."""
    values = {"loai": option.place.kind}
    if option.start:
        values["di"] = option.start.name
        values["km"] = DISTANCES[(option.km >= 50) + (option.km >= 100)]
    if hours and None not in hours:
        values["mua"] = "có" if fsum(h.rain for h in hours) >= 0.5 else "không"
    return values


@dataclass
class Question:
    key: str
    text: str
    choices: tuple[str, ...]
    expected: dict[Option, str]


def questions(case: Case, ranking: list[tuple[Option, float]], hours: dict[str, list[Hour]]) -> list[Question]:
    """Chỉ hỏi khi có thể đối chiếu câu trả lời với mọi phương án đang xét."""
    starts = tuple(dict.fromkeys(s.name for s in case.starts))
    specs = [
        ("loai", "Nơi xa nhất bạn đến giống loại địa điểm nào nhất?", (TOWN, MOUNTAIN, SEA)),
        ("di", "Bạn xuất phát từ đâu?", starts),
        ("km", "Đường bộ một chiều từ điểm xuất phát đến nơi xa nhất dài khoảng bao nhiêu?", DISTANCES),
    ]
    if "mua" not in case.clues:
        specs.append(("mua", "Ở nơi xa nhất bạn đến, trời có mưa không?", ("có", "không")))
    values = {o: labels(o, hours.get(o.place.id)) for o, _ in ranking}
    return [
        Question(key, text, choices, {o: v[key] for o, v in values.items()})
        for key, text, choices in specs
        if len(choices) > 1 and all(c.strip() for c in choices) and all(v.get(key) in choices for v in values.values())
    ]


def by_bits(case, result, hours):
    return next_questions(result, {
        q.text: q.expected.__getitem__ for q in questions(case, result.ranking, hours)
    })


@dataclass
class Revision:
    probability: float  # xác suất nghe câu trả lời này, nếu có trả lời
    places: list[tuple[Place, float]]
    supported: bool  # ít nhất một phương án có đặc điểm này


@dataclass
class Plan:
    question: Question
    replies: dict[str, Revision]
    gain: float  # mức tăng kỳ vọng ở hạng 1, nếu có trả lời


def evaluate(answer: Answer, question: Question) -> Plan:
    if question.key == "huong":
        plan = direction(answer)
        if not plan:
            raise ValueError("bảng không đủ thông tin để xét hướng")
        return plan
    wrong = ERROR / (len(question.choices) - 1)
    return _plan(answer, question, lambda o, c: 1 - ERROR if question.expected[o] == c else wrong, set(question.expected.values()))


def direction(answer: Answer) -> Plan | None:
    """Một điểm xuất phát rõ ràng mới cho người đi mốc chung để nhớ hướng."""
    if len(answer.case.starts) != 1:
        return None
    rows = compass.distribution(answer.result.ranking)
    if not rows:
        return None
    text = "So với điểm xuất phát, nơi xa nhất bạn đến nằm về hướng nào trên bản đồ? Nếu ở gần hoặc không rõ, hãy bỏ qua."
    question = Question("huong", text, compass.LABELS, {})
    possible = {c for row in rows.values() for c, p in row.items() if p > compass.GUESS / len(compass.LABELS) + 1e-12}
    return _plan(answer, question, lambda o, c: rows[o][c], possible)


def _plan(answer: Answer, question: Question, likelihood, possible: set[str]) -> Plan:
    """Tính P(nơi, câu trả lời). Cộng các điểm đi cùng đích trước khi chọn nơi cao nhất."""
    replies = {}
    for choice in question.choices:
        joint = defaultdict(float)
        for option, p in answer.result.ranking:
            joint[option.place] += p * likelihood(option, choice)
        total = fsum(joint.values())
        supported = choice in possible
        if supported:
            ranked = [(place, joint[place] / total) for place, _ in answer.places]
            ranked.sort(key=lambda row: -row[1])
        else:
            ranked = list(answer.places)
        replies[choice] = Revision(total, ranked, supported)
    gain = fsum(r.probability * r.places[0][1] for r in replies.values()) - answer.places[0][1]
    return Plan(question, replies, max(0.0, gain))


def plans(answer: Answer) -> list[Plan]:
    """Ưu tiên khả năng sửa hạng nhất. Khi bằng điểm thì ưu tiên câu có nhiều bit hơn."""
    bits = dict(answer.questions)
    offered = questions(answer.case, answer.result.ranking, answer.hours)
    options = [evaluate(answer, q) for q in offered]
    return sorted(options, key=lambda plan: (-round(plan.gain, 12), -bits[plan.question.text]))


def best(options: list[Plan]) -> Plan | None:
    return options[0] if options and options[0].gain > 1e-12 else None


def most_bits(answer: Answer, options: list[Plan]) -> Plan | None:
    by_text = {p.question.text: p for p in options}
    return next((by_text[q] for q, bits in answer.questions if bits >= 0.1), None)


def reapply(expanded: Answer, original: Plan) -> Plan | None:
    """Xét đúng câu đã hỏi trên bảng mở. Không chọn câu khác khi thiếu số liệu."""
    if original.question.key == "huong":
        return direction(expanded)
    for q in questions(expanded.case, expanded.result.ranking, expanded.hours):
        if q.key == original.question.key and q.choices == original.question.choices:
            return evaluate(expanded, q)
    return None


def stable(before, after) -> bool:
    """Cùng một nơi đạt ngưỡng cả trước và sau khi nghe câu trả lời."""
    return before[0][0] == after[0][0] and min(before[0][1], after[0][1]) >= HIGH


def _ask(plan: Plan) -> str | None:
    print(plan.question.text)
    choices = plan.question.choices
    for i, label in enumerate(choices, 1):
        print(f"  {i}. {label}")
    print("  0. Không nhớ hoặc không có lựa chọn phù hợp")
    while True:
        try:
            raw = input("Chọn số hoặc nhấn Enter để bỏ qua > ").strip()
        except EOFError:
            return None
        if raw in ("", "0"):
            return None
        if raw in {str(i) for i in range(1, len(choices) + 1)}:
            return choices[int(raw) - 1]
        print(f"Hãy nhập một số từ 0 đến {len(choices)}.")


def show_top(after, before=None):
    print("\nCác nơi đứng đầu trong danh sách đang xét")
    original = dict(before or ())
    for i, (place, chance) in enumerate(after[:3], 1):
        change = f"{original[place]:.1%} → " if place in original else ""
        print(f"  {i}. {place.name} ({change}{chance:.1%})")
    print("Đây là điểm tương đối. Nơi thật có thể nằm ngoài danh sách.")


def comparison(usual: Answer, expanded: Answer, plan: Plan | None = None, choice: str | None = None) -> str:
    """So hai bảng cùng điều kiện, tách các nơi mới khỏi những nơi vốn có."""
    before, after = usual.places, expanded.places
    lines = ["KIỂM TRA BƯỚC LỌC 99,5%"]
    if plan is not None and choice is not None:
        again = reapply(expanded, plan)
        if again is None:
            return "Bảng mở thiếu dữ liệu để xét cùng câu hỏi. Giữ kết quả ở bảng thường."
        before, after = plan.replies[choice].places, again.replies[choice].places
        lines.append(f"Hai bảng cùng dùng câu trả lời “{choice}”.")
        if not again.replies[choice].supported:
            lines.append("Mở rộng vẫn không có phương án khớp câu trả lời. Hãy kiểm tra lại manh mối hoặc danh sách nơi.")
        elif not plan.replies[choice].supported:
            lines.append("Có thêm phương án khớp câu trả lời. Chưa thể xác nhận đó là đích thật.")
    original = {place.id: p for place, p in before}
    added = [(i, place, p) for i, (place, p) in enumerate(after, 1) if place.id not in original]
    lines.append(f"Xét lại {usual.pruned} cặp điểm đi và đích. Bảng có {len(before)} → {len(after)} nơi.")
    if expanded.dropped:
        lines.append(f"Vẫn loại {len(expanded.dropped)} nơi thiếu thời tiết trong khung giờ cần xét.")
    if before[0][0].id != after[0][0].id:
        lines.append(f"Hạng nhất đổi từ {before[0][0].name} sang {after[0][0].name}. Cần kiểm thêm bằng chứng.")
    else:
        lines.append(f"{after[0][0].name} vẫn đứng đầu.")
    if after[0][1] >= HIGH and not stable(before, after):
        lines.append(f"Chỉ bảng mở đưa nơi này lên hạng nhất ở mức từ {HIGH:.0%}.")
    lines.append("Ba nơi đầu theo bảng mở (điểm bảng thường → điểm bảng mở)")
    for i, (place, p) in enumerate(after[:3], 1):
        was = f"{original[place.id]:.2%}" if place.id in original else "ngoài bảng"
        lines.append(f"  {i}. {place.name} ({was} → {p:.2%})")
    if added:
        lines.append(f"Thêm {len(added)} nơi. Các nơi mới có hạng tốt nhất")
        for rank, place, p in added[:3]:
            lines.append(f"  Hạng {rank}. {place.name} ({place.id}, {p:.3%})")
    else:
        lines.append("Không thêm mã địa điểm nào.")
    lines.append("Đây là phép so trên cùng lời kể. Nơi thật vẫn có thể nằm ngoài cả hai bảng.")
    return "\n".join(lines)


def interactive(
    answer: Answer, *, prefer_bits: bool = False, ask_direction: bool = False,
    compare: Callable[[Plan, str], None] | None = None,
) -> None:
    """Không hiện nơi đang đoán trước khi nhận câu trả lời. Giữ nguyên lời kể và bảng gốc."""
    if ask_direction:
        compass_plan = direction(answer)
        plan = best([compass_plan]) if compass_plan else None
    else:
        options = plans(answer)
        plan = most_bits(answer, options) if prefer_bits else best(options)
    before = after = answer.places
    choice = None
    if not plan:
        reason = "Không có câu hỏi đạt 0,1 bit" if prefer_bits else "Không có câu hỏi nào dự kiến cải thiện hạng nhất"
        if ask_direction and compass_plan is None:
            reason = f"Cần một điểm xuất phát rõ ràng và ít nhất một nơi cách điểm đi hơn {RADIUS_KM} km để hỏi hướng"
        print(f"{reason}. Giữ bảng gốc.")
    elif (choice := _ask(plan)) is None:
        print("Đã bỏ qua câu hỏi. Giữ bảng gốc.")
    else:
        revision = plan.replies[choice]
        print(f"Đã chọn “{choice}”.")
        if not revision.supported:
            print("Không phương án nào khớp câu trả lời. Giữ bảng gốc và cần kiểm tra lại danh sách nơi.")
        else:
            after = revision.places
            print(f"Trước khi hỏi, {before[0][0].name} đứng đầu với {before[0][1]:.1%}.")
            if ask_direction:
                print(f"Giả định sai số hướng trong ±{compass.SPREAD:g}°, với {compass.GUESS:.0%} câu trả lời chọn ngẫu nhiên.")
            else:
                print(f"Bảng mới giả định người trả lời nhầm nhóm trong {ERROR:.0%} số lần trả lời.")
            if after[0][1] >= HIGH and not stable(before, after):
                print(f"{after[0][0].name} mới đạt ngưỡng {HIGH:.0%} ở hạng nhất sau khi hỏi. Cần thêm bằng chứng độc lập.")
    show_top(after, before if after is not before else None)
    if compare and plan and choice is not None:
        compare(plan, choice)
