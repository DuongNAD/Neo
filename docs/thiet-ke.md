# Thiết kế hệ thống

LLM chỉ đọc và trích bằng chứng. Việc tính năm giao cho luật và mô hình xác suất, để mọi kết luận truy ngược được về câu gốc.

```mermaid
flowchart TD
    A[Toàn thư, quyển 5] --> X[Trích xuất bằng chứng]
    B[VHE] --> X
    C[Nguyên sử, quyển 209] --> X
    X --> D[(Kho bằng chứng SQLite)]
    D --> L1[1. Luật cứng]
    L1 --> L2[2. Mạng ràng buộc]
    L2 --> L3[3. Mô hình xác suất]
    L3 --> T[Dòng thời gian]
    L3 -- mâu thuẫn --> R[Người đọc duyệt]
    R --> D
```

## Đã có và chưa có

| Phần | Trạng thái | Mã nguồn |
|---|---|---|
| Tải văn bản, cố định phiên bản | Có | `src/neo_timeline/fetch.py` |
| Luật can chi, niên hiệu, chữ số Hán | Có | `src/neo_timeline/canchi.py` |
| Đọc và kiểm tra chéo tiêu đề năm | Có | `src/neo_timeline/years.py` |
| Cấu trúc kho bằng chứng | Có, chưa có dữ liệu | `src/neo_timeline/schema.sql` |
| Tách sự kiện, trích bằng chứng | Chưa | |
| Mạng ràng buộc, mô hình xác suất | Chưa, mới có ví dụ nhỏ | `examples/moc_sai_1266.py` |
| Trang xem timeline | Chưa | |

## Các loại bằng chứng

Cột "Loại" là giá trị của `evidence.kind` trong cơ sở dữ liệu. Số dòng tính theo phiên bản Wikisource 2060893.

| Loại | Ví dụ trong nguồn | Chuyển thành |
|---|---|---|
| `year` | "[ 1266]" (VHE, câu `dvsktt-s4136`) | Năm = 1266, có xác suất sai |
| `can_chi` | 丙戌, Bính Tuất (dòng 15) | 1166, 1226, 1286… (chu kỳ 60 năm) |
| `era` | 建中二年, Kiến Trung năm thứ 2 (dòng 15) | Năm đầu niên hiệu + 1 |
| `order` | 自元太宗崩後，関塞往往不通 (dòng 184) | Nguyên Thái Tông mất trước, quan ải tắc sau |
| `gap` | 明年正月，元世祖崩 (dòng 782) | Cách sự kiện đang kể 1 năm |
| `same_time` | 是年冬 (dòng 93) | Cùng năm với sự kiện đang kể |
| `season_month` | 秋八月十日 (dòng 25) | Thứ tự trong cùng một năm |

### Tuổi là bằng chứng khoảng cách

Sách ghi tuổi mụ: sinh ra đã tính là 1 tuổi. Vì vậy:

- **Từ tuổi thọ ra năm sinh:** năm sinh = năm mất − tuổi + 1. Trần Thái Tông mất năm 1277, thọ 60 tuổi, suy ra sinh năm 1218. Dòng 14 cũng ghi ông sinh năm 戊寅 (Mậu Dần), tức 1218.
- **Từ hai lần ghi tuổi:** phần cộng thêm tự triệt tiêu, nên lấy hiệu là đủ.

### Ví dụ: tuổi giúp phát hiện mốc sai

Khâm Thiên Đại vương Nhật Hiệu được phong năm 1226, sách ghi lúc đó mới 2 tuổi (dòng 21). Ông mất lúc 44 tuổi (dòng 442), trong năm có tiêu đề 壬辰十一年 (dòng 436).

- Theo tuổi: 1226 + (44 − 2) = **1268**.
- Theo can chi 壬辰: 1232 hoặc 1292, đều không khớp.
- Theo niên hiệu Thiệu Long năm thứ 11: **1268**.

Hai manh mối độc lập cùng cho năm 1268, nên can chi trong tiêu đề là chỗ sai. Đây là kiểu suy luận dự án muốn làm tự động.

## Ba tầng suy luận

1. **Luật cứng.** Kiểm tra năm có khớp can chi và niên hiệu không.
2. **Mạng ràng buộc.** Tính năm sớm nhất và muộn nhất của từng sự kiện, báo khi các ràng buộc mâu thuẫn. Dự kiến dùng Floyd–Warshall theo bài toán STP của Dechter, Meiri và Pearl.
3. **Mô hình xác suất.** Mỗi mốc có sẵn một khả năng sai, rồi được tính lại theo mọi bằng chứng khác. Kết quả là khoảng năm 80% và xác suất sai của từng mốc.

Khả năng sai ban đầu đang để 5% (`evidence.p_wrong`). Trong quyển 5, 5 trên 68 tiêu đề có can chi sai, tức khoảng 7%. Mẫu còn nhỏ nên con số này sẽ được chỉnh sau.

### Cách đọc tiêu đề năm

Mỗi tiêu đề cho ba manh mối: niên hiệu cộng năm thứ mấy, năm liền sau tiêu đề trước, và can chi. Năm được đề xuất khi ít nhất hai manh mối đồng ý; mọi chỗ lệch mang trạng thái `review`.

Không thể chỉ dựa vào can chi, vì một chữ sai sẽ kéo lệch mọi năm phía sau. Cách "lấy năm gần nhất khớp can chi" chỉ đúng 29 trên 68 tiêu đề của quyển 5, và năm cuối bị đẩy tới 1593.

## Kho bằng chứng

| Bảng | Nội dung |
|---|---|
| `sources` | Tên nguồn, địa chỉ, phiên bản, giấy phép |
| `events` | Mã sự kiện, năm âm lịch theo tiêu đề, số dòng, câu gốc |
| `evidence` | Loại, một hoặc hai sự kiện, giá trị, câu gốc, xác suất sai |

Cơ sở dữ liệu từ chối quan hệ `order`, `gap`, `same_time` nếu thiếu sự kiện thứ hai, và từ chối mọi bằng chứng không có câu gốc.

## Nguyên tắc

- Lưu năm âm lịch, chỉ đổi sang dương lịch khi hiển thị. Trận Đông Bộ Đầu diễn ra vào tháng Chạp năm Đinh Tỵ (1257) nhưng là tháng 1/1258 dương lịch.
- Không tự sửa nguồn. Chỗ mâu thuẫn được đưa cho người đọc duyệt.
- Hai nguồn chép lại nhau chỉ tính là một bằng chứng.
- LLM không được đoán năm. Kết quả có câu gốc không khớp nguyên văn sẽ bị loại.
