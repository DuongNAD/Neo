# Dựng đoạn thiếu từ các lần trước

**Câu hỏi cần phân biệt** là “có thể đã xảy ra việc gì?” và “nếu việc đó có xảy ra thì vào lúc nào?”. Việc từng thấy một bước trong quy trình cũ chỉ đủ để đề xuất một giả thuyết cho lần hiện tại.

## Thử trên phiếu

Mở [so-khao-cuu.html](../examples/so-khao-cuu.html), chọn **Dựng đoạn còn thiếu**. [Hồ sơ mô phỏng](../examples/nhap-kho.json) ghi nhận tiếp nhận H03 lúc 10:00 và nhập kho lúc 11:30. Trong đoạn giữa, chưa có quan sát trực tiếp. Chuyển giữa ba nút để xem tác động của từng giả định.

| Cách xem H03 | Điều được đưa vào đoạn giữa | Mốc ước tính nếu giữ cùng tỷ lệ thời gian |
|---|---|---|
| Mốc gốc | Chưa biết | Để trống |
| Theo [H01](../examples/nhat-ky-H01.txt) | Có thể đã chụp ảnh, sau đó đóng hộp | 10:30 và 11:00 |
| Theo [H02](../examples/nhat-ky-H02.txt) | Có thể đã đối chiếu biên bản | 11:08 |

H01 kéo dài 60 phút. Bước chụp ảnh của H01 được ghi sau 20 phút, tức một phần ba khoảng này. Nếu giữ tỷ lệ đó trong 90 phút của H03, thời điểm ước tính là 10:30. Nếu chỉ giả định hai bước đều xảy ra theo đúng thứ tự ở các phút khác nhau, bước chụp ảnh có thể nằm trong **10:01–11:28**. Không có lý do để coi 10:30 là giờ thực tế. Ước tính của H02 làm tròn 67,5 phút lên 68 phút.

Bấm **Xem căn cứ** để đọc các dòng đã dùng. Muốn kiểm tra gợi ý chụp ảnh, tìm tệp gốc gắn đúng mã H03 và đối chiếu giờ thiết bị. Nếu tìm thấy, thêm một mốc mới cho H03, ghi cách kiểm tra và dựng lại. Một bước khác hẳn các mẫu cũ có thể khiến Neo ngừng đề xuất cả hai. Việc ngừng đề xuất chỉ nói rằng các mẫu đang có chưa phù hợp.

## Nhập nhật ký

Ở **Đề tài**, chọn **Nhập một hoặc nhiều nhật ký từ máy**. Thử chọn cùng lúc [H01](../examples/nhat-ky-H01.txt), [H02](../examples/nhat-ky-H02.txt) và [H03](../examples/nhat-ky-H03.txt). Phiếu nhập tay vẫn cho phép bỏ trống mọi câu hỏi. Riêng tệp nhật ký dùng ba cột phân cách bằng ký tự `|` để máy có thể đọc từng mốc.

```text
2026-09-12 10:00 | H03 | Tiếp nhận
2026-09-12 11:30 | H03 | Nhập kho
```

