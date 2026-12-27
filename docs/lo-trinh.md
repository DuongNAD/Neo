# Lộ trình

[Đề cương](de-cuong-bai-bao.md) và [bản nháp bài báo](ban-nhap-bai-bao.md) · [Kế hoạch nâng cấp và kiểm định trong 12 tuần](ke-hoach-nghien-cuu-neo.md) · [Ca đối chiếu Thiên An Môn 1989](thien-an-mon-1989.md)

**Mục tiêu của Neo** là dựng lại diễn biến của một khoảng thời gian từ bằng chứng xác thực trong quá khứ. Khi còn thiếu mốc, cần nêu những cách diễn ra phù hợp với dữ kiện và căn cứ có thể phân biệt chúng. Chuyến đi, sử liệu và khảo cổ là ba bối cảnh thử nghiệm. [Mốc kiểm tra chuyến đi](cham-diem.md#mốc-kiểm-tra) chỉ đánh giá nhánh đó.

## Dựng lại diễn biến

- [x] [Dựng theo phút, ngày hoặc năm](dong-thoi-gian.md) với mốc có giờ rõ ràng, cận một phía, khoảng cách tối thiểu và tối đa
- [x] Giữ khung theo bằng chứng đã kiểm tra, thử từng giả thuyết riêng và gợi ý mốc có thể phân biệt hai phương án
- [x] Chỉ ra đoạn thiếu mốc, thử che giờ trên lịch sử Git của Neo và so kết quả với giờ đã giữ lại
- [x] Nhập nhiều nhật ký UTF-8, so từng nguồn với dòng lưu trên phiếu và giữ riêng các dòng không khớp
- [x] [Tự đề xuất bước bị thiếu](dung-doan-thieu.md) theo các trình tự cũ có cùng mốc. Thử che một mốc trên 5 lần của cùng một quy trình có ngày đối chiếu
- [x] [So các thời điểm có thể của một mốc](dien-bien-phu.md), giữ các khoảng rời nhau và chỉ ra phương án mâu thuẫn
- [x] [Thử từng điểm ghé](di-chuyen.md) với hai mốc đầu cuối, khoảng thời gian, giới hạn tốc độ và sai số tọa độ
- [x] Đọc giờ ảnh, độ lệch múi giờ và GPS nếu có. Tách giờ sửa ảnh, tạo tệp video và đối chiếu phiếu với tệp gốc
- [x] [Thử lệch đồng hồ từng nhóm nguồn](dong-thoi-gian.md#chạy-và-kiểm-lại), nêu mục nghi chung gốc, giữ số liệu theo phạm vi và tách giờ báo tin
- [x] [Cài lỗi trên bốn ca](thu-nguon-va-dong-ho.txt) để đo khi nào phát hiện được nguồn lệch, và mốc thiên văn nào loại được lỗi cả chuỗi
- [ ] Hiệu chỉnh đồng hồ bằng mốc chung có nguồn độc lập và truyền sai số hiệu chỉnh sang khoảng suy ra
- [ ] Thử mù trên nhiều hồ sơ độc lập, có cả trường hợp một bước thường gặp thực sự không diễn ra. Đo việc khôi phục đúng, đề xuất thừa và độ rộng khoảng dự đoán

## Nghiên cứu lịch sử và khảo cổ

- [x] [Phiếu khảo cứu](khao-cuu.md) cho phép để trống, giữ nguồn và lời diễn giải riêng, nối nhiều tư liệu với nhau
- [x] Kiểm quan hệ năm, giới hạn một phía, chuyển TCN sang CN và mâu thuẫn nhiều bước. Giữ các nhóm độc lập khi một nhóm có vấn đề
- [x] [Đối chiếu quyển 5](toan-thu.md) với nguyên văn trên máy và thử che mốc trên 68 tiêu đề. Đo cả trường hợp niên biểu nhất quán nhưng sai toàn bộ
- [x] Thử quan hệ giữa năm đúc tiền, lớp đất và nền phủ trong [ví dụ giả lập](../examples/lop-dat.json)
- [x] [Thử các cách đọc ba văn bản về ngày 7/5/1954](dien-bien-phu.md), phân biệt giờ sự việc và giờ gửi báo cáo
- [x] [Thử che một đoạn sử năm 1288](doi-su-1288.md), so ba nhóm nguồn, kiểm can chi ngày và chỉ ra các khoảng còn thiếu
- [ ] Kiểm chéo bằng bản khắc hoặc chứng cứ có nguồn gốc khác. Ghi riêng bản gốc, bản sao, người đọc và phiên bản phiên âm
- [ ] Mở rộng liên kết giữa nhân vật, địa danh có dị danh và hiện vật. Cho phép nhiều giả thuyết nhận diện mà chưa gộp mã
- [ ] Nhờ người am hiểu gán và duyệt độc lập quan hệ từ văn bản, rồi thử mù trên đoạn chưa dùng để phát triển
- [ ] Thử trên hồ sơ khảo cổ có quyền sử dụng, gồm sơ đồ địa tầng, dấu vết xáo trộn và thông tin phương pháp định tuổi

## Thử nghiệm trên chuyến đi

Nhánh chuyến đi vẫn ở giai đoạn 2. [Kết quả kiểm định](kiem-dinh-2026-12-26.md) bổ sung 800 chuyến giả lập, 400 lần cài manh mối sai và đối chiếu 100 sự việc. [Quy trình thử mù](thu-mu.md) nêu cách chấm trên chuyến thật mới.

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
- [x] Giữ kho nguồn và đo mức lệch dưới 3 điểm phần trăm trên các lượt Ba Vì có kho đã dựng, xem [kết quả](cham-diem.md#độ-lệch-khi-làm-lại)
- [x] Sơ đồ bên trong nơi đến, từ bản đồ mở và ảnh bản đồ du lịch
- [x] Cân các câu lời kể bỏ ngỏ: nhóm tách ra, đói, mệt, đổi lái chiều nào
- [x] Kể theo từng cảnh; đọc cả loạt ảnh cùng lúc
- [x] Chấm câu chuyện với lời kể thật, xem [kết quả](cham-diem.md#chấm-cả-câu-chuyện)
- [x] Giữ cho phần kể chuyện ít dao động giữa các lượt: lượt xa nhất còn cách trung bình 3,7 điểm, xem [kết quả](cham-diem.md#chấm-cả-câu-chuyện)
- [x] Lưu phần suy nghĩ của AI cho từng lượt vào `suy_nghi.md`
- [x] Hiểu nơi được lời kể gọi thẳng tên, và vẽ được sơ đồ trong phố
- [x] Kiểm tra phần tính toán trên 800 chuyến và thử gỡ đích thật khỏi danh sách, xem [kết quả](kiem-dinh.md#khi-nơi-thật-bị-gỡ-khỏi-danh-sách)
- [ ] So Opus mức `high` với Sonnet mức `low` trên cùng chuyến, mã, kho nguồn và ngân sách. Đã có điểm từng vụ với Opus, chưa đủ phép đo lặp có đối chứng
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
- [x] Tra lịch trình thường gặp cho nơi đứng đầu khi đủ điều kiện, đưa vào lời nhắc kể chuyện (`story.tour`)
- [x] Kiểm thứ tự điểm dừng trong câu trích và trên cả trang, buộc ghi “chỉ là đoán” khi cảnh chỉ dựa vào lịch trình người khác
- [ ] Đo trên chuyến thật số điểm ghé thêm được xác nhận, bị bác bỏ hoặc chưa kiểm được
- [x] Tách kho nguồn và đệm tra web theo miền chặn, lưu đủ bảng xếp hạng và kiểm cả khi phát lại
- [x] Dừng chấm trước khi gọi AI nếu không có nội dung kịch bản 1
- [x] Đếm riêng số khẳng định bị bác bỏ và số khẳng định chưa kiểm được (`grade.claims`)
- [x] Thử mù lần ba và so với hỏi thẳng AI: [Neo chưa giỏi hơn](cham-diem.md#thử-mù-lần-ba-và-so-với-hỏi-thẳng-ai)
- [ ] Khoá mã rồi so ba bản trên 15–20 chuyến mới, cùng đầu vào: hỏi thẳng AI, Neo không có bước ghép, Neo đầy đủ. Sáu chuyến blog cũ đều đã dùng để chỉnh. Chưa thêm quy tắc mới trước khi có kết quả này
- [ ] Đo lại độ lệch bằng `--lan 5` trên một vụ thật hoàn toàn mới
- [ ] Ghi 20 chuyến đi thật có đáp án, theo cách ở [Cách chấm điểm](cham-diem.md#bậc-2-chuyến-đi-thật)
- [ ] Hiệu chỉnh các con số tự chọn trên một nửa số chuyến, chấm trên nửa còn lại, gồm cả mức kéo phần trăm (`BLEND`)
- [x] Tự chọn câu đáng hỏi lại người kể nhất, và nhận câu trả lời thành manh mối ([kết quả](loi-suy-luan.md#hỏi-lại-một-câu-thì-được-gì))
- [x] [Đo một câu về nơi đến](hoi-mot-cau.md) trên cùng chuyến giả lập, gồm người nhớ nhầm, không trả lời và danh sách thiếu nơi thật
- [x] [Đo chi phí mở rộng danh sách](mo-rong.md) sau câu trả lời không khớp. Trong cả ba tình huống, không có thêm phương án khớp câu trả lời
- [x] [Thử câu hỏi về hướng](hoi-huong.md) trên 800 chuyến mới, đo cả khi nhớ lệch và bỏ qua một nửa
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

## Suy luận lịch sử có độ bất định

- [ ] Dùng lõi suy luận cho [bộ thử Toàn thư](toan-thu.md); ở đó mỗi khả năng là một năm, không phải một địa điểm
- [ ] Chạy đủ ba bài thử giấu năm từ nội dung sự kiện. Phép thử trên tiêu đề mới kiểm tra quan hệ đã cung cấp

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
