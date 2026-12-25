"""Tải Bản kỷ quyển 5 (chữ Hán) từ Wikisource, cố định một phiên bản để chạy lại được."""

import hashlib
import json
import sys
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

PAGE = "大越史記全書/本紀卷之五"
REVISION = 2060893  # bản sửa ngày 2021-07-18
API = "https://zh.wikisource.org/w/api.php"
USER_AGENT = "neo-timeline/0.1 (research script)"


def fetch_text(revision: int = REVISION) -> str:
    query = urllib.parse.urlencode(
        {
            "action": "query",
            "prop": "revisions",
            "revids": revision,
            "rvprop": "content",
            "rvslots": "main",
            "format": "json",
            "formatversion": 2,
        }
    )
    request = urllib.request.Request(f"{API}?{query}", headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        page = json.load(response)["query"]["pages"][0]
    if page["title"] != PAGE:
        raise RuntimeError(f"phiên bản {revision} thuộc trang {page['title']}, không phải {PAGE}")
    return page["revisions"][0]["slots"]["main"]["content"]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    text = fetch_text()
    target = Path("data/quyen5.wikitext")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", newline="\n")
    meta = {
        "page": PAGE,
        "revision": REVISION,
        "url": f"https://zh.wikisource.org/w/index.php?oldid={REVISION}",
        "downloaded": date.today().isoformat(),
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
    }
    target.with_suffix(".json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Đã lưu {len(text)} ký tự vào {target}")


if __name__ == "__main__":
    main()
