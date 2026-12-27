# Neo · Phản biện độc lập Bạch Đằng · Vòng 2

Hãy chấm 13 nhận định R01–R13 ở cuối tệp theo thang dưới đây. Chỉ dùng tài liệu trong gói, không xem câu trả lời của AI khác. Giữ nguyên cấu trúc phiếu trống, dấu kiểm input và rubric. Ghi tên mô hình và lượt ở reviewer. Trả đúng một đối tượng JSON, không kèm lời dẫn hoặc hàng rào Markdown. Không tự đặt tổng điểm.

Mỗi ô đã chấm phải có dạng [mức nguyên 0–4, [mã mốc], lý do]. Các mã phải thuộc refs của chính câu. Để null nếu thiếu dữ kiện. Bằng chứng trái chiều khác với sự im lặng. Phân biệt đón lương và lệnh rút, hành động và ý đồ, việc bắt và thời gian giam, nguyên nhân chết và ngày chết. alternative là phương án để thử bác bỏ, không phải chứng cứ. Không xem nhãn do người nhập diễn giải là toàn văn nguồn. Không suy ra năm đóng cọc từ tuổi một vòng gỗ.

Y15, Y129, Y131, Y166, Y209 đều thuộc Nguyên sử. AN_SK và AN4 là các bản của An Nam chí lược. F9 là hành trạng Phàn Tiếp. TT5 là Toàn thư. GX1 và GX2 là lời biểu dẫn trong Tân Nguyên sử. Các mẫu gỗ khác nhau cùng một nghiên cứu không tạo ra bốn nguồn văn bản độc lập. Ngày 09/04/1288 Julius tương ứng 16/04/1288 trên trục Gregorius của hồ sơ.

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

## ho-so-v2.json

