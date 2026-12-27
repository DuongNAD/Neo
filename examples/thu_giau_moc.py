"""Thử che mốc giữa trên chuỗi ngày công bố lưu từ python.org. Chạy ngoại tuyến."""

import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean, median_low

from neo_timeline.chronicle import analogy, axis, timeline

DATA = Path(__file__).with_name("moc-phat-hanh.csv")


def split_cases(path=DATA):
    series = defaultdict(list)
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            series[row["track"]].append(row)
    prior = []
    for track, events in series.items():
        first, hidden, last = events
        records = []
        # Đặt lại mã liên tiếp, không để tên bước, ngày hoặc URL đáp án trong đầu vào.
        for i, r in enumerate([*prior, first, last], 1):
            records.append({
                "id": f"M{i}", "track": r["track"], "stage": r["stage"],
                "title": f"{r['track']} · {r['stage']}", "low": r["date"], "high": r["date"],
                "source": r["source"], "locator": "Release date", "quote": r["date"],
                "verification": "Đã so ngày công bố và chuẩn hóa thành YYYY-MM-DD.",
            })
        if prior:
            yield {"version": 1, "target": track, "unit": "day", "records": records}, hidden
        prior.extend(events)


def evaluate(path=DATA):
    for data, hidden in split_cases(path):
        _, views, _ = timeline.build(data)
        proposals, _ = analogy.propose(data, views[0])
        # Đóng băng dự đoán trước khi mở đáp án.
        predictions = [p.steps[0] for p in proposals if len(p.steps) == 1]
        stages = {s.stage for s in predictions}
        times = [s.estimate for s in predictions if s.estimate is not None]
        prediction = median_low(times) if times and len(stages) == 1 else None
        a, b = [axis.moment(r["low"], "day", "mốc") for r in data["records"][-2:]]
        midpoint = (a + b) // 2
        actual = axis.moment(hidden["date"], "day", "đáp án")
        yield {
            "track": data["target"], "stages": stages, "right": stages == {hidden["stage"]},
            "prediction": axis.show(prediction, "day"), "actual": hidden["date"],
            "error": abs(actual - prediction) if prediction is not None else None,
            "midpoint": abs(actual - midpoint), "count": len(times),
            "covered": bool(times) and min(times) <= actual <= max(times),
        }


def main():
    results = list(evaluate())
    print("Lượt | Mẫu trước | Ước tính | Ngày thật | Sai số | Sai số lấy giữa | Trong dải mẫu")
    for row in results:
        print(" | ".join(str(row[k]) for k in ("track", "count", "prediction", "actual", "error", "midpoint", "covered")))
    paired = [r for r in results if r["error"] is not None]
    print("Đúng tên bước", sum(r["right"] for r in results), "/", len(results), "· Có dự đoán ngày", len(paired))
    if paired:
        for key in ("error", "midpoint"):
            print(key, "· sai số tuyệt đối trung bình", round(mean(r[key] for r in paired), 2), "ngày")


if __name__ == "__main__":
    main()
