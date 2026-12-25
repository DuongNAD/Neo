"""Tạo kho bằng chứng SQLite."""

import sqlite3
import sys
from importlib.resources import files
from pathlib import Path


def connect(path: str | Path) -> sqlite3.Connection:
    """Mở cơ sở dữ liệu và tạo các bảng nếu chưa có."""
    connection = sqlite3.connect(path)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(files(__package__).joinpath("schema.sql").read_text(encoding="utf-8"))
    return connection


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    target = Path("data/timeline.db")
    target.parent.mkdir(parents=True, exist_ok=True)
    connect(target).close()
    print(f"Đã tạo các bảng trong {target}")


if __name__ == "__main__":
    main()
