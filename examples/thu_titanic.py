"""Đồng hồ Titanic chạy trước giờ New York bao nhiêu? Mỗi lời khai cho một khoảng, xem khoảng nào chung được."""

from itertools import combinations
from pathlib import Path

from neo_timeline.chronicle import axis, clocks, notebook, timeline

FILE = Path(__file__).with_name("titanic-1912.json")
SHIP = ("T1", "T2", "T3", "T4")  # các mốc đọc trên đồng hồ Titanic
# Các con số có sẵn, chỉ để so. Không con số nào nằm trong phiếu.
CLAIMS = {"Báo cáo Mỹ": 93, "Báo cáo Anh": 110, "Bride nhìn đồng hồ": 120, "Halpern": 122}


def load(extra=0, back=0, hit=None):
    """Nới thêm extra phút mỗi phía cho mọi mốc, trừ T3 và S1 là mốc tính được chứ không phải lời khai.

    back là số phút đồng hồ tàu đã bị vặn lùi sau va chạm. Giờ chìm được cộng trả lại số phút ấy.
    hit thay cận muộn của giờ va chạm, vì phiếu nới tới 23:48 để ôm cả con số 11:46 của Boxhall.
    """
    data = notebook.read(FILE)
    for row in data["records"]:
        code = row["id"]
        if code == "T1" and hit:
            row["high"] = hit
        if code not in ("T3", "S1"):
            low, high = (axis.moment(row[k], "minute", code) + (back if code == "T2" else 0) for k in ("low", "high"))
            row.update(low=axis.show(low - extra, "minute"), high=axis.show(high + extra, "minute"))
    _, views, issues = timeline.build(data)
    if issues:
        raise ValueError(issues)
    return {view.name.split(" · ")[0]: view for view in views}


def ahead(views, names=()):
    """Khoảng phút Titanic chạy trước New York khi tin cùng lúc các phương án names. None là không số nào khớp."""
    rows, links = dict(views[""].rows), dict(views[""].links)
    for name in names:
        rows |= views[name].rows
        links |= views[name].links
    span = clocks.drift(timeline.View("", rows, links, None), [k for k in SHIP if k in rows])
    return span and (-span[1], -span[0])


def together(views, skip=""):
    """Các nhóm phương án lớn nhất còn chung được một độ lệch."""
    names, found = [n for n in views if n and n not in skip], []
    for size in range(len(names), 0, -1):
        for group in combinations(names, size):
            if not any(set(group) <= set(big) for big, _ in found) and (span := ahead(views, group)):
                found.append((group, span))
    return found


def text(span):
    if span is None:
        return "không số nào khớp"
    low, high = (f"{n // 60}:{n % 60:02}" for n in span)
    return low if low == high else f"{low}–{high}"


def groups(views, skip=""):
    return " · ".join(f"{'+'.join(names)} {text(span)}" for names, span in together(views, skip))


if __name__ == "__main__":
    views = load()
    print("ĐỒNG HỒ TITANIC CHẠY TRƯỚC NEW YORK (giờ:phút)")
    spans = {name: ahead(views, [name] if name else []) for name in views}
    for name, view in views.items():
        print(f"  {view.name or 'Chỉ thứ tự trước sau':50}{text(spans[name])}")
    print("\nNHỮNG NHÓM LỚN NHẤT CÒN CHUNG ĐƯỢC MỘT SỐ")
    print(f"  Đủ năm phương án      {groups(views)}")
    print(f"  Bỏ phép tính Mặt Trời {groups(views, 'E')}")
    print("\nCÁC CON SỐ CÓ SẴN · x là phương án phải sai nếu con số ấy đúng")
    print(f"  {'':25}" + "".join(f"{n or 'gốc':>5}" for n in views))
    for who, minutes in CLAIMS.items():
        fits = ("được" if low <= minutes <= high else "x" for low, high in spans.values())
        print(f"  {f'{who} {text((minutes, minutes))}':25}" + "".join(f"{c:>5}" for c in fits))
    print("\nNỚI SAI SỐ MỌI LỜI KHAI")
    for extra in (0, 2, 4, 5, 10):
        print(f"  thêm ±{extra:<3}{groups(load(extra))}")
    print("\nNẾU VA CHẠM ĐÚNG 23:40 ±2, KHÔNG NHẬN 11:43–11:46")
    print(f"  {'':10}{groups(load(hit='1912-04-14 23:42'))}")
    print("\nNẾU ĐỒNG HỒ TÀU BỊ VẶN LÙI SAU VA CHẠM")
    for back in (5, 23, 47):
        print(f"  lùi {back:<3}{groups(load(back=back))}")
