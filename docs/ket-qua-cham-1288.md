# Sáu nhận định về Bạch Đằng · Lượt chấm minh họa

Một lượt đọc theo [neo-100-v1](thang-diem-100.md). Điểm do Neo tính từ các mức và lý do của người chấm. Chưa có kết quả từ các AI khác. Không gửi tệp này cho người chấm trước khi họ nộp phiếu.

| Mã | Nội dung đã chấm | Tin cậy | Khả thi | Điều cần kiểm tiếp |
|---|---|---:|---:|---|
| BD01 | Ngày giao chiến là 9/4/1288 Julius | 85 | 93 | Kiểm tra lịch địa phương và đối chiếu nguyên bản. Chỉ chấm sự phù hợp của ngày, đã miễn K2 và K3. |
| BD02 | Có thuyền bị kẹt khi nước xuống | 81 | 81 | Xác định luồng nước và địa hình. Câu này không kết luận bao nhiêu thuyền đâm cọc. |
| BD03 | Quân Trần chủ động giả lui để dẫn dụ | 51 | 57 | Mới có một gốc ghi trực tiếp chiến thuật trong tập mã được phép dùng. |
| BD04 | Áo Lỗ Xích bị bắt **và vẫn bị giam tới 19/4** | 31 | 33 | Y7 khiến phần giam liên tục khó đứng vững. Điểm này không loại việc từng bị bắt trong thời gian ngắn. Miễn K3. |
| BD05 | Đích thân Trương Văn Hổ tới Bạch Đằng ngày 9/4 | 45 | 31–51 | Cần phân biệt chuyến vận tải và đoạn hồi thuật. K3 thiếu dữ kiện. |
| BD06 | Cùng một bộ phận thủy quân đi từ Trúc Động đến Bạch Đằng | 59 | 46–66 | Cần nhận diện đơn vị, tuyến và năng lực di chuyển. K3 thiếu dữ kiện. |

**Kiểm phép cộng BD01.** T có các mức 3, 4, 3, 4, 3 nên đạt 15 + 24 + 18 + 16 + 12 = 85. K chỉ xét K1, K4, K5, đạt 24 + 20 + 12 = 56 trên 60 trọng số áp dụng. Quy đổi và làm tròn được 93. K cao ở đây cho thấy các ngày có thể cùng đúng theo giả định lịch đã chọn.

**Đọc khoảng điểm BD06.** Bốn mục đã chấm đóng góp 46 điểm. Chưa có căn cứ chấm K3, còn 20 điểm chưa xác định. Không lấy 56 làm điểm thay thế. Các mức và trần vẫn cần thử với người chấm khác và các hồ sơ mới.

[Hồ sơ](../examples/bach-dang-1288.json) · [Đề](../examples/nhan-dinh-1288.json) · [Mức và lý do của từng ô](../examples/cham-mau-1288.json) · [Bản kể](dien-bien-bach-dang-1288.md)

```sh
uv run neo assess examples/bach-dang-1288.json examples/nhan-dinh-1288.json examples/cham-mau-1288.json
```
