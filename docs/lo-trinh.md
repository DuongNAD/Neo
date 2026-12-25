# Lộ trình

Chưa đạt điều kiện ở mốc kiểm tra thì chưa sang giai đoạn sau. Điều kiện nằm trong [Cách chấm điểm](cham-diem.md#mốc-kiểm-tra).

## Giai đoạn 1: Phần tính toán

- [x] Lõi suy luận: manh mối chắc chắn và manh mối có thể sai
- [x] Địa điểm, độ cao, đường bộ, thời tiết theo giờ, giờ và vị trí trong ảnh
- [x] Suy ra số người và nơi từ tiền vé
- [x] Yếu tố con người, thiên nhiên và chuyện bất ngờ
- [x] Cân manh mối, tìm bộ ít nhất, bắt manh mối sai
- [x] Chấm điểm trên chuyến đi giả lập, có cài thông tin sai

## Giai đoạn 2: Điều tra tự động

- [x] AI đọc lời kể và ảnh; mã nguồn bỏ ý không có nguyên văn
- [x] Nhận từng manh mối một, tự chọn thứ cần tra, tự tìm trên web
- [x] Kiểm câu trích trên trang gốc
- [x] Hỏi "tại sao", dựng chuỗi nhân quả
- [x] Chạy trọn vẹn một vụ thật bằng Claude Sonnet 5.6
- [x] Kiểm lại từng bằng chứng, đoán giá trị đúng của cái sai
- [x] Nhiều agent đoán riêng rồi phản biện nhau; đã đo và để tắt mặc định, xem [kết quả](cham-diem.md#nhiều-agent-có-đoán-giỏi-hơn-không)
- [x] Soát cả câu chuyện có hợp lý không
- [x] Tra nhiều loại nguồn, chấm từng nguồn, gộp trang chép lại nhau
- [x] Lưu hồ sơ để chạy lại ra đúng kết quả cũ
- [x] Nối Gemini, gọi thẳng hoặc qua router
- [x] So Gemini với Sonnet trên cùng một vụ
- [x] Giữ kho nguồn để các lượt chạy lại không lệch quá 3 điểm phần trăm, xem [kết quả](cham-diem.md#độ-lệch-khi-làm-lại)
- [x] Sơ đồ bên trong nơi đến, từ bản đồ mở và ảnh bản đồ du lịch
- [x] Cân các câu lời kể bỏ ngỏ: nhóm tách ra, đói, mệt, đổi lái chiều nào
- [x] Kể theo từng cảnh; đọc cả loạt ảnh cùng lúc
- [x] Chấm câu chuyện với lời kể thật, xem [kết quả](cham-diem.md#chấm-cả-câu-chuyện)
- [x] Giữ cho phần kể chuyện ít dao động giữa các lượt: lượt xa nhất còn cách trung bình 3,7 điểm, xem [kết quả](cham-diem.md#chấm-cả-câu-chuyện)
- [x] Lưu phần suy nghĩ của AI cho từng lượt vào `suy_nghi.md`
- [x] Hiểu nơi được lời kể gọi thẳng tên, và vẽ được sơ đồ trong phố
- [ ] Đo điểm và độ lệch khi dùng Opus 5.6 mức `high`; các số hiện có đều đo với Sonnet 5.6 mức `low`
- [x] Chấm câu chuyện trên một chuyến khác mà máy và người viết mã đều chưa biết đáp án: [47%](cham-diem.md#chuyến-thứ-hai-chưa-biết-đáp-án)
- [x] Thử trên chuyện có thật lấy từ mạng, cấm máy mở trang gốc, xem [kết quả](cham-diem.md#ba-chuyến-lấy-từ-mạng)
- [x] Xét cả tuyến ghé nhiều chỗ trong một ngày
- [x] Tìm ngược: từ manh mối hiếm ra nơi có nó
- [x] Tự tìm nguồn thứ hai khi kết luận treo vào một trang
- [x] Thử mù trên hai chuyến lấy từ mạng: [16% và 21%](cham-diem.md#hai-chuyến-thử-mù), chưa tìm được nơi đến
- [x] Đổi mốc giờ trên đường ("11h vẫn đang đạp") ra quãng đường tối thiểu
- [x] Đề xuất nơi khi đặt mọi manh mối cạnh nhau, không chỉ từng dấu hiệu, xem [kết quả](cham-diem.md#ghép-mọi-manh-mối-đúng-được-bao-nhiêu)
- [x] Thử mù lại trên chuyến mới sau hai việc trên: [27% và 9%](cham-diem.md#thử-mù-lần-hai), một chuyến đúng nơi đến, một chuyến sai
- [x] Khi hai nơi đứng đầu khớp gần như nhau, tìm điều chỉ một nơi có, và hỏi lại câu tách được hai nơi: [kết quả](cham-diem.md#hai-nơi-giống-nhau)
- [x] Thử mù lần ba và so với hỏi thẳng AI: [Neo chưa giỏi hơn](cham-diem.md#thử-mù-lần-ba-và-so-với-hỏi-thẳng-ai)
- [ ] Khoá mã rồi so ba bản trên 15–20 chuyến mới: hỏi thẳng AI, Neo không có bước ghép, Neo đầy đủ. Chưa thêm quy tắc mới trước khi có kết quả này
- [ ] Đưa các điểm dừng thường gặp trên cung đường vào câu chuyện, ghi rõ là đoán
- [ ] Đo lại độ lệch bằng `--lan 5` trên một vụ thật hoàn toàn mới
- [ ] Ghi 20 chuyến đi thật có đáp án, theo cách ở [Cách chấm điểm](cham-diem.md#bậc-2-chuyến-đi-thật)
- [ ] Hiệu chỉnh các con số tự chọn trên một nửa số chuyến, chấm trên nửa còn lại, gồm cả mức kéo phần trăm (`BLEND`)
- [x] Tự chọn câu đáng hỏi lại người kể nhất, và nhận câu trả lời thành manh mối ([kết quả](loi-suy-luan.md#hỏi-lại-một-câu-thì-được-gì))
- [ ] Thử câu hỏi lại trên một chuyến mới, với người kể trả lời thật thay vì dùng đáp án đã biết

**Mốc kiểm tra 1.**

## Giai đoạn 3: Hiểu nhiều loại chuyện hơn

- [ ] Kịch bản mẫu cho hoạt động quen thuộc (đi phượt, ăn ngoài, đi học) để biết bước nào còn thiếu bằng chứng
- [ ] Chuyến nhiều ngày, qua nửa đêm
- [ ] Lấy số chỗ ghé trong ngày từ chuyến đi ở Việt Nam, thay cho số liệu Nam Kinh
- [ ] So tiền gửi xe, giá hàng quán của từng nơi; lấy tổng tiền đã kể trừ giá các món được gọi tên để đoán bữa chưa kể
- [ ] Thêm loại manh mối: hoá đơn khác, tin nhắn, bóng nắng, sự kiện công cộng trong ngày
- [ ] Nhận ra trang web chép ý nhau mà đổi lời
- [ ] Công cụ tìm kiếm riêng, để chạy với model trên máy

**Mốc kiểm tra 2.**

## Giai đoạn 4: Sự kiện xa trong quá khứ

- [ ] Dùng lõi suy luận cho [bộ thử Toàn thư](toan-thu.md); ở đó mỗi khả năng là một năm, không phải một địa điểm
- [ ] Chạy ba bài thử giấu năm

## Giai đoạn 5: Công bố

- [ ] Trang xem kết quả: các kịch bản, bấm vào để xem bằng chứng
- [ ] Báo cáo ngắn, gồm cả phần không làm được

## Rủi ro

| Rủi ro | Cách xử lý |
|---|---|
| Nơi đúng không có trong danh sách | AI được đề xuất nơi mới; báo cáo luôn nhắc giới hạn này |
| Chỉnh con số cho đẹp ở ví dụ đã biết | Tách chuyến dùng để chỉnh và chuyến dùng để chấm |
| AI viết điều mình đoán như chuyện đã xảy ra | Điều suy đoán mang mã G, mã nguồn hạ mức chắc; chấm riêng số câu trái sự thật |
| AI bịa nguồn | Mã nguồn mở lại trang và kiểm câu trích |
| AI nhìn ảnh theo đáp án có sẵn | Tả ảnh khi chưa biết các nơi đang nghi |
| Trang web gài câu lệnh cho AI | Lượt lên mạng không có ảnh và không có công cụ nào khác ngoài tìm và đọc web |
| Trang web yếu hoặc cũ kéo lệch kết quả | Chấm từng nguồn, trang yếu chỉ kéo được một chút |
| Mỗi lần chạy ra một con số khác | Lưu hồ sơ để tái hiện; đo độ lệch bằng `--lan` |
| Người kể nhớ nhầm hoặc cố ý kể sai | Chỉ giảm điểm, không loại; báo cáo chỉ ra manh mối đáng nghi |
| Bị dùng để theo dõi người khác | Chỉ làm với chuyện của chính người dùng hoặc sử liệu; không tra thông tin cá nhân |
