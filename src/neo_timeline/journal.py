"""Nhật ký suy nghĩ: máy được giao việc gì, đã nghĩ gì, tra gì và trả lời ra sao, theo đúng thứ tự.

Phần suy nghĩ là bản tóm tắt mà Claude trả về, thường bằng tiếng Anh; nguyên văn thì không lấy được.
"""

FILE = "suy_nghi.md"
SHORT = 400  # số chữ cái tối đa khi nhắc lại việc được giao


def task(prompt: str) -> str:
    """Đoạn đầu của câu lệnh, đủ để biết lượt đó làm việc gì."""
    first = " ".join(prompt.strip().split("\n\n")[0].split())
    return first if len(first) <= SHORT else first[:SHORT].rsplit(" ", 1)[0] + "…"


def _items(data, depth: int = 0) -> list[str]:
    """Câu trả lời JSON viết thành danh sách lồng nhau cho dễ đọc."""
    pad, rows = "  " * depth, []
    pairs = data.items() if isinstance(data, dict) else ((None, item) for item in data)
    for name, value in pairs:
        if value in (None, "", [], {}):
            continue
        label = f"{name}: " if name else ""
        if isinstance(value, dict) or isinstance(value, list) and any(isinstance(v, (dict, list)) for v in value):
            inner = _items(value, depth + 1)
            if name:
                rows += [f"{pad}- {name}:", *inner]
            elif inner:  # phần tử của danh sách: ý đầu làm gạch đầu dòng, các ý sau thụt vào
                rows += [pad + inner[0].removeprefix("  " * (depth + 1)), *inner[1:]]
        else:
            text = ", ".join(map(str, value)) if isinstance(value, list) else str(value)
            rows.append(f"{pad}- {label}{' '.join(text.split())}")
    return rows


def report(entries: list[dict], model: str, effort: str) -> str:
    guesses = [e["noi"].strip() for e in entries if "xác suất" in e.get("noi", "") or "còn phải nghi" in e.get("noi", "")]
    asked = [e for e in entries if "viec" in e]
    lines = ["# Máy đã nghĩ gì", "", f"Model {model}, mức suy nghĩ `{effort}`. {len(asked)} lượt hỏi AI, {sum(bool(e.get('nghi')) for e in asked)} lượt có lưu phần suy nghĩ.", ""]
    lines += ["Phần **Nghĩ** là bản tóm tắt do Claude trả về, không phải nguyên văn. Phần **Trả lời** là suy đoán của AI, chưa qua bước kiểm của mã nguồn; kết luận cuối nằm trong `ket_qua.md`.", ""]
    if guesses:
        lines += ["## Suy đoán đổi dần ra sao", "", *(f"- {g}" for g in guesses), ""]
    number = 0
    for entry in entries:
        if "noi" in entry:
            lines += [f"- {entry['noi'].strip()}", ""] if entry["noi"].startswith(" ") else [f"## {entry['noi']}", ""]
            continue
        number += 1
        lines += [f"### Lượt {number}" + (f" ({entry['usd']:.2f} USD)" if entry.get("usd") else ""), "", f"**Việc:** {entry['viec']}", ""]
        if entry.get("tim"):
            lines += ["**Đã tra:**", "", *(f"- {t}" for t in entry["tim"]), ""]
        if entry.get("nghi"):
            lines += ["**Nghĩ:**", "", *(f"> {row}".rstrip() for row in entry["nghi"].strip().splitlines()), ""]
        if entry.get("loi"):
            lines += [f"**Hỏng:** {entry['loi']}", ""]
        if entry.get("tra_loi"):
            lines += ["**Trả lời:**", "", *_items(entry["tra_loi"]), ""]
    return "\n".join(lines)
