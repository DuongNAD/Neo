# Thiết kế hệ thống

Đầu ra chính của Neo là [dòng thời gian có căn cứ](dong-thoi-gian.md). Cùng một hồ sơ có thể có nhiều diễn biến phù hợp. Lệnh `neo timeline` dựng từng phương án riêng, tìm các giới hạn về thời gian và giữ mã căn cứ. Nhánh khảo cứu kiểm tra niên đại và liên kết nguồn. Nhánh chuyến đi xếp hạng các địa điểm có thể đến và thử dựng lại diễn biến trong ngày.

## Khảo cứu lịch sử và khảo cổ

[Nhật ký](../src/neo_timeline/chronicle/logs.py) giữ nguyên dòng nguồn, mã lượt và tên bước khi nhập. [Bộ so chuỗi](../src/neo_timeline/chronicle/analogy.py) chỉ đọc khung nguồn đã xử lý, ghép mốc theo hai chiều và trả riêng các bước có thể còn thiếu. Các bước này không được ghi ngược vào mạng ràng buộc. [Phép thử](dung-doan-thieu.md) tách giới hạn do thứ tự khỏi giờ ước tính theo tỷ lệ.

[Phiếu ngoại tuyến](../examples/so-khao-cuu.html) lưu câu hỏi, giả thuyết, dữ kiện và liên kết thành JSON. Các mã M và L là khoá của từng mục trong phiếu. [Bộ đọc](../src/neo_timeline/chronicle/notebook.py) giữ tách biệt các giới hạn năm, quan hệ mô tả và vị trí trích dẫn. Khi so nguyên văn, bộ đọc chỉ mở tệp do người dùng chỉ định và báo mã băm của tệp. Không tự mở đường dẫn ghi trong tư liệu.

[Bộ giải](../src/neo_timeline/chronicle/logic.py) chuyển mỗi điều kiện thành một hoặc hai bất đẳng thức dạng `năm B − năm A ≤ k`. Đổi năm TCN sang trục liên tiếp trước khi tính rồi đổi ngược khi trả kết quả. Tách các nhóm liên thông bằng quan hệ thời gian trước khi thêm mốc tham chiếu để một chu trình mâu thuẫn không chặn cả hồ sơ. Bellman–Ford kiểm tra chu trình âm kể cả khi chưa có năm tuyệt đối. Nếu nhất quán, tìm đường ngắn nhất từ mốc tham chiếu trên đồ thị thuận và đảo để tính hai cận. Đường không tới được để ngỏ cận tương ứng.

Mỗi cận giữ một đường dẫn chứng. Khi có xung đột, mã nguồn trả về một chu trình làm chứng trong mỗi nhóm bị ảnh hưởng. Chu trình này có thể chưa bao quát các mâu thuẫn khác. Can chi được đối chiếu riêng để giữ nguyên niên đại do các giả định khác suy ra. [Phương pháp và giới hạn](khao-cuu.md) giải thích khi nào cần tìm thêm nguồn độc lập.

## Điều tra chuyến đi

Mã nguồn điều khiển vòng lặp, tính xác suất và kiểm chứng. Model AI đọc, tìm kiếm và đề xuất. Model mặc định là Opus 5.6, mức suy nghĩ `high`.

```mermaid
flowchart TD
    B[Bằng chứng thô, từng cái một] --> D[1. AI đọc thành các ý, mỗi ý kèm câu gốc]
    D --> T[2. Mã nguồn tính lại xác suất từng nơi]
    T --> C[3. AI cho biết manh mối nào hiếm, và nơi nào có nó]
    C --> W[4. AI tra các manh mối hiếm trên web]
    W --> K[5. Mã nguồn mở lại trang, kiểm câu trích]
    K --> T
    T -- còn manh mối --> B
    T -- hết manh mối --> N[6. Phản biện theo nhóm nếu bật]
    N --> V[7. Tra vòng cuối, chấm lại nguồn và dấu hiệu]
    V --> M[8. Dựng sơ đồ bên trong nơi đến, cân các câu còn bỏ ngỏ]
    M --> S[9. Kể theo từng cảnh, soát cả câu chuyện, hỏi tại sao, kiểm lại bằng chứng]
```

Khi điều tra, máy không được hỏi lại người dùng.

## Chia việc giữa AI và mã nguồn

| AI làm | Mã nguồn làm |
|---|---|
| Tách lời kể thành từng ý | Bỏ ý không có nguyên văn trong lời kể |
| Tả ảnh khi chưa biết các nơi đang nghi, kể cả đồ ăn thức uống còn nguyên hay đã dùng | Đọc giờ và vị trí ghi trong file ảnh |
| Ước lượng từng manh mối hiếm tới đâu, nêu những nơi có nó | Chọn thứ cần tra: hiếm nhất trước, bỏ qua điều nơi nào cũng có |
| Tìm trang web | Mở lại trang, bỏ kết quả có câu trích không khớp |
| Đề xuất nơi mới | Tra lại độ cao của nơi đó, ghép với nơi đã có nếu trùng |
| Chấm từng nguồn: đúng nơi không, loại nguồn, năm | Tính độ nặng, gộp trang chép lại nhau, bỏ năm không có trên trang |
| Cho điểm từng cách trả lời ở chỗ lời kể bỏ ngỏ, 12 người chấm riêng | Đặt sẵn câu hỏi và các cách trả lời, lấy trung bình, chừa phần cho "chưa biết" |
| Kể theo cảnh, nêu nguyên nhân | Bỏ cảnh không có căn cứ hoặc sai thứ tự thời gian, hạ mức chắc của cảnh chỉ dựa vào suy đoán |
| Phản biện, đối chiếu bằng chứng | Bỏ lý do không chỉ ra được dòng bằng chứng |
| Soát câu chuyện có hợp lý không | Đếm giờ giấc, số người, số tiền; bỏ lời chê không chỉ ra bước nào |

