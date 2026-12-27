"""Kiểm tra ba nhóm tư liệu về Bạch Đằng. Không cần mạng hay khóa API."""

import argparse
import json
from collections import defaultdict
from datetime import date, timedelta
from itertools import pairwise

from neo_timeline.chronicle import axis, timeline
from neo_timeline.chronicle.lunations import Mark, calendars, day_name, fit

# Thứ tự tháng theo An Nam chí lược, q.4. Không dùng ngày của Toàn thư để chọn lịch.
MONTHS = ("10/1287", "11/1287", "12/1287", "1/1288", "2/1288", "3/1288")
AN = (Mark(0, 28, "乙酉"), Mark(1, 11, "戊戌"), Mark(1, 23, "庚戌"),
      Mark(2, 3, "己未"), Mark(2, 23, "己卯"), Mark(2, 28, "甲申"), Mark(2, 29, "乙酉"),
      Mark(3, 4, "己丑"), Mark(3, 11, "丙申"), Mark(5, 3, "丁亥"), Mark(5, 7, "辛卯"))
SK = tuple(Mark(m.month, m.day, {0: "己酉", 4: "乙卯", 7: "乙丑"}.get(i, m.name))
           for i, m in enumerate(AN))
FAN = Mark(5, None, "壬辰")
# Chỉ dùng sau khi thử lịch tương đối. Mùng 1 tháng Giêng theo bảng lịch Nguyên.
ANCHOR = date(1288, 2, 10)  # Gregorius kéo ngược, tương ứng 03/02 Julius
WEST = {"ISEAS", "INA", "BA"}
LINKS = {
    "TT5": "https://zh.wikisource.org/w/index.php?oldid=2060893",
    "AN4": "https://zh.wikisource.org/zh-hans/安南志略/卷四",
    "F9": "https://zh.wikisource.org/wiki/傅與礪詩文集_(四庫全書本)/文集卷09",
    "Y15": "https://zh.wikisource.org/wiki/元史/卷015",
    "Y166": "https://zh.wikisource.org/wiki/元史/卷166",
    "Y209": "https://zh.wikisource.org/wiki/元史/卷209",
    "ISEAS": "https://www.iseas.edu.sg/wp-content/uploads/pdfs/nscwps25.pdf#page=48",
    "INA": "https://nauticalarch.org/wp-content/uploads/2016/02/INA-Annual-2010-1.pdf#page=50",
    "BA": "https://www.cambridge.org/core/services/aop-cambridge-core/content/view/CD6E5A787696821ABFAFED6C47BC49A1/9781316440551c1_p15-48_CBO.pdf/brief_history_of_annan.pdf#page=13",
}
# Thứ tự nhập không phải quan hệ thời gian. Các nhãn sự việc do người đọc gán.
# Mỗi hàng gồm mã, nguồn, vị trí, trích đoạn ngắn hoặc số đo, nhãn, mô tả, ngày, nhóm, nơi.
OBS = [
    ("Y1", "Y209", "Chí Nguyên 24, đoạn hồi thuật", "去年十二月次屯山", "convoy",
     "Đoàn lương tới Đồn Sơn vào tháng Chạp, sau đó gặp thuyền đối phương", (2, None), "", ""),
    ("Y2", "Y209", "Chí Nguyên 25, tháng Giêng", "迓張文虎", "search",
     "Lệnh cho Ô Mã Nhi đi đón thuyền lương", (3, None), "", ""),
    ("A1", "AN4", "Tháng Giêng năm Mậu Tý", "四日己丑", "search",
     "Ô Mã Nhi ra đón tiếp tế bằng đường biển", AN[7], "", ""),
    ("A2", "AN4", "Tháng Giêng năm Mậu Tý", "十一日丙申", "dayu",
     "Giao tranh ở Đa Ngư, nước xuống thì tản", AN[8], "", ""),
    ("Y3", "Y15", "Chí Nguyên 25, tháng hai", "二月丁巳", "decision",
     "Mục chép trở về Vạn Kiếp và chấp thuận đề nghị rút", Mark(4, None, "丁巳"), "", ""),
    ("Y4", "Y15", "Chí Nguyên 25, tháng hai", "壬午", "order",
     "Lệnh cho Ô Mã Nhi và Phàn Tiếp dẫn thủy binh về trước", Mark(4, None, "壬午"), "", ""),
    ("A3", "AN4", "Tháng ba năm Mậu Tý", "三日丁亥", "escort",
     "Kỵ binh hộ tống gặp trở ngại đường thủy, phải đổi đường", AN[9], "", ""),
    ("A4", "AN4", "Tháng ba năm Mậu Tý", "七日辛卯", "truc",
     "Thủy quân tới Trúc Động, Lưu Khuê giao chiến", AN[10], "Đạo thủy quân Nguyên", "Trúc Động"),
    ("Y5", "Y15", "Chí Nguyên 25, tháng ba", "辛卯", "land",
     "Mục ghi Thoát Hoan đưa quân về", Mark(5, None, "辛卯"), "", ""),
    ("Y6", "Y15", "Chí Nguyên 25, tháng ba", "甲午", "inland",
     "Thoát Hoan tới ải Nội Bàng, gặp chặn đánh", Mark(5, None, "甲午"), "Đoàn Thoát Hoan", "Nội Bàng"),
    ("Y7", "Y15", "Chí Nguyên 25, tháng ba", "壬寅", "siming",
     "Mục tới Tư Minh, lệnh cho Áo Lỗ Xích dẫn quân về bắc", Mark(5, None, "壬寅"), "Đoàn Thoát Hoan", "Tư Minh"),
    ("B0", "Y166", "Truyện Phàn Tiếp", "邀遮白藤江", "battle",
     "Thủy quân bị đánh chặn tại Bạch Đằng, cần xác định ngày", None, "Đạo thủy quân Nguyên", "Bạch Đằng"),
    ("B1", "Y166", "Truyện Phàn Tiếp", "潮下", "tide",
     "Nước triều xuống trong trận", None, "", ""),
    ("B2", "Y166", "Truyện Phàn Tiếp", "楫舟膠", "stuck",
     "Thuyền của Phàn Tiếp mắc cạn", None, "", ""),
    ("B3", "Y166", "Truyện Phàn Tiếp", "鈎執", "fan",
     "Phàn Tiếp bị thương rồi bị bắt", None, "", ""),
    ("F1", "F9", "Hành trạng Phàn Tiếp", "三月壬辰至白藤江", "battle",
     "Đến Bạch Đằng và giao chiến vào ngày Nhâm Thìn", FAN, "", ""),
    ("F2", "F9", "Hành trạng Phàn Tiếp", "潮水遽落", "tide",
     "Mô tả triều xuống nhanh", None, "", ""),
    ("F3", "F9", "Hành trạng Phàn Tiếp", "舟不得進退", "stuck",
     "Thuyền bị kẹt, không tiến lui được", None, "", ""),
    ("T1", "TT5", "L700", "三月八日", "battle",
     "Quân Nguyên hội ở Bạch Đằng và bị đánh bại", Mark(5, 8, None), "", ""),
    ("T2", "TT5", "L700", "先是", "stakes",
     "Bố trí cọc trước đó, chưa rõ ngày", None, "", ""),
    ("T3", "TT5", "L700", "佯北", "feint",
     "Khiêu chiến rồi giả lui", Mark(5, 8, None), "", ""),
    ("T4", "TT5", "L700", "水落", "tide",
     "Nước rút trong trận", Mark(5, 8, None), "", ""),
    ("T5", "TT5", "L700", "船盡膠", "stuck",
     "Thuyền đối phương bị kẹt", Mark(5, 8, None), "", ""),
    ("T6", "TT5", "L700", "獲烏馬兒", "omar",
     "Bắt Ô Mã Nhi", Mark(5, 8, None), "Ô Mã Nhi", "Bạch Đằng"),
    ("T7", "TT5", "L700", "擒平章", "aolu",
     "Ghi bắt Áo Lỗ Xích, còn tranh luận", Mark(5, 8, None), "", ""),
    ("T8", "TT5", "L700", "及文虎至", "zhang",
     "Ghi Văn Hổ đến, chưa đủ căn cứ đồng nhất đoàn thuyền", Mark(5, 8, None), "", ""),
    ("T9", "TT5", "L700", "領眾遁", "land",
     "Thoát Hoan và A Thai rút, đoạn này không ghi riêng ngày khởi hành", None, "", ""),
    ("T10", "TT5", "L700", "駕回龍興", "return",
     "Hai vua trở về Long Hưng", None, "", ""),
    ("T11", "TT5", "L700", "十七日", "presentation",
     "Dâng tù binh tại Chiêu Lăng", Mark(5, 17, None), "Ô Mã Nhi", "Chiêu Lăng"),
    ("T12", "TT5", "L702", "二十七日", "capital",
     "Hai vua về kinh", Mark(5, 27, None), "", ""),
    ("W1", "ISEAS", "NSC Working Paper 25, tr. 46–47", "Omar Batur was captured", "omar",
     "Vũ Hồng Liên thuật lại việc bắt Ô Mã Nhi từ sử liệu", None, "", ""),
    ("W2", "INA", "INA Annual 2010, tr. 48, bảng 3", "09.DMN-06", "wood",
     "Đồng Má Ngựa, mẫu gỗ có khoảng hiệu chỉnh 1300–1420. Không dùng định ngày trận đánh.", None, "", ""),
    ("W3", "BA", "Baldanza, tr. 27, dẫn Rashid al-Din", "Toghan’s army", "ambush",
     "Sử Ba Tư kể quân Thoát Hoan bị phục kích. Đoạn dẫn không đủ nhận diện lần xuất quân.", None, "", ""),
]
# Những chi tiết cùng đoạn được thử trên giả định cùng ngày. Tách điều kiện khỏi bản ghi.
RELATIONS = [
    ("L1", "Y4", "B0", "not_after", "Lệnh rút có trước hoặc cùng ngày với trận khi rút"),
    ("L2", "A4", "B0", "not_after", "Theo thứ tự Trúc Động rồi Bạch Đằng trong AN4"),
    ("L3", "B0", "B1", "same", "Giả định con triều trong cùng ngày giao chiến"),
    ("L4", "B1", "B2", "same", "Thuyền kẹt trong lần nước xuống ấy"),
    ("L5", "B2", "B3", "same", "Thử việc bị bắt trong cùng ngày giao chiến"),
    ("L6", "F1", "F2", "same", "Cùng ngày theo đoạn hành trạng"),
    ("L7", "F1", "F3", "same", "Cùng ngày theo đoạn hành trạng"),
    ("L8", "T2", "T1", "not_after", "Cọc có trước khi giao chiến, có thể cùng ngày"),
    ("L9", "T1", "T10", "not_after", "Theo thứ tự ghi trong đoạn Toàn thư"),
    ("L10", "T10", "T11", "not_after", "Theo thứ tự ghi trong đoạn Toàn thư"),
    ("L11", "T11", "T12", "not_after", "Lễ dâng tù binh trước khi về kinh"),
    ("L12", "T1", "T11", "not_after", "Bị đánh bại trước lễ dâng tù binh"),
]
# Không nối ngang T4, T5 và F2, F3 để lấy ngày từ đáp án khi thử ẩn T1.
OPTIONS = (("Theo hành trạng", ("F1",)), ("Theo Toàn thư", ("T1",)),
           ("Kiểm tra đồng thời", ("T1", "F1")))


