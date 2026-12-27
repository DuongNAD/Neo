"""Dựng khung từ bằng chứng đã kiểm tra và thử riêng từng diễn biến có căn cứ."""

import re
from dataclasses import dataclass
from itertools import combinations

from . import analogy, axis, clocks, counts, logic, logs, movement, notebook, origins


@dataclass
class View:
    name: str
    rows: dict
    links: dict
    analysis: logic.Analysis


def _checked(item):
    return not item.get("scenario") and all(item.get(k) for k in ("source", "locator", "quote", "verification"))


def basis(item):
    return re.findall(r"[^,\s]+", item.get("basis", ""))


def _complete(link, rows):
    kind = link.get("kind")
    return (kind in notebook.RELATIONS and link.get("from") in rows and link.get("to") in rows
            and link["from"] != link["to"]
            and (kind != "gap" or link.get("gap") is not None)
            and (kind != "range" or link.get("minimum") is not None or link.get("maximum") is not None))


def build(data, excluded=frozenset()):
    header, rows, links = notebook.parse(data)
    changed = [k for k, r in rows.items() if r.get("format") == "log" and not logs.consistent(r, header["unit"])]
    excluded = set(excluded).union(changed)
    facts = {k: r for k, r in rows.items() if k not in excluded and _checked(r)}
    rules = {k: r for k, r in links.items() if k not in excluded and _checked(r) and _complete(r, facts)}
    entries = rows | links
    checked = facts | rules
    views = [View("", facts, rules, notebook.analyze(facts, rules)[0])]
    drafts = [k for k, r in entries.items() if k not in checked and not r.get("scenario")]
    issues = [f"Chưa dùng · {', '.join(drafts)} · kiểm tra trạng thái nguồn, trích dẫn, cách kiểm tra và hai đầu liên kết."] if drafts else []
    if changed:
        issues.append("Dữ kiện khác dòng nhật ký đã nhập · " + ", ".join(changed))
    groups = {}
    for code, item in entries.items():
        if name := item.get("scenario"):
            groups.setdefault(name, []).append(code)
    for name, codes in groups.items():
        branch = facts | {k: rows[k] for k in codes if k in rows}
        edges = rules | {k: links[k] for k in codes if k in links}
        bad = [k for k in codes if k in excluded or not basis(entries[k]) or not set(basis(entries[k])) <= checked.keys()
               or (k in links and not _complete(links[k], branch))]
        if bad:
            issues.append(f"Chưa dựng phương án {name} · kiểm tra mã căn cứ hoặc liên kết {', '.join(bad)}.")
            continue
        views.append(View(name, branch, edges, notebook.analyze(branch, edges)[0]))
    return header, views, issues


def families(view):
    """Một nguồn mang hai tên nhóm hoặc bản sao bắc cầu vẫn chỉ tính một lần."""
    entries = view.rows | view.links
    parent = {code: code for code in entries}

    def root(code):
        while parent[code] != code:
            code = parent[code]
        return code

    first = {}
    for code, row in entries.items():
        for field in ("source", "family"):
            if value := row.get(field):
                key = " ".join(value.casefold().split())
                parent[root(code)] = root(first.setdefault(key, code))
    for link in view.links.values():
        if link["kind"] == "copy":
            parent[root(link["from"])] = root(link["to"])
    return {code: root(code) for code in parent}


def family_trials(data, views, excluded=frozenset()):
    """Rút cả nhóm, kể cả nguồn chỉ cấp dữ kiện cho liên kết."""
    base = views[0]
    entries = base.rows | base.links
    grouped = {}
    for code, group in families(base).items():
        grouped.setdefault(group, set()).add(code)
    for removed in grouped.values():
        sources = sorted({entries[k]["source"] for k in removed})
        _, trial, _ = build(data, set(excluded) | removed)
        yield sources, removed, {v.name: v for v in trial}


def _window_state(view, code, unit):
    if code not in view.rows:
        return "mất mốc"
    window = view.analysis.windows.get(code)
    if window is None:
        return "mâu thuẫn"
    return axis.interval(window.low, window.high, unit)