- Dùng UTF-8, không có hàng tiêu đề. Bỏ qua dòng trắng nhưng giữ số dòng gốc. Mỗi tệp có tên riêng. Tối đa 200 mốc mỗi phiếu. Trên giao diện, tổng tệp nhật ký được chọn tối đa 1 MB.
- Chọn một trong ba cách ghi thời gian cho toàn hồ sơ, chẳng hạn `-65`, `2026-09-12` hoặc `2026-09-12 10:00`. Chuẩn hóa về cùng lịch và múi giờ trước khi nhập. Chọn thời điểm sự kiện, lưu riêng thời điểm lập sổ nếu hai thời điểm khác nhau.
- Mỗi **mã lượt** chỉ một lần xảy ra cụ thể. Dùng **tên bước** giống hệt nhau khi cùng ý nghĩa. Nếu hai quy trình có tên đầu và cuối giống nhau nhưng không thể so sánh, tách thành hai hồ sơ. Chưa tự nhận dạng dị danh, người hay hiện vật.
- Neo chọn lượt có mốc muộn nhất khi chỉ có một lượt như vậy. Có thể đổi hoặc xóa mã lượt cần dựng trong **Đề tài**. Với phiếu cũ, thêm mã lượt và tên bước ở **Tư liệu** cho từng mốc muốn dùng.
- **Theo nhật ký** nghĩa là đã đọc được các cột từ tệp. Tên tệp, dòng, nội dung và thời điểm được lưu trong JSON. Khi sửa tên bước, tiêu đề, mã lượt hay mốc khác dòng đã lưu, Neo ngừng dùng mục ấy. Muốn đưa vào một cách đọc khác, tạo một mục riêng và nêu căn cứ. Chọn lại tệp gốc khi mở JSON để kiểm tra phiên bản. Nội dung nhật ký có thể nhạy cảm, hãy xem lại trước khi chia sẻ.

## Chạy ngoại tuyến

```bash
uv run neo timeline --nhat-ky examples/nhat-ky-H01.txt examples/nhat-ky-H02.txt examples/nhat-ky-H03.txt --luot H03
uv run neo timeline examples/nhap-kho.json --doi-chieu H01 examples/nhat-ky-H01.txt --doi-chieu H02 examples/nhat-ky-H02.txt --doi-chieu H03 examples/nhat-ky-H03.txt
uv run python examples/thu_giau_moc.py
uv run python -m pytest -q tests/chronicle/test_analogy.py
```

Lệnh đầu đọc trực tiếp ba tệp. Lệnh thứ hai kiểm tra một phiếu đã lưu. Tên sau `--doi-chieu` phải khớp trường `source` trên phiếu. Trong mẫu JSON là H01, H02, H03. Với phiếu nhập từ tệp, tên nguồn mặc định là tên tệp có phần mở rộng. Có thể lặp lại tùy chọn cho từng nguồn. Báo cáo ghi SHA-256 từng tệp đối chiếu. Một dòng bị sửa chỉ loại lượt có liên quan. Nếu dòng thuộc lượt cần dựng thì mọi gợi ý dựa vào lượt đó dừng lại.

## Khi nào Neo để trống

[Bộ so chuỗi](../src/neo_timeline/chronicle/analogy.py) chỉ dùng dữ liệu trong khung gốc. Nó xếp các mốc theo thời gian, giữ riêng mỗi lượt. Một mốc khai trong phương án thủ công hoặc do máy gợi ý không được dùng để tạo bằng chứng mới.

1. Cần ít nhất hai mốc đã ghi trong mỗi lượt. Bỏ qua lượt thiếu căn cứ, có mâu thuẫn, thiếu cận, thiếu tên bước hoặc có cửa sổ thời gian chồng lên nhau.
2. Lượt tham chiếu phải kết thúc trước khi lượt cần dựng bắt đầu. Nếu đường suy thời điểm của mẫu cũ đi qua mốc của lượt cần dựng, bỏ qua mẫu đó.
3. Hai đầu mút phải cùng tên tương ứng. Toàn bộ bước đã biết phải xuất hiện đúng thứ tự trong mẫu cũ. Ghép từ trái và phải phải cho cùng vị trí. Nếu có hai cách ghép, giữ nguyên khoảng trống.
4. Giữa hai mốc đã biết, mỗi bước thêm cần một đơn vị thời gian riêng, kể cả khi chọn hai cận gần nhất. Khoảng hiển thị cho từng bước phụ thuộc giả định về thứ tự. Không thể chọn tùy ý từng thời điểm trong các khoảng rồi bỏ qua thứ tự.
5. Chỉ chiếu theo tỷ lệ khi thời điểm của cả đoạn tham chiếu và hai mốc đích đã xác định. Nếu làm tròn khiến các bước trùng nhau, bỏ ước tính điểm. Mỗi phương án giữ nguyên trình tự của một lượt. Neo không cộng số lượt thành mức tin cậy.

