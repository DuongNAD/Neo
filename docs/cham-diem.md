# Cách chấm điểm

**Chấm nhận định khi chưa có đáp án.** Dùng [hai thang 100](thang-diem-100.md) và [đề chấm độc lập](de-bai-ai-neo.md). Xem [lượt mẫu Bạch Đằng](ket-qua-cham-1288.md). Phần dưới đánh giá kết quả bằng đáp án có sẵn.

**Cập nhật ngày 26/12/2026.** [Thử hỏi một câu](hoi-mot-cau.md) đo thay đổi thứ hạng và các lần đoán sai dù đạt 80% trên hai đợt giả lập, mỗi đợt 800 chuyến. [Đợt trước](kiem-dinh-2026-12-26.md) đo độ tin ở từng ngưỡng và đối chiếu 100 sự việc từ sáu chuyến đã có bảng điểm. [Đợt đầu](kiem-dinh.md) ghi riêng bốn hồ sơ mù đầu tiên. Các bảng dưới đây giữ theo phiên bản khi đo. Xem [quy trình thử mù](thu-mu.md) để chấm chuyến mới.

Một câu trả lời nghe hợp lý chưa chắc đúng. Neo được chấm trên những vụ đã biết đáp án, theo ba bậc từ dễ làm đến khó làm nhất.