def recover(marks=AN):
    """Không đọc bất kỳ mục TT5 nào để suy ra số ngày từ can chi của F9."""
    fits = fit(len(MONTHS), marks)
    return fits, sorted({d for c in fits if (d := c.day(FAN)) is not None})


def variant_conflicts():
    bad = [tuple(i for i, m in enumerate(SK) if c.day(m) is None) for c in calendars(len(MONTHS))]
    size = min(map(len, bad))
    return sorted({seq for seq in bad if len(seq) == size})


def bounds(when, fits):
    if when is None:
        return {}
    if isinstance(when, tuple):
        month, _ = when
        dates = {c.starts[month] - c.starts[3] + d for c in fits for d in range(c.lengths[month])}
    else:
        dates = {n for c in fits if (n := c.offset(when, 3)) is not None}
    if not dates:
        raise ValueError(f"Không có ngày phù hợp cho {when}")
    if len(dates) != max(dates) - min(dates) + 1:
        raise ValueError("Cần tách thành phương án riêng vì khoảng ngày bị đứt")
    return {k: (ANCHOR + timedelta(days=n)).isoformat() for k, n in (("low", min(dates)), ("high", max(dates)))}


def dossier(omit=(), marks=AN):
    # Đừng giữ các ràng buộc lịch ngầm khi chính nguồn cung cấp chúng bị rút.
    omit = set(omit)
    marks = () if "AN4" in omit else tuple(marks)
    fits, _ = recover(marks)
    if not fits:
        raise ValueError("Cần duyệt lại các mốc dựng lịch")
    records = {}
    for code, source, loc, quote, stage, title, when, track, place in OBS:
        if source in omit or (source == "AN4" and when not in marks):
            continue
        if isinstance(when, Mark):
            original = f"Tháng {MONTHS[when.month]} · " + " ".join(str(x) for x in (when.day, when.name) if x)
        elif when is not None:
            original = f"Tháng {MONTHS[when[0]]}"
        else:
            original = "Không gán ngày từ trích đoạn"
        records[code] = {
            "id": code, "title": title, "source": source, "family": "Nguyên sử" if source.startswith("Y") else source,
            "locator": loc, "quote": quote, "method": LINKS[source], "stage": stage, "track": track, "place": place,
            "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. " + original + ".", **bounds(when, fits)}
    links = []
    for code, a, b, kind, note in RELATIONS:
        if a not in records or b not in records:
            continue
        ref = records[a]
        links.append({"id": code, "from": a, "to": b, "kind": kind, "source": ref["source"],
                      "locator": ref["locator"], "quote": ref["quote"], "verification": note})
    for index, (scenario, refs) in enumerate(OPTIONS):
        if "B0" not in records or not set(refs) <= records.keys():
            continue
        for ref in refs:
            links.append({"id": f"S{index}_{ref}", "from": "B0", "to": ref, "kind": "same",
                          "scenario": scenario, "basis": f"B0 {ref}"})
    result = {"version": 1, "unit": "day", "title": "Bạch Đằng 1288 · Dựng lại cuộc rút quân",
            "focus": "B0", "start": "1288-04-06", "end": "1288-05-05",
            "question": "Che Toàn thư, còn có thể dựng lại những sự việc nào?",
            "notes": "Ngày trên trục là lịch Gregorius kéo ngược. 16/04 tương ứng 09/04 Julius và 8 tháng ba. "
                     "Mỗi mốc ghi điều một nguồn thuật lại. Các liên kết cùng ngày là điều kiện đang thử. "
                     "Đối chiếu quốc tế W1, W2 không được dùng để tính ngày.",
            "records": list(records.values()), "links": links}
    if omit:
        result["notes"] = "Lần thử bỏ nguồn. Các ngày dùng lịch Gregorius kéo ngược."
    return result