def sensitivity(data, header, views, excluded=()):
    """So từng phương án với chính nó. Không âm thầm chọn phương án khác khi mất căn cứ."""
    focus, unit = header.get("focus"), header["unit"]
    lines = ["", "THỬ BỎ TỪNG NHÓM NGUỒN · giữ nguyên mốc đã quy đổi trên phiếu.",
             "Không dùng phép này để xác nhận độc lập các phép đổi lịch. Cần tính lại từ dữ liệu gốc."]
    for names, removed, trial in family_trials(data, views, excluded):
        lines.append("Bỏ " + " + ".join(names) + f" · {len(removed)} mục trực tiếp")
        for view in views:
            title = view.name or "Khung gốc"
            if view.name not in trial:
                lines.append(f"  {title} · mất căn cứ dựng phương án")
                continue
            after = trial[view.name]
            codes = [focus] if focus else list(view.rows)
            changed = []
            for code in codes:
                old = _window_state(view, code, unit)
                new = _window_state(after, code, unit)
                if old != new:
                    changed.append(f"{code} {old} → {new}")
            detail = " · ".join(changed) or (f"{focus} không đổi" if focus else "không đổi khoảng của các mốc")
            lines.append(f"  {title} · {detail}")
    return lines


def identity(view):
    """Liên kết cùng lúc chỉ nói về giờ. Nơi hoặc người khác nhau thì chưa phải một việc."""
    for code, link in view.links.items():
        if link["kind"] != "same":
            continue
        a, b = view.rows[link["from"]], view.rows[link["to"]]
        apart = [f"{label} ({a[k]} / {b[k]})" for k, label in (("place", "nơi"), ("track", "đối tượng"), ("person", "người"))
                 if a.get(k) and b.get(k) and a[k].casefold() != b[k].casefold()]
        if apart:
            yield f"  {code} · {link['from']} = {link['to']} mới đặt cùng lúc, chưa chắc cùng một việc · khác {', '.join(apart)}"


def repeated(view, unit):
    """Một tên sự việc ở hai thời điểm không thể trùng là hai lần xảy ra. Nhật ký lặp bước là chuyện thường nên bỏ qua."""
    groups = {}
    for code, row in view.rows.items():
        if row.get("stage") and not row.get("format") and code in view.analysis.windows:
            groups.setdefault(row["stage"].casefold(), []).append(code)
    lines = []
    for codes in groups.values():
        for a, b in combinations(codes, 2):
            x, y = view.analysis.windows[a], view.analysis.windows[b]
            if any(p.high is not None and q.low is not None and p.high < q.low for p, q in ((x, y), (y, x))):
                lines.append(f"  {a} và {b} cùng tên {view.rows[a]['stage']!r} nhưng không thể cùng lúc, tính là hai lần · "
                             f"{axis.interval(x.low, x.high, unit)} / {axis.interval(y.low, y.high, unit)}")
    return lines


def ordered(view):
    def key(code):
        w = view.analysis.windows[code]
        return (w.low if w.low is not None else w.high if w.high is not None else float("inf"), code)

    return sorted(view.analysis.windows, key=key)


