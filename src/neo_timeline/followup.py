"""Chọn một câu đáng hỏi lại người kể nhất. Hai nơi đến còn ngang nhau thì `apart.py` lo phần hỏi.

    các cảnh đã kể -> đoạn giờ máy phải tự lấp -> đoạn trống nhiều nhất -> một câu hỏi mở về đoạn đó

Câu mà máy phân vân nhất chưa chắc đáng hỏi: "về tới nơi làm gì trước tiên" có bốn cách ngang nhau, nhưng biết rồi thì
cả ngày vẫn mờ như cũ. Việc bị bỏ sót nằm ở những đoạn không ai kể, nên máy hỏi về cả đoạn. Câu hỏi để mở và không
nhắc điều máy đang đoán, vì đưa sẵn lựa chọn thì người kể dễ gật theo, mà cách đúng có khi nằm ngoài danh sách.
"""

import re
from pathlib import Path
from typing import NamedTuple

from . import apart, coherence, story
from .places import Place

BLUR = {story.SURE: 0.0, story.LIKELY: 0.5, story.GUESS: 1.0}  # một giờ của cảnh này còn mờ bao nhiêu
WORTH = 0.5  # giờ mờ; ít hơn mức này thì không đáng làm phiền người kể
WHOLE_DAY = 0.6  # đoạn dài hơn chừng này của chuyến đi thì gần như bắt kể lại từ đầu, nên chỉ hỏi phần ở nơi đến
ROAD = (story.START, story.OUT, story.BACK)
ASK = "Từ {since} đến {until}, bạn (và người đi cùng, nếu có) đã ghé những đâu, theo thứ tự nào, ở mỗi chỗ ai làm gì? Nhớ giờ nào thì ghi giờ đó."
HEAD = "## Câu đáng hỏi lại nhất"
ANSWERED = "Trả lời câu hỏi lại"


class Stretch(NamedTuple):
    """Một đoạn liền của chuyến đi mà lời kể và ảnh chưa nói rõ."""

    begin: float
    end: float
    blur: float  # số giờ còn mờ
    question: str
    settles: list[str]  # mã các câu bỏ ngỏ nằm trong đoạn này


def _timed(scenes: list[dict], begin: float, end: float) -> list[tuple[float, float, dict]]:
    """Chia cả chuyến cho các cảnh, không chừa khe và không đè lên nhau.

    Khoảng giờ ghi ở các cảnh có thể chồng nhau, nên ranh giới là điểm giữa lúc cảnh trước hết và lúc cảnh sau bắt đầu.
    """
    spans = [(span, scene) for scene in scenes if scene["phan"] == story.DURING and (span := coherence.clock(scene["luc"]))]
    spans.sort(key=lambda x: sum(x[0]))
    cuts = [begin]
    for (a, _), (b, _) in zip(spans, spans[1:]):
        cuts.append(min(max((a[1] + b[0]) / 2, cuts[-1]), end))
    return [(cuts[n], [*cuts[1:], end][n], scene) for n, (_, scene) in enumerate(spans)]


def _mark(dossier, place: Place, scene: dict) -> str:
    """Gọi một cảnh đã chắc bằng chính lời người kể, không bằng điều máy suy ra."""
    layout = dossier.maps.get(place.id)
    if layout and scene["o_dau"] in layout.told:
        return f"lúc ở {scene['o_dau']}"
    told = {f.id: f.text for f in dossier.facts if f.id[0] == "K"}
    quote = next((told[code] for code in scene["dua_vao"] if code in told), "")
    return f'lúc "{" ".join(quote.split())}"' if quote else "lúc chụp tấm ảnh đã gửi"


