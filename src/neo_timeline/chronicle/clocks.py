"""Đồng hồ của một nguồn được lệch bao nhiêu thì lời kể còn khớp với các nguồn khác?

Lệch cả nhóm cùng một lượng (sai múi giờ, giờ mùa hè, đổi lịch) khác với sai riêng
từng mốc (nhớ nhầm, làm tròn). Hai phép thử được tính riêng.
"""

from dataclasses import dataclass

from . import logic, notebook

CLOCK = "nguồn"


@dataclass(frozen=True)
class Drift:
    sources: tuple[str, ...]
    members: tuple[str, ...]
    span: tuple[int | None, int | None] | None  # cộng vào giờ ghi, None là không lượng nào khớp
    widen: int | None  # nới thêm mỗi phía của từng mốc, None là nới bao nhiêu cũng không khớp


def _moved(view, codes, low, high):
    rows = dict(view.rows)
    for code in codes:
        row = rows[code] = dict(rows[code])
        for key, amount in (("low", low), ("high", high)):
            if row.get(key) is not None:
                row[key] = logic.civil(logic.ordinal(row[key]) + amount)
    return rows


def shifted(view, codes, amount):
    return _moved(view, codes, amount, amount)


def drift(view, codes):
    result, _ = notebook.analyze(view.rows, view.links, clocks=dict.fromkeys(codes, CLOCK))
    # Mâu thuẫn ở nhóm không dùng đồng hồ này vẫn còn nguyên dù đồng hồ lệch bao nhiêu.
    return None if result.conflicts else result.offsets.get(CLOCK)


def _widen(view, codes):
    def fits(amount):
        return not notebook.analyze(_moved(view, codes, -amount, amount), view.links)[0].conflicts

    points = [logic.ordinal(r[k]) for r in view.rows.values() for k in ("low", "high") if r.get(k) is not None]
    reach = sum(int(link.get(k) or 0) for link in view.links.values() for k in ("gap", "minimum")) + len(view.links)
    low, high = 0, max(points) - min(points) + reach  # rộng hơn mức này thì cận của nhóm không còn tác dụng
    if fits(0):
        return 0
    if not fits(high):
        return None
    while high - low > 1:
        middle = (low + high) // 2
        low, high = (low, middle) if fits(middle) else (middle, high)
    return high


def drifts(views, scenario=""):
    """Mỗi lần chỉ một nhóm nguồn lệch. Các nhóm khác giữ nguyên giờ ghi."""
    from .timeline import families

    base = views[0]
    view = next(v for v in views if v.name == scenario or scenario and v.name.startswith(scenario))
    groups = {}
    for code, group in families(base).items():
        if code in base.rows:
            groups.setdefault(group, []).append(code)
    found = []
    for codes in groups.values():
        timed = [k for k in codes if any(n is not None for n in notebook.span(view.rows[k]))]
        if timed:
            sources = tuple(sorted({base.rows[k]["source"] for k in codes}))
            found.append(Drift(sources, tuple(timed), drift(view, timed), _widen(view, timed)))
    return found


def amount(n, unit):
    size = abs(n)
    if unit != "minute":
        text = f"{size} {'năm' if unit == 'year' else 'ngày'}"
    else:
        hours, minutes = divmod(size, 60)
        text = " ".join(x for x in (f"{hours} giờ" if hours else "", f"{minutes} phút" if minutes or not hours else "") if x)
    return ("−" if n < 0 else "+" if n > 0 else "") + text


def _span(span, unit):
    low, high = span
    if low is None:
        return f"khớp khi cộng tối đa {amount(high, unit)}"
    if high is None:
        return f"khớp khi cộng ít nhất {amount(low, unit)}"
    return f"khớp khi cộng từ {amount(low, unit)} đến {amount(high, unit)}" if low != high else f"chỉ khớp khi cộng đúng {amount(low, unit)}"


def report(views, unit):
    lines = ["", "THỬ LỆCH ĐỒNG HỒ TỪNG NHÓM NGUỒN · mỗi lần một nhóm, cả nhóm lệch cùng một lượng.",
             "Cộng lượng này vào giờ ghi để ra giờ thật. Các nhóm khác giữ nguyên giờ ghi trên phiếu."]
    for view in views:
        broken = bool(view.analysis.conflicts)
        lines.append((view.name or "Khung gốc") + (" · đang mâu thuẫn" if broken else ""))
        blind, useless = [], []
        for d in drifts(views, view.name):
            name = " + ".join(d.sources)
            if d.span == (None, None):
                blind.append(name)
            elif d.span:
                lines.append(f"  {name} [{', '.join(d.members)}] · {_span(d.span, unit)}")
            elif d.widen is None:
                useless.append(name)
            else:
                extra = amount(d.widen, unit).lstrip("+")
                lines.append(f"  {name} [{', '.join(d.members)}] · lệch chung bao nhiêu cũng không khớp, "
                             f"chỉ khớp nếu từng mốc sai riêng, nới thêm {extra} mỗi phía")
        if blind:
            lines.append("  Chưa nguồn nào khác kiểm được giờ của " + "; ".join(blind))
        if useless:
            lines.append("  Sửa giờ của nhóm này không gỡ được mâu thuẫn: " + "; ".join(useless))
    lines.append("Nếu mọi nguồn cùng lệch một lượng, phép thử này không phát hiện được. "
                 "Cần một mốc ngoài lời kể như thiên văn, vòng can chi hoặc máy đo đã hiệu chuẩn.")
    return lines