def battle_dates(omit=(), *, fixed_cycle=False):
    """Chỉ dùng ngày của T1 và F1 còn lại cùng các mốc lịch chưa bị che.

    Ghép trên cùng một lịch ứng viên trước khi lấy tập ngày. Giao hai khoảng
    riêng lẻ có thể ghép ngày của hai lịch không tương thích.
    """
    dated = [when for code, source, _, _, _, _, when, _, _ in OBS
             if code in ("F1", "T1") and source not in omit]
    if not dated:
        return None
    marks = () if "AN4" in omit else AN
    admitted = set()
    for cal in fit(len(MONTHS), marks):
        if fixed_cycle and cal.name(3, 1) != day_name(ANCHOR):
            continue
        offsets = {cal.offset(mark, 3) for mark in dated}
        if len(offsets) == 1 and None not in offsets:
            offset = offsets.pop()
            admitted.add((ANCHOR + timedelta(days=offset), cal.day(dated[0])))
    return sorted(admitted)


def _spans(days):
    if days is None:
        return "[UNKNOWN] không còn mốc định ngày trận"
    if not days:
        return "[CONFLICT] không có lịch chung"
    # Chỉ dùng chênh lệch 7 ngày cho cửa sổ năm 1288 này.
    western = sorted({day - timedelta(days=7) for day, _ in days})
    lunar = sorted({n for _, n in days})
    labels = [d.strftime("%d/%m") for d in western]
    if len(western) > 3 and (western[-1] - western[0]).days == len(western) - 1:
        labels = [labels[0] + "–" + labels[-1]]
    return ", ".join(labels) + f" · {len(lunar)} khả năng ngày âm"


