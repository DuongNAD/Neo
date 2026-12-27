"""Rút nguồn và cài lỗi trên bốn ca đã có. Chạy ngoại tuyến, không gọi AI, không mở chuyến mù nào.

Các phép thử này đo cách bộ kiểm phản ứng với lỗi biết trước. Chúng không chấm sử liệu đúng hay sai.
"""

import random
import runpy
from collections import Counter
from copy import deepcopy
from dataclasses import replace
from datetime import datetime, timedelta
from itertools import combinations
from pathlib import Path

from neo_timeline.chronicle import clocks, logic, notebook, origins, sky, timeline
from neo_timeline.chronicle.canchi import can_chi

EXAMPLES = Path(__file__).parent
RIVER = runpy.run_path(str(EXAMPLES / "doi_su_1288.py"))
CASES = {"Bạch Đằng 1288": "bach-dang-1288", "Điện Biên Phủ 1954": "dien-bien-phu", "Thiên An Môn 1989": "thien-an-mon-1989"}
SHIFTS = {"day": (1, 2, 5, 10, 30, 60, 365), "minute": (5, 15, 30, 60, 120, 600, 1440)}
YEARS = tuple(range(1226, 1294))  # năm của 68 tiêu đề quyển 5, xem docs/thu-nien-dai.txt


def cases():
    for name, file in CASES.items():
        data = notebook.read(EXAMPLES / f"{file}.json")
        header, views, _ = timeline.build(data)
        yield name, data, header["unit"], views


def groups(view, base):
    """Nhóm nguồn có ít nhất một mốc mang giờ."""
    found = {}
    for code, group in timeline.families(base).items():
        if code in base.rows and any(n is not None for n in notebook.span(view.rows[code])):
            found.setdefault(group, []).append(code)
    return list(found.values())


# 1. Rút nguồn


def withdrawn():
    """Bỏ mục khỏi phiếu đã đổi lịch, so với dựng lại phiếu từ đầu khi thiếu nguồn ấy."""
    data = notebook.read(EXAMPLES / "bach-dang-1288.json")
    for source in ("AN4", "F9", "TT5", "Y15"):
        gone = {source} if not source.startswith("Y") else {"Y15", "Y166", "Y209"}
        codes = {r["id"] for r in data["records"] + data["links"] if r.get("source") in gone}
        kept = timeline.build(data, codes)[1][0]
        again = timeline.build(RIVER["dossier"](gone))[1][0]
        spans = [{k: (w.low, w.high) for k, w in v.analysis.windows.items()} for v in (kept, again)]
        looser = [k for k in spans[0] if k in spans[1] and spans[0][k] != spans[1][k]]
        yield source, len(kept.rows), looser


# 2. Một nguồn lệch đồng hồ


def planted(view, base, unit):
    """Dịch cả nhóm rồi hỏi: có mâu thuẫn không, và những nhóm nào có thể là thủ phạm?"""
    sets = groups(view, base)
    for guilty in sets:
        for size in SHIFTS[unit]:
            for amount in (-size, size):
                rows = clocks.shifted(view, guilty, amount)
                result, _ = notebook.analyze(rows, view.links)
                if not result.conflicts:
                    yield None
                    continue
                broken = replace(view, rows=rows, analysis=result)
                named = {ref for c in result.conflicts for ref in c.refs}
                cycle = [g for g in sets if named & set(g)]
                suspects = [g for g in sets if clocks.drift(broken, g) is not None]
                yield len(cycle), guilty in cycle, len(suspects), guilty in suspects


def witnesses(count, seed, kind, link, keep=len(YEARS), slack=0):
    """Chia các năm cho vài nhân chứng giả định rồi cài một kiểu lỗi. Chỉ dữ liệu năm là thật.

    keep là số năm còn giữ, slack là số năm mỗi mốc ghi rộng ra hai phía.
    """
    rng = random.Random(seed)
    years = sorted(rng.sample(YEARS, keep))
    owner = [i % count for i in range(keep)]
    rng.shuffle(owner)  # nhân chứng nào cũng có mốc
    guilty = rng.randrange(count)
    mine = [i for i, who in enumerate(owner) if who == guilty]
    amount = rng.choice((-1, 1)) * rng.choice((1, 2, 5, 12, 60))
    hit = mine if kind == "cả nhân chứng" else rng.sample(mine, 1)
    bounds = {f"M{i}": (y + amount * (i in hit) - slack, y + amount * (i in hit) + slack) for i, y in enumerate(years)}
    links = [(f"L{i}", f"M{i}", f"M{i + 1}", b - a if link == "gap" else None) for i, (a, b) in enumerate(zip(years, years[1:]))]
    if not logic.solve(bounds, links).conflicts:
        return "không thấy"
    fits = {who: logic.solve(bounds, links, clocks={f"M{i}": "c" for i, w in enumerate(owner) if w == who}) for who in range(count)}
    blamed = [who for who, r in fits.items() if not r.conflicts]
    if not blamed:
        return "không đồng hồ nào gỡ được"
    if blamed != [guilty]:
        return "nhiều nghi phạm" if guilty in blamed else "chỉ sai người"
    low, high = fits[guilty].offsets["c"]
    return "đúng người, đúng mức" if low == high == -amount else "đúng người, mức còn rộng"