def stretches(dossier, place: Place) -> list[Stretch]:
    """Các đoạn còn mờ của chuyến đi, đoạn mờ nhất đứng trước."""
    begin, end = dossier.case.begin, dossier.case.end
    timed = _timed(dossier.stories[place.id]["dien_bien"], begin, end)
    first, last = f"lúc bắt đầu đi (khoảng {begin}h)", "lúc về tới nơi"
    runs, since = [[]], [first]
    for _, _, scene in timed:
        if BLUR[scene["chac"]]:
            runs[-1].append(scene)
        elif runs[-1]:
            runs.append([])
            since.append(_mark(dossier, place, scene))
        else:
            since[-1] = _mark(dossier, place, scene)
    span = {id(scene): (a, b) for a, b, scene in timed}
    known = {code for code, _, _ in dossier.guesses.get(place.id, [])}
    found = []
    for run, start, stop in zip(runs, since, [*since[1:], last]):
        # Hai cảnh chắc đứng liền nhau thì đoạn trước kết thúc ở cảnh đầu trong hai cảnh đó.
        if run and stop != last:
            after = next(n for n, (_, _, scene) in enumerate(timed) if scene is run[-1]) + 1
            stop = _mark(dossier, place, timed[after][2])
        there = [scene for scene in run if scene["o_dau"] not in ROAD]
        if there and len(there) < len(run) and span[id(run[-1])][1] - span[id(run[0])][0] > WHOLE_DAY * (end - begin):
            start = "lúc tới nơi" if run[0] is not there[0] else start
            stop = "lúc bắt đầu về" if run[-1] is not there[-1] else stop
            run = there
        if not run:
            continue
        if start == stop:  # một câu kể trùm cả hai đầu, như "7h sáng đi, chiều về"
            start, stop = "lúc mở đầu", stop.replace("lúc ", "lúc kết thúc quãng ", 1)
        blur = sum(BLUR[scene["chac"]] * (span[id(scene)][1] - span[id(scene)][0]) for scene in run)
        settles = sorted({code for scene in run for code in scene["dua_vao"] if code in known}, key=lambda code: int(code[1:]))
        found.append(Stretch(span[id(run[0])][0], span[id(run[-1])][1], blur, ASK.format(since=start, until=stop), settles))
    return sorted(found, key=lambda s: -s.blur)


def best(dossier) -> Stretch | None:
    """Đoạn đáng hỏi nhất của nơi đang dẫn đầu, hoặc None khi mọi đoạn đã đủ rõ."""
    place = dossier.answer.places[0][0]
    if place.id not in dossier.stories:
        return None
    return next((s for s in stretches(dossier, place) if s.blur >= WORTH), None)


def _hour(at: float) -> str:
    minutes = round(at * 4) * 15
    return f"{minutes // 60}:{minutes % 60:02d}"


def lines(dossier) -> list[str]:
    if telling := apart.lines(dossier):  # còn phân vân nơi đến thì hỏi điều đó trước: sai nơi là sai cả câu chuyện
        return [HEAD, "", *telling]
    if not (chosen := best(dossier)):
        return []
    out = [HEAD, "", f"> {chosen.question}", ""]
    out.append(
        f"Đây là đoạn máy phải tự lấp nhiều nhất, khoảng {_hour(chosen.begin)}–{_hour(chosen.end)}. "
        + (f"Trả lời được thì gỡ luôn các câu {', '.join(chosen.settles)} ở trên. " if chosen.settles else "")
        + "Câu hỏi để mở, không nhắc điều máy đang đoán, để người kể khỏi bị dẫn theo."
    )
    return out


def read(report: str) -> str:
    """Câu hỏi đã ghi trong một báo cáo, rỗng nếu báo cáo không có."""
    _, _, rest = report.partition(HEAD + "\n")
    found = re.search(r"^> (.+)$", rest.split("\n## ")[0], re.MULTILINE)
    return found[1] if found else ""


def answer(folder: Path, question: str, told: str) -> Path:
    """Ghi câu trả lời thành manh mối tiếp theo, giữ nguyên lời người kể."""
    numbers = [int(m[0]) for p in folder.iterdir() if (m := re.match(r"\d+", p.name))]
    target = folder / f"{max(numbers, default=0) + 1:02d}.txt"
    target.write_text(f"{ANSWERED} \"{question}\":\n{told.strip()}\n", encoding="utf-8")
    return target