def _describe(view, header):
    unit = header["unit"]
    windows = view.analysis.windows
    lines = []
    for conflict in view.analysis.conflicts:
        lines.append(f"[CONFLICT] MÂU THUẪN · {', '.join(conflict.refs)} · tạm dừng nhóm {', '.join(conflict.members)}")
    if not view.rows:
        return ["Chưa có mốc đủ căn cứ. Ghi cách đã kiểm tra từng bằng chứng để bắt đầu."]
    for code in ordered(view):
        row, w = view.rows[code], windows[code]
        inferred = (w.low, w.high) != notebook.span(row)
        label = "giả thuyết" if row.get("scenario") else "mốc đã đối chiếu"
        if row.get("format") == "log" and not row.get("scenario"):
            label = "theo nhật ký"
        if row.get("format") == "media" and not row.get("scenario"):
            label = "theo siêu dữ liệu"
        if inferred:
            label = "suy ra trong phương án" if view.name else "suy từ ràng buộc"
        refs = dict.fromkeys((code,) + w.lower_refs + w.upper_refs)
        who = " · ".join(x for x in (row.get("track"), row.get("person"), row.get("title") or code, row.get("place")) if x)
        # Nhãn mô tả xuất xứ của mốc, không phải xác suất sự kiện đã xảy ra.
        assumed = any((view.rows.get(k) or view.links.get(k) or {}).get("scenario") for k in refs)
        tag = "HYPOTHESIS" if assumed else "INFERENCE" if inferred else "FACT"
        lines.append(f"  [{tag}] {axis.interval(w.low, w.high, unit)} · {who} · {label} [{', '.join(refs)}]")
        if unit == "year" and row.get("cycle") and w.low == w.high and w.low and w.low > 0:
            expected = notebook.can_chi(w.low)
            if row["cycle"] != expected:
                lines.append(f"    CẦN DUYỆT · ghi {row['cycle']}, tính theo năm {w.low} là {expected}")
    if any(w.low is not None and w.high is not None and w.low != w.high for w in windows.values()):
        for side, label in (("low", "sớm"), ("high", "muộn")):
            points = sorted((getattr(w, side), k) for k, w in windows.items() if w.low is not None and w.high is not None)
            lines.append(f"  Cách xếp {label} · " + " → ".join(f"{k} {axis.show(n, unit)}" for n, k in points))
    gaps = list(axis.gaps(windows.values(), header.get("start"), header.get("end")))
    if gaps:
        lines.append("[UNKNOWN] Đoạn chưa có mốc chính xác")
        for a, b in gaps:
            possible = [k for k, w in windows.items() if (w.low is not None or w.high is not None)
                        and (w.low is None or w.low <= b) and (w.high is None or w.high >= a)]
            detail = " · có thể có " + ", ".join(possible) if possible else ""
            lines.append(f"  {axis.interval(a, b, unit)}{detail}")
    return lines


def distinguish(views):
    """Một mốc chung có hai khoảng rời nhau sẽ giúp phân biệt ít nhất hai phương án."""
    valid = [v for v in views[1:] if not v.analysis.conflicts]
    if len(valid) < 2:
        return None
    for code in views[0].rows:
        low = [(v.analysis.windows[code].low, v) for v in valid if v.analysis.windows[code].low is not None]
        high = [(v.analysis.windows[code].high, v) for v in valid if v.analysis.windows[code].high is not None]
        if low and high:
            first, early = min(high, key=lambda p: p[0])
            last, late = max(low, key=lambda p: p[0])
            if first < last:
                return code, early, late
    return None


def focus_report(views, code, unit):
    """Tách khoảng theo khung gốc với hợp có điều kiện của các phương án."""
    if not code:
        return []
    base = views[0]
    if code not in base.analysis.windows:
        return [f"MỐC CẦN DỰNG · {code} chưa có trong khung gốc hoặc thuộc nhóm mâu thuẫn."]
    window = base.analysis.windows[code]
    lines = [f"MỐC CẦN DỰNG · {code} · {base.rows[code].get('title') or ''}",
             "Khung gốc · " + axis.interval(window.low, window.high, unit)]
    valid = []
    for view in views[1:]:
        if view.analysis.conflicts:
            lines.append(f"  {view.name} · mâu thuẫn, tạm bỏ phương án")
            continue
        w = view.analysis.windows[code]
        valid.append(w)
        refs = dict.fromkeys((code,) + w.lower_refs + w.upper_refs)
        lines.append(f"  {view.name} · {axis.interval(w.low, w.high, unit)} [{', '.join(refs)}]")
    if valid:
        periods = " hoặc ".join(axis.interval(a, b, unit) for a, b in axis.union(valid))
        lines.append(f"Nếu một trong các phương án nhất quán đúng · {periods}")
        lines.append("Chỉ xét quan hệ thời gian của các phương án đã dựng. Có thể còn cách giải thích khác.")
    return lines