Mỗi lượt gọi AI chỉ có một loại công cụ: lượt xem ảnh không lên mạng, lượt lên mạng không có ảnh. Ngân sách mặc định là 5 USD theo giá API cho mỗi lượt điều tra, đổi được bằng `--tran`. Chi phí thực có thể vượt mức dự kiến do các lượt gọi đang chạy và cách [Claude Code ước tính chi phí](https://code.claude.com/docs/en/cli-reference). Tiền được chia theo chặng: tra mạng dọc đường dừng ở khoảng 35% của trần, vòng tra cuối dừng ở khoảng 50%, sơ đồ và lịch trình ở khoảng 58%, phần còn lại dành cho kể chuyện. Nơi dẫn đầu được kể và hỏi "tại sao" trước, các nơi khác kể sau. Một số bước có thể bị bỏ qua và ghi ở đầu báo cáo. Lỗi khi đọc manh mối có thể dừng cả lượt. Lần chạy tiếp có ngân sách mới.

Phần suy nghĩ của từng lượt gọi được lưu vào `suy_nghi.md` kèm số tiền của lượt đó, kể cả khi máy dừng giữa chừng. Nó chỉ để người đọc hiểu máy đi tới kết luận ra sao, không được dùng làm căn cứ. Neo lấy nó từ bản tóm tắt mà Claude trả về cùng câu trả lời, chứ không yêu cầu AI viết suy nghĩ vào câu trả lời, vì Anthropic cảnh báo rằng cách đó dễ bị từ chối.

## Từng manh mối một

Máy nhận từng manh mối theo thứ tự và không biết trước cái sau. Sau mỗi cái, máy ghi lại còn phải nghi bao nhiêu nơi. Hai lời kể mâu thuẫn thì giữ cả hai để cân, không ghi đè. Các mẩu cắt ra từ cùng một câu chỉ tính là một căn cứ.

Chuyện xảy ra **sau** chuyến đi có thể là hậu quả nhưng không thể là nguyên nhân. Ví dụ kể ngày 24 rằng "sáng nay 9h mới dậy" thì đó là sáng hôm sau, nên không được dùng để giải thích vì sao hôm 23 đi lúc 12h.

### Tìm ngược từ manh mối hiếm

Nghe "người chèo thuyền chèo bằng chân", thám tử nghĩ ngay "ở đâu người ta chèo như vậy?", chứ không lấy bốn nơi bất kỳ ra hỏi lần lượt. Máy làm theo cách đó:

1. Có dấu hiệu mới thì AI cho biết **bao nhiêu phần số nơi trong vùng có điều này**, và nêu tối đa ba nơi khớp nhất. Mỗi dấu hiệu được xét riêng, vì chúng có thể xảy ra ở các chỗ khác nhau. Cuối cùng có thêm hai người ước lượng nữa, và mã nguồn lấy trung bình nhân.
2. Dấu hiệu mà hơn 20% số nơi đều có thì không tra. "Sáng xe đón ở khách sạn" đúng với mọi nơi, tra cũng không phân biệt được gì.
3. Số còn lại được tra trên web, hiếm nhất trước, cho các nơi vừa được nêu và các nơi đang dẫn đầu.

| AI chọn mức | Khả năng một nơi chưa tra có điều đó |
|---|---|
| hơn một nửa số nơi có | 70% |
| một phần năm tới một nửa | 30% |
| một phần hai mươi tới một phần năm | 10% |
| dưới một phần hai mươi | 2,5% |
| chỉ một hai nơi trong cả vùng | 0,5% |

Ở bước này lời đề xuất của AI **không làm nơi đó tăng điểm**. Nó chỉ quyết định tra ở đâu; điểm chỉ tăng khi có câu trích thật. Bước [ghép mọi manh mối](#ghép-mọi-manh-mối) ở dưới thì khác. Độ hiếm thì có vào phép tính: một câu trích tốt cho dấu hiệu hiếm kéo nơi đó lên từ khoảng mười lần (mức 2,5%) tới vài chục lần (mức 0,5%), còn trước đây dấu hiệu nào cũng chỉ kéo được khoảng 1,25 lần.

### Ghép mọi manh mối

Có nơi chỉ lộ ra khi đặt mọi manh mối cạnh nhau. Trước lượt tra cuối, ba người đọc riêng tất cả manh mối rồi mỗi người nêu tối đa năm nơi, xếp từ hợp nhất. Họ không được xem máy đang nghi nơi nào.

- Nơi mới thì được thêm vào danh sách, và cũng được đem đi tra trên web.
- Ý kiến của cả ba gộp thành **một manh mối có giới hạn**. Mức khớp thô tối đa 0,9 gấp 90 lần mức 0,01 của nơi không ai nêu. Tỷ số điểm sau khi tính nhiễu còn phụ thuộc các ứng viên khác. Nêu sau, hoặc chỉ một người nêu, thì được ít hơn. Hai nơi nêu liền nhau mà giải thích được ngần ấy manh mối thì chia đều, không phân thứ tự.
- Sau khi trừ phần ý kiến có thể sai, tỷ số thật ở bốn chuyến mù là từ 33 tới 81 lần. Vẫn đủ để lật thứ hạng: nó đã [đẩy nơi đúng từ hạng 1 xuống hạng 5](cham-diem.md#thử-mù-lần-ba-và-so-với-hỏi-thẳng-ai) ở chuyến Núi Trầm.
- Tỷ số thô là lựa chọn thủ công tham khảo [13 chuyến đã biết chuyện thật](cham-diem.md#ghép-mọi-manh-mối-đúng-được-bao-nhiêu). Tỷ lệ nêu đúng một nơi đã ghé không trực tiếp cho biết tỷ số này.
- Đây vẫn là **suy đoán**: ba người đọc lại chính các manh mối đã được tính riêng, nên có phần bị tính hai lần. Báo cáo để nó ở mục riêng, ghi rõ là AI đoán, và không tính nó vào bộ manh mối ít nhất.

### Nơi được gọi tên

Lời kể gọi thẳng tên một nơi, như "hồ gươm" hay "quán cafe lục thuỷ", và cho thấy đã tới đó thì tên ấy là một căn cứ riêng. Nơi chưa có trong danh sách được thêm vào, với toạ độ do AI nhớ. Hai chỗ cách nhau dưới 3 km là hai điểm dừng của cùng một chuyến. Nơi chỉ nhắc tới, đi ngang qua hoặc nói là không tới thì không được tính là đã tới. Khi chỉ còn một nơi đáng nghi do chính lời kể gọi tên, máy bỏ lượt tra để so sánh các nơi và dành tiền cho phần dựng chuyện.

Ngã tư, bến xe hay thị trấn mà họ chạy qua hoặc đổi xe ở đó thì cho biết **hướng đi**. Muốn tới một nơi mà phải vòng xa mới qua được chỗ ấy thì nơi đó giảm còn một phần mười. Không loại hẳn, vì người ta vẫn có thể đi vòng.

## Thử bằng chuyện đã có trên mạng

Khi chấm bằng một bài blog có thật thì phải giấu bài đó đi, bằng `--chan tên-miền`. Có ba lớp:

- Tên miền bị cấm được lọc khỏi mọi lượt tìm, trước khi kết quả tới tay AI.
- AI không mở được trang thuộc tên miền đó. Bước kiểm câu trích cũng không nhận nó, kể cả khi một trang khác chuyển hướng tới.
- Nếu kết quả tìm, trang AI định mở hoặc câu trả lời vẫn có địa chỉ bị cấm thì câu trả lời ấy bị bỏ, không vào hồ sơ.

Mỗi danh sách cấm có kho nguồn riêng, bắt đầu từ trống và không đọc kho thường. Tra trực tiếp bằng Gemini chưa lọc được nên máy từ chối chạy khi có `--chan`.

Cách này không giấu được trang khác chép lại bài gốc, và không xoá được điều model đã đọc lúc huấn luyện.

## Cách tính

Mỗi manh mối cho biết nó hợp với từng nơi tới đâu, từ 0 đến 1. `p_wrong` là khả năng chính manh mối đó sai.

| Manh mối | So với | `p_wrong` |
|---|---|---|
| Kịp đi về | Giờ lái xe khi đường thoáng, cộng ít nhất nửa tiếng ở lại | 0: không kịp thì loại hẳn |
| Độ cao | Độ cao tại nơi đó và xung quanh trong 5 km | 5% |
| Đường đi | 300 ngày có thể xảy ra, xem mục dưới | 5% |
| Lạnh, mưa | Thời tiết từng giờ của ngày đó | 5% |
| Sương mù | Mã thời tiết, tầm nhìn nếu có, độ ẩm và mây thấp | 20%; 50% nếu ảnh đã cho thấy có sương |
| Thứ nhìn thấy hoặc gặp ở đó | Mô tả tra được của từng nơi, hoặc loại nơi | 10% |
| Tiền vé | Số người nhân giá vé, cộng tiền gửi xe | 10% |
| Vị trí ghi trong ảnh | Toạ độ nơi đó | 1% |

Trong `core.infer`, chỉ manh mối chắc chắn mới trực tiếp loại một khả năng. Trong cả quy trình, `trip.solve` còn thu hẹp danh sách đến 99,5% tổng điểm trước khi tra thời tiết. Khi người kể nhắc lạnh, mưa hoặc sương, các nơi thiếu số liệu trong khung giờ cũng bị bỏ. Nơi thật vì thế vẫn có thể rời danh sách.

### Con người, thiên nhiên và chuyện bất ngờ

Với mỗi nơi, máy thử 300 ngày có thể xảy ra rồi xem bao nhiêu ngày khớp với lời kể.

| Yếu tố | Cách đưa vào |
|---|---|
| Chạy nhanh, bình thường, chậm | Giờ lái nhân 1,0, 1,3 hoặc 1,6 |
| Nhớ không chính xác | Giờ lệch ngẫu nhiên khoảng 15 phút; độ cao nói số tròn thì được phép lệch nhiều hơn |
| Chỉ nói buổi, như "sáng đi, chiều về" | Lấy tạm một giờ cho mỗi buổi (sáng 8h, chiều 17h, tối 20h) và cho lệch khoảng một tiếng; báo cáo nhắc là giờ lấy tạm |
| Không kể giờ đi hoặc giờ về | Lấy tạm 8h và 18h, cho lệch khoảng 2–3 tiếng; báo cáo ghi rõ là giờ lấy tạm. Không biết ngày nào thì mới dừng lại |
| "chạy 2h mới tới" | Hiểu là đi mất hai tiếng, không phải tới lúc 2 giờ |
| Nói rời một thành phố, như "từ Hà Nội đi chơi" | Phố phường trong vòng 10 km quanh đó chỉ còn 5% khả năng là nơi đến; kể một địa chỉ cụ thể thì không áp dụng |
| Chỉ kể lúc bắt đầu quay về, không kể lúc về tới nhà | Giờ rời đi lấy theo lời kể, giờ về tới nhà tính từ quãng đường; báo cáo ghi rõ đó là giờ máy tính. Bắt đầu xuống núi chưa phải là về: kể xuống mất bao lâu thì cộng thêm |
| Kể một giờ mà lúc đó vẫn chưa tới nơi, như "chạy một tiếng thì thấy biển chỉ đường" | Nơi gần quá thì phải la cà lâu hơn mới khớp, nên khả năng giảm nhanh: một nửa ngay từ đầu, rồi giảm tiếp theo số giờ thừa. Lời kể chỉ ngụ ý, như "11 giờ trưa chân tay mỏi rã rời", thì tin 60% (số tự chọn) |
| Đi xe buýt, xe đạp hay đi bộ | Giờ đường tra được là của ô tô, nên tính lại: xe buýt khoảng 28–45 km/h, xe đạp khoảng 12–20 km/h, xe đạp điện 17–28 km/h, đi bộ 3–5,5 km/h (số tự chọn) |
| Đi nhóm chờ nhau | Trung bình 6 phút với 2 người, 18 phút với nhóm đông hơn |
| Lạnh, sương | Đi chậm hơn, có thể dừng đổi lái hay chụp ảnh |
| Lần dừng đã được kể | Trung bình 15 phút; hỏng xe, hết điện, phải sạc hay chờ người giúp thì trung bình 1 tiếng |
| Ngại đổ đèo khi trời tối, ngại ở ngoài trời lạnh quá lâu | Giảm khả năng của những ngày như vậy |
| Thích đi gần | Nơi càng xa thì khả năng ban đầu càng thấp |
| Tắc đường, hỏng xe, lạc | 8%, 3% và 5% |

Các con số trong hai bảng trên do người viết tự chọn, **chưa hiệu chỉnh bằng dữ liệu thật**.

### Một ngày có thể ghé nhiều chỗ

Mỗi khả năng là **nơi xa nhất** của chuyến đi, kèm tối đa ba chỗ ghé khác. Mỗi manh mối về nơi chốn chỉ cần khớp với **một** chỗ trong ngày. Ví dụ leo bậc đá ở Hang Múa, ngồi thuyền ở Tam Cốc.

Cho ghé thêm thì dễ sinh thói nhồi điểm dừng cho khớp hết lời kể. Nên chỗ ghé thêm phải trả giá:

- **Chuyến nhiều chỗ vốn hiếm hơn.** Mức ban đầu là 52%, 36%, 10% và 2% cho một, hai, ba, bốn chỗ, đo từ [417 chuyến đi trong ngày ở Nam Kinh](https://discovery.ucl.ac.uk/10178712/1/accepted%20version%20Qi%20et%20al.%202023.pdf). Chưa có số liệu như vậy cho Việt Nam.
- **Phải chọn đúng nó giữa hàng trăm nơi.** Chỗ càng xa điểm kia thì càng ít khả năng: cứ thêm một tiếng xe thì còn khoảng một phần năm. Cùng nghiên cứu trên cho biết thời gian trung bình mỗi chặng dưới nửa tiếng ở 55% số chuyến.
- **Phải kịp giờ:** mỗi chỗ ít nhất nửa tiếng, cộng thời gian lái thêm.
- **Phải được tra rồi.** Nơi chưa biết gì thì không được dùng để giải thích một manh mối, trừ khi đã biết điều đó hiếm tới đâu.

Cách nghĩ này giống chẩn đoán khi bệnh nhân có thể mắc nhiều bệnh cùng lúc: tìm bộ [nhỏ nhất và hợp lý nhất](https://cspo.org/wp-content/uploads/2014/11/read_Peng-Reggia-Plausibility-of-Dignostic-Hypotheses.pdf) giải thích được mọi triệu chứng. Có dấu hiệu không khớp với nơi nào đã biết thì báo cáo ghi thêm "một chỗ khác chưa rõ". Câu nói "chỗ đầu tiên" hay "chỗ cuối cùng" chỉ được gán cho điểm đầu hoặc điểm cuối của tuyến.

Báo cáo có hai bảng: nơi xa nhất, và **khả năng đã ghé từng nơi**. Bảng sau cộng lại có thể quá 100%.

Trước khi kể chuyện, nếu có điểm xuất phát và lời kể chưa gọi tên nơi đã đến, máy tra lịch trình phổ biến cho nơi đứng đầu. Máy giữ điểm dừng có tên trong đúng câu trích đã xác minh. Nếu câu trích hoặc cả trang không kể đúng thứ tự AI đưa ra, máy ghi “chưa rõ thứ tự”. Chỉ nơi đang xét được dùng các điểm gợi ý này. Cảnh chỉ dựa vào lịch trình của khách khác, kể cả khi kèm phép tính hoặc suy đoán, phải mang nhãn “chỉ là đoán”, và báo cáo đếm riêng các chỗ ghé như vậy. [Các phép thử](../tests/test_blind.py) kiểm cả trường hợp AI tự nhận “gần như chắc”.

### Một con số có thể cho biết nhiều hơn những gì nó ghi

"260k cho 2 xe, gồm 10k một xe" không nói đi mấy người. Trừ 20k gửi xe còn 240k, tức 4 người × 60k hoặc 6 người × 40k. Hai xe máy thường chở 4 người, nên cách chia 6 người vẫn được giữ nhưng điểm thấp hơn. So với giá vé từng nơi thì ra cùng lúc số người và nơi đến.

## Tra cứu và chấm nguồn

Giá vé Tam Đảo trên mạng có ít nhất bốn mức: miễn phí, 30k, 40k và 60k. Trước đây mỗi lần chạy máy chỉ gặp vài trang, trang nào cũng nặng như nhau, nên xác suất nhảy theo trang tình cờ gặp. Giờ máy làm như sau:

1. **Tìm mà không để lộ manh mối.** Câu tìm giá vé chỉ nêu nơi cần tra. Hỏi "có phải 60k không" thì dễ tìm ra đúng trang nói 60k.
2. **Tra nhiều loại nguồn:** trang chính thức, báo chí, cẩm nang. Nếu nhiều mức giá chỉ gặp đúng một lần thì chắc còn sót, nên tra thêm hai loại nữa.
3. **Ba lượt chấm riêng cho mỗi nguồn,** không cho người chấm biết vụ việc. Độ nặng là tích của ba điểm:

| Điểm | Các mức |
|---|---|
| Đúng nơi | đúng nơi này 1; cùng khu nhưng là điểm khác 0,3; nơi khác 0; không rõ 0,5 |
| Loại nguồn | chính thức 1; báo chí 0,8; trang du lịch 0,5; cá nhân 0,4 |
| Độ mới so với ngày đi | trong 1 năm 1; 2 năm 0,8; 3–4 năm 0,6; cũ hơn 0,3; không ghi năm 0,6 |

4. **Nhiều trang cùng nói một giá thì giá đó chắc dần tới 1,** chứ không cộng dồn để lấn át giá khác. Trang chép lại nhau chỉ tính một phiếu.
5. **Vòng cuối luôn chạy đủ cho mọi nơi còn nghi.** Dừng ngay khi thấy đủ chắc thì kết quả sẽ nghiêng về bên đang thắng.
6. **Bằng chứng về nơi nào thì tính cho nơi đó.** Hỏi về Tam Cốc mà trang chỉ nói tới Hang Múa ở ngay cạnh thì điểm thuộc về Hang Múa.
7. **Không để kết luận treo vào một trang.** Máy thử bỏ từng trang ra; nếu nơi đứng đầu đổi quá 10 điểm thì tìm thêm nguồn khác cho dấu hiệu đó. Nó tìm cho mọi nơi còn nghi, vì chỉ tìm cho bên đang dẫn đầu thì bên đó luôn thắng.

Dấu hiệu khác, như cảnh trong ảnh hay hàng quán, cũng được chấm nguồn theo ba điểm trên. Mỗi nơi bắt đầu ở [mức hiếm chung](#tìm-ngược-từ-manh-mối-hiếm) của dấu hiệu, rồi từng trang kéo đi theo độ nặng của nó: trang yếu chỉ kéo một chút, và mọi trang cộng lại kéo tối đa một phần ba quãng đường. Có giới hạn này vì nơi nổi tiếng luôn có nhiều trang viết hơn, mà nhiều trang không có nghĩa là hợp hơn. Nhiều câu trên cùng một trang là một nguồn, và các mẩu cắt từ cùng một câu kể là một dấu hiệu.

Báo cáo có bảng điểm từng nguồn. Các mức điểm trên là số tự chọn.

### Tên riêng trên biển và trong lời kể

Tên riêng được xử lý khác các dấu hiệu còn lại:

- **Tên đọc được trên biển, băng rôn** (địa danh, vị thần, công trình, sự kiện) là một dấu hiệu tách riêng. Nơi nào chưa có trang web nói có tên đó thì chỉ được 0,1 điểm. Nhờ vậy một bức tượng lạ không tra ra được không làm loãng cái tên nằm cạnh nó.
- **Lời kể gọi thẳng tên nơi đã tới** thì được dùng ngay, vẫn chừa 10% khả năng nói sai. Mã nguồn chỉ hỏi AI khi lời kể có tên một nơi trong danh sách, và AI phải phân biệt "đã tới" với "chỉ nhắc tới" hay "không tới".

## Sơ đồ bên trong nơi đến

Biết đã tới Ba Vì chưa đủ để kể lại một buổi chiều. Phải biết bãi xe nằm giữa hai ngôi đền thì mới suy ra được: muốn qua đền thứ hai phải xuống lại bãi xe, và người mệt có thể ngồi lại đó chờ.

Với tối đa hai nơi có khả năng từ 15% trở lên, máy dựng sơ đồ từ ba nguồn:

| Nguồn | Cho biết | Kiểm bằng |
|---|---|---|
| OpenStreetMap | Bãi xe, hàng ăn, đền chùa, đỉnh núi, đường và bậc thang, kèm toạ độ | Tính lại đường ngắn nhất từ bãi xe |
| Trang web | Mỗi đền thờ ai, bao nhiêu bậc, chỗ ăn ở đâu | Câu trích phải có thật trên trang |
| Ảnh bản đồ du lịch đặt trong `data/ban_do/<mã nơi>/` | Các cốt độ cao, tên khu, lối đi | Chưa kiểm tự động, chỉ để đối chiếu |

Cùng một dữ liệu được dùng làm hai việc. **Máy đọc bản chữ:** mỗi khu một dòng với quãng đi bộ, độ cao phải leo, số phút lên xuống, khu nào phải quay lại bãi xe mới sang được. **Người đọc xem bản vẽ:** một file SVG đúng tỉ lệ, có số thứ tự các cảnh.

Khu phố có hàng nghìn hàng quán, nên máy chỉ giữ chỗ được lời kể gọi tên, vài bãi xe và các điểm tham quan gần nhất; bản vẽ chỉ hiện chỗ có trong câu chuyện. Bãi xe trong phố là bãi gần tâm khu nhất trên bản đồ, không phải bãi đã biết là họ gửi.

Tốc độ leo là số tự chọn: lên 5–10 m độ cao mỗi phút, xuống 10–20 m, cộng thêm quãng đi ngang. Bản đồ không ghi lối đi thì quãng đường chỉ là ước lượng, và vẽ bằng nét chấm.

## Chỗ lời kể bỏ ngỏ

Lời kể ngắn nên phần lớn câu chuyện nằm ở chỗ không ai nói. Mã nguồn tự đặt câu hỏi từ những gì đã có:

- Mỗi lần dừng được kể trên đường: ở chiều đi, chiều về hay cả hai? Dừng ở chính nơi đến thì không hỏi câu này.
- Sơ đồ có khu phải leo: đã lên khu nào, khu nào trước? Nhóm từ ba người: cả nhóm có đi cùng nhau không, hay có người ở lại chờ?
- Lời kể không nói số người và không suy ra được từ tiền vé: đi một mình, hai người, hay từ ba người trở lên?
- Lời kể gọi tên hai hoặc ba chỗ có trên sơ đồ: ghé chỗ nào trước, có chỗ nào ghé hai lần không?
- Một chỗ được kể ở nhiều câu, có câu kèm giờ, có câu không: việc không kèm giờ thuộc lần ghé nào?
- Xe hỏng hay hết điện giữa đường: mọi người về bằng cách nào?
- Đi xe điện: có sạc giữa chuyến không, mấy lần, bao lâu, và trong lúc chờ thì ở đâu? Máy tự tra quãng đường thật của một lần sạc, giờ sạc và chỗ sạc; mã nguồn tính sẵn mỗi giờ cắm sạc chạy thêm được bao nhiêu km.
- Lời kể có chuyện ăn: trước chuyến đi đã ăn chưa, và lần ăn đầu tiên là lúc nào? Lời kể nói số lần ăn thì câu chuyện phải có đủ bấy nhiêu lần.
- Vì sao tới giờ đó mới lên đường? Về tới nơi thì làm gì trước tiên?

Mỗi câu có sẵn 2–6 cách trả lời, không chồng lên nhau, và dùng được cho mọi chuyến đi. Trước đây AI tự nghĩ ra các cách, nên mỗi lượt một bộ khác nhau và không so được với nhau.

Mười hai người chấm AI cho phần trăm từng cách, không ai biết điểm của ai. Mã nguồn lấy trung bình, rồi kéo bớt về mức chia đều, vì trên hai chuyến đã biết đáp án [máy tự tin quá mức](loi-suy-luan.md). Phần "chưa biết" không bao giờ bằng 0. Mỗi người thấy các cách theo một thứ tự khác, vì cách đứng đầu danh sách hay được thêm 5–10 điểm. Đây là chỗ duy nhất AI được cho thẳng phần trăm: tính từ mức hay gặp và độ mạnh của căn cứ, như ở mục "Hỏi tại sao", thì chỉ có vài nấc nên một người đổi ý là con số nhảy mạnh. Đổi lại, 12 người này cùng một model nên **trung bình của họ chỉ cho biết model nghĩ gì, không phải 12 bằng chứng**.

Hai cách đứng đầu cách nhau dưới 25 điểm thì báo cáo ghi "chưa ngã ngũ", và câu chuyện phải kể cả hai kèm phần trăm chứ không chọn hẳn một. Nhờ vậy một thay đổi nhỏ không làm cả câu chuyện lật sang hướng khác.

Điều suy ra mang mã **G** để không lẫn với bằng chứng, và không được dùng làm căn cứ khi hỏi "tại sao".

## Kể theo từng cảnh

Có những câu mà trả lời khác đi thì cả ngày khác hẳn: mấy người đi, ghé đâu trước, lên khu nào, cả nhóm có tách ra không. Máy ghép các câu này thành những bộ giả định, rồi kể **tối đa ba bản trọn vẹn** cho nơi đang dẫn đầu, mỗi bản kèm xác suất. Xác suất của một bản là tích xác suất từng câu, tức coi các câu là độc lập, nên chỉ là ước lượng. Chỉ bản đầu được chấm điểm.

Câu chuyện gồm 8–12 cảnh, từ trước lúc đi tới sau khi về. Mỗi cảnh ghi rõ giờ, khu nào trên sơ đồ, ai có mặt, làm gì, vì sao, trong người ra sao, chắc tới đâu, và khả năng khác là gì. Nhóm tách ra thì mỗi nhánh một cảnh.

Đầu mỗi câu chuyện có một khung do mã nguồn tự ghi: rời nhà, tới nơi, ở lại, rời đi lúc nào, mấy người theo tiền vé, chỗ dừng chân đầu tiên cao bao nhiêu và chỗ ăn gần nhất. Trước đây để AI tự nhắc tới các điều này thì có lượt nhắc, có lượt quên.

Cảnh chỉ được ghi "gần như chắc" khi có lời kể hoặc ảnh làm căn cứ. Chuyện xảy ra sau chuyến đi chỉ được nằm ở phần sau chuyến đi.

## Đọc cả loạt ảnh

Các ảnh đứng liền nhau trong thư mục được xem chung một lượt. Đặt cạnh nhau mới thấy chỗ nào ở dưới, chỗ nào phải leo mới tới, sương dày lên hay tan đi, và nhóm có ít nhất mấy người. Cả loạt chỉ tính là **một** dấu hiệu khi tìm nơi đến, vì các ảnh cùng một chuyến không độc lập với nhau. Máy không nhận dạng người và không chép biển số xe.

## Hỏi "tại sao"

Mỗi câu hỏi giữ vài nguyên nhân cạnh tranh, luôn chừa một phần cho "lý do khác, chưa biết". AI nêu nguyên nhân và căn cứ; mã nguồn tính phần trăm từ mức hay gặp và độ mạnh của căn cứ. Các hệ số này cũng tự chọn, nên phần trăm ở đây chỉ để xếp thứ tự.

Chuỗi nhân quả phải có ít nhất hai bước dựa vào bằng chứng; bước tự suy ra được ghi là suy đoán.

## Nhiều agent cùng suy đoán

Bật bằng `--nhom 5`. Phần này có ba vòng:

1. **Đoán riêng.** Mỗi agent nhìn cùng bằng chứng theo một góc: đường đi, tiền bạc, tự nhiên, thói quen, và nghi ngờ (giả sử có một câu sai). Các agent không thấy ý của nhau, và không thấy máy đang nghiêng về đâu.
2. **Phản biện.** Mỗi giả thuyết đứng đầu có một agent khác lo việc bác bỏ nó. Lý do không chỉ ra được dòng bằng chứng thì bị bỏ.
3. **Kiểm thử.** Hai câu hỏi được nhiều agent đòi tra nhất sẽ được tra cho mọi nơi như nhau, và câu trích vẫn phải có thật.

**Số phiếu không cộng vào xác suất.** Các agent dùng chung một model nên dễ sai giống nhau: năm phiếu giống nhau không phải là năm bằng chứng. Nhóm chỉ đổi được xác suất khi thêm nơi mới hoặc tra ra bằng chứng mới.

Khi dùng Gemini, mỗi agent bắt đầu bằng một khoá riêng và tự chuyển khoá khi gặp lỗi.

## Soát cả câu chuyện

Từng bằng chứng đúng riêng lẻ chưa chắc ghép lại thành chuyện hợp lý. Mỗi kịch bản viết xong được đọc lại từ đầu đến cuối:

- **Mã nguồn đếm:** các cảnh có đúng thứ tự giờ không, có khoảng trống dài nào không, nhóm tách ra thì các nhánh có đủ người không, có đủ giờ leo hết các khu đã kể không, tiền có khớp không, bằng chứng nào chưa được nhắc tới.
- **AI đọc:** bước nào cần một điều kiện mà câu chuyện không có. Ví dụ hai người đi hai xe thì không có ai ngồi sau để đổi lái, nên phải có ít nhất ba người.

Có chỗ mâu thuẫn thì viết lại một lần, và chỉ giữ bản mới nếu nó ít lỗi hơn. Kết luận "liền mạch" hay "còn chỗ gượng" **không đổi xác suất**: nơi sai vẫn có thể có một câu chuyện rất trơn tru.

## Hỏi lại một câu

Trong `neo solve`, người dùng có thể chọn một câu hỏi đóng trước khi thấy bảng dự đoán. Trong các [câu về loại nơi, điểm đi, khoảng cách và mưa](hoi-mot-cau.md), `--hoi` chọn câu có mức tăng kỳ vọng lớn nhất ở hạng nhất. `--hoi-bit` chọn câu có nhiều bit thông tin nhất. Tuỳ chọn riêng [`--hoi-huong`](hoi-huong.md) cần một điểm xuất phát, chia góc phương vị thành tám hướng và giữ nguyên điểm của nơi cách điểm đi không quá 5 km. Máy không lưu câu trả lời.

[`--mo-rong`](mo-rong.md) so bảng thông thường với một lượt `trip.solve(full_pool=True)` dùng dữ liệu đã lưu. Bảng mở bỏ riêng bước lọc theo tổng điểm 99,5%, giữ điều kiện thời gian và quy tắc lấy thời tiết của bảng thường. Khi kết hợp với một cách hỏi, chỉ so nếu người dùng trả lời và có thể tính lại cùng câu trên bảng mở. Không đổi câu giữa hai lượt.

### Hỏi mở khi điều tra

Cuối báo cáo, máy chọn đúng một câu đáng hỏi lại người kể. Hai nơi đến còn ngang nhau thì câu đó là câu [tách hai nơi](#hai-nơi-khớp-gần-như-nhau), vì sai nơi là sai cả câu chuyện. Còn lại thì mã nguồn tự tính, không gọi AI:

1. Chia cả chuyến cho các cảnh. Cảnh "gần như chắc" không mờ, "có khả năng" mờ một nửa, "chỉ là đoán" mờ hoàn toàn.
2. Các cảnh mờ liền nhau thành một đoạn. Đoạn có nhiều giờ mờ nhất được chọn. Đoạn chiếm hơn 60% chuyến đi thì chỉ hỏi phần ở nơi đến, để người kể khỏi phải kể lại từ đầu.
3. Hai đầu của đoạn được gọi bằng chính lời người kể. Câu hỏi để mở và không nhắc điều máy đang đoán.

Máy không chọn câu nó phân vân nhất. "Về tới nơi làm gì trước tiên" có bốn cách ngang nhau, nhưng biết rồi thì cả ngày vẫn mờ như cũ. Cách hỏi theo trục giờ, kèm ai làm gì ở từng chỗ, dựa theo [nghiên cứu về lấy lời kể](loi-suy-luan.md#nghiên-cứu-nói-gì).

`neo answer` ghi câu trả lời thành manh mối tiếp theo, rồi `neo investigate` chạy lại. Hết đoạn đáng hỏi thì máy không hỏi nữa.

Câu trả lời thường nêu tên nhiều chỗ xa nhau. Chỗ nằm trên đường tới một nơi khác cũng được kể thì được coi là chỗ ghé, không tranh chỗ với nơi đến.

### Hai nơi khớp gần như nhau

Hai nơi cách xa nhau, không cùng nằm trong một ngày đi, và nơi thứ hai còn từ 10% trở lên thì máy làm thêm một bước:

1. AI so hai nơi, tìm điều khác nhau mà lời kể có nhắc tới, rồi tra điều đó cho **cả hai** như nhau. AI không được biết máy đang nghiêng về đâu.
2. AI viết một câu hỏi mở mà người đi nơi này và người đi nơi kia sẽ trả lời khác hẳn. Mã nguồn bỏ câu hỏi nào nhắc tên một trong hai nơi, để người kể khỏi bị dẫn theo.
3. Tra xong mà nơi thứ hai vẫn còn từ 20% thì đầu báo cáo ghi "Chưa ngã ngũ" và nhắc đừng coi nơi đứng đầu là đáp án.

Phần có ích nhất là câu hỏi, không phải lượt tra, xem [kết quả đo](cham-diem.md#hai-nơi-giống-nhau). Các mức 10% và 20% là số tự chọn.

## Kiểm lại bằng chứng

Máy bỏ hẳn từng manh mối ra, rồi hỏi các manh mối còn lại: "vậy đáng lẽ phải là bao nhiêu?". Làm vậy thì một câu sai không tự bênh vực được mình.

| Kết luận | Nghĩa |
|---|---|
| đáng tin | Đặt cạnh các manh mối khác thì không đáng ngờ hơn lúc đầu |
| cần xem lại | Đáng ngờ hơn lúc đầu, nhưng chưa tới 1/3 |
| nghi sai | Khả năng sai từ 1/3 trở lên, hoặc không nơi nào khớp |
| đúng, số liệu tra được bị sót | Ảnh đã xác nhận, nên chỗ lệch là do số liệu |
| chưa kiểm được | Chưa tra được gì để đối chiếu |

Ví dụ, sửa "1000 m" trong vụ Ba Vì thành "2500 m" thì máy nghi câu này và đoán thật ra khoảng 1115 m.

Thứ không đo được bằng số, như hai trang web ghi hai giá khác nhau, thì để AI đối chiếu. AI phải chỉ ra dòng mâu thuẫn cụ thể. Con số nào không có sẵn trong các dòng đó thì báo cáo ghi rõ là AI tự tính.

## Cân manh mối

Manh mối có hai loại giá trị, nên báo cáo ghi cả hai:

- **Tìm nơi đến:** bỏ manh mối đó đi thì nơi đứng đầu mất bao nhiêu phần trăm.
- **Dựng diễn biến:** bao nhiêu bước và nguyên nhân dựa vào nó. Lạnh và sương hầu như không giúp tìm ra Ba Vì, nhưng giải thích vì sao phải đổi lái, chờ nhau và dừng chụp ảnh.

Máy cũng tính khả năng từng manh mối bị sai, và tìm bộ nhỏ nhất vẫn ra cùng đáp án.

Những thứ dễ làm lệch kết quả:

- Số tròn, giờ nhớ nhầm, giá đăng trên mạng đã cũ.
- Số liệu thời tiết là mô hình, hay sót sương trên núi.
- Nơi nổi tiếng có nhiều bài viết hơn, nên dễ tìm được bằng chứng hơn.
- Một bằng chứng bị tính hai lần. Máy đã gộp các mẩu cùng câu và các trang giá vé chép lại nhau, nhưng chưa nhận ra trang chép ý mà đổi lời.

## Tái hiện và độ lệch

Đây là hai chuyện khác nhau:

- **Tái hiện.** Khi hoàn thành, Neo lưu câu trả lời của AI, chữ trên các trang đã mở, phần kho đã dùng, dữ liệu thời tiết và đường đi có sẵn, sơ đồ, danh sách địa điểm và thiết lập vào thư mục `ho_so/`. `neo replay` chạy lại từ đó, không hỏi AI, không lên mạng, rồi so từng dòng, bỏ qua dòng chi phí. Cần giữ bản mã tương thích và bộ manh mối gốc. Thiếu câu trả lời đã lưu thì máy dừng.
- **Độ lệch khi làm lại:** AI và trang web có thể trả lời khác đi. `neo investigate --lan 5` điều tra năm lần, lần nào cũng hỏi AI lại từ đầu, rồi so với yêu cầu: không lượt nào cách trung bình quá 3 điểm phần trăm.

Lệch nhiều nhất là do **mỗi lượt tình cờ gặp những trang web khác nhau**. Vì vậy máy giữ một kho nguồn trong `data/nguon/kho.json` và bồi thêm qua từng lượt: giá vé theo từng nơi, các dấu hiệu theo từng file manh mối và từng nơi. Thứ gì đã tra ở ba lượt thì dùng luôn kho, không lên mạng nữa; giá vé còn dấu hiệu sót thì tra tiếp tới sáu lượt. Sau 180 ngày thì tra lại, vì giá có thể đã đổi.

Các lượt đầu có thể dao động khi kho còn ít nguồn. [Phép đo Ba Vì](cham-diem.md#độ-lệch-khi-làm-lại) chưa cho biết một vụ mới sẽ ổn định từ lượt nào. `--lan 5` trả báo cáo lượt cuối. Neo giữ xác suất của mọi nơi trong từng lượt trước khi chọn ba cột hiển thị, và đánh giá độ lệch của nơi có điểm trung bình cao nhất. Nếu bảng bị cắt và thiếu nơi cần xét, máy ghi “không rõ” và bỏ kết luận về độ lệch của nơi đó.

`neo replay` kiểm cả thứ tự và xác suất chưa làm tròn, dung sai tuyệt đối 10⁻¹². Bản cũ chỉ có bốn hạng đầu thì chỉ kiểm các hạng đã lưu. Khi có `--chan`, Neo tách kho nguồn và khoá câu trả lời tìm web theo tập miền. Xem [quy trình thử mù](thu-mu.md) và [kết quả phát lại](kiem-dinh-2026-12-26.md#phát-lại-hồ-sơ-cũ).

Phần kể chuyện từng lệch nhiều hơn hẳn phần tìm nơi đến. Ba việc đã kéo nó xuống: các cách trả lời được đặt sẵn và lấy trung bình của 12 người chấm, chỗ chưa ngã ngũ thì kể cả hai cách, và khung giờ do mã nguồn ghi. Số đo ở [Chấm cả câu chuyện](cham-diem.md#chấm-cả-câu-chuyện).

Mỗi báo cáo cũng tự ước tính độ lệch: bỏ từng lượt tra, từng người chấm, từng người ước lượng độ hiếm và từng trang ra rồi xem kết quả đổi bao nhiêu. Nếu cả kết luận chỉ có một nguồn thì lấy luôn mức đổi khi mất nguồn đó. **Ổn định chưa có nghĩa là đúng:** máy có thể sai giống nhau ở mọi lượt.

## Dùng model chạy trên máy

Model phải gọi được công cụ, và xem được ảnh nếu muốn dùng ảnh. Đường đi, độ cao, thời tiết và việc mở trang đã do mã nguồn lo, nên chỉ cần thêm **một công cụ tìm kiếm**, như SearXNG tự cài hoặc một API tìm kiếm. Phần này chưa làm; hiện có Claude qua Claude Code, và Gemini qua Google hoặc router kiểu OpenAI.

## Mã nguồn

| Phần | File trong `src/neo_timeline/` |
|---|---|
| Vòng điều tra, đọc bằng chứng, báo cáo | `investigate.py` |
| Câu còn bỏ ngỏ, kể theo cảnh | `story.py` |
| Sơ đồ bên trong nơi đến | `sitemap.py` |
| Chấm câu chuyện với lời kể thật | `grade.py` |
| Gọi AI | `ai.py` (Claude), `gemini.py` |
| Kiểm câu trích trên trang web | `webcheck.py` |
| Lọc tên miền bị cấm khỏi kết quả tìm | `search_guard.py` |
| Ghi file lưu tạm không bị cụt | `keep.py` |
| Tra giá vé, chấm và gộp nguồn, kể cả nguồn của các dấu hiệu | `sources.py` |
| Lưu hồ sơ, chạy lại, giữ kho nguồn, đo độ lệch | `record.py` |
| Soát cả câu chuyện | `coherence.py` |
| Chọn câu hỏi lại, ghi câu trả lời | `followup.py` |
| Thử hỏi một câu về đích trong `neo solve` | `clarify.py` |
| Tính góc phương vị và khả năng nhớ từng hướng | `compass.py` |
| Tách hai nơi khớp gần như nhau | `apart.py` |
| Nhóm agent suy đoán, phản biện | `panel.py` |
| Kiểm lại bằng chứng, đoán giá trị đúng | `recheck.py` |
| Nguyên nhân cạnh tranh | `causes.py` |
| Cân manh mối, bộ ít nhất | `weigh.py` |
| Lõi suy luận | `core.py` |
| Dựng lại chuyến đi | `trip.py`, `factors.py` |
| Tuyến ghé nhiều chỗ | `route.py` |
| Tìm ngược từ manh mối hiếm | `propose.py` |
| Nhật ký suy nghĩ | `journal.py` |
| Pin xe điện | `battery.py` |
| Địa điểm, đường, thời tiết, ảnh, tiền vé | `places.py`, `roads.py`, `weather.py`, `media.py`, `tickets.py` |
| Phép thử | `simulate.py`, `stress.py` |

## Chưa làm được

- Chuyến nhiều ngày hoặc qua nửa đêm.
- Thứ tự ghé các chỗ trong bảng xếp hạng; hiện chỉ phần kể chuyện mới xếp thứ tự.
- So tiền gửi xe với giá gửi xe của từng nơi.
- Xem nội dung video; hiện chỉ đọc giờ và vị trí.
- Câu hỏi không xoay quanh một chuyến đi.
- Tính đường từ chỗ được gọi tên này sang chỗ kia; giờ đi về vẫn tính tới giữa khu, nên đoạn chạy thêm trong phố chưa vào phép tính.
- Đưa quãng đường của một lần sạc vào phép tính giờ giấc; hiện chỉ dùng khi hỏi và kể chuyện.
- Sơ đồ cho nơi mà OpenStreetMap chưa ghi các khu bên trong.