# 3. Cả chuỗi cùng lệch


def blind_shifts(reach=36525):
    """Số mức dịch cả chuỗi 1288 trong ±100 năm mà từng lớp mốc ngoài vẫn không phát hiện."""
    first = datetime(1288, 4, 9)  # mùng 1 tháng ba, lịch Gregorius kéo ngược

    def moon(days):
        day = first + timedelta(days=days)
        local = sky.new_moon(day) + timedelta(hours=7)
        return abs((datetime(local.year, local.month, local.day) - day).days) <= 1

    def season(days):
        """Cốc vũ (30°) nằm trong tháng, nới 3 ngày vì lịch xưa dùng tiết khí trung bình."""
        start, end = (sky.sun_longitude(first + timedelta(days=days + k)) for k in (-3, 32))
        return (30 - start) % 360 <= (end - start) % 360  # kinh độ quay vòng qua 0 ở Xuân phân

    left = [n for n in range(-reach, reach + 1) if n]
    yield "Chỉ quan hệ trước sau và khoảng cách", len(left), min(map(abs, left))
    left = [n for n in left if n % 60 == 0]
    yield "Thêm can chi ngày", len(left), min(map(abs, left))
    left = [n for n in left if moon(n)]
    yield "Thêm mùng 1 rơi vào sóc, lệch tối đa 1 ngày", len(left), min(map(abs, left))
    left = [n for n in left if season(n)]
    yield "Thêm Cốc vũ nằm trong tháng ba", len(left), min(map(abs, left), default=None)
    left = [n for n in left if can_chi((first + timedelta(days=n)).year) == can_chi(1288)]
    yield "Thêm can chi năm Mậu Tý", len(left), min(map(abs, left), default=None)


# 4. Nguồn chung gốc


def hidden_families():
    """Giấu ô family rồi xem gợi ý tìm lại được bao nhiêu cặp nguồn đã khai chung gốc."""
    for name, data, _, _ in cases():
        told = {(r["source"], r.get("family") or r["source"]) for r in data["records"] if r.get("source")}
        family = dict(told)
        truth = {frozenset(p) for p in combinations(family, 2) if family[p[0]] == family[p[1]]}
        bare = deepcopy(data)
        for row in bare["records"]:
            row.pop("family", None)
        view = timeline.build(bare)[1][0]
        found = {frozenset(p) for s in origins.suspects(view) for p in combinations({view.rows[k]["source"] for k in s.codes}, 2)}
        yield name, len(truth), len(found & truth), len(found - truth), len(family) * (len(family) - 1) // 2 - len(truth)


def copied():
    """Thêm một bài đăng lại của từng nguồn dưới tên mới. Đếm số nhóm Neo tưởng là độc lập."""
    ways = {"chép nguyên câu": lambda r: r["quote"],
            "kể lại và nêu tên nguồn": lambda r: f"Theo {r['source'].split('·')[0].strip()}, {r.get('title') or r['quote']}",
            "kể lại, không nêu nguồn": lambda r: r.get("title") or "Một câu kể khác"}
    for way, write in ways.items():
        total = Counter()
        for _, data, _, views in cases():
            before = {k: (w.low, w.high) for k, w in views[0].analysis.windows.items()}
            for group in groups(views[0], views[0]):
                more = deepcopy(data)
                for i, code in enumerate(group):
                    row = next(r for r in data["records"] if r["id"] == code)
                    clone = {k: v for k, v in row.items() if k not in ("family", "method", "context")}
                    more["records"].append(clone | {"id": f"ZZ{i}", "source": "Bài đăng lại", "quote": write(row), "title": "", "note": ""})
                view = timeline.build(more)[1][0]
                after = {k: (w.low, w.high) for k, w in view.analysis.windows.items() if k in before}
                total["lượt"] += 1
                total["tính thêm một nhóm"] += len(set(timeline.families(view)[k] for k in view.rows)) > len({timeline.families(views[0])[k] for k in views[0].rows})
                total["được nêu nghi vấn"] += any(any(c.startswith("ZZ") for c in s.codes) for s in origins.suspects(view))
                total["làm đổi khoảng giờ"] += before != after
        yield way, total


# 5. Mặt Trời làm mốc ngoài ở ca 1989