def report(data, source=None, text=None, *, documents=(), omit_sources=(), test_families=False, test_clocks=False):
    if (source is None) != (text is None) or (source is not None and not source.strip()):
        raise ValueError("để so nguyên văn, cung cấp cả --source và --text")
    results, excluded, seen = [], set(), set()
    documents = ([(source, text)] if text is not None else []) + list(documents)
    omitted, entries = set(), {}
    if documents or omit_sources:
        _, rows, links = notebook.parse(data)
        entries = rows | links
        for code in omit_sources:
            name = entries.get(code, {}).get("source")
            if not name:
                raise ValueError(f"không tìm thấy tên nguồn của {code!r}")
            omitted.add(name)
        for name, path in documents:
            if name in seen:
                raise ValueError(f"tên nguồn bị lặp khi đối chiếu {name!r}")
            if not name.strip() or not any(r.get("source") == name for r in entries.values()):
                raise ValueError(f"không có mục nào mang tên nguồn {name!r}")
            seen.add(name)
            check, failed = notebook.verify(entries, name, path)
            results.extend(check)
            excluded.update(failed)
    withdrawn = {k for k, row in entries.items() if row.get("source") in omitted}
    header, views, issues = build(data, excluded | withdrawn)
    unit = header["unit"]
    lines = [header.get("title") or "Dòng thời gian", header.get("question") or "",
             f"Đơn vị · {axis.LABELS[unit]} · Khoảng là giới hạn của một mốc, chưa biết thời lượng.",
             "[FACT] nguồn có ghi · [INFERENCE] suy từ ràng buộc · [HYPOTHESIS] cần giả định thêm.",
             "Các cách xếp sớm và muộn minh họa những mốc đủ hai cận. Chưa xếp hạng khả năng."]
    if header.get("start") is not None or header.get("end") is not None:
        lines.append("Phạm vi tìm đoạn trống · " + axis.interval(header.get("start"), header.get("end"), unit))
    if header.get("notes"):
        lines.append(header["notes"])
    if excluded:
        lines.append("Loại khỏi lần dựng này vì chưa khớp nguồn · " + ", ".join(sorted(excluded)))
    for name in sorted(omitted):
        ids = [k for k in entries if k in withdrawn and entries[k]["source"] == name]
        lines.append(f"Tạm bỏ nguồn · {name} [{', '.join(ids)}] · không sửa phiếu gốc")
    lines.extend(issues)
    lines.extend(focus_report(views, header.get("focus"), unit))
    if test_families:
        lines.extend(sensitivity(data, header, views, excluded | withdrawn))
        lines.extend(origins.report(views[0]))
    if test_clocks:
        lines.extend(clocks.report(views, unit))
    lines.extend(counts.report(header["counts"], unit))
    lines.extend(analogy.describe(data, views[0], header))
    if (match := distinguish(views)) and match[0] != header.get("focus"):
        code, early, late = match
        title = views[0].rows[code].get("title") or code
        lines.append(f"Mốc giúp phân biệt · {code} {title} xảy ra khi nào?")
        for v in (early, late):
            w = v.analysis.windows[code]
            lines.append(f"  {v.name} · {axis.interval(w.low, w.high, unit)}")
    for view in views:
        base_title = ("KHUNG THEO NGUỒN ĐÃ NHẬP" if any(r.get("format") for r in view.rows.values())
                      else "KHUNG THEO BẰNG CHỨNG ĐÃ ĐỐI CHIẾU")
        lines += ["", "PHƯƠNG ÁN · " + view.name if view.name else base_title]
        if view.name and view.analysis.conflicts:
            lines.append("Phương án mâu thuẫn với các điều kiện đang dùng.")
        lines.extend(movement.describe(data, header, view))
        lines.extend(_describe(view, header))
        lines.extend(identity(view))
        if not view.name:
            lines.extend(repeated(view, unit))
        for code, item in (view.rows | view.links).items():
            if not view.name or item.get("scenario"):
                if item.get("scenario"):
                    detail = f"giả định theo {', '.join(basis(item))}"
                else:
                    detail = " · ".join(item[k] for k in ("source", "locator", "quote", "verification"))
                if code in view.links:
                    kind = item["kind"]
                    relation = {"gap": f"+{item.get('gap')}", "before": "<", "not_after": "≤", "same": "=",
                                "range": f"+[{item.get('minimum') or 0}, {item.get('maximum') if item.get('maximum') is not None else '∞'}]"}
                    detail = f"{item['from']} {relation.get(kind, notebook.RELATIONS[kind])} {item['to']} · {detail}"
                lines.append(f"  [{code}] {detail}" + (" · " + item["note"] if item.get("note") else ""))
    lines += ["", *results, "Khớp bản ghi chưa xác thực sự kiện. Đoạn thiếu dữ liệu vẫn có thể có hoạt động."]
    return "\n".join(lines)