```json
{
  "version": 1,
  "unit": "day",
  "title": "Bạch Đằng · phản biện từng nhận định",
  "focus": "B0",
  "start": "1288-04-06",
  "end": "1288-05-05",
  "question": "Các nguồn cho phép khẳng định tới đâu?",
  "notes": "Trục ngày Gregorius kéo ngược. Phạm vi chỉ để tìm khoảng trống. Có ghi chép đến 1289.",
  "records": [
    {
      "id": "Y1",
      "title": "Đoàn lương tới Đồn Sơn vào tháng Chạp, sau đó gặp thuyền đối phương",
      "source": "Y209",
      "family": "Nguyên sử",
      "locator": "Chí Nguyên 24, đoạn hồi thuật",
      "quote": "去年十二月次屯山",
      "method": "https://zh.wikisource.org/wiki/元史/卷209",
      "stage": "convoy",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 12/1287.",
      "low": "1288-01-12",
      "high": "1288-02-09"
    },
    {
      "id": "Y2",
      "title": "Lệnh cho Ô Mã Nhi đi đón thuyền lương",
      "source": "Y209",
      "family": "Nguyên sử",
      "locator": "Chí Nguyên 25, tháng Giêng",
      "quote": "迓張文虎",
      "method": "https://zh.wikisource.org/wiki/元史/卷209",
      "stage": "search",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 1/1288.",
      "low": "1288-02-10",
      "high": "1288-03-10"
    },
    {
      "id": "A1",
      "title": "Ô Mã Nhi ra đón tiếp tế bằng đường biển",
      "source": "AN4",
      "family": "AN4",
      "locator": "Tháng Giêng năm Mậu Tý",
      "quote": "四日己丑",
      "method": "https://zh.wikisource.org/zh-hans/安南志略/卷四",
      "stage": "search",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 1/1288 · 4 己丑.",
      "low": "1288-02-13",
      "high": "1288-02-13"
    },
    {
      "id": "A2",
      "title": "Giao tranh ở Đa Ngư, nước xuống thì tản",
      "source": "AN4",
      "family": "AN4",
      "locator": "Tháng Giêng năm Mậu Tý",
      "quote": "十一日丙申",
      "method": "https://zh.wikisource.org/zh-hans/安南志略/卷四",
      "stage": "dayu",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 1/1288 · 11 丙申.",
      "low": "1288-02-20",
      "high": "1288-02-20"
    },
    {
      "id": "Y3",
      "title": "Mục chép trở về Vạn Kiếp và chấp thuận đề nghị rút",
      "source": "Y15",
      "family": "Nguyên sử",
      "locator": "Chí Nguyên 25, tháng hai",
      "quote": "二月丁巳",
      "method": "https://zh.wikisource.org/wiki/元史/卷015",
      "stage": "decision",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 2/1288 · 丁巳.",
      "low": "1288-03-12",
      "high": "1288-03-12"
    },
    {
      "id": "Y4",
      "title": "Lệnh cho Ô Mã Nhi và Phàn Tiếp dẫn thủy binh về trước",
      "source": "Y15",
      "family": "Nguyên sử",
      "locator": "Chí Nguyên 25, tháng hai",
      "quote": "壬午",
      "method": "https://zh.wikisource.org/wiki/元史/卷015",
      "stage": "order",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 2/1288 · 壬午.",
      "low": "1288-04-06",
      "high": "1288-04-06"
    },
    {
      "id": "A3",
      "title": "Kỵ binh hộ tống gặp trở ngại đường thủy, phải đổi đường",
      "source": "AN4",
      "family": "AN4",
      "locator": "Tháng ba năm Mậu Tý",
      "quote": "三日丁亥",
      "method": "https://zh.wikisource.org/zh-hans/安南志略/卷四",
      "stage": "escort",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 3/1288 · 3 丁亥.",
      "low": "1288-04-11",
      "high": "1288-04-11"
    },
    {
      "id": "A4",
      "title": "Thủy quân tới Trúc Động, Lưu Khuê giao chiến",
      "source": "AN4",
      "family": "AN4",
      "locator": "Tháng ba năm Mậu Tý",
      "quote": "七日辛卯",
      "method": "https://zh.wikisource.org/zh-hans/安南志略/卷四",
      "stage": "truc",
      "track": "Đạo thủy quân Nguyên",
      "place": "Trúc Động",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 3/1288 · 7 辛卯.",
      "low": "1288-04-15",
      "high": "1288-04-15"
    },
    {
      "id": "Y5",
      "title": "Mục ghi Thoát Hoan đưa quân về",
      "source": "Y15",
      "family": "Nguyên sử",
      "locator": "Chí Nguyên 25, tháng ba",
      "quote": "辛卯",
      "method": "https://zh.wikisource.org/wiki/元史/卷015",
      "stage": "land",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 3/1288 · 辛卯.",
      "low": "1288-04-15",
      "high": "1288-04-15"
    },
    {
      "id": "Y6",
      "title": "Thoát Hoan tới ải Nội Bàng, gặp chặn đánh",
      "source": "Y15",
      "family": "Nguyên sử",
      "locator": "Chí Nguyên 25, tháng ba",
      "quote": "甲午",
      "method": "https://zh.wikisource.org/wiki/元史/卷015",
      "stage": "inland",
      "track": "Đoàn Thoát Hoan",
      "place": "Nội Bàng",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 3/1288 · 甲午.",
      "low": "1288-04-18",
      "high": "1288-04-18"
    },
    {
      "id": "Y7",
      "title": "Mục tới Tư Minh, lệnh cho Áo Lỗ Xích dẫn quân về bắc",
      "source": "Y15",
      "family": "Nguyên sử",
      "locator": "Chí Nguyên 25, tháng ba",
      "quote": "壬寅",
      "method": "https://zh.wikisource.org/wiki/元史/卷015",
      "stage": "siming",
      "track": "Đoàn Thoát Hoan",
      "place": "Tư Minh",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 3/1288 · 壬寅.",
      "low": "1288-04-26",
      "high": "1288-04-26"
    },
    {
      "id": "B0",
      "title": "Thủy quân bị đánh chặn tại Bạch Đằng, cần xác định ngày",
      "source": "Y166",
      "family": "Nguyên sử",
      "locator": "Truyện Phàn Tiếp",
      "quote": "邀遮白藤江",
      "method": "https://zh.wikisource.org/wiki/元史/卷166",
      "stage": "battle",
      "track": "Đạo thủy quân Nguyên",
      "place": "Bạch Đằng",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Không gán ngày từ trích đoạn."
    },
    {
      "id": "B1",
      "title": "Nước triều xuống trong trận",
      "source": "Y166",
      "family": "Nguyên sử",
      "locator": "Truyện Phàn Tiếp",
      "quote": "潮下",
      "method": "https://zh.wikisource.org/wiki/元史/卷166",
      "stage": "tide",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Không gán ngày từ trích đoạn."
    },
    {
      "id": "B2",
      "title": "Thuyền của Phàn Tiếp mắc cạn",
      "source": "Y166",
      "family": "Nguyên sử",
      "locator": "Truyện Phàn Tiếp",
      "quote": "楫舟膠",
      "method": "https://zh.wikisource.org/wiki/元史/卷166",
      "stage": "stuck",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Không gán ngày từ trích đoạn."
    },
    {
      "id": "B3",
      "title": "Phàn Tiếp bị thương rồi bị bắt",
      "source": "Y166",
      "family": "Nguyên sử",
      "locator": "Truyện Phàn Tiếp",
      "quote": "鈎執",
      "method": "https://zh.wikisource.org/wiki/元史/卷166",
      "stage": "fan",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Không gán ngày từ trích đoạn."
    },
    {
      "id": "F1",
      "title": "Đến Bạch Đằng và giao chiến vào ngày Nhâm Thìn",
      "source": "F9",
      "family": "F9",
      "locator": "Hành trạng Phàn Tiếp",
      "quote": "三月壬辰至白藤江",
      "method": "https://zh.wikisource.org/wiki/傅與礪詩文集_(四庫全書本)/文集卷09",
      "stage": "battle",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 3/1288 · 壬辰.",
      "low": "1288-04-16",
      "high": "1288-04-16"
    },
    {
      "id": "F2",
      "title": "Mô tả triều xuống nhanh",
      "source": "F9",
      "family": "F9",
      "locator": "Hành trạng Phàn Tiếp",
      "quote": "潮水遽落",
      "method": "https://zh.wikisource.org/wiki/傅與礪詩文集_(四庫全書本)/文集卷09",
      "stage": "tide",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Không gán ngày từ trích đoạn."
    },
    {
      "id": "F3",
      "title": "Thuyền bị kẹt, không tiến lui được",
      "source": "F9",
      "family": "F9",
      "locator": "Hành trạng Phàn Tiếp",
      "quote": "舟不得進退",
      "method": "https://zh.wikisource.org/wiki/傅與礪詩文集_(四庫全書本)/文集卷09",
      "stage": "stuck",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Không gán ngày từ trích đoạn."
    },
    {
      "id": "T1",
      "title": "Quân Nguyên hội ở Bạch Đằng và bị đánh bại",
      "source": "TT5",
      "family": "TT5",
      "locator": "L700",
      "quote": "三月八日",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "stage": "battle",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 3/1288 · 8.",
      "low": "1288-04-16",
      "high": "1288-04-16"
    },
    {
      "id": "T2",
      "title": "Bố trí cọc trước đó, chưa rõ ngày",
      "source": "TT5",
      "family": "TT5",
      "locator": "L700",
      "quote": "先是",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "stage": "stakes",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Không gán ngày từ trích đoạn."
    },
    {
      "id": "T3",
      "title": "Khiêu chiến rồi giả lui",
      "source": "TT5",
      "family": "TT5",
      "locator": "L700",
      "quote": "佯北",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "stage": "feint",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 3/1288 · 8.",
      "low": "1288-04-16",
      "high": "1288-04-16"
    },
    {
      "id": "T4",
      "title": "Nước rút trong trận",
      "source": "TT5",
      "family": "TT5",
      "locator": "L700",
      "quote": "水落",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "stage": "tide",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 3/1288 · 8.",
      "low": "1288-04-16",
      "high": "1288-04-16"
    },
    {
      "id": "T5",
      "title": "Thuyền đối phương bị kẹt",
      "source": "TT5",
      "family": "TT5",
      "locator": "L700",
      "quote": "船盡膠",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "stage": "stuck",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 3/1288 · 8.",
      "low": "1288-04-16",
      "high": "1288-04-16"
    },
    {
      "id": "T6",
      "title": "Bắt Ô Mã Nhi",
      "source": "TT5",
      "family": "TT5",
      "locator": "L700",
      "quote": "獲烏馬兒",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "stage": "omar",
      "track": "Ô Mã Nhi",
      "place": "Bạch Đằng",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 3/1288 · 8.",
      "low": "1288-04-16",
      "high": "1288-04-16"
    },
    {
      "id": "T7",
      "title": "Ghi bắt Áo Lỗ Xích, còn tranh luận",
      "source": "TT5",
      "family": "TT5",
      "locator": "L700",
      "quote": "擒平章",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "stage": "aolu",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 3/1288 · 8.",
      "low": "1288-04-16",
      "high": "1288-04-16"
    },
    {
      "id": "T8",
      "title": "Ghi Văn Hổ đến, chưa đủ căn cứ đồng nhất đoàn thuyền",
      "source": "TT5",
      "family": "TT5",
      "locator": "L700",
      "quote": "及文虎至",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "stage": "zhang",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 3/1288 · 8.",
      "low": "1288-04-16",
      "high": "1288-04-16"
    },
    {
      "id": "T9",
      "title": "Thoát Hoan và A Thai rút, đoạn này không ghi riêng ngày khởi hành",
      "source": "TT5",
      "family": "TT5",
      "locator": "L700",
      "quote": "領眾遁",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "stage": "land",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Không gán ngày từ trích đoạn."
    },
    {
      "id": "T10",
      "title": "Hai vua trở về Long Hưng",
      "source": "TT5",
      "family": "TT5",
      "locator": "L700",
      "quote": "駕回龍興",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "stage": "return",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Không gán ngày từ trích đoạn."
    },
    {
      "id": "T11",
      "title": "Dâng tù binh tại Chiêu Lăng",
      "source": "TT5",
      "family": "TT5",
      "locator": "L700",
      "quote": "十七日",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "stage": "presentation",
      "track": "Ô Mã Nhi",
      "place": "Chiêu Lăng",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 3/1288 · 17.",
      "low": "1288-04-25",
      "high": "1288-04-25"
    },
    {
      "id": "T12",
      "title": "Hai vua về kinh",
      "source": "TT5",
      "family": "TT5",
      "locator": "L702",
      "quote": "二十七日",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "stage": "capital",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Tháng 3/1288 · 27.",
      "low": "1288-05-05",
      "high": "1288-05-05"
    },
    {
      "id": "W1",
      "title": "Vũ Hồng Liên thuật lại việc bắt Ô Mã Nhi từ sử liệu",
      "source": "ISEAS",
      "family": "ISEAS",
      "locator": "NSC Working Paper 25, tr. 46–47",
      "quote": "Omar Batur was captured",
      "method": "https://www.iseas.edu.sg/wp-content/uploads/pdfs/nscwps25.pdf#page=48",
      "stage": "omar",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Không gán ngày từ trích đoạn."
    },
    {
      "id": "W2",
      "title": "Đồng Má Ngựa, mẫu gỗ có khoảng hiệu chỉnh 1300–1420. Không dùng định ngày trận đánh.",
      "source": "INA",
      "family": "INA",
      "locator": "INA Annual 2010, tr. 48, bảng 3",
      "quote": "09.DMN-06",
      "method": "https://nauticalarch.org/wp-content/uploads/2016/02/INA-Annual-2010-1.pdf#page=50",
      "stage": "wood",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Không gán ngày từ trích đoạn."
    },
    {
      "id": "W3",
      "title": "Sử Ba Tư kể quân Thoát Hoan bị phục kích. Đoạn dẫn không đủ nhận diện lần xuất quân.",
      "source": "BA",
      "family": "BA",
      "locator": "Baldanza, tr. 27, dẫn Rashid al-Din",
      "quote": "Toghan’s army",
      "method": "https://www.cambridge.org/core/services/aop-cambridge-core/content/view/CD6E5A787696821ABFAFED6C47BC49A1/9781316440551c1_p15-48_CBO.pdf/brief_history_of_annan.pdf#page=13",
      "stage": "ambush",
      "track": "",
      "place": "",
      "verification": "Đã đọc đoạn nguồn, đối chiếu thủ công. Không gán ngày từ trích đoạn."
    },
    {
      "id": "GY1",
      "source": "Y209",
      "family": "Nguyên sử",
      "method": "https://zh.wikisource.org/wiki/元史/卷209",
      "locator": "Chí Nguyên 25, tháng Hai",
      "quote": "米十一萬三千餘石",
      "title": "Đoạn về A Bát Xích ghi thu hơn 113.000 thạch gạo.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GY2",
      "source": "Y209",
      "family": "Nguyên sử",
      "method": "https://zh.wikisource.org/wiki/元史/卷209",
      "locator": "Chí Nguyên 25, tháng Hai",
      "quote": "得米四萬餘石",
      "title": "Đoạn về Ô Mã Nhi ghi thu hơn 40.000 thạch.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GY3",
      "source": "Y209",
      "family": "Nguyên sử",
      "method": "https://zh.wikisource.org/wiki/元史/卷209",
      "locator": "Lời tướng ở Vạn Kiếp",
      "quote": "且天時已熱，恐糧盡師老",
      "title": "Trời đã nóng, lo hết lương và quân kiệt sức.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GY4",
      "source": "Y209",
      "family": "Nguyên sử",
      "method": "https://zh.wikisource.org/wiki/元史/卷209",
      "locator": "Hồi thuật tháng Chạp",
      "quote": "乃沉米於海，趨瓊州",
      "title": "Văn Hổ bỏ gạo xuống biển rồi đi Quỳnh Châu.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GY5",
      "source": "Y209",
      "family": "Nguyên sử",
      "method": "https://zh.wikisource.org/wiki/元史/卷209",
      "locator": "Sau đoạn hồi thuật",
      "quote": "風不得進",
      "title": "Gió cản đoàn Phí Củng Thìn. Đoàn Từ Khánh cũng trôi dạt.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GY6",
      "source": "Y129",
      "family": "Nguyên sử",
      "method": "https://zh.wikisource.org/wiki/元史/卷129",
      "locator": "Truyện Lai A Bát Xích",
      "quote": "會將士多疫不能進",
      "title": "Nhiều tướng sĩ mắc dịch, không tiến được.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GY7",
      "source": "Y129",
      "family": "Nguyên sử",
      "method": "https://zh.wikisource.org/wiki/元史/卷129",
      "locator": "Truyện Lai A Bát Xích",
      "quote": "所得關阨皆失守，乃議班師",
      "title": "Mất các cửa ải đã chiếm, rồi bàn việc rút quân.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GY8",
      "source": "Y15",
      "family": "Nguyên sử",
      "method": "https://zh.wikisource.org/wiki/元史/卷015",
      "locator": "Chí Nguyên 25, Nhâm Ngọ tháng Hai",
      "quote": "命烏馬兒、樊楫將水兵先還",
      "title": "Lệnh cho hai tướng đưa thủy quân về trước.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GY9",
      "source": "Y166",
      "family": "Nguyên sử",
      "method": "https://zh.wikisource.org/wiki/元史/卷166",
      "locator": "Truyện Phàn Tiếp",
      "quote": "楫與烏馬兒將舟師還",
      "title": "Ô Mã Nhi và Phàn Tiếp dẫn thủy quân trở về.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GY10",
      "source": "Y166",
      "family": "Nguyên sử",
      "method": "https://zh.wikisource.org/wiki/元史/卷166",
      "locator": "Truyện Phàn Tiếp",
      "quote": "賊鈎執毒殺之",
      "title": "Kể việc bắt rồi giết bằng độc, không ghi riêng ngày chết.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GY11",
      "source": "Y131",
      "family": "Nguyên sử",
      "method": "https://zh.wikisource.org/wiki/元史/卷131",
      "locator": "Truyện Áo Lỗ Xích",
      "quote": "奧魯赤轉戰以出",
      "title": "Áo Lỗ Xích đánh mở đường ra.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GA1",
      "source": "AN_SK",
      "family": "AN4",
      "method": "https://zh.wikisource.org/wiki/安南志略_%28四庫全書本%29/卷04",
      "locator": "Quyển 4, sau Trúc Động",
      "quote": "却由白藤江遇敵",
      "title": "Gặp đối phương khi đi đường sông Bạch Đằng.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GA2",
      "source": "AN_SK",
      "family": "AN4",
      "method": "https://zh.wikisource.org/wiki/安南志略_%28四庫全書本%29/卷04",
      "locator": "Quyển 4, trước khi lui",
      "quote": "地熱水濕糧匱",
      "title": "Đất nóng, nước ẩm, thiếu lương. Đoạn tiếp nói quân mệt.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GF1",
      "source": "F9",
      "family": "F9",
      "method": "https://zh.wikisource.org/wiki/傅與礪詩文集_(四庫全書本)/文集卷09",
      "locator": "Hành trạng Phàn Tiếp",
      "quote": "至竹洞賊復大至",
      "title": "Có giao chiến tại Trúc Động trước khi tới Bạch Đằng.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GF2",
      "source": "F9",
      "family": "F9",
      "method": "https://zh.wikisource.org/wiki/傅與礪詩文集_(四庫全書本)/文集卷09",
      "locator": "Sau đoạn bị bắt",
      "quote": "明年使者至求公等",
      "title": "Kể việc sứ giả đến vào năm sau.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GF3",
      "source": "F9",
      "family": "F9",
      "method": "https://zh.wikisource.org/wiki/傅與礪詩文集_(四庫全書本)/文集卷09",
      "locator": "Sau đoạn sứ giả tới",
      "quote": "公已被毒",
      "title": "Hành trạng cho rằng Phàn Tiếp bị đầu độc.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GX1",
      "source": "X251",
      "family": "X251",
      "method": "https://zh.wikisource.org/zh-hant/新元史/卷251",
      "locator": "Lời biểu được dẫn lại",
      "quote": "樊參政病卒",
      "title": "Lời biểu nói Phàn Tiếp chết bệnh.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GX2",
      "source": "X251",
      "family": "X251",
      "method": "https://zh.wikisource.org/zh-hant/新元史/卷251",
      "locator": "Lời biểu được dẫn lại",
      "quote": "烏馬兒參政途中舟覆",
      "title": "Lời biểu báo thuyền Ô Mã Nhi lật trên đường.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GT1",
      "source": "TT5",
      "family": "TT5",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "locator": "L700",
      "quote": "迎張文虎等粮船，不遇",
      "title": "Ghi đón thuyền lương Văn Hổ không gặp ở phần đầu mục trận đánh.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GT2",
      "source": "TT5",
      "family": "TT5",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "locator": "L700",
      "quote": "王已植樁於白藤",
      "title": "Hưng Đạo vương đã cho đóng cọc trước khi giao chiến.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GT3",
      "source": "TT5",
      "family": "TT5",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "locator": "L700",
      "quote": "挑戰佯北，賊眾來追",
      "title": "Ghi khiêu chiến, giả thua rồi bị đuổi theo.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GT4",
      "source": "TT5",
      "family": "TT5",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "locator": "L700",
      "quote": "擒平章奥魯赤",
      "title": "Ghi bắt được Áo Lỗ Xích.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GT5",
      "source": "TT5",
      "family": "TT5",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "locator": "L712",
      "quote": "夜鑽船沉水",
      "title": "Mục tháng Hai âm lịch 1289 thuật việc đục thuyền ban đêm.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "GT6",
      "source": "TT5",
      "family": "TT5",
      "method": "https://zh.wikisource.org/w/index.php?oldid=2060893",
      "locator": "L700",
      "quote": "文虎粮船閣樁上",
      "title": "Ở đoạn sau, sử Việt kể thuyền lương Văn Hổ vướng cọc.",
      "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."
    },
    {
      "id": "DM02",
      "source": "Kimura",
      "family": "INA",
      "method": "https://doi.org/10.1111/1095-9270.12033",
      "locator": "Bảng 1 · Wk-25595",
      "quote": "09.DMN-02",
      "title": "Tuổi vòng gỗ · 68.2% 1280–1390 · 95.4% 1270–1390",
      "verification": "Đọc hai dải năm hiệu chỉnh công bố. Không gán thành ngày đóng cọc."
    },
    {
      "id": "DM05",
      "source": "Kimura",
      "family": "INA",
      "method": "https://doi.org/10.1111/1095-9270.12033",
      "locator": "Bảng 1 · Wk-25596",
      "quote": "09.DMN-05",
      "title": "Tuổi vòng gỗ · 68.2% 1295–1390 · 95.4% 1280–1400",
      "verification": "Đọc hai dải năm hiệu chỉnh công bố. Không gán thành ngày đóng cọc."
    },
    {
      "id": "DM06",
      "source": "Kimura",
      "family": "INA",
      "method": "https://doi.org/10.1111/1095-9270.12033",
      "locator": "Bảng 1 · Wk-25597",
      "quote": "09.DMN-06",
      "title": "Tuổi vòng gỗ · 68.2% 1315–1410 · 95.4% 1300–1420",
      "verification": "Đọc hai dải năm hiệu chỉnh công bố. Không gán thành ngày đóng cọc."
    },
    {
      "id": "DM07",
      "source": "Kimura",
      "family": "INA",
      "method": "https://doi.org/10.1111/1095-9270.12033",
      "locator": "Bảng 1 · Wk-25598",
      "quote": "09.DMN-07",
      "title": "Tuổi vòng gỗ · 68.2% 1280–1390 · 95.4% 1270–1400",
      "verification": "Đọc hai dải năm hiệu chỉnh công bố. Không gán thành ngày đóng cọc."
    }
  ],
  "links": [
    {
      "id": "L1",
      "from": "Y4",
      "to": "B0",
      "kind": "not_after",
      "source": "Y15",
      "locator": "Chí Nguyên 25, tháng hai",
      "quote": "壬午",
      "verification": "Lệnh rút có trước hoặc cùng ngày với trận khi rút"
    },
    {
      "id": "L2",
      "from": "A4",
      "to": "B0",
      "kind": "not_after",
      "source": "AN4",
      "locator": "Tháng ba năm Mậu Tý",
      "quote": "七日辛卯",
      "verification": "Theo thứ tự Trúc Động rồi Bạch Đằng trong AN4"
    },
    {
      "id": "L3",
      "from": "B0",
      "to": "B1",
      "kind": "same",
      "source": "Y166",
      "locator": "Truyện Phàn Tiếp",
      "quote": "邀遮白藤江",
      "verification": "Giả định con triều trong cùng ngày giao chiến"
    },
    {
      "id": "L4",
      "from": "B1",
      "to": "B2",
      "kind": "same",
      "source": "Y166",
      "locator": "Truyện Phàn Tiếp",
      "quote": "潮下",
      "verification": "Thuyền kẹt trong lần nước xuống ấy"
    },
    {
      "id": "L5",
      "from": "B2",
      "to": "B3",
      "kind": "same",
      "source": "Y166",
      "locator": "Truyện Phàn Tiếp",
      "quote": "楫舟膠",
      "verification": "Thử việc bị bắt trong cùng ngày giao chiến"
    },
    {
      "id": "L6",
      "from": "F1",
      "to": "F2",
      "kind": "same",
      "source": "F9",
      "locator": "Hành trạng Phàn Tiếp",
      "quote": "三月壬辰至白藤江",
      "verification": "Cùng ngày theo đoạn hành trạng"
    },
    {
      "id": "L7",
      "from": "F1",
      "to": "F3",
      "kind": "same",
      "source": "F9",
      "locator": "Hành trạng Phàn Tiếp",
      "quote": "三月壬辰至白藤江",
      "verification": "Cùng ngày theo đoạn hành trạng"
    },
    {
      "id": "L8",
      "from": "T2",
      "to": "T1",
      "kind": "not_after",
      "source": "TT5",
      "locator": "L700",
      "quote": "先是",
      "verification": "Cọc có trước khi giao chiến, có thể cùng ngày"
    },
    {
      "id": "L9",
      "from": "T1",
      "to": "T10",
      "kind": "not_after",
      "source": "TT5",
      "locator": "L700",
      "quote": "三月八日",
      "verification": "Theo thứ tự ghi trong đoạn Toàn thư"
    },
    {
      "id": "L10",
      "from": "T10",
      "to": "T11",
      "kind": "not_after",
      "source": "TT5",
      "locator": "L700",
      "quote": "駕回龍興",
      "verification": "Theo thứ tự ghi trong đoạn Toàn thư"
    },
    {
      "id": "L11",
      "from": "T11",
      "to": "T12",
      "kind": "not_after",
      "source": "TT5",
      "locator": "L700",
      "quote": "十七日",
      "verification": "Lễ dâng tù binh trước khi về kinh"
    },
    {
      "id": "L12",
      "from": "T1",
      "to": "T11",
      "kind": "not_after",
      "source": "TT5",
      "locator": "L700",
      "quote": "三月八日",
      "verification": "Bị đánh bại trước lễ dâng tù binh"
    },
    {
      "id": "S0_F1",
      "from": "B0",
      "to": "F1",
      "kind": "same",
      "scenario": "Theo hành trạng",
      "basis": "B0 F1"
    },
    {
      "id": "S1_T1",
      "from": "B0",
      "to": "T1",
      "kind": "same",
      "scenario": "Theo Toàn thư",
      "basis": "B0 T1"
    },
    {
      "id": "S2_T1",
      "from": "B0",
      "to": "T1",
      "kind": "same",
      "scenario": "Kiểm tra đồng thời",
      "basis": "B0 T1"
    },
    {
      "id": "S2_F1",
      "from": "B0",
      "to": "F1",
      "kind": "same",
      "scenario": "Kiểm tra đồng thời",
      "basis": "B0 F1"
    }
  ]
}
```

