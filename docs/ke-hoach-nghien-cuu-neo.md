# Neo · Kế hoạch nâng cấp và kiểm định trên sử liệu

Bản đề xuất 1 · 27/12/2026 · 12 tuần kể từ khi triển khai. Lịch dưới đây giả định có một người phát triển và có thể mời hai người đọc độc lập cho đợt kiểm định. Chưa có cam kết tham gia của chuyên gia.

## Quyết định đầu tiên

Ưu tiên phát hiện **khi nào một kết luận vượt quá phạm vi chứng cứ**. Câu hỏi nghiên cứu là liệu việc giữ riêng địa điểm, thời gian, đối tượng và nguồn gốc lời kể có giúp giảm kết luận sai mà vẫn phục dựng được nhiều chi tiết đúng.

Trong [phép đối chứng](../examples/doi_chung_nien_dai.py) trên 68 tiêu đề năm liên tiếp, cách nội suy đơn giản và Neo đưa cùng quyết định ở cả năm điều kiện. Khi mọi mốc còn thấy bị dịch một năm, cả hai sai 280/280 lượt mà không báo mâu thuẫn. Hai mươi lần che cùng một quyển chưa cho biết hệ thống làm được gì trên các hồ sơ độc lập.

Neo hiện có [sổ khảo cứu](khao-cuu.md), [bộ giải thời gian](dong-thoi-gian.md), [thử bỏ nhóm nguồn và tính lại lịch](phan-bien-1288.md), [hai thang điểm](thang-diem-100.md). Đợt tới giữ nguyên phiếu cũ để đối chiếu, bổ sung khả năng dưới đây theo thứ tự phụ thuộc.

## Các mốc bàn giao

| Tuần | Việc chính | Bàn giao và điều kiện nghiệm thu |
|---|---|---|
| 1–2 · P0 | Tách từng nhận định. Ghi thời điểm xảy ra, giờ quan sát, giờ gửi tin, nơi quan sát, nơi sự việc xảy ra, đối tượng và đơn vị đếm. | Lược đồ tương thích phiếu v1, bộ chuyển đổi và các ca kiểm thử. Tất cả phiếu cũ đọc được. Không tự biến giờ điện báo thành giờ xảy ra hoặc nhận xét về một nhóm thành nhận xét toàn thành phố. |
| 3–4 · P0 | Theo dấu thông tin từ chứng nhân qua bản dịch, điện báo, bản đăng lại đến nhận định. Lưu quan hệ đã biết và quan hệ còn nghi ngờ riêng. | Báo cáo căn cứ cho mỗi kết luận. Thêm bản sao không tăng số gốc. Rút một gốc phải tính lại cả ngày đã đổi lịch, thân phận và quan hệ suy ra từ gốc đó. Chạy lại cả ba ca phát triển bên dưới. |
| 5–6 · P1 | So sánh các giả thuyết. Thử xem hai lời kể có thể cùng đúng khi tách nơi, thời điểm, nhóm người hoặc ý nghĩa động từ. | Với mỗi tranh chấp, nêu giả thuyết cạnh tranh, điều kiện loại, mã dẫn và câu hỏi phân biệt. Bảo toàn các khoảng rời nhau. Khi thiếu dữ kiện, giữ trạng thái chưa biết. Người đọc phê duyệt việc ghép hai sự việc. |
| 7–8 · P1 | Chọn chứng cứ nên tìm trước. Xếp câu hỏi theo số cặp giả thuyết còn sống mà mỗi kết quả quan sát có thể phân biệt. | Báo cáo cách tính, chi phí tiếp cận, trường hợp không lấy được tài liệu. So với chọn ngẫu nhiên và chọn nguồn được dẫn nhiều nhất trên cùng ngân sách. Không suy ra xác suất từ số phương án. |
| 9–10 · P0 trước công bố | Khóa đề và thử mù trên hồ sơ mới. Hai người đối chiếu độc lập, người thứ ba phân xử nếu có điều kiện. | Nhật ký chọn mẫu, phiên bản dữ liệu, bảng bất đồng, điểm đối chứng và lỗi theo ca. Thiếu chuyên gia thì báo là thử nội bộ. |
| 11–12 · P1 | Kiểm tra khả năng lặp lại và chuẩn bị bản nghiên cứu. | Một người ngoài nhóm chạy lại từ hướng dẫn. Xuất dữ liệu được phép chia sẻ, liên kết nguồn, mã chạy, kết quả âm và giới hạn. Nếu chưa vượt đối chứng, công bố bộ dữ liệu và phân tích lỗi, không tuyên bố ưu thế thuật toán. |

**Tình trạng ngày 27/12/2026.** Đã có một phần của hai mốc P0 đầu.

| Việc trong P0 | Đã làm | Chưa làm |
|---|---|---|
| Tách phạm vi | Giờ báo tin, số liệu theo phạm vi, cảnh báo khi hai mốc cùng giờ khác nơi | Nơi quan sát tách khỏi nơi xảy ra, ô nhập số liệu trên trình duyệt |
| Theo dấu nguồn | Nêu nghi chung gốc, thử đồng hồ từng nhóm, dựng lại lịch khi rút nguồn ở ca 1288 | Dựng lại tự động cho mọi phiếu. Hiện chỉ ca 1288 có dữ kiện gốc để dựng lại |
| Phép phá thử | Rút nguồn, nhân bản nguồn, lệch một nguồn và cả chuỗi. [Số đo](thu-nguon-va-dong-ho.txt) | Địa danh đồng âm, bản kể có phạm vi hẹp |

