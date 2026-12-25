"""Tách sự kiện trong từng năm, giữ nguyên câu gốc.

Mỗi đoạn văn là một mục. Mục được chia nhỏ hơn khi trong đoạn có câu mở đầu bằng
mốc thời gian mới ("三月八日，...") hoặc bằng chữ báo kể ngược ("初，", "先是").
Phần kể ngược và phần "năm sau" không mang năm của tiêu đề, nên `year` là None:
gán năm tiêu đề cho chúng là sai.
"""

import re
from dataclasses import dataclass

from .canchi import DIGITS, parse_number
from .years import HEADING, YearRow, read_years

NUMBER = f"[{DIGITS[1:]}]+"
SEASONS = "春夏秋冬"

# Mốc thời gian ở đầu câu: mùa, tháng (có thể nhuận), ngày; ít nhất phải có một phần.
DATE = re.compile(
    rf"^(?:是[年歲歳月])?(?P<season>[{SEASONS}](?=[，閏正{DIGITS[1:]}]))?"
    rf"(?:(?P<leap>閏)?(?P<month>正|{NUMBER})月)?"
    rf"(?P<day>(?!一日){NUMBER}日)?"  # "一日" trong văn này nghĩa là "một hôm"
)
FLASHBACK = re.compile(r"^(?:國?初(?![定置試])|先是|前年)")
RETURN = re.compile(r"^(?:至是.{6}|是日)")  # "至是果然。" quá ngắn, để lại với câu trước
NEXT_YEAR = re.compile(r"^明年")

ANNOTATION = re.compile(r"\{\{annotate\|(.*?)\}\}")
VARIANT = re.compile(r"-\{([^{}]*)\}-")
BIOGRAPHY = re.compile(r"誕生|改元|壽[^，。]+歲")  # câu có mốc trong tiểu sử đầu đời vua
PAGE_MARK = re.compile(r"\[\d+[ab]\*\d+\*\d+\]")


@dataclass(frozen=True)
class Event:
    id: str
    year: int | None  # năm âm lịch theo tiêu đề; None nếu câu kể chuyện của năm khác
    line: int
    part: int  # thứ tự trong dòng, bắt đầu từ 1
    kind: str  # "main", "flashback", "next_year" hoặc "bio"
    season: str
    month: int | None
    leap: bool
    day: int | None
    quote: str  # nguyên văn wikitext, kể cả ký hiệu, để kiểm tra lại được

    @property
    def text(self) -> str:
        return clean(self.quote)


def clean(raw: str, notes: bool = False) -> str:
    """Bỏ ký hiệu wiki. `notes=True` giữ lời chú trong ngoặc tròn."""
    while VARIANT.search(raw):
        raw = VARIANT.sub(r"\1", raw)
    raw = ANNOTATION.sub(r"（\1）" if notes else "", raw)
    return re.sub(r"</?small>", "", PAGE_MARK.sub("", raw)).strip()


def sentences(raw: str) -> list[str]:
    """Cắt theo dấu 。 nhưng không cắt trong lời thoại 「」 hay lời chú {{}}.

    Ghép các câu lại luôn cho đúng chuỗi ban đầu.
    """
    opening, closing = "「『", "」』"
    balanced = sum(map(raw.count, opening)) == sum(map(raw.count, closing))
    result, start, quote_depth, i = [], 0, 0, 0
    while i < len(raw):
        if raw.startswith("{{", i):
            i = raw.find("}}", i) + 2 if "}}" in raw[i:] else len(raw)
            continue
        if balanced:
            quote_depth += (raw[i] in opening) - (raw[i] in closing)
        i += 1
        if quote_depth or not (raw[i - 1] == "。" or raw[i - 1] in closing and raw[i - 2] in "。！？"):
            continue
        while raw.startswith("{{annotate", i):  # lời chú đứng sau dấu chấm thuộc câu trước
            end = raw.find("}}", i)
            i = end + 2 if end >= 0 else len(raw)
        result.append(raw[start:i])
        start = i
    return result + ([raw[start:]] if raw[start:] else [])


def parse_date(text: str) -> tuple[str, int | None, bool, int | None]:
    match = DATE.match(text)
    month, day = match["month"], match["day"]
    try:
        return (
            match["season"] or "",
            None if month is None else 1 if month == "正" else parse_number(month),
            bool(match["leap"]),
            None if day is None else parse_number(day[:-1]),
        )
    except ValueError:  # "五六月": hai tháng liền nhau, không quy về một số
        return match["season"] or "", None, False, None


def _segments(body: str) -> list[tuple[str, str]]:
    """Chia một đoạn thành các mẩu (loại, nguyên văn)."""
    parts: list[tuple[str, str]] = []
    kind = "main"
    for sentence in sentences(body):
        head = clean(sentence)
        if FLASHBACK.match(head):
            new = "flashback"
        elif NEXT_YEAR.match(head):
            new = "next_year"
        elif RETURN.match(head) or DATE.match(head)[0]:
            new = "main"
        else:
            new = None
        if new is None and parts:
            parts[-1] = (kind, parts[-1][1] + sentence)
        else:
            kind = new or kind
            parts.append((kind, sentence))
    return parts


def _paragraphs(text: str) -> list[tuple[int, str]]:
    """Các đoạn kèm số dòng; nối lại câu bị ngắt giữa chừng bởi dấu phẩy cuối dòng."""
    result: list[tuple[int, str]] = []
    for number, line in enumerate(text.splitlines(), 1):
        if result and result[-1][1].endswith("，") and result[-1][0] == number - 1 and line:
            result[-1] = (result[-1][0], f"{result[-1][1]}\n{line}")
        else:
            result.append((number, line))
    return result


def split_events(text: str, years: list[YearRow] | None = None) -> list[Event]:
    rows = {row.line: row for row in (read_years(text) if years is None else years)}
    events: list[Event] = []
    current: YearRow | None = None
    for line, raw in _paragraphs(text):
        pieces = None
        if line in rows:
            current = rows[line]
            body = raw[HEADING.match(raw).end() :]
            body = re.sub(r"^元?\{\{annotate\|.*?\}\}", "", body).lstrip("，")
        elif raw.startswith(":") and "史臣" not in raw and BIOGRAPHY.search(raw):
            body = raw.lstrip(":")
            pieces = [("bio", s) for s in sentences(body) if BIOGRAPHY.search(clean(s))]
        elif not raw.strip() or raw[0] in ":=|{}":  # lời bàn của sử thần và khung trang
            continue
        elif current is None or raw.startswith("大越史記本紀全書卷"):  # dòng khép quyển
            continue
        else:
            body = raw
        if not body.strip():
            continue
        for part, (kind, quote) in enumerate(pieces or _segments(body), 1):
            season, month, leap, day = parse_date(clean(quote))
            events.append(
                Event(
                    id=f"q5-{line:04d}-{part}",
                    year=current.year if kind == "main" else None,
                    line=line,
                    part=part,
                    kind=kind,
                    season=season,
                    month=month,
                    leap=leap,
                    day=day,
                    quote=quote,
                )
            )
    return events
