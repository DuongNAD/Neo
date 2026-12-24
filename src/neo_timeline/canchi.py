"""Can chi, chữ số Hán và niên hiệu: phần luật cứng, không có xác suất."""

CAN = "甲乙丙丁戊己庚辛壬癸"
CHI = "子丑寅卯辰巳午未申酉戌亥"
DIGITS = "元一二三四五六七八九十"

# Năm âm lịch đầu tiên của các niên hiệu trong Bản kỷ quyển 5.
# Mỗi niên hiệu liệt kê các cách viết gặp trong văn bản.
ERA_START = {
    "建中": 1225,  # Kiến Trung
    "天應政平": 1232,  # Thiên Ứng Chính Bình
    "元豐": 1251,  # Nguyên Phong
    "元豊": 1251,
    "紹隆": 1258,  # Thiệu Long
    "寶符": 1273,  # Bảo Phù
    "寳符": 1273,
    "紹寶": 1279,  # Thiệu Bảo
    "紹寳": 1279,
    "重興": 1285,  # Trùng Hưng
}


def can_chi(year: int) -> str:
    """1226 -> 丙戌."""
    return CAN[(year - 4) % 10] + CHI[(year - 4) % 12]


def is_valid_can_chi(text: str) -> bool:
    """Chỉ 60 trên 120 cặp can và chi có thật, ví dụ 甲丑 không tồn tại."""
    return CAN.index(text[0]) % 2 == CHI.index(text[1]) % 2


def parse_number(text: str) -> int:
    """元 -> 1, 十 -> 10, 二十一 -> 21. Chỉ cần đến 99 cho năm niên hiệu."""
    if text == "元":
        return 1
    tens, ten, ones = text.rpartition("十")
    value = (DIGITS.index(tens) if tens else 1) * 10 if ten else 0
    return value + (DIGITS.index(ones) if ones else 0)