## Thử che mốc có đáp án

[Dữ liệu](../examples/moc-phat-hanh.csv) gồm 18 ngày công bố từ các trang phát hành của Python Software Foundation. Mỗi dòng có URL để mở lại đúng nguồn. Chọn ba loại mốc Beta 1, RC 1 và bản chính thức để thử quy trình lặp có ngày đối chiếu. [Mã thử](../examples/thu_giau_moc.py) lần lượt giấu toàn bộ dòng RC 1 của phiên bản cần dựng, kể cả tên bước và URL. Mã đối chiếu chỉ có những phiên bản cũ hơn và hai mốc biên của phiên bản hiện tại. Đây là dựng lại sau sự kiện vì ngày kết thúc đã biết.

| Lượt | Số mẫu cũ | Ngày ước tính | Ngày công bố RC 1 | Lệch tuyệt đối | Lệch khi lấy giữa |
|---|---:|---|---|---:|---:|
| 3.10 | 1 | 04/08/2021 | [02/08/2021](https://www.python.org/downloads/release/python-3100rc1/) | 2 ngày | 14 ngày |
| 3.11 | 2 | 16/08/2022 | [08/08/2022](https://www.python.org/downloads/release/python-3110rc1/) | 8 ngày | 8 ngày |
| 3.12 | 3 | 09/08/2023 | [06/08/2023](https://www.python.org/downloads/release/python-3120rc1/) | 3 ngày | 10 ngày |
| 3.13 | 4 | 03/08/2024 | [01/08/2024](https://www.python.org/downloads/release/python-3130rc1/) | 2 ngày | 9 ngày |
| 3.14 | 5 | 02/08/2025 | [22/07/2025](https://www.python.org/downloads/release/python-3140rc1/) | 11 ngày | 0 ngày |

Để chấm một ngày đại diện, phép thử lấy trung vị thấp của các ngày ước tính cùng tên bước. Giao diện vẫn giữ riêng từng kết quả. Đường cơ sở dùng ngày giữa hai mốc, làm tròn xuống. Sai số tuyệt đối trung bình là **5,2 ngày** và **8,2 ngày**. Cách dùng mẫu cũ tốt hơn 3 lần, ngang 1 lần và kém hơn 1 lần. Ngày thật chỉ nằm giữa ước tính nhỏ nhất và lớn nhất trong 2/5 lần. Không nên dùng dải ước tính đó như khoảng tin cậy.

Tên bước trùng đáp án 5/5 lần vì các chuỗi được chọn đều có cùng cấu trúc. Thử nghiệm này chưa đo khả năng nhận ra một bước hiếm, phân biệt bước có thật với bước chỉ thường gặp, hay khả năng khôi phục lịch sử nói chung. Khi một quy trình đã đổi, mẫu cũ dễ gây sai. Cần kiểm tra tiếp trên dữ liệu độc lập có cả lượt thực sự bỏ qua một bước.

## Cơ sở phương pháp

- [W3C OWL-Time](https://www.w3.org/TR/owl-time/) phân biệt thời điểm, khoảng và quan hệ thứ tự. [PROV-O](https://www.w3.org/TR/prov-o/) mô tả hoạt động và nguồn gốc của dữ liệu. Neo dùng các khái niệm này để tách mốc khỏi bản ghi, chưa triển khai đầy đủ hai chuẩn.
- [Dechter, Meiri và Pearl, Temporal Constraint Networks](https://ftp.cs.ucla.edu/pub/stat_ser/r113-L-reprint.pdf) là cơ sở cho cách biểu diễn ràng buộc bằng khoảng. Quy tắc ghép lượt và phép ước tính theo tỷ lệ ở đây là giả thuyết thử nghiệm riêng của Neo.