## de-v2.json

```json
{
  "rubric": "neo-100-v1",
  "questions": [
    {
      "id": "R01",
      "claim": "Thiếu tiếp tế đường biển là nguyên nhân duy nhất dẫn tới quyết định rút quân.",
      "refs": [
        "Y1",
        "Y3",
        "GY1",
        "GY2",
        "GY3",
        "GY4",
        "GY5",
        "GY6",
        "GY7",
        "GA2"
      ],
      "alternative": "Lương, sức khỏe, thời tiết và việc mất cửa ải có thể cùng tác động."
    },
    {
      "id": "R02",
      "claim": "Bệnh trong quân là một yếu tố khiến quân Nguyên phải tính chuyện rút.",
      "refs": [
        "GY3",
        "GY6",
        "GY7",
        "GA2",
        "Y3"
      ],
      "alternative": "Bệnh có thể chỉ được ghi với một bộ phận quân, chưa rõ tác động đến quyết định chung."
    },
    {
      "id": "R03",
      "claim": "Thoát Hoan ra lệnh cho thủy quân rút trước.",
      "refs": [
        "Y4",
        "GY8",
        "GY9",
        "GA1",
        "GA2",
        "GT1"
      ],
      "alternative": "Một lệnh rút chung vẫn có thể đi kèm nhiệm vụ phụ tại cửa sông."
    },
    {
      "id": "R04",
      "claim": "Ngày giao chiến tại Bạch Đằng, thủy quân Nguyên còn tìm thuyền lương.",
      "refs": [
        "GY8",
        "GY9",
        "GT1",
        "GT6",
        "GA1",
        "Y2",
        "A1",
        "T1",
        "T8"
      ],
      "alternative": "Chi tiết đón lương có thể thuộc đợt trước hoặc một nhiệm vụ trong lúc rút."
    },
    {
      "id": "R05",
      "claim": "Đích thân Văn Hổ có mặt tại Bạch Đằng vào ngày giao chiến.",
      "refs": [
        "GT1",
        "GT6",
        "GY4",
        "GY5",
        "Y1",
        "T8",
        "T1"
      ],
      "alternative": "Có thể nhắc một đoàn khác hoặc kể lại một chuyến đã diễn ra trước đó."
    },
    {
      "id": "R06",
      "claim": "Quân Trần chuẩn bị trận địa cọc trước trận Bạch Đằng.",
      "refs": [
        "GT2",
        "GT6",
        "B1",
        "B2",
        "F2",
        "F3",
        "DM02",
        "DM05",
        "DM06",
        "DM07"
      ],
      "alternative": "Một số cọc có thể thuộc thời điểm hoặc công năng khác."
    },
    {
      "id": "R07",
      "claim": "Cả bốn cọc được lấy mẫu trong bảng 1 đều đã được sử dụng từ năm 1288.",
      "refs": [
        "GT2",
        "DM02",
        "DM05",
        "DM06",
        "DM07"
      ],
      "alternative": "Các cọc có thể thuộc nhiều lần xây dựng, hoặc chưa rõ địa tầng."
    },
    {
      "id": "R08",
      "claim": "Quân Trần có động tác giả lui tại Bạch Đằng.",
      "refs": [
        "GT3",
        "B0",
        "B1",
        "F1",
        "F2",
        "T3",
        "T4"
      ],
      "alternative": "Đợt rút cục bộ có thể được diễn giải thành nghi binh sau trận."
    },
    {
      "id": "R09",
      "claim": "Trận Trúc Động là một bước định trước trong kế dẫn dụ tới Bạch Đằng.",
      "refs": [
        "A3",
        "A4",
        "GF1",
        "GA1",
        "GT3",
        "F1",
        "T3"
      ],
      "alternative": "Có thể là cuộc truy kích bị đẩy lui, còn kế giả lui chỉ diễn ra tại Bạch Đằng."
    },
    {
      "id": "R10",
      "claim": "Áo Lỗ Xích từng bị bắt trong trận.",
      "refs": [
        "GT4",
        "Y7",
        "GY11",
        "T1"
      ],
      "alternative": "Một người có thể thoát sau khi bị bắt, hoặc người chép có thể nhầm danh tính."
    },
    {
      "id": "R11",
      "claim": "Phàn Tiếp chết ngay tại Bạch Đằng trong ngày giao chiến.",
      "refs": [
        "B3",
        "GY10",
        "GF2",
        "GF3",
        "GX1"
      ],
      "alternative": "Truyện có thể thuật gọn nhiều việc cách nhau một thời gian."
    },
    {
      "id": "R12",
      "claim": "Phàn Tiếp chết do bị đầu độc.",
      "refs": [
        "B3",
        "GY10",
        "GF2",
        "GF3",
        "GX1"
      ],
      "alternative": "Lời biểu cho rằng ông chết bệnh. Cần phân biệt ngày chết và nguyên nhân chết."
    },
    {
      "id": "R13",
      "claim": "Thuyền đưa Ô Mã Nhi về bị cố ý đánh chìm.",
      "refs": [
        "T6",
        "GT5",
        "GX2"
      ],
      "alternative": "Một bản báo thuyền lật chưa phân biệt được tai nạn và chủ ý."
    }
  ]
}
```