## Ba ca dùng để phát triển

| Ca | Phép thử | Lỗi cần bắt |
|---|---|---|
| [Bạch Đằng 1288](doi-su-1288.md) | Che cả một nguồn rồi tính lại từ ngày âm và can chi gốc | Vẫn dùng mốc lịch của nguồn đã che. Đánh đồng tuổi gỗ với ngày dựng cọc. |
| [Điện Biên Phủ 1954](dien-bien-phu.md) | So giờ bắt với giờ báo cáo và thử hai giả định về danh tính sự kiện | Ép hai thời điểm khác nhau thành một hoặc lấp kín khoảng không được phép. |
| [Thiên An Môn 1989](thien-an-mon-1989.md) | Tách khu vực quảng trường, đường tiếp cận, các nhóm di chuyển và phạm vi số thương vong | Từ việc một chứng nhân không nhìn thấy suy thành không có sự việc. Ghép ước tính khác mẫu số. Gán ngày của ảnh cho sự kiện khác. |

Ba ca này đã biết kết quả và được dùng để sửa phương pháp. Loại cả ba khỏi tập thử mù. Ca Bắc Kinh bắt đầu bằng phiếu v1 và đối chiếu thủ công. Dùng kết quả để xác định trường nào thật sự cần thêm trước khi sửa mã.

## Thiết kế kiểm định đề xuất

1. **Đơn vị thử.** Thí điểm 12 hồ sơ mới thuộc ít nhất ba loại tư liệu, mỗi hồ sơ có cả nhận định kiểm chứng được và nhận định cố ý thiếu căn cứ. Đây là cỡ thử vận hành, chưa cam kết đủ lực thống kê. Chia tập theo sự kiện và dòng truyền bản trước khi tinh chỉnh, giữ đáp án ngoài phần người dựng có thể xem.
2. **Ba đối chứng.** Dùng cùng dữ liệu đầu vào cho cách đọc thẳng mốc đã ghi, nội suy theo thứ tự khi áp dụng được và phiên bản Neo hiện tại. Đo riêng phần tăng thêm của từng nâng cấp. Ghi rõ nếu một phương pháp không hỗ trợ một loại bài.
3. **Phép phá thử.** Che từng gốc cùng mọi dữ kiện phát sinh, nhân bản nguồn, cài lỗi chung đồng hồ, đổi địa danh đồng âm, thêm bản kể có phạm vi hẹp. Khi ẩn mốc, kiểm cả tiêu đề, chú thích, trường ngày đã chuẩn hóa và mã tệp để tránh lộ đáp án.
4. **Chỉ số chính.** Trên các nhận định có chuẩn đối chiếu, đo số kết luận sai chia cho số kết luận đã chốt, kèm tỷ lệ đã chốt trên toàn bộ câu hỏi. So ở cùng tỷ lệ trả lời. Với bài định thời, báo thêm tỷ lệ khoảng chứa đáp án và độ rộng khoảng. Đếm riêng lỗi suy rộng phạm vi, lỗi đếm trùng và tỷ lệ bỏ ngỏ đúng khi thiếu chứng cứ.
5. **Quy tắc quyết định.** Đặt trước mức trả lời cần so sánh và mức cải thiện có ý nghĩa sau đợt thí điểm, trước tập kiểm định tiếp theo. Báo kết quả theo từng hồ sơ và khoảng bất định lấy mẫu lại theo hồ sơ. Nếu kết quả chưa rõ, giữ kết luận mở. Mọi ca kiểm thử lỗi đã biết có tính bắt buộc phải qua trước khi phát hành.

## Cách dùng AI và thang điểm

Giữ riêng T (sức mạnh chứng cứ) và K (khả thi trong điều kiện đã nêu). Không quy đổi điểm thành xác suất. Chỉ tổng hợp phiếu cùng đề và cùng dấu kiểm. Cho AI chấm độc lập, khóa câu trả lời trước khi đối chiếu. Đo độ lệch với người đọc và số lần AI viện dẫn sai. Mười mô hình đọc một bản tin vẫn chỉ có một bản tin. Không thưởng điểm cho việc kể kín các khoảng trống.

Chưa ưu tiên chỉnh trọng số theo quốc gia, xây mô phỏng thủy văn hoặc tự tính mật độ C14 khi thiếu dữ liệu đo. Mọi trường tự do có thể bỏ trống. Không công bố dữ liệu nhận diện không cần thiết của nhân chứng hoặc người thân.

## Việc đầu tiên khi triển khai

Tạo các ca kiểm thử về phạm vi, thời điểm và phụ thuộc nguồn trước khi đổi lược đồ. Mỗi ca phải có hai phát biểu gần giống nhau, nêu cụ thể bằng chứng nào cho phép phát biểu hẹp và vì sao chưa thể chốt phát biểu rộng. Dùng bảng kết quả để quyết định có chuyển sang sinh giả thuyết tự động hay chưa.
