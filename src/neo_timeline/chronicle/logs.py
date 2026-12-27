"""Đọc nhật ký UTF-8 có cấu trúc. Một dòng là một mốc do nguồn ghi nhận."""

import re

from . import axis


def fields(line):
    parts = [s.strip() for s in line.split("|")]
    if len(parts) != 3 or not all(parts):
        raise ValueError("cần đủ ba cột thời điểm | mã lượt | tên bước")
    stamp, track, stage = parts
    unit = "year" if re.fullmatch(r"-?[0-9]{1,7}", stamp) else "day" if len(stamp) == 10 else "minute"
    value = axis.moment(stamp, unit, "cột đầu")
    return unit, value, track, stage


def consistent(row, unit):
    """Chặn đổi mốc hay nhận diện sau nhập mà vẫn mang nhãn đối chiếu từ nhật ký."""
    try:
        kind, value, track, stage = fields(row.get("quote", ""))
    except ValueError:
        return False
    return (kind == unit and row.get("low") == row.get("high") == value
            and row.get("track") == track and row.get("stage") == row.get("title") == stage)


def read(paths, target=None):
    entries, sources = [], set()
    unit, latest, winners = None, None, set()
    for path in paths:
        name = path.name.strip()
        if not name or name in sources:
            raise ValueError(f"cần tên tệp riêng cho mỗi nhật ký, kiểm tra {name!r}")
        sources.add(name)
        count = len(entries)
        with path.open(encoding="utf-8-sig") as f:
            for i, raw in enumerate(f, 1):
                line = raw.strip()
                if not line:
                    continue
                try:
                    kind, t, track, stage = fields(line)
                except ValueError as e:
                    raise ValueError(f"{name} L{i} · {e}") from None
                if unit and kind != unit:
                    raise ValueError(f"{name} L{i} · cần dùng cùng đơn vị thời gian")
                if len(entries) >= 200:
                    raise ValueError("vượt giới hạn 200 mốc trên một phiếu")
                unit = kind
                if latest is None or t > latest:
                    latest, winners = t, {track}
                elif t == latest:
                    winners.add(track)
                stamp = line.split("|", 1)[0].strip()
                entries.append({
                    "id": f"M{len(entries)+1}", "format": "log", "track": track,
                    "title": stage, "stage": stage, "low": stamp, "high": stamp,
                    "source": name, "locator": f"L{i}", "quote": line,
                    "verification": "Đã đọc ba cột từ dòng gốc. Chưa xác minh sự việc.",
                })
        if len(entries) == count:
            raise ValueError(f"{name} không có mốc nào")
    if target is None and len(winners) == 1:
        target = next(iter(winners))
    return {"version": 1, "title": "Dựng lại từ nhật ký", "unit": unit, "target": target or "",
            "notes": "Các mốc phản ánh nội dung tệp. Cần kiểm tra nguồn và đồng hồ trước khi kết luận.",
            "records": entries, "links": []}
