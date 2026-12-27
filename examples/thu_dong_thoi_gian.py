"""Che giờ của một commit thật. Không sửa kho và không đọc nội dung tệp."""

import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

from neo_timeline.chronicle import axis, timeline

ROOT = Path(__file__).resolve().parents[1]


def trial():
    zone = timezone(timedelta(hours=7))
    names = ["Dựng khung dự án", "Bổ sung suy luận chuyến đi", "Hợp nhất thay đổi"]
    commits = []
    for revision in ("481021b", "57a6390", "4657ff7"):
        line = subprocess.check_output(
            ["git", "show", "-s", "--format=%H|%P|%cI", revision], cwd=ROOT, encoding="utf-8"
        ).strip()
        code, parents, stamp = line.split("|")
        commits.append((code, parents.split(), datetime.fromisoformat(stamp).astimezone(zone)))
    records, links = [], []
    for i, (code, parents, when) in enumerate(commits):
        visible = when.strftime("%Y-%m-%d" if i == 1 else "%Y-%m-%d %H:%M")
        records.append({
            "id": f"M{i+1}", "title": names[i], "source": "Git của Neo",
            "locator": code[:7], "quote": visible, "verification": "Đọc thời điểm commit, quy về UTC+7.",
            "low": visible + (" 00:00" if i == 1 else ""), "high": visible + (" 23:59" if i == 1 else ""),
        })
        if i:
            parent = commits[i - 1][0]
            if parent not in parents:
                raise ValueError("Lịch sử cục bộ thiếu liên kết cha cần kiểm.")
            links.append({
                "id": f"L{i}", "from": f"M{i}", "to": f"M{i+1}", "kind": "related",
                "source": "Git của Neo", "locator": code[:7], "quote": parent[:7],
                "verification": "Đã kiểm mã cha của commit.",
            })
            links.append({
                "id": f"G{i}", "from": f"M{i}", "to": f"M{i+1}", "kind": "not_after",
                "scenario": "Đồng hồ không chạy ngược", "basis": f"L{i}",
                "note": "Thử giả định giờ commit con không sớm hơn giờ commit cha.",
            })
    data = {"version": 1, "title": "Che giờ commit giữa", "unit": "minute", "records": records, "links": links}
    actual = commits[1][2].strftime("%Y-%m-%d %H:%M")
    return data, actual


if __name__ == "__main__":
    data, actual = trial()
    print(timeline.report(data))
    _, views, _ = timeline.build(data)
    answer = axis.moment(actual, "minute", "đáp án")
    for view in views:
        w = view.analysis.windows["M2"]
        print(view.name or "Chỉ giữ ngày", "·", w.high - w.low + 1, "phút ứng viên",
              "·", "chứa" if w.low <= answer <= w.high else "không chứa", actual)