## phieu-v2.json

```json
{
  "rubric": "neo-100-v1",
  "input": "15ba2aef92d5eefa6b08b39f0caefe128dbf8f114882406ee259b164b84cf739",
  "reviewer": "",
  "answers": {
    "R01": {
      "support": [],
      "against": [],
      "marks": {
        "T1": null,
        "T2": null,
        "T3": null,
        "T4": null,
        "T5": null,
        "K1": null,
        "K2": null,
        "K3": null,
        "K4": null,
        "K5": null
      }
    },
    "R02": {
      "support": [],
      "against": [],
      "marks": {
        "T1": null,
        "T2": null,
        "T3": null,
        "T4": null,
        "T5": null,
        "K1": null,
        "K2": null,
        "K3": null,
        "K4": null,
        "K5": null
      }
    },
    "R03": {
      "support": [],
      "against": [],
      "marks": {
        "T1": null,
        "T2": null,
        "T3": null,
        "T4": null,
        "T5": null,
        "K1": null,
        "K2": null,
        "K3": null,
        "K4": null,
        "K5": null
      }
    },
    "R04": {
      "support": [],
      "against": [],
      "marks": {
        "T1": null,
        "T2": null,
        "T3": null,
        "T4": null,
        "T5": null,
        "K1": null,
        "K2": null,
        "K3": null,
        "K4": null,
        "K5": null
      }
    },
    "R05": {
      "support": [],
      "against": [],
      "marks": {
        "T1": null,
        "T2": null,
        "T3": null,
        "T4": null,
        "T5": null,
        "K1": null,
        "K2": null,
        "K3": null,
        "K4": null,
        "K5": null
      }
    },
    "R06": {
      "support": [],
      "against": [],
      "marks": {
        "T1": null,
        "T2": null,
        "T3": null,
        "T4": null,
        "T5": null,
        "K1": null,
        "K2": null,
        "K3": null,
        "K4": null,
        "K5": null
      }
    },
    "R07": {
      "support": [],
      "against": [],
      "marks": {
        "T1": null,
        "T2": null,
        "T3": null,
        "T4": null,
        "T5": null,
        "K1": null,
        "K2": null,
        "K3": null,
        "K4": null,
        "K5": null
      }
    },
    "R08": {
      "support": [],
      "against": [],
      "marks": {
        "T1": null,
        "T2": null,
        "T3": null,
        "T4": null,
        "T5": null,
        "K1": null,
        "K2": null,
        "K3": null,
        "K4": null,
        "K5": null
      }
    },
    "R09": {
      "support": [],
      "against": [],
      "marks": {
        "T1": null,
        "T2": null,
        "T3": null,
        "T4": null,
        "T5": null,
        "K1": null,
        "K2": null,
        "K3": null,
        "K4": null,
        "K5": null
      }
    },
    "R10": {
      "support": [],
      "against": [],
      "marks": {
        "T1": null,
        "T2": null,
        "T3": null,
        "T4": null,
        "T5": null,
        "K1": null,
        "K2": null,
        "K3": null,
        "K4": null,
        "K5": null
      }
    },
    "R11": {
      "support": [],
      "against": [],
      "marks": {
        "T1": null,
        "T2": null,
        "T3": null,
        "T4": null,
        "T5": null,
        "K1": null,
        "K2": null,
        "K3": null,
        "K4": null,
        "K5": null
      }
    },
    "R12": {
      "support": [],
      "against": [],
      "marks": {
        "T1": null,
        "T2": null,
        "T3": null,
        "T4": null,
        "T5": null,
        "K1": null,
        "K2": null,
        "K3": null,
        "K4": null,
        "K5": null
      }
    },
    "R13": {
      "support": [],
      "against": [],
      "marks": {
        "T1": null,
        "T2": null,
        "T3": null,
        "T4": null,
        "T5": null,
        "K1": null,
        "K2": null,
        "K3": null,
        "K4": null,
        "K5": null
      }
    }
  }
}
```

Điền phiếu trên. Không đưa các giả thuyết alternative vào trường support.