def sensitivity_report():
    lines = ["TÍNH LẠI TỪ MỐC GỐC · Julius 1288 · giữ mùng 1 tháng Giêng ở ngày 03/02",
             "Bỏ nguồn | Lịch tương đối | Thêm mốc Giáp Tý 27/01/2019"]
    for omit in [(), ("TT5",), ("F9",), ("AN4",), ("AN4", "TT5"), ("AN4", "F9"), ("TT5", "F9")]:
        free = _spans(battle_dates(omit))
        fixed = _spans(battle_dates(omit, fixed_cycle=True))
        lines.append(f"{' + '.join(omit) or 'Giữ đủ'} | {free} | {fixed}")
    lines.append("Phép kiểm ngày có điều kiện, không chứng minh toàn bộ diễn biến hay các nguồn độc lập.")
    return "\n".join(lines)


def held_out(marks=AN):
    # Chỉ đọc đáp án sau khi khóa kết quả. Các tổng thuật hiện đại có thể đã dùng chính TT5.
    masked = dossier({"TT5", *WEST}, marks)
    _, views, _ = timeline.build(masked)
    view = next(v for v in views if v.name == "Theo hành trạng")
    if view.analysis.conflicts:
        raise ValueError("Mâu thuẫn trong dữ kiện đối chiếu")
    predicted = {}
    for key, row in view.rows.items():
        predicted.setdefault(row["stage"], []).append((key, view.analysis.windows[key]))
    scores = []
    reference, _ = recover()
    for code, source, _, _, label, title, when, *_ in OBS:
        if source != "TT5":
            continue
        matches = predicted.get(label, [])
        state = "thiếu"
        if matches:
            state = "có sự việc"
            if when:
                n = axis.moment(bounds(when, reference)["low"], "day", code)
                if any(w.low == w.high == n for _, w in matches):
                    state = "cùng ngày"
                elif any((w.low is None or w.low <= n) and (w.high is None or w.high >= n) for _, w in matches):
                    state = "chưa chốt ngày"
                else:
                    state = "khác ngày"
        scores.append((code, state, title, [k for k, _ in matches]))
    return view, scores


