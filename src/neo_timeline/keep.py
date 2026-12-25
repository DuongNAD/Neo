"""Ghi và đọc các file lưu tạm. Bị ngắt giữa chừng thì file cũ còn nguyên, và một file hỏng không làm dừng cả lượt chạy."""

import json
import os
import tempfile
from pathlib import Path


def save(path: Path, data, **how) -> None:
    """Ghi ra file tạm rồi mới đổi tên, nên không bao giờ có file viết dở."""
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, name = tempfile.mkstemp(dir=path.parent, prefix=".dang_ghi_")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            json.dump(data, file, **({"ensure_ascii": False} | how))
        os.replace(name, path)
    except BaseException:
        Path(name).unlink(missing_ok=True)
        raise


def load(path: Path, default=None):
    """Dữ liệu đã lưu. File chưa có hoặc đã hỏng thì trả về `default`, để nơi gọi tính hay tải lại. File hỏng được cất riêng."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default
    except ValueError:  # JSON cụt, hoặc chữ mã hoá hỏng
        path.replace(path.with_name(path.name + ".hong"))
        return default
