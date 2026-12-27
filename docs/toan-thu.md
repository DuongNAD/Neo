# Bộ thử Toàn thư

*Đại Việt sử ký toàn thư*, Bản kỷ quyển 5 (1226–1293), là bộ sử liệu đầu tiên dùng để phát triển [nhánh khảo cứu của Neo](khao-cuu.md). Câu hỏi chính là mốc nào có thể suy ra từ các quan hệ còn lại, chi tiết nào bất nhất và phải tìm thêm nguồn nào để phân xử. Các năm quy đổi trong dự án là chuẩn đối chiếu nội bộ.

```
uv run neo chronicle fetch    # tải quyển 5 từ Wikisource
uv run neo chronicle years    # xuất data/years.csv và in các chỗ cần duyệt
uv run neo chronicle db       # tạo kho bằng chứng SQLite trống
uv run python examples/moc_sai_1266.py
uv run neo chronicle check examples/nhat-hieu.json --source TT5 --text data/quyen5.wikitext
uv run python examples/kiem_nien_dai.py
```

## Vì sao hợp làm bài thử

Việc cần làm giống hệt với chuyến đi hôm qua: vài mẩu bằng chứng, một số có thể sai, cần suy ra điều không ghi rõ. Khác ở chỗ khả năng là một năm chứ không phải một nơi, và đáp án đã biết trước.

| Loại bằng chứng | Ví dụ trong nguồn | Chuyển thành |
|---|---|---|
| `can_chi` | 丙戌, Bính Tuất (dòng 15) | 1166, 1226, 1286… (chu kỳ 60 năm) |
| `era` | 建中二年, Kiến Trung năm thứ 2 (dòng 15) | Năm đầu niên hiệu + 1 |
| `order` | 自元太宗崩後，関塞往往不通 (dòng 184) | Nguyên Thái Tông mất trước, quan ải tắc sau |
| `gap` | 明年正月，元世祖崩 (dòng 782) | Cách sự kiện đang kể 1 năm |
| `same_time` | 是年冬 (dòng 93) | Cùng năm với sự kiện đang kể |
| `season_month` | 秋八月十日 (dòng 25) | Thứ tự trong cùng một năm |

Tuổi cũng là bằng chứng khoảng cách. Sách ghi tuổi mụ, nên năm sinh = năm mất − tuổi + 1.

### Ví dụ: tuổi giúp phát hiện mốc sai

Khâm Thiên Đại vương Nhật Hiệu được phong năm 1226, sách ghi lúc đó mới 2 tuổi (dòng 21). Ông mất lúc 44 tuổi (dòng 442), trong năm có tiêu đề 壬辰十一年 (dòng 436).

- Theo tuổi: 1226 + (44 − 2) = **1268**.
- Theo niên hiệu Thiệu Long năm thứ 11: **1268**.
- Theo can chi 壬辰: 1232 hoặc 1292, đều không khớp.

Hai cách tính cùng dẫn đến năm 1268 nhưng cùng dựa vào một truyền bản. [Phiếu Nhật Hiệu](../examples/nhat-hieu.json) đánh dấu can chi cần duyệt và giữ nguyên chữ 壬辰. Theo ghi chép đối chiếu ảnh trước đây của dự án, bản khắc ở tờ 31b ghi 戊辰. Lượt kiểm tự động này chỉ đọc bản gõ, chưa đọc lại ảnh bản khắc.

## Đã có

- Đọc đủ 68 tiêu đề năm. Năm được đề xuất khi ít nhất hai trong ba manh mối (niên hiệu, thứ tự, can chi) đồng ý.
- Tách mỗi năm thành từng mẩu sự kiện, giữ câu gốc, đánh dấu đoạn kể ngược và đoạn nói về năm sau.
- Cấu trúc kho bằng chứng: từ chối bằng chứng không có câu gốc.

Chỉ dựa vào can chi thì không đủ, vì một chữ sai kéo lệch mọi năm phía sau. Lấy năm kế tiếp khớp can chi, tính từ tiêu đề liền trước, chỉ đúng 29 trên 68 tiêu đề.

## Lỗi đã tìm thấy