def dawn():
    """Phương Chính viết "此时已近黎明，约6时左右". Hỏi đồng hồ của ông còn lệch được bao nhiêu nếu lúc ấy chưa có Mặt Trời."""
    data = notebook.read(EXAMPLES / "thien-an-mon-1989.json")
    rise = sky.sunrise(datetime(1989, 6, 4), 39.9, 116.39, hours=9).strftime("%Y-%m-%d %H:%M")  # giờ mùa hè, UTC+9
    name = next(link["scenario"] for link in data["links"] if link.get("scenario", "").startswith("B"))
    known = {"locator": "examples/thu_nguon_va_dong_ho.py", "quote": "此时已近黎明，约6时左右", "verification": "Tính lại từ công thức"}
    for with_sun in (False, True):
        trial = deepcopy(data)
        if with_sun:
            trial["records"].append({"id": "S0", "title": "Mặt Trời mọc", "source": "Tính thiên văn", "low": rise, "high": rise, **known})
            trial["links"].append({"id": "HS", "from": "F2", "to": "S0", "kind": "not_after", "scenario": name, "basis": "F2 S0", **known})
        views = timeline.build(trial)[1]
        yield rise, with_sun, next(d for d in clocks.drifts(views, name) if "F1" in d.members)


def part_1():
    yield "1. RÚT NGUỒN Ở CA BẠCH ĐẰNG · bỏ mục trên phiếu so với dựng lại từ đầu"
    for source, kept, looser in withdrawn():
        yield f"  Bỏ {source} · còn {kept} mốc · khi dựng lại, {len(looser)} mốc có khoảng khác" + (f" ({', '.join(looser)})" if looser else "")


def part_2(rounds=200):
    yield "2. MỘT NHÓM NGUỒN LỆCH ĐỒNG HỒ · mọi phương án vốn đang khớp"
    for name, _, unit, views in cases():
        rows = [r for v in views if not v.analysis.conflicts for r in planted(v, views[0], unit)]
        seen = [r for r in rows if r]
        alone = [sum(r[i] == 1 and r[i + 1] for r in seen) for i in (0, 2)]
        yield (f"  {name} · {len(rows)} lượt · thấy mâu thuẫn {len(seen)} · nhóm lệch có trong danh sách nghi "
               f"{sum(r[3] for r in seen)}/{len(seen)} · chỉ ra đúng một nhóm {alone[1]}/{len(seen)} (chỉ dựa vào vòng mâu thuẫn {alone[0]}/{len(seen)})")
    yield f"  Năm của quyển 5 chia cho nhân chứng giả định, {rounds} lượt mỗi dòng"
    for kind in ("cả nhân chứng", "một mốc"):
        for link, keep, slack, label in (("gap", 68, 0, "đủ 68 năm, biết khoảng cách"), ("gap", 20, 1, "20 năm, biết khoảng cách, mốc ±1 năm"),
                                         ("order", 20, 1, "20 năm, chỉ biết trước sau, mốc ±1 năm")):
            for count in (2, 3, 5):
                tally = Counter(witnesses(count, seed, kind, link, keep, slack) for seed in range(rounds))
                yield f"  Lệch {kind} · {count} nhân chứng · {label} · " + " · ".join(f"{k} {v}" for k, v in tally.most_common())


def part_3():
    yield "3. CẢ CHUỖI 1288 CÙNG LỆCH · số mức dịch trong ±100 năm vẫn không bị phát hiện"
    for label, count, nearest in blind_shifts():
        yield f"  {label} · {count}" + (f" · gần nhất {nearest} ngày" if nearest else "")


def part_4():
    yield "4. NGUỒN CHUNG GỐC · giấu ô family"
    for name, truth, hit, wrong, other in hidden_families():
        yield f"  {name} · tìm lại {hit}/{truth} cặp · nêu nhầm {wrong}/{other} cặp"
    yield "  Thêm một bài đăng lại cho từng nhóm nguồn"
    for way, total in copied():
        yield f"  {way} · " + " · ".join(f"{k} {total[k]}" for k in ("lượt", "tính thêm một nhóm", "được nêu nghi vấn", "làm đổi khoảng giờ"))


def part_5():
    yield "5. MẶT TRỜI LÀM MỐC NGOÀI Ở CA 1989 · phương án B, gán hai giờ rời quảng trường làm một"
    for rise, with_sun, found in dawn():
        text = (f"đồng hồ của Phương Chính cộng từ {found.span[0]:+d} đến {found.span[1]:+d} phút thì khớp" if found.span
                else "không lượng lệch chung nào của Phương Chính làm khớp")
        yield (f"  Thêm điều kiện chưa có Mặt Trời ({rise[-5:]}, UTC+9)" if with_sun else "  Chỉ có các lời kể") + " · " + text


if __name__ == "__main__":
    for part in (part_1, part_2, part_3, part_4, part_5):
        print("\n".join(part()), end="\n\n")
