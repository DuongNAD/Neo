# Neo nên hỏi gì, suy được gì và chấm thế nào?

Ghi ngày 25/12/2026. [Bản kiểm định](kiem-dinh.md) ghi những gì đã đo. Trang này giải thích các lựa chọn kỹ thuật và đề xuất phép thử kế tiếp. Các ngưỡng thử dưới đây chưa được hiệu chỉnh cho người đi chơi ở Việt Nam.

## 1. Tìm đúng nơi có đủ để kể lại cả ngày?

**Chưa đủ.** Hai người cùng ghé một địa đạo có thể đi hai đường về, gặp những người khác nhau và có lý do khác nhau. Biết đúng địa đạo giúp kiểm tra lối ra, giờ mở cửa và quãng đường. Việc người đi đã gặp ai hoặc đã nghĩ gì cần căn cứ riêng.

Một ví dụ từ [chuyến Vịnh Mốc](cham-diem.md#thử-mù-lần-hai) cho thấy nên tách một cảnh thành từng ý.

| Ý muốn viết | Căn cứ đủ cho ý nào? | Cách ghi |
|---|---|---|
| Người kể đi xuống một đoạn tối và hẹp | Lời kể đã có hai đặc điểm ấy | Giữ mã K và câu gốc |
| Đó là địa đạo Vịnh Mốc | Nhiều dấu hiệu và kết quả xếp hạng | Ghi là giả thuyết về nơi đến |
| Một lối ra thông ra biển | Có thể kiểm bằng sơ đồ hoặc nguồn nói rõ lối ra | Ghi đặc điểm của nơi đó kèm nguồn T |
| Người kể đã ra đúng lối ấy và nhìn thấy biển | Trang du lịch chỉ chứng minh có lối ra | Để mở cho tới khi có lời kể hoặc ảnh phù hợp |
| Người kể đi vì muốn hiểu chiến tranh | Cần người đi xác nhận động cơ | Để ở phần giả thuyết, không đưa vào phần đã biết |

[Min và cộng sự, FActScore, 2023](https://aclanthology.org/2023.emnlp-main.741/) tách văn bản thành những khẳng định nhỏ để đo phần được nguồn hỗ trợ. [Liu và cộng sự, 2023](https://aclanthology.org/2023.findings-emnlp.467/) tách việc có đủ trích dẫn khỏi việc mỗi trích dẫn có thực sự hỗ trợ câu đi kèm. Áp dụng cho Neo, cần chấm theo **hai chiều**.

- Từ đáp án sang báo cáo, tính số việc thật được nêu đủ, một phần, bỏ qua và nói trái. Giữ `neo grade` để so với điểm cũ.
- Từ báo cáo sang căn cứ, tách từng điều máy khẳng định. Đếm riêng có căn cứ, thiếu căn cứ, bị bác bỏ và chưa thể kiểm. Một đáp án không ghi món ăn chưa đủ để bảo máy kể sai món.
- Trong phần đã suy ra, tách ý có sẵn trong đầu vào khỏi ý mới được người đi xác nhận. Báo cả số câu khẳng định và số câu còn bỏ ngỏ, để một bản im lặng không thắng chỉ vì ít sai.

**Cách so rẻ nhất** là dùng cùng một đáp án để chấm bản chỉ xếp lại lời kể theo giờ và bản Neo đầy đủ. Đo phần việc mới tìm đúng, phần khẳng định sai tăng thêm và chi phí. Lặp với nơi đến được cung cấp sẵn để tách lỗi tìm nơi khỏi lỗi kể chuyện.

## 2. Khi nào nên nói chưa biết?

Có hai câu riêng. Nơi nào đứng đầu **trong các nơi đang xét**? Có đủ căn cứ để tin nơi thật nằm trong đó? `core.infer` chỉ chuẩn hoá các lựa chọn còn lại. Một danh sách còn duy nhất một nơi cho nó 100% dù cả danh sách có thể sai. Nhánh `route.ELSEWHERE` dành cho một **điểm ghé thêm** chưa rõ tên. Nó không dành xác suất cho một **đích chính** chưa biết.

[Geifman và El-Yaniv, 2017](https://arxiv.org/abs/1705.08500) xem xét sự đánh đổi giữa tỷ lệ câu được trả lời và tỷ lệ sai trong các câu đã trả lời. Với Neo, thử như sau.

1. Ghi nơi thật có trong danh sách ban đầu, có được đề xuất thêm, còn sau lọc thời gian và thời tiết, rồi xếp hạng mấy. Dùng mã chuẩn và danh sách tên tương đương đã khoá trước. Ghi riêng đúng trong bán kính 10 km.
2. Ở mỗi ngưỡng 50%, 80%, 95%, báo số vụ máy chọn một nơi trên tổng số vụ, cùng số sai trên số đã chọn. Nếu không chọn vụ nào, tỷ lệ sai để trống. Đây là các mốc khảo sát.
3. Thử cặp cùng lời kể khi giữ và khi gỡ mã nơi thật. Với bản có AI, ghi riêng số lần đề xuất lại được nơi đã gỡ. Nếu có tên khác cùng một địa điểm, chạy thêm lượt gỡ cả nhóm tên.
4. Khi không nơi nào giải thích được dấu hiệu quan trọng, hoặc thứ hạng phụ thuộc một nguồn, trình bày các nơi cạnh tranh và bằng chứng còn thiếu. Đo cả số lần từ chối nhầm khi bằng chứng thực ra đủ.

**Cách đọc điểm.** “Máy nói 80%” chỉ được kiểm bằng nhiều dự đoán tương tự có đáp án. Để kiểm hạng nhất, đặt `p` bằng điểm của nơi đầu bảng, `y` bằng 1 nếu đúng và 0 nếu sai. Tính Brier bằng trung bình `(p − y)²`. Cùng tập chuyến thì càng nhỏ càng tốt. Vẫn phải kèm số chuyến, mức tin trung bình và tỷ lệ đúng trong từng nhóm, vì Brier còn phản ánh khả năng phân biệt các vụ dễ và khó. Xem [Guo và cộng sự, 2017](https://proceedings.mlr.press/v70/guo17a.html) và [giải thích của scikit-learn](https://scikit-learn.org/stable/modules/calibration.html).

**Chưa nên chỉnh `BLEND` để tăng số câu đúng đầu.** Trong [`story.average`](../src/neo_timeline/story.py), với `k` lựa chọn cụ thể, mỗi điểm mới bằng `(1 − b)/(k + 1) + b × điểm trung bình`. Hiệu của hai điểm chỉ bị nhân với `b`. Khi `b > 0`, thứ tự giữa các lựa chọn cụ thể giữ nguyên. Việc này có thể đổi nhãn “chưa ngã ngũ”, cách kể và độ tin. Muốn sửa một lựa chọn bị xếp sai cần cải thiện bằng chứng, danh sách lựa chọn hoặc cách chấm. Chỉ thử `b` trên tập chỉnh, giữ nguyên phiếu gốc và đánh giá xác suất cả phần “chưa biết”.

## 3. Khi thiếu giờ về thì có dựng được chuyến đi?

| Dữ liệu | Bản đã kiểm tra xử lý ra sao | Điều còn phải giữ mở |
|---|---|---|
| Có ngày, giờ đi và giờ về đến nhà | `trip.build_case` dùng khung giờ đã kể | Giờ rời điểm cuối còn phụ thuộc đường về |
| Có ngày, giờ đi và giờ bắt đầu quay về | `quay_ve` cho phép tính giờ về dựa trên quãng đường, `investigate` dùng `trip.finish` | Đây là ước lượng theo nơi đầu bảng |
| Kể theo buổi | `trip.told_parts` nhận một số mẫu, dùng giờ tạm và dung sai | “Tối” có thể khác nhau giữa người kể |
| Có giờ đi, thiếu cả hai mốc về và không nhận ra buổi về | `trip.timed` chưa nhận vụ | Vẫn có thể kiểm các sự việc trước mốc cuối đã thấy |

Đề xuất dùng [mạng ràng buộc thời gian của Dechter, Meiri và Pearl](https://doi.org/10.1016/0004-3702(91)90006-6) cho phần còn thiếu. Mỗi lần ghé có một giờ đến, một giờ rời và mã riêng. Cùng một địa điểm ghé hai lần phải có hai cặp mốc. Quan hệ “đi từ A sang B mất 30–50 phút” là `30 ≤ đến_B − rời_A ≤ 50`. Cho phép tách nhóm khi hai người có mốc khác nhau.

Ví dụ giả định, rời A lúc 10:00–10:15 thì tới B trong 10:30–11:05. Nếu ảnh xác nhận đã đứng ở B lúc 10:45 thì thu hẹp giờ tới còn 10:30–10:45. Không thể từ đó suy ra giờ về nhà. Nếu ảnh nói 10:20, cần kiểm lại đồng hồ, điểm chụp và khoảng di chuyển trước khi coi mâu thuẫn là lời kể sai.

Thử bằng cách che lần lượt giờ về nhà, cả hai mốc về, rồi cả giờ đi. Chấm tỷ lệ chạy được, độ rộng và tỷ lệ khoảng giờ chứa mốc thật. Không lấy chính giờ máy tự điền làm bằng chứng để loại nơi. Bài thử thứ tự có thể học cách đặt câu hỏi trước/sau từ [TORQUE, 2020](https://aclanthology.org/2020.emnlp-main.88/), dù dữ liệu của họ là tin tiếng Anh.

## 4. Có nên thêm các điểm dừng thường gặp?

Dùng lịch trình phổ biến để **gợi ý kiểm tra**. Chỉ nêu “có thể ghé” nếu còn đủ thời gian và có đường đi hợp lý. Nếu chỉ dựa vào tour mẫu, không nâng thành sự kiện của chuyến đi. Điểm dừng ở ngoài tuyến của kịch bản thứ hai cũng không được chuyển sang chỉ vì đã tìm thấy ở kịch bản đầu.

- [Qi và cộng sự, bảng 2, trang 9](https://discovery.ucl.ac.uk/10178712/1/accepted%20version%20Qi%20et%20al.%202023.pdf) khảo sát 417 khách ở Lishui, Nam Kinh. Tỷ lệ chuỗi dài 2, 3, 4, 5 chặng là 52,28%, 36,45%, 9,59%, 1,68%. Neo quy đổi thành 1–4 điểm tham quan. Bảng này còn cho 55,01% có thời gian trung bình mỗi chặng dưới 30 phút và thêm 29,07% từ 30 phút đến dưới một giờ. Hệ số `HOP = 1.6` là lựa chọn của Neo.
- [Nghiên cứu mạng du lịch Đông Nam Á, 2025, mục 3 và bảng 12](https://www.mdpi.com/2073-431X/14/1/27) có 143.489 đánh giá tại Việt Nam, trên 25 điểm phổ biến. Mạng vô hướng nối các nơi có chung người đánh giá. Nó giúp nghĩ ra ứng viên, nhưng thiếu căn cứ để suy ra thứ tự, cùng ngày hay số điểm mỗi ngày của khách nội địa.

Vì vậy, tạm giữ hệ số hiện tại làm đối chứng. Trong nhật ký Việt Nam, ghi tách **điểm tham quan**, **dừng kỹ thuật** như đổi xe và **lần ghé lại**. Đếm cả chuyến trên bốn điểm để biết mô hình bỏ sót bao nhiêu. So ba bản cùng đầu vào và ngân sách, gồm tắt lịch trình, chỉ gợi câu hỏi và đưa điểm dừng vào cảnh với nhãn đoán. Báo số điểm mới xác nhận đúng, số bị bác bỏ và số chưa thể xác minh trên mỗi chuyến.

## 5. Hỏi một câu hay tìm thêm một trang?

**Cập nhật 26/12.** Đã [thử chọn một câu trên chuyến giả lập](hoi-mot-cau.md), đối chiếu cả số lần sửa đúng và làm sai. [Mở lại các phương án](mo-rong.md) khi câu trả lời không khớp chưa cải thiện kết quả. [Hỏi hướng](hoi-huong.md) giúp chọn ba nơi trong mô phỏng nếu người đi nhớ đủ sát. Đây là các phép đo riêng về nơi đến. Phép so với tra cứu và người trả lời thật bên dưới vẫn còn mở.

Khi hai nơi còn khó phân biệt, hỏi một điều người đi có thể nhớ mà hai giả thuyết cho câu trả lời khác nhau. Chẳng hạn “Bạn đổi xe ở đâu?” Khi nơi đã rõ, hỏi đoạn giữa hai mốc có thật. Chấp nhận “không nhớ”. Chỉ đưa câu hỏi cho người kể trước khi họ xem danh sách nơi máy đoán.

[Hope, Mullis và Gabbert, 2013](https://researchportal.port.ac.uk/en/publications/who-what-when-using-a-timeline-technique-to-facilitate-recall-of-/) thấy lợi ích của việc sắp ký ức theo thời gian trong thí nghiệm nhân chứng. [Nghiên cứu so sánh Anh và Liban](https://www.open-access.bcu.ac.uk/14960/1/Culture_and_the_Timeline_Technique_-_Accepted.pdf) cho thấy kết quả thay đổi theo nhóm. Hiệu quả với nhật ký du lịch tiếng Việt vẫn cần đo.

Giữ nguyên mã, nguồn ban đầu và ngân sách. Từ cùng trạng thái, so ba nhánh độc lập trên tập chỉnh.

| Nhánh | Thông tin bổ sung | Câu hỏi cần trả lời |
|---|---|---|
| Chạy lại | Không thêm gì | Dao động tự nhiên là bao nhiêu? |
| Tra cứu | Một lượt tra theo điểm khác biệt | Có thêm bằng chứng độc lập và đổi hạng đúng không? |
| Hỏi | Một câu trả lời thật, ghi nguyên văn | Thêm được bao nhiêu việc đúng ngoài các việc được nói thẳng? |

Tách hiệu quả trực tiếp và suy rộng bằng cách gắn nhãn các việc câu trả lời vừa tiết lộ. Chấm lại **cả hai bản** trên cùng tập việc chưa tiết lộ. Đo riêng tỷ lệ “không nhớ”, số phút người kể phải bỏ ra và những việc trước đúng sau sai. `neo answer` thêm file vào thư mục, nên sao chép bộ manh mối sang thư mục làm việc riêng trước khi thử nhánh này.

## 6. Chấm bằng AI đến đâu thì dừng?

Chín phiếu trong `grade.py` cùng một model. [Zheng và cộng sự, 2023](https://papers.nips.cc/paper_files/paper/2023/hash/91f18a1287b398d378ef22505bf41832-Abstract-Datasets_and_Benchmarks.html) mô tả thiên lệch do vị trí, độ dài, xu hướng ưu ái đầu ra của chính model và giới hạn suy luận. Không thể dùng sự đồng thuận làm đáp án thật.

Đề xuất để người biết chuyện duyệt tất cả khẳng định bị bác bỏ và các trường hợp phiếu chia rẽ, cộng một mẫu ngẫu nhiên từ nhóm đồng thuận. Che tên model và phiên bản. Chốt tiêu chí trước khi chấm, lưu cả phiếu gốc và quyết định duyệt. Nếu hai bản cùng lặp lại một chi tiết sai, thêm ca kiểm thử cho chi tiết đó ở tập chỉnh.

## 7. Cần bao nhiêu chuyến mới quyết định được?

Giữ mốc thử hiện tại để phát hiện lỗi lớn. Nếu tạm giả định các chuyến độc lập và cùng cách lấy mẫu, [khoảng Wilson 95%](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm) cho 5/10 là khoảng 23,7–76,3%, cho 7/10 là 39,7–89,2%. Mười chuyến chỉ cho quyết định sơ bộ. Nhiều lượt cùng chuyến hữu ích để đo độ lặp lại, vẫn chỉ có một chuyến.

Xem [quy trình thử mù](thu-mu.md) để chuẩn bị dữ liệu, chấm hai mốc và giữ riêng những điều chưa xác định.
