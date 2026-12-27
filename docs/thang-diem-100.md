# Neo · Hướng dẫn chấm độc lập cho người và AI

**Phiên bản neo-100-v1 · 27/12/2026**  
Chấm từng nhận định đúng như câu chữ trong đề. Mỗi nhận định có hai điểm 0–100. **T** đo mức bằng chứng ủng hộ phát biểu. **K** đo khả năng diễn biến xảy ra trong những điều kiện đang xét. Một hành trình có thể đi kịp dù chưa ai xác nhận người đó đã đi. Không cộng hoặc lấy trung bình T và K. Hai điểm đều chưa được hiệu chuẩn thành xác suất lịch sử.

## Quy trình gửi cho nhiều AI

1. Gửi riêng cho mỗi AI cùng hướng dẫn, cùng hồ sơ, cùng đề và cùng phiếu trống. Giữ kín các bài chấm khác đến khi tất cả đã trả lời. Ghi tên mô hình và lượt chạy vào trường `reviewer`.
2. Chấm trong phạm vi hồ sơ. Đọc trích đoạn, định vị, ghi chú, cách kiểm tra và các quan hệ. Nếu cần nghiên cứu mới, ghi vào đề nghị kiểm tra rồi mở một vòng khác sau khi mọi người có cùng tài liệu bổ sung. Không tự nhận đã kiểm tra nguyên bản nếu chỉ đọc trích đoạn.
3. Trả lại một tệp JSON đúng cấu trúc phiếu, giữ nguyên `rubric`, `input` và các mã. Mỗi ô đã chấm ghi mức 0–4, danh sách mã bằng chứng và một lý do cụ thể. Không tự cộng điểm. Giữ `null` khi thiếu dữ kiện. Liệt kê bằng chứng có sức bác bỏ ngay cả khi không thuận với kết luận ban đầu.
4. Neo kiểm mã dẫn, gom xuất xứ, kiểm mâu thuẫn, tính điểm, rồi báo trung vị và độ lệch. Nhiều AI cùng đọc một cuốn sách vẫn chỉ có một nguồn lịch sử.

## Bảng T · Bằng chứng ủng hộ đến đâu?

| Mã và trọng số | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **T1 · Truy vết và chất lượng nguồn · 20** | Đã phát hiện dẫn sai hoặc giả mạo | Chỉ có lời thuật lại khó truy | Tìm được văn bản và đoạn nhưng xuất xứ còn yếu | Có bản, vị trí, trích đoạn và cách đối chiếu cụ thể | Đã kiểm nguyên bản hoặc bản lưu, bối cảnh và đường truyền bản, có thể tái kiểm |
| **T2 · Mức trực tiếp · 24** | Nguồn bác bỏ nội dung chính | Chỉ có dấu vết gián tiếp, thiếu mắt xích quyết định | Xác nhận một phần, còn phải suy thêm | Ghi rõ hành động chính, còn một chi tiết phải nối | Nêu rõ đúng đối tượng và toàn bộ chi tiết cần chứng minh |
| **T3 · Độc lập nguồn · 24** | Không còn nguồn ủng hộ dùng được | Một gốc, kể cả các bản chép | Có ít nhất hai nhóm nhưng có thể cùng gốc | Hai nhóm có đường truyền khác nhau, có lý do tin là độc lập | Ít nhất ba nhóm với căn cứ độc lập rõ, có kiểm tra sự phụ thuộc |
| **T4 · Khớp chi tiết · 16** | Lệch chi tiết cốt lõi | Mới khớp bối cảnh chung | Khớp một chi tiết phân biệt được sự việc | Khớp nhiều chi tiết, còn sai số hoặc điều kiện | Khớp tất cả chi tiết then chốt sau khi chuẩn hóa lịch, tên, đơn vị |
| **T5 · Đối chiếu phản chứng · 16** | Phản chứng đánh đổ nhận định | Còn phản chứng trọng yếu | Đã thử cách giải thích cạnh tranh nhưng chưa phân định | Đã kiểm điểm yếu chính, có lý do rõ để giữ nhận định | Đã kiểm cả phương án thay thế mạnh nhất và giải thích được khác biệt bằng chứng cứ |

