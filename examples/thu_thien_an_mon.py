"""Thử sai số của bốn giờ ước chừng, không thay đổi phiếu gốc."""

from pathlib import Path

from neo_timeline.chronicle import axis, notebook, timeline

FILE = Path(__file__).with_name("thien-an-mon-1989.json")
APPROXIMATE = {"F1", "C1", "F2", "L1"}


def trial(minutes):
    """Đặt lại biên đối xứng quanh giờ gốc. Giữ nguyên giờ thông báo và các cận ngày."""
    if type(minutes) is not int or not 0 <= minutes <= 60:
        raise ValueError("Biên thử cần là số nguyên từ 0 đến 60 phút")
    data = notebook.read(FILE)
    rows = {r["id"]: r for r in data["records"]}
    for code in APPROXIMATE:
        row = rows[code]
        lo, hi = (axis.moment(row[k], "minute", code) for k in ("low", "high"))
        if hi - lo != 30:
            raise ValueError(f"{code} đã thay đổi biên gốc ±15 phút")
        center = (lo + hi) // 2
        row.update(low=axis.show(center - minutes, "minute"), high=axis.show(center + minutes, "minute"))
    _, views, issues = timeline.build(data)
    if issues or views[0].analysis.conflicts:
        raise ValueError(f"Cần kiểm tra phiếu gốc {issues} {views[0].analysis.conflicts}")
    return {view.name.split(" · ")[0]: view for view in views[1:]}


if __name__ == "__main__":
    print("Biên thử cho F1, C1, F2, L1. C0 giữ nguyên giờ ghi trong báo cáo.")
    for radius in (0, 15, 30, 60):
        choices = trial(radius)
        print(f"\n±{radius} phút")
        for code, view in choices.items():
            if view.analysis.conflicts:
                refs = ", ".join(view.analysis.conflicts[0].refs)
                print(f"  {code} · mâu thuẫn ({refs})")
            else:
                w = view.analysis.windows["F1"]
                print(f"  {code} · còn lịch phù hợp · F1 {axis.interval(w.low, w.high, 'minute')}")
    print("\nKhớp thời gian chưa xác nhận cùng sự kiện. X là đối chứng cố ý ghép sai ngày.")
