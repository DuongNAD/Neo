# Cách chấm điểm

Giấu năm đã biết, cho hệ thống đoán lại, rồi so với đáp án. Mỗi bài thử chạy 20 lần với phần giấu khác nhau, vì một lần chia may rủi có thể cho kết quả đẹp giả.

## Ba bài thử

| Bài thử | Giấu gì | Bằng chứng còn lại | Đo gì |
|---|---|---|---|
| 1. Dễ | 20% tiêu đề năm | Thứ tự câu, mùa, tháng, các mốc khác | Đường ống có chạy đúng không |
| 2. Khó | 20% tiêu đề năm và toàn bộ thứ tự câu | Chỉ quan hệ nêu trong nội dung | Khả năng suy luận thật |
| 3. Có lỗi | Như bài 2, thêm 5% mốc bị sửa sai | Như bài 2 | Khả năng bắt mốc sai |

## Tránh lộ đáp án

Khi giấu một tiêu đề, phải giấu luôn những thứ cho biết năm đó:

- Can chi, niên hiệu và chú thích niên hiệu Tống, Nguyên đi kèm tiêu đề.
- Số dòng và mã sự kiện, nếu chúng tăng dần theo thời gian (bài 2 và 3).
- Việc các sự kiện nằm chung dưới một tiêu đề (bài 2 và 3).

Đáp án là năm đã qua kiểm tra chéo, không phải can chi in trong tiêu đề.

## Cách đơn giản phải thắng

| Bài thử | Cách so sánh |
|---|---|
| 1 | Nội suy theo vị trí câu; điểm giữa hai mốc gần nhất |
| 2, 3 | Điểm giữa khoảng năm mà mạng ràng buộc cho phép |

**Đang đề xuất, cần chốt trước tuần 3.** Ở bài 2 và 3 thứ tự câu đã bị giấu, nên "hai mốc gần nhất" không còn xác định. Vì vậy bảng trên dùng mạng ràng buộc làm cách so sánh.

## Các số cần báo cáo

- Sai số trung bình, tính bằng năm.
- Tỷ lệ đáp án nằm trong khoảng 80%. Đạt khi vào khoảng 75–85%; thấp hơn nghĩa là hệ thống quá tự tin.
- Độ rộng trung bình của khoảng 80%. Khoảng quá rộng thì đúng nhưng vô dụng.
- Với mốc sai: bắt được bao nhiêu phần trăm, và bao nhiêu cảnh báo là đúng.
- Độ phủ: bao nhiêu sự kiện bị giấu còn ít nhất một quan hệ. Điểm của nhóm có quan hệ và nhóm không có được báo riêng.

Độ phủ đáng lo nhất. Quét thô bằng regex, quyển 5 chỉ có 9 chỗ nói khoảng cách trực tiếp như 明年 và 前年. Phần lớn bằng chứng khoảng cách sẽ phải lấy từ tuổi nhân vật.

## Điều kiện đi tiếp

| Cổng | Cuối tuần | Điều kiện |
|---|---|---|
| 1 | 2 | Đọc đúng ít nhất 95% tiêu đề năm, có 150 sự kiện |
| 2 | 5 | Sai số ở bài thử 2 thấp hơn cách so sánh ít nhất 20% |
| 3 | 7 | Ít nhất 85 trên 100 bằng chứng kiểm tay là đúng |

Ở cổng 2:

- Giảm từ 20% trở lên: làm tiếp phần LLM.
- Giảm từ 5% đến dưới 20%: thêm một tuần trích bằng chứng khoảng cách, rồi đo lại.
- Dưới 5%: dừng, công bố bộ dữ liệu và kết quả âm tính.

Các ngưỡng này là ước lượng ban đầu, sẽ xem lại sau giai đoạn 1.
