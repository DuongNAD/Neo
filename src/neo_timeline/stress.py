"""Cài thông tin sai vào một vụ đã biết, để xem máy có bị lừa không và có nhận ra cái sai không.

Mọi câu dưới đây là bịa để thử, không bao giờ lẫn vào vụ việc thật: mỗi lần thử làm trên một
bản sao của vụ việc.
"""

from dataclasses import dataclass, replace
from pathlib import Path

from . import recheck, tickets, trip, weigh
from .core import Contradiction, doubt
from .places import MOUNTAIN, SEA, TOWN, Place
from .weigh import SUSPICIOUS

# (mô tả, loại manh mối, nội dung sai)
LIES = [
    ("độ cao 300 m", "do_cao", {"met": 300, "cau": "[bịa] khoảng 300 m"}),
    ("độ cao 2500 m", "do_cao", {"met": 2500, "cau": "[bịa] khoảng 2500 m"}),
    ("đi 2,5–3 tiếng mỗi chiều", "xuat_phat", {"gio_di": [2.5, 3], "cau": "[bịa] mỗi chiều gần 3 tiếng"}),
    ("đi chỉ 15 phút", "xuat_phat", {"gio_di": [0.2, 0.3], "cau": "[bịa] đi có 15 phút"}),
    ("vé hết 400k", "ve", {"tong": 400000, "xe": 2, "gui_xe": 10000, "nguoi": 4, "cau": "[bịa] vé hết 400k"}),
    ("đi biển", "quan_sat", {"cau": "[bịa] có tắm biển", "hop_loai": {SEA: 0.95, TOWN: 0.05, MOUNTAIN: 0.02}, "khac": 0.02}),
]


@dataclass
class Trial:
    lie: str
    mode: str  # "thay" câu đúng, hay "thêm" cạnh câu đúng
    first: str
    chance: float  # xác suất của nơi đúng
    fooled: bool
    caught: bool  # câu bịa bị nghi là sai
    blamed: list[str]  # câu đúng mà bị nghi oan
    maybe: str = ""  # máy đoán giá trị đúng là gì, chỉ có khi bắt được câu bịa


def _plant(case: trip.Case, key: str, said: dict, mode: str) -> tuple[trip.Case, str]:
    """Trả về bản sao của vụ việc có câu bịa, kèm tên manh mối bịa."""
    names = {"do_cao": "độ cao", "xuat_phat": "đường đi", "ve": "tiền vé"}
    if key == "quan_sat":
        return replace(case, observations=[*case.observations, {"ten": "câu bịa", **said}]), "câu bịa"
    if mode == "thêm":
        more = [*case.more, (key, said)]
        return replace(case, more=more), f"{names[key]}, lời khác ({len(more) + 1})"
    if key == "ve":
        return replace(case, payment=tickets.read(said)), names[key]
    return replace(case, clues=case.clues | {key: case.clues.get(key, {}) | said}), names[key]


def run(case: trip.Case, truth: Place, candidates: list[Place], cache: Path) -> list[Trial]:
    trials = []
    for text, key, said in LIES:
        for mode in ("thay", "thêm"):
            if key == "quan_sat" and mode == "thay" or key == "xuat_phat" and not case.starts:
                continue
            planted, name = _plant(case, key, said, mode)
            try:
                answer = trip.solve(planted, candidates, cache)
            except Contradiction:
                trials.append(Trial(text, mode, "không nơi nào", 0.0, True, True, []))
                continue
            doubts = {c.name: doubt(answer.result, c.name) for c in trip.clues(planted, answer.hours)}
            place = answer.places[0][0]
            maybe = ""
            if doubts[name] >= SUSPICIOUS:
                guesses, _ = recheck.guess(weigh.Scale(answer, candidates, cache), name)
                maybe = f"{guesses[0].text} ({guesses[0].chance:.0%})" if guesses else "chưa đoán được"
            trials.append(
                Trial(
                    text, mode, place.name, dict(answer.places).get(truth, 0.0), place != truth, doubts[name] >= SUSPICIOUS,
                    [n for n, d in doubts.items() if d >= SUSPICIOUS and n != name], maybe,
                )
            )
    return trials


def report(trials: list[Trial], truth: Place) -> str:
    lines = [f"CÀI THÔNG TIN SAI, nơi đúng là {truth.name}", "  câu bịa | cách cài | máy trả lời | nơi đúng còn | bắt được câu bịa | máy đoán thật ra là | nghi oan"]
    for t in trials:
        lines.append(
            f"  {t.lie} | {t.mode} | {t.first} | {t.chance:.0%} | {'có' if t.caught else 'không'} | {t.maybe or '-'} | {', '.join(t.blamed) or 'không'}"
        )
    held = sum(not t.fooled for t in trials)
    lines.append(f"  Giữ đúng {held}/{len(trials)} lần, bắt được câu bịa {sum(t.caught for t in trials)}/{len(trials)} lần.")
    return "\n".join(lines)
