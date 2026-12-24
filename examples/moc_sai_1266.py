"""Tìm mốc sai bằng cách liệt kê hết mọi khả năng.

VHE ghi "Kiến Trung năm thứ 2" là 1266, trong khi Bính Tuất ứng với 1226.
Cách này chỉ hợp với vài sự kiện; bộ suy luận thật sẽ dùng MCMC.
"""

import sys
from itertools import combinations, product

CAN = "Giáp Ất Bính Đinh Mậu Kỷ Canh Tân Nhâm Quý".split()
CHI = "Tý Sửu Dần Mão Thìn Tỵ Ngọ Mùi Thân Dậu Tuất Hợi".split()
can_chi = lambda y: f"{CAN[(y - 4) % 10]} {CHI[(y - 4) % 12]}"

# (sự kiện, năm ghi trong nguồn, can chi nếu có), xếp theo thứ tự trước -> sau
ev = [("Nhà Trần thành lập", 1225, None), ("Kiến Trung năm thứ 2", 1266, "Bính Tuất"),
      ("Đổi niên hiệu Thiên Ứng Chính Bình", 1232, None), ("Trận Đông Bộ Đầu", 1257, None)]
YEARS, P_SAI = range(1200, 1301), 0.05

def infer(dung_can_chi):
    score = [dict() for _ in ev]; sai = [0.0] * len(ev); total = 0.0
    for k in range(3):  # giả sử tối đa 2 mốc sai cùng lúc
        for bad in combinations(range(len(ev)), k):
            w = (1 - P_SAI) ** (len(ev) - k) * (P_SAI / len(YEARS)) ** k
            for t in product(*[YEARS if i in bad else [e[1]] for i, e in enumerate(ev)]):
                if any(a > b for a, b in zip(t, t[1:])): continue
                if dung_can_chi and any(e[2] and can_chi(y) != e[2] for e, y in zip(ev, t)): continue
                total += w
                for i, y in enumerate(t):
                    score[i][y] = score[i].get(y, 0) + w
                    sai[i] += w * (i in bad)
    for i, e in enumerate(ev):
        top = sorted(score[i], key=score[i].get, reverse=True)
        need, acc = [], 0.0
        for y in top:
            need.append(y); acc += score[i][y] / total
            if acc >= 0.8: break
        print(f"  {e[0]}: ghi {e[1]}, suy ra {min(need)}-{max(need)}, P(mốc sai) = {sai[i]/total:.2f}")

sys.stdout.reconfigure(encoding="utf-8")
print("Chỉ dùng thứ tự:"); infer(False)
print("Thêm can chi:");    infer(True)
