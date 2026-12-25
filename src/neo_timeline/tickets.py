"""Từ số tiền vé suy ra đi mấy người và ở đâu.

Ví dụ trả 260 nghìn cho 2 xe máy, gửi xe 10 nghìn một chiếc: còn 240 nghìn tiền vé. Nơi bán
vé 60 nghìn thì ra đúng 4 người. Nơi bán 40 nghìn thì phải là 6 người, tức 3 người một xe:
vẫn có thể, nhưng khó hơn. Biết chắc số người thì chỉ còn một cách chia.
"""

import csv
import io
from dataclasses import dataclass
from importlib.resources import files

WEAK = 0.25  # nơi chỉ có nguồn yếu thì điểm được kéo về mức "chưa biết" này nặng bấy nhiêu
MATCH, CROWDED, UNKNOWN, MISMATCH = 0.9, 0.3, 0.2, 0.02  # giá có thể đã đổi, nên không khớp vẫn chưa phải là loại hẳn


@dataclass(frozen=True)
class Payment:
    quote: str
    total: int
    vehicles: int = 0
    parking: int = 0  # tiền gửi mỗi xe
    seats: int = 2  # số người thường đi trên mỗi xe; hơn một người nữa là chở quá
    people: int | None = None  # số người, nếu đã được kể

    def groups(self, prices: tuple[int, ...]) -> list[tuple[int, int]]:
        """Các cặp (số người, giá vé) cộng tiền gửi xe ra đúng tổng đã trả."""
        rest = self.total - self.vehicles * self.parking
        most = self.vehicles * (self.seats + 1) or 50
        counts = [self.people] if self.people else range(1, most + 1)
        return [(n, price) for price in sorted(set(prices)) if price > 0 for n in counts if n * price == rest]

    def crowded(self, people: int) -> bool:
        return self.vehicles > 0 and people > self.vehicles * self.seats


def read(raw: dict) -> Payment:
    payment = Payment(
        raw["cau"], raw["tong"], raw.get("xe", 0), raw.get("gui_xe", 0), raw.get("cho_moi_xe", 2), raw.get("nguoi")
    )
    if payment.parking and not payment.vehicles:
        raise ValueError("có tiền gửi xe thì phải ghi số xe")
    if payment.total <= payment.vehicles * payment.parking:
        raise ValueError("tổng tiền vé phải lớn hơn tiền gửi xe")
    return payment


def prices() -> dict[str, tuple[int, ...]]:
    """Giá vé người lớn đã tra được của từng nơi; một nơi có thể có nhiều điểm bán vé."""
    text = files(__package__).joinpath("tickets.csv").read_text(encoding="utf-8")
    return {r["id"]: tuple(map(int, r["adult_prices"].split())) for r in csv.DictReader(io.StringIO(text))}


def fit(payment: Payment, known: tuple[int, ...] | None, trust: dict[int, float] | None = None) -> float:
    """Mức hợp trung bình theo từng nguồn giá, nguồn đáng tin hơn thì nặng hơn (`trust` cho từng mức giá).

    Nguồn nào cũng có thể sai, nên không lấy giá khớp nhất: làm vậy thì nơi nào tra được nhiều giá
    hơn sẽ dễ khớp tình cờ hơn. Nơi có 1 trong 3 nguồn khớp chỉ được khoảng một phần ba điểm.
    """
    if known is None:
        return UNKNOWN

    def one(price: int) -> float:
        groups = payment.groups((price,))
        if not groups:
            return MISMATCH
        return CROWDED if all(payment.crowded(n) for n, _ in groups) else MATCH

    if trust is None:
        return sum(map(one, known)) / len(known)
    return (WEAK * UNKNOWN + sum(trust[p] * one(p) for p in known)) / (WEAK + sum(trust[p] for p in known))


def explain(payment: Payment, known: tuple[int, ...] | None, trust: dict[int, float] | None = None) -> str:
    if known is None:
        return "chưa tra được giá vé ở đây"
    if groups := payment.groups(known):
        parking = f" + {payment.vehicles} xe × {_dong(payment.parking)}" if payment.parking else ""
        agree = sum(bool(payment.groups((price,))) for price in known)
        among = f"; chỉ {agree}/{len(known)} nguồn giá khớp" if agree < len(known) else ""
        if trust and among:
            share = sum(trust[p] for p in known if payment.groups((p,))) / (sum(trust.values()) or 1)
            among = f"; có {len(known)} mức giá khác nhau, các mức khớp chiếm {share:.0%} độ tin"
        return " hoặc ".join(
            f"{n} người × {_dong(price)}{parking} = {_dong(payment.total)}"
            + (", nhưng phải chở quá số người thường lệ" if payment.crowded(n) else "")
            for n, price in groups
        ) + among
    listed = ", ".join("miễn phí" if price == 0 else _dong(price) for price in sorted(set(known)))
    who = f" với {payment.people} người" if payment.people else ""
    return f"giá vé tra được: {listed}; không ghép ra số tiền này{who}"


def _dong(amount: int) -> str:
    return f"{amount:,}đ".replace(",", ".")