T4 so từng chi tiết giữa các quan sát. Chỉ có một lời kể, không có dữ liệu đối chiếu thì để trống T4. T5 cần nói rõ đã thử bác bỏ thế nào. Không tìm thấy câu phản bác trong một đoạn ngắn chưa đủ để cho mức 4.

## Bảng K · Diễn biến có thể xảy ra trong điều kiện ấy không?

| Mã và trọng số | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **K1 · Thời gian · 24** | Vi phạm ràng buộc bắt buộc | Phải sửa một mốc quan trọng | Chỉ khớp ở biên hoặc với giả định mạnh | Có khoảng thời gian phù hợp, còn sai số | Các mốc có thể cùng đúng với lịch hoặc đồng hồ đã kiểm |
| **K2 · Không gian và di chuyển · 20** | Không thể tới kịp theo giới hạn đã cho | Đòi đường hoặc tốc độ rất khó đạt | Có thể về mặt địa điểm, tuyến chưa rõ | Tuyến phù hợp với thời lượng và địa hình đã biết | Đủ căn cứ về tuyến, tốc độ, sai số và thời gian dự phòng |
| **K3 · Nguồn lực và điều kiện vật chất · 20** | Thiếu điều kiện bắt buộc đã xác minh | Cần điều kiện bất thường chưa được giải thích | Có phương tiện hay hiện tượng phù hợp, chưa đo đủ | Nhiều dữ kiện phù hợp, còn một giới hạn chưa đo | Có số liệu kiểm tra đủ năng lực, môi trường và giới hạn vật chất |
| **K4 · Trình tự và cơ chế · 20** | Các bước loại trừ nhau | Thiếu bước thiết yếu | Nối được nếu thêm giả định đáng kể | Chuỗi hợp lý, còn một bước suy ra | Từng bước thiết yếu đều được kiểm tra và nối đúng trình tự |
| **K5 · Độ bền khi đổi giả định · 16** | Thử hợp lý nào cũng làm phương án thất bại | Phụ thuộc một giả định dễ đảo | Còn khả thi ở một số biến thể, chưa ổn định | Vẫn khả thi sau một phép thử quan trọng | Vẫn đứng vững qua nhiều phép thử khác nhau có ghi kết quả |

Điểm 0 cần bằng chứng bất lợi. Mục chưa biết dùng `null`. Chỉ người ra đề được miễn trước K2 hoặc K3 nếu bản chất câu hỏi không liên quan, phải nêu lý do trong `omit`. Không miễn vì thiếu tài liệu. Khi chỉ xét việc quy đổi ngày, K không đánh giá khả năng di chuyển của cả hạm đội.

## Công thức và giới hạn

Mỗi trục dùng **100 × tổng (trọng số × mức) / (4 × tổng trọng số áp dụng)**. Làm tròn nửa điểm lên ở cuối, sau đó áp trần. Chẳng hạn T ở các mức 2, 3, 2, 2, 3 được 10 + 18 + 12 + 8 + 12 = **60/100** trước trần.

