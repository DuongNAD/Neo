# Lộ trình

Kế hoạch gốc kéo dài 10 tuần, mỗi tuần 8–10 giờ. Chưa qua cổng thì chưa sang giai đoạn sau. Điều kiện của từng cổng nằm trong [Cách chấm điểm](cham-diem.md).

## Giai đoạn 1: Dữ liệu mốc (tuần 1–2)

- [x] Tách quyển 5 thành từng năm theo tiêu đề
- [x] Kiểm tra chéo can chi, niên hiệu và thứ tự; ghi mọi chỗ lệch
- [x] Thiết kế bảng `events`, `evidence`, `sources`
- [ ] Kiểm tay 20 tiêu đề
- [ ] Đối chiếu 5 tiêu đề sai can chi với bản khắc in
- [ ] Tách sự kiện trong mỗi năm, gán mã, giữ câu gốc
- [ ] Ghép với 284 sự kiện VHE cùng giai đoạn
- [ ] Tìm xem đã có dự án nào làm việc này trên *Toàn thư* chưa
- [x] Tìm toàn văn *Nguyên sử* quyển 209, vì giai đoạn 4 phụ thuộc vào nó

**Sản phẩm:** `years.csv`, `timeline.db` và danh sách lỗi tìm được. **Cổng 1.**

## Giai đoạn 2: Bộ suy luận (tuần 3–5)

- [ ] Chốt cách so sánh cho bài thử 2 và 3
- [ ] Gán tay khoảng 100 quan hệ thứ tự và khoảng cách, ưu tiên tuổi nhân vật
- [ ] Viết mạng ràng buộc và các cách nội suy
- [ ] Viết MCMC trên dữ liệu giả lập trước, vì ở đó biết chắc đáp án
- [ ] Chạy ít nhất 4 chuỗi từ điểm đầu khác nhau, so kết quả
- [ ] Chạy bài thử 1, 2, 3 và viết một trang kết quả

**Sản phẩm:** bộ suy luận và bảng điểm. **Cổng 2: quyết định làm tiếp hay dừng.**

## Giai đoạn 3: Trích bằng chứng bằng LLM (tuần 6–7)

- [ ] Viết mẫu JSON: loại bằng chứng, hai sự kiện, giá trị, câu gốc
- [ ] Loại mọi kết quả có câu gốc không khớp nguyên văn
- [ ] Kiểm tay 100 bằng chứng, chia theo loại
- [ ] So điểm khi dùng bằng chứng gán tay và bằng chứng của LLM
- [ ] Chạy lại với tên nhân vật đã thay, để biết LLM có nhớ sẵn không

**Sản phẩm:** script trích xuất và bảng độ chính xác theo từng loại. **Cổng 3.**

## Giai đoạn 4: Nguồn thứ hai (tuần 8–9)

- [ ] Lấy phần An Nam trong *Nguyên sử* quyển 209, đổi niên hiệu nhà Nguyên sang năm
- [ ] Ghép các sự kiện chung, như ba lần quân Mông – Nguyên đánh Đại Việt
- [ ] Liệt kê chỗ hai sách ghi khác nhau và xem mô hình nghiêng về bên nào
- [ ] Đọc tay từng chỗ khác nhau, ghi nhận xét

**Sản phẩm:** bảng các điểm bất đồng giữa hai nguồn.

## Giai đoạn 5: Công bố (tuần 10)

- [ ] Trang xem timeline: thanh năm, độ chắc chắn, bấm vào để xem câu gốc
- [ ] Báo cáo 4–6 trang, gồm cả phần không làm được
- [ ] Một lệnh chạy lại toàn bộ kết quả
- [ ] Nhờ một người học sử đọc và phản biện

## Rủi ro

| Rủi ro | Cách xử lý |
|---|---|
| LLM nhớ sẵn lịch sử, điểm đẹp mà không suy luận | LLM chỉ trích bằng chứng; chạy lại với tên nhân vật đã thay |
| LLM trích sai | Dùng regex trước, bắt buộc kèm câu gốc, kiểm tay 100 mẫu |
| Quá ít quan hệ nêu rõ trong văn bản | Khai thác tuổi nhân vật; đo độ phủ trước khi chạy bài thử 2 |
| Hiểu sai câu chữ Hán khi gán tay | Nhờ người biết Hán văn xem một phần mẫu từ tuần 3 |
| Dùng LLM gán hộ bộ quan hệ mẫu | Không làm, vì bộ này là đáp án để chấm LLM ở giai đoạn 3 |
| Ép thứ tự làm giãn thời gian | Luôn so kết quả có và không có ràng buộc thứ tự |
| Bộ lấy mẫu bị kẹt | Bài nhỏ thì liệt kê hết; bài lớn thì so nhiều chuỗi với nhau |
| Hai nguồn chép nhau | Ghi quan hệ giữa các nguồn, gộp thành một bằng chứng |
