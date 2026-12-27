"""Claude Code gọi file này ngay trước mỗi lượt tìm web, để tên miền bị cấm không hiện trong kết quả.

Cấm mở trang thôi thì chưa đủ: tiêu đề và địa chỉ của bài gốc trong kết quả tìm cũng đủ làm lộ đáp án của vụ thử mù.
Chạy riêng như một chương trình nhỏ nên không nhập gì từ phần còn lại của Neo.
"""

import json
import sys


def guard(asked: dict, sites: list[str]) -> dict:
    def banned(domain: str) -> bool:
        host = domain.lower().rstrip(".").encode("idna").decode("ascii")
        return any(host == s or host.endswith("." + s) or s.endswith("." + host) for s in sites)

    if asked.get("allowed_domains"):  # công cụ tìm không nhận cùng lúc hai danh sách
        kept = [d for d in asked["allowed_domains"] if not banned(d)]
        if kept:
            return asked | {"allowed_domains": kept}
        asked = {k: v for k, v in asked.items() if k != "allowed_domains"}
    return asked | {"blocked_domains": sorted({*(asked.get("blocked_domains") or []), *sites})}


if __name__ == "__main__":
    sys.stdin.reconfigure(encoding="utf-8")  # Windows mặc định dùng bảng mã khác, gặp chữ "Đ" là dừng và không lọc được gì
    changed = guard(json.load(sys.stdin)["tool_input"], sys.argv[1:])
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow", "updatedInput": changed}}))
