"""Khôi phục lịch tương đối theo chuỗi tháng liên tiếp và can chi ghi trong nguồn.

Người nhập xác định thứ tự các tháng (kể cả tháng nhuận nếu có). Không mặc định
một triều đại dùng lịch của triều đại khác, không cần biết ngày dương lịch.
"""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import date
from itertools import accumulate, product

from .canchi import CAN, CHI

CYCLE = tuple(CAN[i % 10] + CHI[i % 12] for i in range(60))


def day_name(day: date) -> str:
    """Ngày dân dụng Gregorius kéo ngược. Giáp Tý 27/01/2019 theo Y. T. Liu.

    https://ytliu0.github.io/ChineseCalendar/sexagenary
    Đặt riêng mốc này để thử độ nhạy với giả định vòng can chi liên tục.
    """
    return CYCLE[(day - date(2019, 1, 27)).days % len(CYCLE)]


@dataclass(frozen=True)
class Mark:
    """Chỉ số tháng từ 0 trong chuỗi. Số ngày và can chi có thể khuyết một bên."""

    month: int
    day: int | None
    name: str | None

    def __post_init__(self):
        if type(self.month) is not int or self.month < 0:
            raise ValueError("chỉ số tháng phải là số nguyên không âm")
        if self.day is not None and (type(self.day) is not int or not 1 <= self.day <= 30):
            raise ValueError("ngày phải thuộc 1–30")
        if self.name is not None and self.name not in CYCLE:
            raise ValueError("can chi ngày không hợp lệ")
        if self.name is None and self.day is None:
            raise ValueError("cần ngày hoặc can chi")


@dataclass(frozen=True)
class Calendar:
    lengths: tuple[int, ...]
    starts: tuple[int, ...]
    phase: int

    def day(self, mark: Mark) -> int | None:
        """Trả số ngày nếu dữ kiện khả dĩ. Một tháng ngắn hơn một vòng can chi."""
        start = self.starts[mark.month]
        length = self.lengths[mark.month]
        if mark.name is None:
            return mark.day if mark.day <= length else None
        day = (CYCLE.index(mark.name) - self.phase - start) % 60 + 1
        if day > length or mark.day is not None and mark.day != day:
            return None
        return day

    def name(self, month: int, day: int) -> str | None:
        if not 1 <= day <= self.lengths[month]:
            return None
        return CYCLE[(self.phase + self.starts[month] + day - 1) % 60]

    def offset(self, mark: Mark, anchor: int) -> int | None:
        """Số ngày so với mùng 1 tháng neo, có thể âm."""
        day = self.day(mark)
        return None if day is None else self.starts[mark.month] + day - 1 - self.starts[anchor]


def calendars(count: int) -> Iterator[Calendar]:
    """Liệt kê lịch ứng viên theo từng cửa sổ ngắn, không gán xác suất."""
    if type(count) is not int or not 1 <= count <= 13:
        raise ValueError("cần một chuỗi từ 1 đến 13 tháng")
    for lengths in product((29, 30), repeat=count):
        starts = tuple(accumulate(lengths[:-1], initial=0))
        for phase in range(60):
            yield Calendar(lengths, starts, phase)


def fit(count: int, marks: Iterable[Mark]) -> list[Calendar]:
    """Chỉ giữ lịch khớp đồng thời tất cả các mốc, kể cả các mốc trùng ngày."""
    marks = tuple(marks)
    if any(m.month >= count for m in marks):
        raise ValueError("mốc ngoài chuỗi tháng")
    return [cal for cal in calendars(count) if all(cal.day(m) is not None for m in marks)]
