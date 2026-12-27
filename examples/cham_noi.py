"""Đối chiếu mã nơi xa nhất với bảng xếp hạng trong hồ sơ, không gọi AI. Hồ sơ cũ chỉ còn bốn nơi đầu nên có khi chưa xác định được."""

import argparse
import json
import math
from pathlib import Path

from neo_timeline import record

EPS = 1e-12


def ranking(settings: dict) -> tuple[dict[str, float], bool]:
    """Xác suất của từng nơi, và bảng có đủ mọi nơi không."""
    if "bang_day_du" not in settings:
        return settings["xac_suat"], False
    return {row["id"]: row["p"] for row in settings["bang_day_du"]}, True


def compare(saved: dict[str, float], truth: str, full: bool = False) -> tuple[bool, bool, bool | None, int]:
    """Trả về đúng đầu, trong ba, trong nhóm 80% và số nơi đã cộng đến khi dừng. `full` là bảng có đủ mọi nơi, nên phải cộng đủ 1."""
    if not saved or not truth.strip() or any(not math.isfinite(p) or not 0 <= p <= 1 for p in saved.values()):
        raise ValueError("thiếu mã nơi đúng hoặc bảng xác suất không hợp lệ")
    if sum(saved.values()) > 1 + EPS or ((full or len(saved) < 4) and sum(saved.values()) < 1 - EPS):
        raise ValueError("bảng xác suất thiếu dòng hoặc sai tổng")
    order = sorted(saved, key=saved.get, reverse=True)
    mass, count = 0.0, 0
    for key in order:
        mass += saved[key]
        count += 1
        if mass >= 0.8 - EPS:
            break
    inside = truth in order[:count]
    if not inside and mass < 0.8 - EPS:
        inside = None
    return truth == order[0], truth in order[:3], inside, count


def read(folder: Path) -> dict:
    keep = folder / record.FOLDER
    settings = json.loads((keep / "thiet_lap.json").read_text(encoding="utf-8"))
    text = (keep / "ket_qua.md").read_text(encoding="utf-8")
    if record._print(record._body(text)) != settings["bao_cao"]:
        raise ValueError(f"{folder.name} có báo cáo khác với hồ sơ")
    return settings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vu", action="append", nargs=2, metavar=("THƯ_MỤC", "MÃ_ĐÚNG"), required=True)
    args = parser.parse_args()
    rows, folders, versions = [], set(), set()
    for name, truth in args.vu:
        folder = Path(name).resolve()
        if folder in folders:
            parser.error(f"thư mục bị lặp {folder.name}")
        folders.add(folder)
        try:
            settings = read(folder)
            versions.add((settings["ma_nguon"], settings["model"], settings["nghi"]))
            table, full = ranking(settings)
            first, three, inside, size = compare(table, truth, full)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            parser.error(f"{folder.name} — {exc}")
        rows.append((first, three, inside))
        label = {True: "có", False: "không", None: "chưa xác định"}[inside]
        prefix = ">" if sum(table.values()) < 0.8 - EPS else ""
        print(f"{folder.name} | đầu {int(first)} | trong ba {int(three)} | nhóm 80% {label} | cỡ nhóm {prefix}{size}")
    n = len(rows)
    hits = sum(r[2] is True for r in rows)
    missing = sum(r[2] is None for r in rows)
    bound = f"{hits}–{hits + missing}" if missing else str(hits)
    print(
        f"Đúng đầu {sum(r[0] for r in rows)}/{n}, trong ba {sum(r[1] for r in rows)}/{n}, "
        f"trong nhóm 80% {bound}/{n}."
    )
    if len(versions) > 1:
        print("Có nhiều bản mã hoặc cấu hình AI. Chỉ dùng bảng này để mô tả.")


if __name__ == "__main__":
    main()