- `support` gồm mã mốc có nội dung thực sự ủng hộ nhận định hoặc một phần được giải thích. Bối cảnh chung không đủ để thêm mã. Neo gộp các mốc cùng tên nguồn, cùng `family` hoặc có liên kết `copy` đã kiểm, kể cả sao chép bắc cầu. Cùng nguồn ở hai quyển vẫn chỉ tính một nhóm. Các tên khác nhau chỉ cho biết giới hạn trên của số nguồn độc lập.
- Một nhóm ủng hộ giới hạn T ở **59**. T3 không vượt các mức 0, 1, 3, 4 khi số nhóm ủng hộ được dẫn trong chính ô T3 lần lượt là 0, 1, 2, từ 3. Người chấm có thể chọn thấp hơn. Không có nguồn ủng hộ thì để trống T hoặc ghi 0 có chứng cứ.
- T2 ở mức 0 hoặc 1 giới hạn T ở **49**. Nếu `against` có phản chứng trọng yếu chưa giải quyết, T cũng bị giới hạn ở **49**. Đây là trần, không trừ hai lần. T5 phải dẫn tất cả mã phản chứng khi chấm. Nguồn im lặng hay một cách hiểu khác chưa đủ để đưa vào `against`.
- Nếu bộ giải tìm thấy mâu thuẫn thời gian liên quan đến `scope` trong phương án đang thử hoặc chứng minh không kịp qua `via`, **K = 0** theo đúng giả định ấy. Nhóm mâu thuẫn khác không ảnh hưởng. Việc máy tìm được một cách xếp không tự cấp điểm K. Các mức do người chấm gán cần được xem lại nếu bất đồng với phép kiểm.
- Khi có ô trống, tính hai lần với mức 0 và 4 ở ô đó, giữ nguyên mẫu số và áp trần. Chẳng hạn thiếu K3 có trọng số 20 khi các tiêu chí khác đạt tối đa thì báo **80–100**, chưa có điểm đơn. Bỏ trống toàn trục thì báo chưa chấm. Khoảng này biểu thị phần chưa chấm, không phải khoảng tin cậy thống kê.
- Với nhiều phiếu, lấy trung vị riêng từng trục đã đủ điểm, báo nhỏ nhất, lớn nhất và số phiếu được tính. Đánh dấu nếu độ lệch từ 15 điểm, một tiêu chí lệch từ 2 mức sau giới hạn, hoặc bất đồng về việc có phản chứng. Đọc lại lý do và bằng chứng trước khi kết luận. Tên người chấm khác nhau không chứng minh các lượt độc lập.

## Diễn giải sau khi chấm đủ

| Điểm | T · Tin cậy | K · Khả thi |
|---|---|---|
| 90–100 | Bằng chứng rất mạnh | Rất phù hợp các điều kiện đã xét |
| 75–89 | Bằng chứng mạnh | Khả thi cao |
| 60–74 | Có căn cứ, còn điểm yếu | Khả thi có điều kiện |
| 40–59 | Căn cứ hạn chế | Cần giả định đáng kể |
| 0–39 | Căn cứ rất yếu hoặc bị bác bỏ | Khó khả thi, xem lý do nếu bằng 0 |

Quy tắc khi viết sử cho Neo: nếu cả hai trục đạt 75, đủ điểm và không có cờ bất đồng, có thể đưa vào phần diễn biến chính kèm nguồn. Các trường hợp khác ghi rõ giả thuyết, điểm còn thiếu hoặc mâu thuẫn. K bằng 0 do bộ giải chỉ loại cách diễn giải với những ràng buộc đang xét. Không suy rộng kết quả một sự việc cho toàn chiến dịch.

## Định dạng và chạy lại

- Bộ câu hỏi có `rubric` và `questions`. Mỗi câu gồm `id`, `claim`, `refs` là các mã mốc được phép dẫn. `scenario` chọn phương án đã dựng, mặc định khung gốc. `scope` chọn mốc để kiểm tra mâu thuẫn, mặc định bằng `refs`. `via` dùng cho giả thuyết đi qua điểm ghé. `omit` là bảng mã miễn và lý do.
- Mỗi đáp án gồm `support`, `against`, `marks`. Ví dụ một ô là `"K1": [3, ["M1","M2"], "Hai mục cùng tháng, chưa có giờ đến."]`. Mọi mã phải nằm trong `refs` của câu. Đề và dữ kiện được gắn cùng dấu kiểm SHA-256 để tránh trộn phiên bản. Dấu kiểm không xác minh danh tính người chấm.
- Chạy từ thư mục Neo với Python 3.11 trở lên. Lệnh tạo phiếu từ chối ghi đè. Thêm `--json` khi tổng hợp để giữ cả phiếu gốc, điểm đã giới hạn và lý do.

```sh
uv run neo assess examples/bach-dang-1288.json examples/nhan-dinh-1288.json --tao-mau phieu-moi.json
uv run neo assess examples/bach-dang-1288.json examples/nhan-dinh-1288.json ai-1.json ai-2.json
```

**Giới hạn của bản 1.** Các trọng số, ngưỡng và trần là lựa chọn thiết kế ban đầu. Neo không tự xác minh nghĩa câu trích, sự độc lập thật của hai tác giả, hay tính trung thực của nhận xét. Cần chấm mù trên những hồ sơ khác trước khi hiệu chỉnh các ngưỡng. Không đánh giá một AI bằng số điểm cao mà nó cho một giả thuyết.
