"""Kiểm câu trích: tự mở trang web và xem câu đó có thật trên trang không."""

import html
import ipaddress
import re
import socket
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Sequence

from .places import USER_AGENT

LIMIT = 3_000_000  # byte


def plain(text: str) -> str:
    """Bỏ khác biệt về khoảng trắng, hoa thường, kiểu dấu nháy và cách mã hoá dấu tiếng Việt."""
    text = unicodedata.normalize("NFC", html.unescape(text)).lower()
    text = re.sub("[\u201c\u201d\u2018\u2019\"'`]", "", text)
    text = re.sub("[\u2013\u2014\u2212]", "-", text)
    return re.sub(r"\s+", " ", text).strip()


def domain(text: str) -> str:
    """Chấp nhận tên miền hoặc URL bài gốc, chặn cả các tên miền con."""
    parts = urllib.parse.urlsplit(text.strip() if "://" in text else "//" + text.strip())
    host = (parts.hostname or "").rstrip(".").removeprefix("www.")
    if parts.username is not None or not re.fullmatch(r"[\w-]+(?:\.[\w-]+)+", host):
        raise ValueError("cần tên miền như blog.vn")
    return host.encode("idna").decode("ascii")


def within(url: str, sites: Sequence[str]) -> bool:
    """Trang có thuộc một trong các tên miền này không, kể cả tên miền con."""
    if not sites:
        return False
    try:
        host = (urllib.parse.urlsplit(url).hostname or "").rstrip(".").encode("idna").decode("ascii")
    except ValueError:
        return True  # không thể kiểm tra tên miền thì không dùng nguồn trong lượt thử mù
    return any(host == s or host.endswith("." + s) for s in sites)


def _public(url: str) -> bool:
    """Chỉ mở trang công khai, không mở địa chỉ trong mạng nội bộ."""
    parts = urllib.parse.urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return False
    try:
        found = socket.getaddrinfo(parts.hostname, None)
    except OSError:
        return False
    return all(ipaddress.ip_address(item[4][0].split("%")[0]).is_global for item in found)


class _PublicOnly(urllib.request.HTTPRedirectHandler):
    def __init__(self, blocked=()):
        self.blocked = blocked

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if within(newurl, self.blocked):
            raise urllib.error.URLError("chuyển hướng tới trang bị chặn")
        if not _public(newurl):
            raise urllib.error.URLError("chuyển hướng tới địa chỉ không công khai")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def page_text(url: str, *, blocked=()) -> str | None:
    """Chữ trên trang, hoặc None nếu không mở được."""
    if within(url, blocked) or not _public(url):
        return None
    address = urllib.parse.quote(url, safe=":/?&=#%+,;@()!$*'~")
    request = urllib.request.Request(address, headers={"User-Agent": f"Mozilla/5.0 {USER_AGENT}"})
    try:
        with urllib.request.build_opener(_PublicOnly(blocked)).open(request, timeout=25) as response:
            raw = response.read(LIMIT).decode(response.headers.get_content_charset() or "utf-8", "replace")
    except (OSError, ValueError, LookupError):
        return None
    raw = re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", raw)
    return plain(re.sub(r"<[^>]+>", " ", raw))


def quoted(quote: str, page: str | None) -> bool:
    """Câu trích có nằm nguyên trên trang không. Câu quá ngắn thì không tính là bằng chứng."""
    wanted = plain(quote)
    return page is not None and len(wanted) >= 12 and wanted in page
