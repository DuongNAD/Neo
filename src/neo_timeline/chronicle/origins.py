"""Nêu những mục có thể cùng một gốc mà phiếu chưa khai. Chỉ gợi ý để người đọc duyệt, không tự gộp."""

import re
import unicodedata
from dataclasses import dataclass
from itertools import combinations
from urllib.parse import unquote, urlsplit

ALIKE = 0.6  # tỷ lệ cụm ba ký tự chung của câu ngắn hơn
SHORT = 12  # câu trích ngắn hơn mức này trùng nhau chưa nói lên điều gì
CLOCK_WORDS = re.compile(r"\d+|\b(?:giờ|phút|ngày|tháng|năm|mồng|mùng|đúng|khoảng|lúc)\b|[年月日時时分]")


@dataclass(frozen=True)
class Suspect:
    codes: tuple[str, ...]
    why: str


def _plain(text):
    return re.sub(r"[\W_]+", " ", unicodedata.normalize("NFKC", text or "").casefold()).strip()


def _grams(text):
    # Hai nguồn độc lập vẫn viết ngày giờ giống nhau, nên bỏ phần ấy trước khi so.
    text = CLOCK_WORDS.sub("", _plain(text)).replace(" ", "")
    return {text[i:i + 3] for i in range(len(text) - 2)} if len(text) >= SHORT else set()


def _name(source):
    """Tên người hoặc tổ chức đứng trước dấu · trong ô nguồn. Mã ngắn như Y15 không đủ để dò."""
    name = _plain((source or "").split("·")[0])
    name = re.sub(r"\b\d+\b", "", name).strip()
    return name if len(name) >= 6 and " " in name else ""


def _work(url):
    """Hai trang nằm trong cùng một cuốn hoặc cùng một thư mục."""
    parts = urlsplit(url or "")
    path = unquote(parts.path).strip("/").split("/")
    return (parts.netloc, tuple(path[:-1])) if parts.netloc and len(path) >= 3 else None


def _why(a, b):
    if a.get("method") and a["method"] == b.get("method"):
        return "cùng một địa chỉ"
    if _work(a.get("method")) and _work(a.get("method")) == _work(b.get("method")):
        return "cùng một cuốn hoặc một thư mục"
    x, y = _grams(a.get("quote")), _grams(b.get("quote"))
    if x and y and len(x & y) >= ALIKE * min(len(x), len(y)):
        return "câu trích gần như nhau"
    for one, other in ((a, b), (b, a)):
        name = _name(one.get("source"))
        told = " ".join(_plain(other.get(k)) for k in ("title", "quote", "context", "note"))
        if name and f" {name} " in f" {told} ":
            return f"mục kia thuật lại {one['source'].split('·')[0].strip()}"
    return ""


def suspects(view):
    from .timeline import families

    groups = {}
    for code, group in families(view).items():
        if code in view.rows:
            groups.setdefault(group, []).append(code)
    found = []
    for left, right in combinations(groups.values(), 2):
        hits = [(a, b, why) for a in left for b in right if (why := _why(view.rows[a], view.rows[b]))]
        # Một câu ngắn trùng nhau là thường. Từ hai câu giống hệt trở lên thì đáng hỏi.
        same = [(a, b, "từ hai câu trích giống hệt nhau") for a in left for b in right
                if _plain(view.rows[a].get("quote")) and _plain(view.rows[a].get("quote")) == _plain(view.rows[b].get("quote"))]
        if len({_plain(view.rows[a]["quote"]) for a, *_ in same}) >= 2:
            hits += same
        if hits:
            codes = tuple(dict.fromkeys(k for a, b, _ in hits for k in (a, b)))
            found.append(Suspect(codes, " · ".join(dict.fromkeys(why for *_, why in hits))))
    return found


def report(view):
    found = suspects(view)
    if not found:
        return []
    return ["", "NGHI CHUNG GỐC · phiếu đang tính là các nhóm riêng, cần duyệt rồi ghi cùng family nếu đúng.",
            *(f"  {', '.join(s.codes)} · {s.why}" for s in found)]