| Bậc | Đáp án từ đâu | Cho biết gì | Tình trạng |
|---|---|---|---|
| 1. Chuyến đi giả lập | Máy tạo ra | Phép tính có chạy đúng, xác suất có đáng tin không | Đã chạy 400 chuyến mỗi kiểu |
| 2. Chuyến đi thật | Người đi xác nhận | Máy có dùng được ngoài đời không | 2 chuyến do người đi xác nhận, đều đã dùng để chỉnh; 9 chuyến và 8 chuyện ngắn lấy từ blog. Chưa đủ để kết luận, chưa có tập chấm riêng |
| 3. [Bộ thử Toàn thư](toan-thu.md) | Sử liệu | Dữ kiện có đủ để suy năm và có mâu thuẫn không? | Đã kiểm tra tách dữ kiện và [thử che năm trên tiêu đề](toan-thu.md#thử-trên-tiêu-đề-ngày-26122026), chưa chấm mù trên quan hệ do người đọc gán |

## Bậc 1: chuyến đi giả lập

Máy chọn một điểm xuất phát, một ngày và một nơi, rồi "kể lại" như người thật: độ cao làm tròn, giờ lệch ngẫu nhiên. Riêng độ cao và giờ đi, mỗi thứ có 5% khả năng bị nhớ nhầm hẳn. Neo chỉ thấy lời kể và phải đoán lại nơi đó trong 632 nơi. Bậc này chỉ thử phần tính toán, **không thử AI**.

Kết quả gộp bốn lượt `uv run neo score --trips 100`, với `--seed` từ 1 đến 4. Nơi đến được bốc theo hai kiểu, vì mức nổi tiếng dùng để bốc cũng chính là mức Neo dùng để đoán:

| Manh mối | Đúng ngay | Trong 3 nơi đầu | Trong nhóm 80% | Cỡ nhóm 80% | Lệch |
|---|---|---|---|---|---|
| **Bốc theo mức nổi tiếng (lạc quan)** | | | | | |
| Cách đơn giản: lấy nơi khớp nhất về độ cao | 7% | 7% | | | 552 km |
| Chỉ độ cao | 7% | 12% | 86% | 355 nơi | 561 km |
| Thêm điểm đi và giờ đi | 22% | 31% | 88% | 44 nơi | 36 km |
| Thêm thời tiết | 22% | 32% | 87% | 44 nơi | 36 km |
| **Bốc đều mọi nơi (bi quan)** | | | | | |
| Cách đơn giản: lấy nơi khớp nhất về độ cao | 0% | 0% | | | 597 km |
| Đủ các manh mối trên | 6% | 16% | 86% | 48 nơi | 55 km |

Bảng đo khi danh sách có 632 nơi. Sau khi thêm 18 điểm đi trong ngày quanh Hà Nội, bốn lượt chạy lại cho kết quả gần như cũ: đủ manh mối thì đúng ngay 21% và trong 3 nơi đầu 34% (bốc theo nổi tiếng), 7% và 17% (bốc đều).

"Nhóm 80%" là nhóm nhỏ nhất có tổng xác suất đạt 80%. Cỡ nhóm và độ lệch là số trung vị.

- **Điểm xuất phát và giờ đi có ích nhất,** đưa độ lệch từ hàng trăm km xuống vài chục km.
- **Lạnh, mưa, sương không giúp tìm ra nơi,** vì các nơi gần nhau thường có thời tiết giống nhau. Chúng có ích khi dựng diễn biến.
- **Muốn ra đúng một nơi cần manh mối riêng của nơi đó,** như ảnh hay giá vé.

### Xác suất có đáng tin không

| Máy nói | Đúng, bốc theo nổi tiếng | Đúng, bốc đều |
|---|---|---|
| Khoảng 9% | 11% (322 chuyến) | 4% (361 chuyến) |
| 35–39% | 53% (36) | 28% (25) |
| 59–61% | 75% (20) | 25% (8) |
| 88–93% | 86% (22) | 50% (6) |

Nếu nơi đến là chỗ ít người biết thì máy tự tin quá mức. Các nhóm ở ba dòng dưới còn nhỏ nên con số dao động nhiều.

### Cài một câu sai

Mỗi chuyến giả lập bị thay độ cao hoặc giờ đi bằng một con số sai rõ rệt:

| | Kết quả trên 400 chuyến |
|---|---|
| Nơi đúng trong 3 nơi đầu, khi chưa cài | 30% |
| Nơi đúng trong 3 nơi đầu, sau khi cài | 14% |
| Bắt được câu sai | 57% |
| Nghi oan câu đúng | 2% |

Khi bắt được câu sai, máy đoán lại giá trị đúng. Có ít manh mối thì **phần đoán lại chưa đáng tin**:

| | Độ cao | Giờ đi mỗi chiều |
|---|---|---|
| Đoán lại được, trên số câu đã bắt | 129/129 | 74/100 |
| Câu sai lệch (trung vị) | 1894 m | 3,5 tiếng |
| Giá trị đoán lại lệch | 12 m | 0,8 tiếng |
| Luôn đoán một số cố định thì lệch | 9 m | 0,7 tiếng |

- **Chưa hơn cách đoán một số cố định.** Phần lớn nơi trong danh sách ở vùng thấp, nên đoán "vùng thấp" gần như luôn đúng. Trong 13 chuyến lên nơi cao từ 300 m, máy chỉ đoán lại đúng 1.
- **Phần trăm kèm theo dùng được với độ cao:** máy nói 82% thì đúng 84%, nói 95% thì đúng 88%. Với giờ đi thì máy nói quá: nói 59% mà chỉ đúng 13%.
- **Có manh mối riêng thì khác hẳn.** Vụ Ba Vì có vé và ảnh, và cả 6 lần bắt được số bịa, giá trị đoán lại đều khớp với chuyến đi thật: độ cao 1115 m, mỗi chiều 0,9–1,4 tiếng, vé 260k cho 4 người.

Khi chỉ có ít manh mối, một câu sai làm hại rất nhiều. Ngưỡng nghi ngờ (1/3) được chọn khi nhìn vụ Ba Vì, chứ không chỉnh trên các chuyến giả lập này.

### Giới hạn của bậc này

- Thời tiết, giờ lái xe và mức nổi tiếng dùng để tạo chuyến đi cũng là số liệu dùng để suy luận, nên điểm đẹp hơn thực tế.
- Nơi đúng luôn có trong danh sách, và chuyến đi luôn kịp về. Ngoài đời thì không chắc.
- Điểm xuất phát, giờ bắt đầu và giờ kết thúc luôn được kể đúng.
- Chỉ dùng hai ngày và bốn điểm xuất phát.
- Chưa thử manh mối từ ảnh, hàng quán và tiền vé.

## Bậc 2: chuyến đi thật

Phép thử quyết định cần người đi xác nhận. [Quy trình thử mù](thu-mu.md) mô tả cách tách đầu vào, đáp án và kho nguồn.

1. Ghi 20 chuyến đi đã biết chắc nơi đến, càng nhiều kiểu càng tốt: núi, biển, thị trấn, gần, xa.
2. Với mỗi chuyến, viết lời kể **trước khi** xem lại ảnh hay bản đồ, để giữ nguyên chỗ nhớ sai.
3. Tách diễn biến thật thành từng sự việc trong [mẫu đáp án](../examples/dap_an_mau.toml) và giữ **ngoài** thư mục vụ việc. Sau khi lưu dự đoán, chép bản đã khoá vào `dap_an.toml` ở thư mục để chấm.
4. Dùng 10 chuyến để chỉnh các con số, 10 chuyến còn lại chỉ để chấm, và chỉ chấm một lần.

Chấm riêng nơi đến, các mốc giờ, nguyên nhân và những chỗ máy khẳng định sai.

### Vụ đầu tiên: Ba Vì

Người đi đã xác nhận nơi đến là Ba Vì. Vụ này **không tính vào điểm**, vì mã nguồn được sửa trong lúc nhìn vào nó. Nó chỉ cho thấy máy chạy trọn vẹn được, và chỗ nào còn yếu.

Mỗi dòng là một lượt chạy từ đầu, máy nhận mười manh mối lần lượt. Các lượt này chạy **trước khi** có phần chấm nguồn; kết quả với bản hiện tại nằm ở [mục độ lệch](#độ-lệch-khi-làm-lại).

| Model, mức suy nghĩ | Lượt | Ba Vì | Tam Đảo | Suy ra 4 người | Thời gian | Giá theo API |
|---|---|---|---|---|---|---|
| Sonnet 5.6, `low` | 1 | 77% | 23% | có | 8 phút 37 | 2,23 USD |
| Sonnet 5.6, `low` | 2 | 86% | 12% | không | 7 phút 20 | 1,36 USD |
| Sonnet 5.6, `medium` | 1 | 99% | 1% | có | 7 phút 20 | 1,40 USD |
| Sonnet 5.6, `medium` | 2 | 92% | 7% | có | 8 phút 00 | 1,35 USD |
| Gemini Helium, `low` | 1 | 94% | 5% | có | 9 phút 16 | 0,66 USD |
| Gemini Helium, `medium` | 1 | 77% | 18% | không | 10 phút 42 | 1,17 USD |

Giữa các lượt mã nguồn có thay đổi, nên chúng không hoàn toàn so được với nhau. Với Gemini, phần tra web vẫn do Claude làm và đã tính trong giá.

- **Chưa thấy Gemini hay Sonnet hơn hẳn trên vụ này.** Cả sáu lượt đều đặt Ba Vì đứng đầu, và hai con số của Gemini nằm trong khoảng 77–99% mà Sonnet cũng cho ra.
- **Mức `low` không nhanh hơn.** Phần lớn thời gian là chờ tra web, nên giảm suy nghĩ hầu như không tiết kiệm gì.
- **Tiền vé quyết định kết quả.** Ở lượt 2, trước khi tra giá vé, mức `medium` còn nghiêng về Tam Đảo (54%).
- **Tra hụt thì mất luôn thông tin.** Ở lượt `low` thứ hai, câu trích giá vé Ba Vì không khớp trang gốc nên bị bỏ, và máy không suy ra được số người.
- **Bộ ít manh mối nhất** ở cả hai lượt `medium` gồm ba cái: độ cao, đường đi và tiền vé, đủ để ra Ba Vì với 90%.
- **Ảnh hầu như không giúp tìm nơi.** Không trang nào tả đúng kiểu lan can trong ảnh.

### Độ lệch khi làm lại

Yêu cầu: chạy nhiều lần thì không lượt nào cách trung bình quá 3 điểm phần trăm. Mọi lượt dưới đây đều hỏi AI lại từ đầu (Sonnet 5.6, `low`), chỉ khác nhau ở [kho nguồn](thiet-ke.md#tái-hiện-và-độ-lệch):

| | Các lượt cho Ba Vì | Trung bình | Lượt xa nhất | Đạt 3 điểm? | Thời gian mỗi lượt | Giá theo API |
|---|---|---|---|---|---|---|
| Không có kho | 72,7%, 75,7%, 77,2%, 86,3%, 71,8%, 70,4% | 75,7% | 10,6 điểm | **không** | 7 đến 11 phút | 2,4 đến 3,5 USD |
| Kho A, gom từ ba lượt đầu | 76,0%, 78,4%, 76,8% | 77,1% | 1,3 điểm | có | 3 đến 4 phút | 0,8 đến 1,0 USD |
| Kho B, gom từ ba lượt sau | 75,0%, 73,6%, 74,1% | 74,3% | 0,7 điểm | có | 3 đến 4 phút | 0,9 đến 1,0 USD |

Lượt thứ tư ở dòng đầu bị hỏng giữa chừng vì lỗi chương trình, rồi được chạy tiếp từ chỗ dừng, nên không tính vào cột thời gian và giá.

**Có kho thì đạt yêu cầu.** Hai kho được gom riêng, vậy mà gộp cả sáu lượt lại thì trung bình là 75,7% và lượt xa nhất vẫn chỉ cách 2,7 điểm. Mức này sát giới hạn, và lượt cao nhất hơn lượt thấp nhất 4,7 điểm.

Hai kho này được dựng từ hồ sơ của sáu lượt không có kho. Lệnh `--lan 5` chạy trọn từ một vụ chưa có kho thì mới thử bằng AI giả trong bộ kiểm thử, chưa đo trên vụ thật.

Con số từng nhảy vì ba lý do:

- **Mỗi lượt tình cờ gặp những trang khác nhau.** Trong sáu lượt không có kho, chỉ lượt ra 86% là không gặp trang nào ghi vé Tam Đảo 60k. Hai kho thì gặp cùng bốn mức giá Tam Đảo: 15k, 30k, 40k và 60k.
- **Một nhận xét lẻ nặng như trang chính thức.** Câu "trên đỉnh không có đồ ăn" của một khách du lịch đã góp phần kéo Ba Vì từ 92% xuống 58% trong một lượt cũ. Giờ trang yếu chỉ kéo được một chút.
- **Một câu kể bị tách thành hai dấu hiệu,** nên cùng một trang bị tính hai lần.

Khi đọc các con số này:

- **Ổn định chưa có nghĩa là đúng.** Đây là một vụ duy nhất, và cách chấm nguồn được sửa trong lúc nhìn vào nó.
- **Máy bớt tự tin hơn các lượt cũ,** vì trang yếu không còn được tính như bằng chứng mạnh. Con số khoảng 75% nghĩa là Tam Đảo vẫn chưa bị loại.
- **Độ lệch máy tự ước tính chỉ để tham khảo.** Các báo cáo dùng kho ghi 4,1 đến 6,0 điểm, cao hơn mức đo được. Ngược lại, lượt ra 86% chỉ tự ghi 2,3 điểm.
- **Tái hiện:** chín hồ sơ (ba lượt sau không có kho và sáu lượt có kho) chạy lại bằng `neo replay` đều ra báo cáo giống từng chữ, không gọi AI và không lên mạng.

### Chấm cả câu chuyện

Đoán trúng nơi đến mới là một phần. `neo grade` chấm cả câu chuyện: lời kể thật được tách thành từng sự việc, rồi chín người chấm AI (luôn là Sonnet 5.6 mức `low`) làm riêng xem báo cáo có nêu ra không, và lấy trung bình. Trước đây chỉ có ba người, mà cùng một báo cáo, điểm của từng người chênh nhau tới 22 điểm.

| Mức | Điểm | Khi nào |
|---|---|---|
| nêu đúng | 1 | Kịch bản đứng đầu nói ra và coi là khả năng chính |
| đúng một phần | 0,5 | Nói thiếu, hoặc chỉ xếp vào khả năng phụ |
| không nhắc | 0 | |
| nói trái | 0 | Khẳng định điều ngược lại |

Các mức có nêu hoặc nói trái phải kèm đoạn trích có thật trong báo cáo. Mã nguồn chuyển phiếu thiếu căn cứ sang “không nhắc”. Bộ chấm cũng đếm riêng số câu trái sự thật.

Vụ Ba Vì có 16 sự việc. Máy không được xem lời kể thật ở lượt nào trong bảng. Các bản cũ đã được chấm lại bằng chín người, nên số có khác lần công bố trước (44%, 62%, 66%, 75%, 59%):

| Bản | Manh mối | Ba Vì | Điểm câu chuyện | Nêu đúng | Một phần | Không nhắc | Nói trái | Câu trái sự thật |
|---|---|---|---|---|---|---|---|---|
| 1. Trước khi có sơ đồ | 10 | 77% | 42% | 4 | 6 | 6 | 0 | 0 |
| 2. Có sơ đồ, câu bỏ ngỏ, kể theo cảnh | 10 | 77% | 62% | 6 | 8 | 0 | 2 | 5 |
| 3. Giảm độ nặng của số máy tự tính | 10 | 77% | 64% | 6 | 9 | 0 | 1 | 4 |
| 4. Như bản 3 | thêm 8 ảnh | 76% | 73% | 9 | 6 | 0 | 1 | 6 |
| 5. Tách riêng tên đọc được trên biển | thêm 8 ảnh | 91% | 63% | 6 | 9 | 0 | 1 | 5 |
| 6. Cách trả lời đặt sẵn, 12 người chấm, có khung giờ | thêm 8 ảnh | 92% | 66% | 7 | 7 | 1 | 1 | 1 |
| 7. Như bản 6, kho nguồn rỗng | thêm 8 ảnh | 70% | 65% | 7 | 8 | 1 | 0 | 2 |

- **Có sơ đồ và câu bỏ ngỏ thì kể được nhiều hơn hẳn:** các bản sau được 62–73%, so với 42% ở bản đầu.
- **Mọi bản trong bảng đều do Sonnet 5.6 mức `low` điều tra.** Từ ngày 24/12/2026 máy mặc định dùng Opus 5.6 mức `high`; điểm và độ lệch của cấu hình này chưa đo.
- **Phần kể chuyện đã ít dao động hơn: từ 9 điểm xuống 6 điểm giữa lượt cao nhất và thấp nhất.** Bản 4 và 5 cùng manh mối, chỉ hai lượt mà đã cách nhau 9 điểm. Bản hiện tại đã kể lại sáu lượt, lượt nào cũng hỏi AI lại từ đầu: bốn lượt giữ nguyên phần tìm nơi đến (71%, 67%, 68%, 67%) và hai lượt làm lại toàn bộ (66%, 65%). Trung bình 67%, năm lượt cách trung bình không quá 3 điểm, lượt xa nhất cách 3,7 điểm. Vì vậy **gần đạt chứ chưa đạt hẳn** yêu cầu 3 điểm.
- **Phần trăm của từng cách trả lời thì ổn định hơn.** Khi giữ nguyên phần tìm nơi đến, làm lại tám lượt thì 36 trong 39 con số cách trung bình không quá 3 điểm, xa nhất 4,8 điểm. Làm lại toàn bộ thì hồ sơ mỗi lượt một khác, nên có con số chênh nhau tới 8 điểm giữa hai lượt.
- **Ổn định hơn không có nghĩa là đoán giỏi hơn.** Điểm trung bình không tăng so với bản 4 và 5. Đổi lại, số câu trái sự thật giảm từ 5–6 xuống 1–3 mỗi lượt, vì chỗ chưa ngã ngũ thì máy kể cả hai khả năng thay vì chọn liều một cái.
- **Tách riêng tên trên biển thì nơi đến chắc hơn rõ rệt.** Băng rôn ghi lễ giỗ Đức Thánh Tản Viên Sơn năm 2026, và báo VOV xác nhận Đền Thượng có làm lễ này. Trước đó cái tên bị gộp chung với một bức tượng không tra ra được nên hầu như không có tác dụng.
- **Kể nhiều hơn thì cũng sai nhiều hơn.** Bản đầu không có câu nào trái sự thật vì nó bỏ trống phần khó.
- **Có những chuyện không manh mối nào cho biết,** như chỉ đổi lái lúc đi, hay hai người leo tiếp còn hai người ngồi chờ. Máy có nêu ra nhưng xếp vào khả năng thấp: chuyện tách nhóm chỉ được 6–8%, lượt nào cũng vậy. Muốn máy chọn đúng thì cần thêm manh mối.
- **Đưa luôn lời kể thật vào làm manh mối** thì máy ra Ba Vì 100% và dựng đúng chuyện tách nhóm, đổi lái lúc đi. Lượt này không chấm điểm vì đã có đáp án trong manh mối.
- **Các điểm này có thể cao hơn thực tế.** Mã nguồn, danh sách câu hỏi và các cách trả lời đặt sẵn đều được viết khi đã biết đáp án vụ này, và chỉ có một vụ. Phải chấm trên một chuyến mà cả máy lẫn người viết mã chưa biết đáp án thì mới tin được.

### Chuyến thứ hai, chưa biết đáp án

Một chuyến trong thành phố ngày 24/12/2026, đi xe máy điện, 16 manh mối gồm một ảnh. Lời kể đã gọi tên nơi đến, nên bài này chỉ chấm phần dựng lại diễn biến. Đáp án được ghi sau khi máy đã viết xong báo cáo (Opus 5.6, `high`, một lượt). Vài manh mối là lời người kể sửa chỗ máy hiểu sai ở các bản trước, và mã nguồn cũng được sửa theo, nên máy đã được giúp ít nhiều.

**Bản đầu được 47% của 16 sự việc:** nêu đúng 6, đúng một phần 3, không nhắc 6, nói trái 1. Vụ Ba Vì được 62–73%. Hai con số không so thẳng được với nhau vì khác manh mối và khác model, nhưng chênh lệch này hợp với điều đã ngờ: điểm Ba Vì cao hơn thực tế, vì mã nguồn được viết khi đã biết đáp án vụ đó.

- **Phần khung thì đúng:** hai người, giờ đi, quán ghé lúc chụp ảnh, chỗ sạc xe và đồ đã ăn ở đó, hết điện gần tới trọ, nhờ người tới giúp. Phần lớn các ý này có sẵn trong manh mối; máy tự suy ra số người và thứ tự ghé.
- **Sai giờ về:** máy cho rời đi lúc 18:15–19:30, thật ra khoảng 17h. Mỗi lần dừng được kể đều bị tính 15 phút, kể cả lần hết điện phải chờ người tới giúp.
- **Bỏ sót lần ghé đầu:** họ tới cùng một trung tâm thương mại hai lần, còn các cách trả lời đặt sẵn chỉ cho ghé mỗi chỗ một lần.
- **Thấy chỗ vô lý mà không đi tới cùng:** phần tự soát đã nói sạc vài tiếng khó đủ chạy 38 km, nhưng không có câu hỏi nào về việc sạc thêm dọc đường. Thật ra họ có sạc thêm.
- **Không manh mối nào cho biết:** món ăn và chỗ ăn trưa, chuyện thay quần áo mới, một người về trước bằng xe ôm.

Ba lỗi đầu đã sửa thành quy tắc chung. Điểm sau khi sửa trên chính chuyến này **không còn là phép thử công bằng**, vì lúc sửa đã biết đáp án; phải chờ một chuyến khác.

### Hỏi lại một câu rồi chạy lại

Máy tự chọn một câu hỏi lại về đoạn từ lúc đi tới lúc vào quán. Câu trả lời được viết theo đúng chuyện thật, chỉ trong phạm vi câu hỏi, rồi cả vụ chạy lại (Opus 5.6, `high`, một lượt, 3,13 USD).

| | Trước | Sau |
|---|---|---|
| Điểm trên 16 sự việc | 47% | **72%** |
| Nêu đúng | 6 | 9 |
| Đúng một phần | 3 | 5 |
| Không nhắc | 6 | 2 |
| Nói trái | 1 | 0 |

- **Khoảng một nửa mức tăng (12,5 điểm) là do câu trả lời nói thẳng ra:** bữa phở, lần ghé Vincom thay đồ, lần chụp ảnh đầu.
- **Nửa còn lại (12,8 điểm) không tách được nguyên nhân.** Giữa hai lần chạy, mã nguồn đã được sửa khi biết đáp án, như thêm câu hỏi về sạc nhiều lần và về việc có người về trước. Chưa chạy bản mã mới mà không có câu trả lời, nên đừng coi cả 25 điểm là công của câu hỏi.
- **Khi biết thêm chuyện thật thì điểm thấp xuống.** Người kể trả lời thêm bốn câu, chuyện thật dài thành 26 việc, và điểm trên danh sách đó là 38% trước, 57% sau. Mười việc thêm vào phần lớn không manh mối nào nhắc tới, như đẩy xe về, ghé mua mì, rửa bát, dọn phòng.
- **Câu hỏi kế tiếp tự chuyển sang đoạn còn trống,** từ quán tới lúc xe hết điện.
- **Phép thử này lộ ra một lỗi nặng:** chỗ dừng ăn dọc đường bị coi là tranh chỗ với nơi đến. Đã sửa trước khi chạy và có kiểm thử giữ.

### Ba chuyến lấy từ mạng

Lấy ba bài blog kể về một ngày đi chơi có thật ở Việt Nam. Từ mỗi bài chỉ rút ra sáu mẩu kể ngắn, không nêu tên nơi nào, và viết đáp án trước khi chạy máy. Lúc chạy thì cấm mở trang gốc (`--chan`); đã kiểm là hồ sơ không có trang đó.

| Chuyến thật | Mẩu kể đưa cho máy, ví dụ | Nơi đến | Điểm câu chuyện lần đầu |
|---|---|---|---|
| [Đà Lạt đi thác Pongour](https://jaysjaunt.wordpress.com/2014/12/06/choose-your-own-adventure/) | tiền xăng 75 nghìn, đường nhỏ có trâu | **đúng**, xếp đầu với 47% | 26% của 13 sự việc |
| [Hà Nội đi Ninh Bình](https://thesensiblefay.com/blog/hanoi-to-ninh-binh-day-trip) | người chèo thuyền chèo bằng chân, 500 bậc đá | sai, nơi đúng không lọt vào các nơi đầu | 24% của 15 sự việc |
| [Đà Nẵng qua đèo Hải Vân](https://jayexiomo.com/2026/05/31/riding-the-hai-van-pass-an-easy-rider-tour-from-da-nang/) | đường tàu sát biển, suối rất lạnh | sai, Bà Nà 26%, đèo Hải Vân 17% | không chấm được: hết tiền trước khi kể chuyện |

Kết quả này thấp hơn hẳn hai chuyến của người dùng (47% và 62–73%). Lý do chính là manh mối ít hơn nhiều, và hai chuyến kia máy đã được sửa khi biết đáp án. Ba chuyến này đã giúp tìm ra bốn [lỗi suy luận](loi-suy-luan.md#danh-sách-lỗi), nên từ nay chúng cũng chỉ là chuyến **để chỉnh**.

Sau khi cho máy xét cả tuyến nhiều chỗ ghé và tìm ngược từ manh mối hiếm, chạy lại hai chuyến máy đã đoán sai:

| Chuyến | Nơi đứng đầu, trước → sau | Điểm câu chuyện, trước → sau |
|---|---|---|
| Ninh Bình | sai → **đúng**, Tam Cốc 58% | 24% → 27% của 15 sự việc |
| Hải Vân | sai → **đúng**, đèo Hải Vân 36% | không chấm được → 35% của 14 sự việc |

Đây **không phải phép thử công bằng**: mã được sửa khi đã biết đáp án, lần sau được tiêu 5 USD thay vì 4 USD, và máy có thể dùng lại nguồn đã giữ trong kho từ lần trước. Tìm đúng nơi cũng gần như không làm điểm câu chuyện Ninh Bình tăng, vì điểm mất ở những việc lời kể không nhắc, như xem đền ở Hoa Lư, đạp xe giữa ruộng, ngắm hoàng hôn.

### Hai chuyến thử mù

Một agent riêng tìm hai bài blog tiếng Việt và tiếng Anh, viết manh mối rồi viết đáp án. Người sửa mã không mở đáp án cho tới khi máy chạy và chấm xong. Trang gốc bị cấm, và không có trong hồ sơ.

| Chuyến thật | Nơi máy xếp đầu | Nơi thật ở đâu trong bảng | Điểm câu chuyện |
|---|---|---|---|
| [Đạp xe Hà Nội – Phủ Lý, tới nhà thờ Sở Kiện](https://kysuphuot.blogspot.com/2020/02/vua-ap-xe-vua-ke-chuyen-ha-noi-phu-ly.html) | sai: Hoàn Kiếm 18% | không có trong danh sách | **16%** của 15 sự việc |
| [Xe máy Sài Gòn – sân chim Vàm Sát, Cần Giờ](https://bennett2006-gmv.blogspot.com/2017/07/vam-sat-bird-sanctuary-in-can-gio.html) | sai: làng muối Lý Nhơn 15%, cách Vàm Sát chừng 7 km | hạng 8, 4% | **21%** của 15 sự việc |

Đây là số công bằng nhất hiện có, và nó thấp: với sáu mẩu kể ngắn không có tên nơi nào, máy **chưa tìm được nơi đến**. Hai điều cần biết khi đọc:

- Lượt chạy đầu của cả hai chuyến bị sập vì lỗi mã, nên mã được sửa sau khi đã đọc manh mối và thấy bảng xếp hạng dở của chuyến Cần Giờ. Đáp án thì vẫn chưa mở. Chuyến Cần Giờ dùng lại một phần câu trả lời của lượt sập nên tiêu nhiều hơn trần 5 USD.
- Độ lệch máy tự ước tính là 6 và 11 điểm, còn xa mức 2–3 điểm. Muốn con số đứng yên thì phải [chạy nhiều lượt](#độ-lệch-khi-làm-lại).

Hai chuyến lộ ra thêm lỗi, đã ghi ở [danh sách lỗi](loi-suy-luan.md#danh-sách-lỗi). Sửa xong rồi tính lại trên đúng bằng chứng cũ, không hỏi AI thêm:

- **Hà Nội – Phủ Lý:** Hoàn Kiếm không còn đứng đầu. Vùng đứng đầu là các làng nghề ở Phú Xuyên, Ứng Hoà (25%), đúng hướng hai bố con đã đi nhưng mới được nửa đường.
- **Cần Giờ:** vùng Lý Nhơn – Vàm Sát đứng đầu với 25%, sát ngay sau là vùng bãi biển Cần Giờ 24%. Riêng Vàm Sát vẫn chỉ 4%.

Vì đã dùng để sửa mã, từ nay hai chuyến này cũng chỉ là chuyến **để chỉnh**. Muốn có điểm công bằng cho bản mới thì phải tìm chuyến khác.

### Thử mù lần hai

Sau khi thêm mốc giờ trên đường và bước [ghép mọi manh mối](thiet-ke.md#ghép-mọi-manh-mối), mã được khoá rồi mới chạy hai chuyến mới. Hai agent khác tìm bài và viết đáp án. Trang gốc bị cấm và không có trong hồ sơ, mã không đổi trong lúc chạy, mỗi chuyến chỉ chấm một lần.

| Chuyến thật | Nơi máy xếp đầu | Nơi thật ở đâu trong bảng | Điểm câu chuyện |
|---|---|---|---|
| [Xe máy Huế – khu phi quân sự, địa đạo Vịnh Mốc](https://solotravellerontourdotcom.wordpress.com/2014/12/21/16-dmz-a-surprisingly-emotional-journey/) | **đúng**: Vịnh Mốc 78% | hạng 1 | **27%** của 18 sự việc |
| [Xe buýt Sài Gòn – núi Chứa Chan](https://lethanhtu127.wordpress.com/2016/08/29/nui-chua-chan-hanh-trinh-dien-ro-cua-1-thoi-ngu-dai/) | sai: Núi Bà Đen 95% | hạng 2, 5% | **9%** của 18 sự việc |

- **Vịnh Mốc** là lần đầu máy tìm đúng nơi đến khi thử mù. Bước ghép mọi manh mối quyết định việc này: trước nó Ngũ Hành Sơn đứng đầu với 29%, Vịnh Mốc 15%; sau nó Vịnh Mốc 77%.
- **Chứa Chan** sai, và máy sai với vẻ rất chắc. Cả hai núi đều có lối leo theo cột điện đánh số, giữa chừng máy còn cho 45% và 38%. Bước ghép cũng nghiêng về Bà Đen, nơi nổi tiếng hơn.
- **Điểm câu chuyện vẫn thấp** ngay cả khi đúng nơi. Phần lớn sự việc thật là chuyện gặp dọc đường mà sáu mẩu kể không hề nhắc, nên máy chỉ ghi được là chưa biết.
- Hai chuyến là quá ít để nói bản mới giỏi hơn. Chuyến lần này cũng khác chuyến lần trước, nên không so 27% với 16% như một phép đo tiến bộ.

Lỗi lộ ra ở chuyến Chứa Chan: "bắt đầu **quay xuống**" (núi) bị hiểu là bắt đầu về nhà, và xe buýt bị tính nhanh như ô tô. Sửa xong rồi tính lại trên đúng bằng chứng cũ thì Bà Đen còn 77%, Chứa Chan lên 23%: vẫn sai, nhưng bớt quá tự tin. Từ nay hai chuyến này là chuyến **để chỉnh**.

### Hai nơi giống nhau

Lỗi thứ hai của chuyến Chứa Chan là chọn hẳn một nơi khi hai nơi khớp như nhau. Sửa cách cộng điểm cho nơi nổi tiếng rồi tính lại bốn chuyến mù trên đúng bằng chứng cũ, không hỏi AI thêm:

| Chuyến | Khả năng của vùng thật, trước → sau | Hạng |
|---|---|---|
| Phủ Lý | 6,5% → 8,6% | 6 → 5 |
| Vàm Sát | 56% → 59% | 1 |
| Vịnh Mốc | 79% → 74% | 1 |
| Chứa Chan | 23% → 35% | 2 |

Ba chuyến lên, một chuyến xuống. Vịnh Mốc xuống vì giới hạn mới cũng bớt điểm của nơi đúng khi nơi đúng có nhiều trang viết.

Sau đó chạy [bước tách hai nơi](thiet-ke.md#hai-nơi-khớp-gần-như-nhau) với AI thật trên hai chuyến còn phân vân, mỗi chuyến tra hai điều, tốn chừng 1 USD. Rồi trả lời câu máy hỏi bằng chuyện thật:

| Chuyến | Trước | Tra thêm | Máy hỏi | Trả lời | Sau khi trả lời |
|---|---|---|---|---|---|
| Chứa Chan | 35% | 36% | Xuống chuyến xe buýt đầu ở đâu để đón chuyến thứ hai? | ngã tư Vũng Tàu, chỗ Biên Hòa | **96%** |
| Chứa Chan | 35% | 36% | như trên | không nhớ rõ | 41%, Bà Đen 59% |
| Vịnh Mốc | 73% | 72% | Bước ra khỏi chỗ tối, hẹp đó thì thấy cảnh gì? | trước mặt là biển | **95%** |

- **Câu hỏi có ích, lượt tra thì không.** Trang web nói được mỗi núi có bao nhiêu cột điện, nhưng người kể không đếm tới cột cuối nên không so được. Vì vậy máy giờ chỉ tra một điều thay vì hai; mức một điều này chưa chạy lại với AI thật.
- **Không hỏi thì chuyến Chứa Chan vẫn sai.** Bà Đen vẫn đứng đầu, chỉ khác là báo cáo ghi rõ chưa ngã ngũ.
- **Con số sau khi trả lời hơi đẹp quá.** Câu trả lời do người sửa máy viết từ chuyện thật, và cách hiểu "đi qua đâu là đi hướng nào" được thêm vào sau khi thấy máy bỏ phí câu đó. Hai chuyến này chỉ để chỉnh, không phải điểm thử mù.

### Thử mù lần ba, và so với hỏi thẳng AI

Hai chuyến mới, mã khoá trước khi chạy, trang gốc bị cấm. Lần này còn có đối chứng: đưa đúng sáu mẩu kể đó cho cùng model (Opus 5.6, mức `high`) trong **một lượt hỏi, không tra mạng, không qua Neo**. Cả hai cách được chấm bởi cùng nhóm chín người chấm.

| Chuyến | Neo: nơi thật ở hạng mấy | Hỏi thẳng: nơi thật ở hạng mấy | Điểm câu chuyện, Neo | Điểm câu chuyện, hỏi thẳng |
|---|---|---|---|---|
| Phủ Lý | không có trong danh sách | 4, 10% | **16%** | 10% |
| Vàm Sát | 8, 4% | **1, 62%** | 21% | **41%** |
| Vịnh Mốc | **1, 78%** | **1, 84%** | 27% | **30%** |
| Chứa Chan | 2, 5% | 2, 31% | 9% | **12%** |
| [Hà Nội – Núi Trầm](https://jackiedsee.wordpress.com/2016/05/28/review-lich-trinh-da-ngoai-nui-tram-trong-vong-01-ngay/) | **không trả lời được**; sau khi sửa: 5, 3% | không có trong 5 nơi | sau khi sửa: 9% | 9% |
| [Buôn Ma Thuột – thác Dray Sáp, Dray Nur](https://seemore4less.wordpress.com/2019/06/27/buon-ma-thuot-drei-sap-and-drey-nur/) | **1, 61%** (lượt chạy lại) | **1, 66%** | 21% | **25%** |

**Neo chưa giỏi hơn hỏi thẳng.** Nơi đến thì Neo đúng 2 trên 6, hỏi thẳng đúng 3 trên 6. Câu chuyện thì trung bình 17% và 21%. Số câu nói trái sự thật thì ngang nhau: 16 và 17 câu. Hỏi thẳng tốn chừng 0,07 USD một lượt, Neo tốn tới 5 USD một chuyến. Những điều cần biết khi đọc:

- Sáu chuyến là quá ít để nói bên nào hơn. Chênh lệch này có thể chỉ là ngẫu nhiên.
- Điểm của Neo ở bốn chuyến đầu là của các bản mã cũ. Bốn đáp án đó đã mở từ trước, nên câu hỏi dành cho đối chứng được chốt trước khi xem kết quả.
- Model có thể đã đọc các bài blog này lúc được huấn luyện, và điều đó giúp cả hai cách.
- Mỗi chuyến hỏi thẳng ba lượt, bảng lấy lượt đầu. Nơi đứng đầu giống nhau cả ba lượt, trừ chuyến Phủ Lý.
- Chuyến Buôn Ma Thuột ghé cả hai thác nằm sát nhau, nên nêu thác nào cũng tính là đúng nơi.

**Núi Trầm.** Không ai kể giờ về, nên lượt đầu Neo dừng lại và không đoán gì. Đó là kết quả chính thức của chuyến này. Sau khi sửa, Neo xếp Núi Trầm **đầu bảng** với 9,6% nếu chỉ dựa vào manh mối và nguồn tra được. Bước [ghép mọi manh mối](thiet-ke.md#ghép-mọi-manh-mối) đẩy nó xuống hạng 5, vì cả ba người đều nghĩ tới Đền Sóc, nơi nổi tiếng hơn. Tính lại bốn chuyến mù từ hồ sơ đã lưu, không hỏi AI thêm:

| Chuyến | Không có bước ghép | Có bước ghép |
|---|---|---|
| Vịnh Mốc | hạng 2, 15% | **hạng 1, 78%** |
| Chứa Chan | hạng 2, 9% | hạng 2, 5% |
| Núi Trầm | **hạng 1, 10%** | hạng 5, 3% |
| Dray Sáp, Dray Nur | hạng 1 và 2, mỗi nơi 15% | **hạng 1 và 2, 61% và 19%** |

Bước ghép giúp hai chuyến và hại hai chuyến. Nó gần như là hỏi thẳng AI, nên cũng đúng và sai giống hỏi thẳng: giúp khi nơi thật có tiếng, hại khi nơi thật ít người biết hơn. Bốn chuyến chưa đủ để bỏ hay giữ nó.

**Lượt đầu của chuyến Buôn Ma Thuột bị lộ.** Cấm mở trang gốc không cấm nó hiện trong kết quả tìm. AI thấy tiêu đề bài, rồi còn tìm thẳng tên blog đó. Lượt này bị dừng và bỏ, đáp án vẫn chưa mở. Lượt trong bảng là lượt chạy lại với mã đã khoá, trong thư mục riêng không có câu trả lời cũ; 89 lượt tìm và mở trang không lần nào chạm tới blog gốc. Người sửa mã đã thấy tên bài gốc trước lượt chạy lại, nhưng không sửa mã sau đó. Phần hỏi thẳng được làm trước khi biết chuyện lộ. Giờ tên miền bị cấm được [lọc khỏi mọi lượt tìm](thiet-ke.md#thử-bằng-chuyện-đã-có-trên-mạng). Năm chuyến kia không có dấu vết của blog gốc trong hồ sơ. Riêng chuyến Núi Trầm, lặp lại không lọc 26 câu tìm nhận ra được là của nó thì blog gốc không hiện lần nào. Bốn chuyến cũ thì chỉ kiểm được hồ sơ, vì kết quả tìm không được lưu.

Từ nay cả hai chuyến là chuyến **để chỉnh**.

### Ghép mọi manh mối đúng được bao nhiêu

Tám chuyện ngắn, mỗi chuyện sáu mẩu kể không có tên nơi đến, do hai agent riêng tìm từ blog. Chỉ hỏi [bước ghép mọi manh mối](thiet-ke.md#ghép-mọi-manh-mối), ba người mỗi chuyện, không chạy cả vụ và không lên mạng. Tổng cộng khoảng 1,3 USD.

| Chuyện thật | Nơi được nêu đầu tiên | Đúng không |
|---|---|---|
| [Hà Nội – chùa Tây Thiên, 2007](http://vietnamesegod.blogspot.com/2007_05_01_archive.html) | thị trấn Tam Đảo, cả 3 người | sai, cách 6 km; Tây Thiên được 2 người nêu thứ hai |
| [Đạp xe Hà Nội – Đường Lâm, 2013](https://juraphotos.wordpress.com/2013/12/13/cycling-to-duong-lam-village/) | Đường Lâm, cả 3 người | đúng |
| [Đồng Hới – động Thiên Đường, 2014](https://travellingonwards.wordpress.com/2014/03/03/phong-nha-ke-bang-national-park/) | động Thiên Đường, cả 3 người | đúng |
| [Hà Nội – chùa Hương, 2010](https://neilinvietnam.wordpress.com/2010/12/27/day-trip-to-perfume-pagoda/) | chùa Hương, cả 3 người | đúng |
| [Nha Trang – Ba Hồ, Dốc Lết, 2006](http://flyliceyouplick.blogspot.com/2006/07/nha-trang-ba-ho-falls-and-doc-let-beach.html) | suối Ba Hồ, cả 3 người | đúng, là chỗ ở lâu nhất; nơi xa nhất là Dốc Lết, được cả 3 nêu thứ hai |
| [Mũi Né – Bàu Trắng, 2011](http://reedaboutbeer.blogspot.com/2011/06/mui-ne-scooter-sand-dunes-bia-saigon.html) | Bàu Trắng, cả 3 người | đúng |
| [Hội An – Cẩm Thanh, 2017](https://ahpekbiker.blogspot.com/2017/02/cycling-vietnam-hoi-to-cam-thanh-of.html) | rừng dừa Bảy Mẫu, cả 3 người | đúng |
| [Quảng Ngãi – Sơn Mỹ, 2012](https://mattbrowntown.wordpress.com/2012/11/27/the-art-of-haggling-and-a-somber-morning-at-the-mai-lai-massacre-museum/) | khu chứng tích Sơn Mỹ, cả 3 người | đúng |

Nơi nêu đầu tiên là nơi đã ghé thật ở **7 trên 8** chuyện. Cộng năm chuyến cũ thì là 11 trên 13, và sức nặng của bước này lấy theo số đó. Đừng đọc số này là máy đúng 7 trên 8:

- Phần lớn là điểm du lịch có tiếng. Hai lần sai đều rơi vào nơi ít người biết hơn hoặc nằm sát một nơi nổi tiếng.
- Model có thể đã đọc chính các bài blog này lúc được huấn luyện. Không có cách nào kiểm được từ đây.
- Ba người cùng một model nên họ sai giống nhau: ở chuyện Tây Thiên cả ba đều chọn Tam Đảo.

### Nhiều agent có đoán giỏi hơn không

Trên vụ Ba Vì, cả 5 agent đều chọn Ba Vì. Để biết điều đó có nghĩa gì không, cho các agent đoán 30 chuyến giả lập (Gemini Helium, `low`), tính là đúng nếu cách nơi thật không quá 25 km:

| | Lựa chọn đầu tiên đúng | Có trong 3 lựa chọn đầu | Lựa chọn đầu tiên lệch (trung vị) |
|---|---|---|---|
| Phần tính toán của Neo | 10/30 | 16/30 | 89 km |
| Từng agent riêng lẻ | 3, 3 và 1/30 | 5, 4 và 2/30 | 94, 82 và 79 km |
| Gộp mọi lựa chọn của 3 agent (tới 9 nơi) | | 6/30 | |

Nhóm agent đúng ở 1 chuyến mà phần tính toán sai, còn ngược lại là 11 chuyến. Vì vậy phần này **mặc định tắt** và số phiếu không cộng vào xác suất. Nhóm vẫn có ích ở chỗ tìm lý do phản bác và gợi ý thứ cần tra.

Phép so này có lợi cho phần tính toán, vì chuyến giả lập được tạo từ chính số liệu mà nó dùng. Nó cũng mới thử một model ở một mức suy nghĩ.

### Cài câu bịa vào vụ này

Kết quả lịch sử của ví dụ Ba Vì với `neo stress` là giữ đúng 11/11 và bắt 7/11 câu bịa. [Đo lại ở bản `4657ff7`](kiem-dinh.md#khi-manh-mối-sai) vẫn giữ đúng 11/11 nhưng bắt 5/11. Cả hai lần đo đều nghi câu “nhiều sương mù” trong mọi biến thể.

## Mốc kiểm tra

| Mốc | Điều kiện |
|---|---|
| 1 | Trên 10 chuyến thật để chấm, ít nhất 5 chuyến có đích đúng trong 3 nơi đầu của bảng nơi xa nhất và ít nhất 7 chuyến có đích đúng trong nhóm 80% |
| 2 | Trên cùng 10 chuyến: ít nhất 70% mốc giờ thật nằm trong khoảng máy đưa ra, và không quá 1 trong 10 điều máy ghi là đã biết bị người đi bác bỏ |

Mười chuyến là ít, nên chỉ đủ để phát hiện máy sai nặng. Các ngưỡng này là ước lượng ban đầu.