Bảy chỗ dưới đây là khác biệt mà dự án đã ghi lại khi so bản điện tử với ảnh bản khắc ở kho của [Hội Bảo tồn Di sản chữ Nôm](https://www.nomfoundation.org/). Liên kết dẫn tới trang chủ, cần tìm theo số tờ. Muốn xác định bản nào có sai sót, cần lưu ảnh đối chiếu, định danh bản in và cách đọc từng chữ.

| Năm | Bản Wikisource | Bản khắc in | Tờ |
|---|---|---|---|
| 1236 | 端平元年 | 端平三年 | 9a |
| 1252 | 淳祐十三年 | 淳祐十二年 | 18b |
| 1255 | 丁卯 Đinh Mão | 乙卯 Ất Mão | 20a |
| 1265 | 乙酉 Ất Dậu | 乙丑 Ất Sửu | 29b |
| 1268 | 壬辰 Nhâm Thìn | 戊辰 Mậu Thìn | 31b |
| 1288 | 壬子 Nhâm Tý | 戊子 Mậu Tý | 54a |
| 1292 | 壬寅 Nhâm Dần | 壬辰 Nhâm Thìn | 60b |

Năm 1255, bản khắc còn ghi 春二月, trong khi Wikisource ghi 春三月. Bản gõ trên trang của Hội Bảo tồn Di sản chữ Nôm có cùng các lỗi này, nên nhiều khả năng Wikisource chép từ đó. Mới đối chiếu các tiêu đề trên, phần còn lại của văn bản có thể vẫn còn lỗi. Năm tiêu đề sai can chi đã được xem lại trên ảnh cắt; hai chú thích 1236 và 1252 mới qua một lượt đọc.

VHE cũng có một lỗi: câu `dvsktt-s4136` ghi "Bính Tuất, Kiến Trung năm thứ 2 [ 1266]", trong khi cả hai đều là 1226.

[Kiểm định trên bản đang lưu](kiem-dinh.md#phần-sử-liệu) cho 439 mẩu sự kiện, trong đó 31 mẩu chưa gán năm. Năm tiêu đề cần duyệt tự động là nhóm sai can chi. Hai lỗi chú thích còn lại đến từ đối chiếu thủ công.

## Thử trên tiêu đề ngày 26/12/2026

[Chương trình](../examples/kiem_nien_dai.py) đọc 68 tiêu đề và lập năm đối chiếu bằng niên hiệu. Mỗi lượt giấu 14 năm, thay mã ngẫu nhiên, xáo thứ tự dữ liệu và chỉ truyền cho bộ giải các mốc còn lại cùng quan hệ được phép dùng. Không truyền nguyên văn, can chi, số dòng hoặc năm đã giấu. Hai mươi lượt cùng một quyển tạo 280 lượt đối chiếu cho mỗi cách thử.

| Điều kiện | Đúng năm | Sai năm | Chưa đủ thông tin | Dừng do mâu thuẫn |
|---|---:|---:|---:|---:|
| Bỏ hết quan hệ thời gian | 0 | 0 | 280 | 0 |
| Chỉ biết quan hệ năm trước và năm sau | 265 | 0 | 15 | 0 |
| Cho biết mỗi cặp kế tiếp cách đúng một năm | 280 | 0 | 0 | 0 |
| Cách một năm, cộng 1 vào ba mốc còn hiện | 0 | 0 | 0 | 280 |
| Cách một năm, cộng 1 vào mọi mốc còn hiện | 0 | 280 | 0 | 0 |

**Vì sao có thể sai hết mà không báo mâu thuẫn?** Khi mọi mốc cùng dịch một năm, hiệu giữa hai năm giữ nguyên. Khi ba mốc riêng lẻ bị sửa, bộ giải thấy xung đột ở 20/20 lượt, nhưng không tự xác định ba mốc nào sai. Những năm bị che ở rìa có thể thiếu cận nếu chỉ dùng thứ tự. Tính được 280/280 khi đã giả định liên tiếp chỉ chứng tỏ phép tính khôi phục đúng dãy đã biết.

So riêng với can chi cho 5/68 chỗ lệch ban đầu, 68/68 khi dịch một năm và lại 5/68 khi dịch 60 năm. Vì vậy cần thêm mốc tuyệt đối có nguồn gốc khác. Xem [bảng chạy và mã băm bản văn](thu-nien-dai.txt).

## Ba bài thử

Ba bài dưới đây yêu cầu dùng nội dung sự kiện. Kết quả kiểm tra các tiêu đề ở trên chưa đủ để đánh dấu hoàn thành.

| Bài thử | Giấu gì | Bằng chứng còn lại |
|---|---|---|
| 1. Dễ | 20% tiêu đề năm | Thứ tự câu, mùa, tháng, các mốc khác |
| 2. Khó | 20% tiêu đề năm và toàn bộ thứ tự câu | Chỉ quan hệ nêu trong nội dung |
| 3. Có lỗi | Như bài 2, thêm 5% mốc bị sửa sai | Như bài 2 |

Khi giấu một tiêu đề phải giấu luôn can chi, niên hiệu, chú thích niên hiệu Tống và Nguyên, cùng số dòng, số tờ và mã sự kiện chứa số dòng. Dùng mã ngẫu nhiên và cất bảng ánh xạ riêng. Mỗi bài chạy 20 lần với phần giấu khác nhau.

## Chưa làm

- [ ] Trích bằng chứng thứ tự, khoảng cách, tuổi từ các mẩu sự kiện
- [ ] Người gán tay khoảng 100 quan hệ làm đáp án. Không dùng LLM gán hộ, vì bộ này dùng để chấm LLM
- [ ] Nối với lõi suy luận và chạy ba bài thử

## Dự án liên quan

Chưa tìm thấy dự án nào tự động suy ra năm trên *Toàn thư* kèm độ chắc chắn. Nhưng kiểm tra niên đại trong sách này đã có người làm, như [Okazaki](https://cir.nii.ac.jp/crid/1050282812642968704?lang=en) bằng nhật thực, nguyệt thực và [Lê Thành Lân](https://mactoc.com/xay-dung-cac-nien-bieu-lich-su-cua-viet-nam-le-thanh-lan-vien-cong-nghe-thong-tin-vien-khoa-hoc-va-cong-nghe-viet-nam-571/) bằng tay cho thời Mạc.

- Gần nhất về cách làm: [AI Historian, 2026](https://arxiv.org/html/2608.29133) và [ChronoLog nối với OxCal, 2022](https://www.cambridge.org/core/product/4A082D5DDD43B395D476D4DE3C3613B6/core-reader).
- Nền tảng: [mạng ràng buộc thời gian của Dechter, Meiri và Pearl, 1991](https://ftp.cs.ucla.edu/pub/stat_ser/r113-L-reprint.pdf).

Lịch Đại Việt giai đoạn này có thể lệch lịch Trung Quốc, nên bài thử chỉ xét tới năm, chưa xét ngày.