def bridges(view):
    """Đề xuất chuyển nơi nếu hai ghi nhận được gán cùng đối tượng. Không tự thêm tuyến."""
    tracks = defaultdict(list)
    for k, r in view.rows.items():
        if r.get("track") and r.get("place"):
            tracks[r["track"]].append(k)
    windows = view.analysis.windows
    for track, keys in tracks.items():
        if any(k not in windows or windows[k].low is None or windows[k].high is None for k in keys):
            continue
        keys.sort(key=lambda k: windows[k].low)
        if any(windows[a].high >= windows[b].low for a, b in pairwise(keys)):
            continue
        for a, b in pairwise(keys):
            first, last = view.rows[a]["place"], view.rows[b]["place"]
            if first != last:
                yield track, a, b, first, last, windows[a].low, windows[b].high


def coverage(view, start, end):
    missing = list(axis.gaps(view.analysis.windows.values(), start, end))
    size = end - start + 1
    return size - sum(y - x + 1 for x, y in missing), size, missing


def report():
    fits, days = recover()
    lines = [f"Thử {60 * 2 ** len(MONTHS)} lịch · {len(fits)} lịch khớp · Nhâm Thìn tháng ba có số ngày {days}",
             f"Ẩn hai cặp tháng ba · số ngày âm {recover(AN[:-2])[1]}",
             f"Ngày Gregorius nếu vẫn giữ mốc đầu năm · {bounds(FAN, recover(AN[:-2])[0])['low']}",
             f"Thêm ngày 30 tháng Chạp · {len(fit(6, (*AN, Mark(2, 30, None))))} lịch",
             "Bản Tứ khố · nhóm nhỏ nhất cần duyệt " + " hoặc ".join(
                 ", ".join(f"{SK[i].day}/{MONTHS[SK[i].month]} {SK[i].name}" for i in group)
                 for group in variant_conflicts())]
    view, scores = held_out()
    lines.append("DỰNG KHI CHE TT5 VÀ CÁC NGHIÊN CỨU HIỆN ĐẠI · Gregorius kéo ngược")
    for k in timeline.ordered(view):
        w = view.analysis.windows[k]
        lines.append(f"{axis.interval(w.low, w.high, 'day')} · {k} · {view.rows[k]['title']}")
    lines.append("MỞ LẠI TT5 · so các nhãn đã gán thủ công")
    for code, state, title, matches in scores:
        lines.append(f"{code} · {state} · {title} · {', '.join(matches) or '—'}")
    header, views, _ = timeline.build(dossier())
    full = next(v for v in views if v.name == "Kiểm tra đồng thời")
    for label, trial in (("Che TT5 và tổng thuật", view), ("Mở lại toàn bộ", full)):
        n, size, gaps = coverage(trial, header["start"], header["end"])
        lines.append(f"{label} · {n}/{size} ngày có mốc xác định trong mô hình")
        lines.append("Chưa có mốc · " + ", ".join(axis.interval(a, b, "day") for a, b in gaps))
    lines.append("ĐOẠN NỐI GIẢ ĐỊNH · nếu đúng là cùng đối tượng, chưa biết đường đi")
    for track, a, b, first, last, low, high in bridges(full):
        lines.append(f"{track} · {first} → {last} · {axis.interval(low, high, 'day')} [{a}, {b}]")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    outputs = parser.add_mutually_exclusive_group()
    outputs.add_argument("--phieu", action="store_true", help="in JSON để mở từ phiếu Neo")
    outputs.add_argument("--kiem-nguon", action="store_true", help="rút cả dữ kiện lịch rồi tính lại ngày trận")
    args = parser.parse_args()
    if args.kiem_nguon:
        print(sensitivity_report())
    else:
        print(json.dumps(dossier(), indent=2, ensure_ascii=False) if args.phieu else report())
