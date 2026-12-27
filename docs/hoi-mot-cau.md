# Hỏi thêm một câu có giúp tìm đúng nơi?

Ngày 26/12/2026. Thử riêng phần tính toán của `neo solve`. Đối tượng cần tìm là mã địa điểm xa nhất của chuyến đi. Bài thử này không đo khả năng kể chuyện, đọc ảnh hay hỏi mở của `neo investigate`.

**Hỏi thêm có ích trong mô phỏng, nhưng chưa đủ căn cứ để đổi cách hỏi mặc định.** Trên 800 chuyến xác nhận, tỷ lệ đúng đầu kỳ vọng tăng từ 12,375% lên 14,465% khi ưu tiên hạng nhất. So với cách chọn theo bit, mức tăng chỉ 0,265 điểm phần trăm và có thể do cách lấy mẫu. Khi gỡ đích thật, số lượt sai có điểm từ 80% trở lên tăng từ 6 lên 11. Vì thế cả hai chế độ đều do người dùng chủ động bật.

[Bảng seed 9–16](hoi-mot-cau-09-16.txt) · [Bảng seed 17–24](hoi-mot-cau-17-24.txt) · [Chương trình đo](../examples/hoi_mot_cau.py)

**Hai phép thử tiếp theo** dùng các chuyến khác để [mở lại nơi bị lọc](mo-rong.md) và [hỏi hướng trên bản đồ](hoi-huong.md). So các cách hỏi trên cùng bộ chuyến của từng đợt. Tỷ lệ của các đợt khác nhau còn phụ thuộc vào chuyến được bốc.

## Kết quả xác nhận trên 800 chuyến mới

Giả định người đi bỏ qua 20% số câu. Trong những lần họ trả lời, 10% chọn nhầm nhóm. Điểm trong bảng là trung bình trên mọi khả năng trả lời, kể cả bỏ qua. Các số thập phân là kỳ vọng từ mô phỏng.

| Cách chọn | Đúng đầu khi bốc theo trọng số | Đúng đầu khi bốc đều | Đúng đầu chung | Trong ba hạng đầu | Sai thành đúng / 800 | Đúng thành sai / 800 |
|---|---:|---:|---:|---:|---:|---:|
| Không hỏi | 19,50% | 5,25% | 12,375% | 22,000% | 0 | 0 |
| Luôn hỏi quãng đường | 19,81% | 7,08% | 13,445% | 25,465% | 13,68 | 5,12 |
| `--hoi-bit` | 20,97% | 7,43% | 14,200% | 26,825% | 20,16 | 5,56 |
| `--hoi` | 21,50% | 7,43% | 14,465% | 26,490% | 22,32 | 5,60 |

- **So hai cách hỏi**, `--hoi` cao hơn `--hoi-bit` 0,265 điểm phần trăm ở hạng nhất. Khoảng bootstrap 95% từ −0,39 đến +0,97 điểm phần trăm có chứa 0. Cả hai đạt cùng 7,43% trong nhóm bốc đều. Nếu cần danh sách ba nơi để kiểm tiếp, cách theo bit có kết quả mô tả nhỉnh hơn ở cả hai đợt.
- **So với không hỏi**, `--hoi` tăng 2,09 điểm phần trăm, khoảng bootstrap 95% từ +1,135 đến +3,105. Máy hỏi 786/800 chuyến, gồm 411 câu về loại nơi, 342 câu về quãng đường và 33 câu về mưa. Một đích bị loại từ bước thu hẹp 99,5%. Vẫn tính chuyến này trong mẫu số.
- **Khi người đi nhớ kém hơn**, lợi ích gần như mất. Nếu tỷ lệ nhầm trong số câu trả lời tăng từ 10% lên 30%, `--hoi` chỉ còn 12,445% đúng đầu, hơn không hỏi 0,07 điểm phần trăm. `--hoi-bit` còn 12,250%. Nếu không có câu trả lời sai, hai cách lần lượt đạt 15,475% và 15,175%.

### Điểm cao có làm giảm rủi ro?

| Cách chọn | Từ 80% / 800, danh sách gốc | Sai trong số đó | Sai và đạt ngưỡng cả hai lần với cùng mã | Từ 80% / 800 khi gỡ đích, tất cả sai | Cùng mã đạt ngưỡng cả hai lần khi gỡ đích |
|---|---:|---:|---:|---:|---:|
| Không hỏi | 14 | 2 | 2/14 | 6 | 6 |
| Luôn hỏi quãng đường | 21,64 | 4,48 | 1,84/13,24 | 6,72 | 3,60 |
| `--hoi-bit` | 20,68 | 2,80 | 0,56/11,96 | 8,60 | 3,72 |
| `--hoi` | 21,92 | 4,24 | 2/13,92 | 11 | 5,24 |

Tỷ lệ đúng đầu chung tăng, đồng thời **số lượt sai ở điểm cao cũng tăng**. Ví dụ với `--hoi`, khi gỡ đích thật, 5,76 trong 11 lượt đạt 80% chưa đạt ngưỡng với cùng mã ở hạng nhất trước khi hỏi. Chương trình cảnh báo các lượt mới vượt ngưỡng. Ngay cả khi cùng một nơi đạt ngưỡng cả hai lần, nó vẫn có thể sai. Chưa dùng điều kiện này để tự động xác nhận nơi đến.

**Quyết định cho dự án.** Giữ cả hai lựa chọn để thử, không tự hỏi khi chạy lệnh giải thường. Bước tiếp theo là đo trên người đi thật trước khi họ đọc dự đoán. Ghi riêng số lần họ không nhớ, nhóm trả lời khác nhãn dữ liệu và số lần câu hỏi làm đổi từ đúng sang sai. Đã [kiểm tra riêng việc mở lại danh sách](mo-rong.md) khi câu trả lời không hợp nơi nào.

## Thử ngay

Từ thư mục dự án, dùng [chuyến giả định](../examples/hoi_lai.toml) từ Hà Nội, cao khoảng 300 m, đi mất hai tiếng. Cần danh sách địa điểm cùng dữ liệu đường đi và thời tiết. Lệnh giải có thể tải dữ liệu nếu máy chưa lưu. Hai lệnh dưới đây không gọi AI và không ghi câu trả lời vào hồ sơ.

```bash
uv run neo solve examples/hoi_lai.toml --hoi
uv run neo solve examples/hoi_lai.toml --hoi-bit
```

Máy hỏi trước khi in tên các đích. Nhập số tương ứng, gõ `0` hoặc nhấn Enter nếu không nhớ. Lựa chọn không khớp nơi nào cũng giữ nguyên bảng gốc và có cảnh báo. Mỗi lượt bắt đầu từ cùng một tệp, nên có thể thử các câu trả lời khác nhau. Bỏ cả hai tuỳ chọn để xem báo cáo bình thường.

| Lượt thử với dữ liệu lưu trên máy | Kết quả đầu bảng |
|---|---|
| Bỏ qua câu hỏi | Tam Đảo 8,2% |
| `--hoi`, chọn có mưa | Tam Đảo 17,5% |
| `--hoi`, chọn không mưa | Ba Vì từ 7,7% lên 12,0% |
| `--hoi-bit`, chọn đường một chiều từ 50 đến dưới 100 km | Tam Đảo từ 8,2% lên 14,2% |

Các con số chỉ so sánh những nơi còn trong danh sách. Ví dụ này không có đáp án thật. Với [ví dụ Ba Vì](../examples/hom_qua.toml), đỉnh Ba Vì đạt 93,4% trước khi hỏi và mọi lựa chọn đều giữ nó ở hạng nhất. Vì thế `--hoi` không hỏi.

## Hai cách chọn câu khác nhau ở đâu?

**Theo bit**, máy tìm câu chia đều nhất tổng điểm giữa các lựa chọn. Câu trả lời cho biết mình thuộc nhóm nào. Một nhóm vẫn có thể gồm hàng chục địa điểm khó phân biệt.

**Theo hạng nhất**, máy tính xem có thể chọn đúng thêm bao nhiêu lần nếu nghe câu trả lời rồi mới chọn một địa điểm. Cách này áp dụng [giá trị kỳ vọng của thông tin trong quyết định, Berkeley CS 188](https://inst.eecs.berkeley.edu/~cs188/textbook/vpis/vpi.html), với điểm thưởng 1 khi chọn đúng và 0 khi chọn sai. Neo coi câu trả lời là tín hiệu có thể nhầm.

Ví dụ có năm nơi A–E, điểm lần lượt 40%, 35%, 12%, 8%, 5%. Câu về loại nơi chia thành ba nhóm AB, C, DE. Câu về quãng đường chia thành ACDE và B. Câu đầu được nhiều bit hơn nhưng chưa tách được A và B. Câu sau có thể đưa B lên đầu. [Kiểm thử](../tests/test_clarify.py) tính cả trường hợp nghe một câu trả lời ngoài hai nhóm có mặt trong bảng.

Với phương án `o` gồm điểm đi và đích, gọi `p(o)` là điểm hiện có. Với `k` lựa chọn, xác suất nghe câu trả lời `r` bằng 0,9 nếu trùng nhóm và `0,1/(k−1)` nếu khác. Với mỗi câu, [mã tính](../src/neo_timeline/clarify.py) thực hiện ba bước.

1. Với từng đáp án `r`, tính `J(d,r)` bằng tổng `p(o) × P(r|o)` trên các phương án có cùng đích `d`. Phải cộng trước khi chọn đích. Hai điểm xuất phát khác nhau vẫn có thể dẫn đến cùng một nơi.
2. Lấy giá trị lớn nhất của `J(d,r)` theo đích cho mỗi đáp án, cộng qua mọi đáp án rồi trừ điểm hạng nhất ban đầu. Chọn câu có mức tăng dương lớn nhất. Nếu bằng nhau thì ưu tiên câu có nhiều bit hơn. Tỷ lệ bỏ qua giả định như nhau cho mọi câu nên không đổi thứ tự.
3. Khi người đi chọn `r`, chia từng `J(d,r)` cho tổng trên tất cả đích. Điểm thấp vẫn được giữ. Không sửa manh mối gốc, không tìm lại địa điểm bị loại và không tính lại kịch bản.

**Các câu có thể hỏi** gồm loại nơi, nơi xuất phát nếu có nhiều điểm đi đã biết, quãng đường một chiều và mưa. Quãng đường dùng hai ranh giới 50 và 100 km. Mưa dùng tổng từ 0,5 mm trong khung giờ chuyến đi. Không hỏi mưa khi lời kể đã nhắc mưa hoặc thiếu số liệu ở bất kỳ nơi nào còn xét. Mô hình thời tiết cả khung giờ có thể khác điều người đi thấy khi ở tại chỗ. Một thị trấn ven biển cũng có thể được người kể xếp vào nhóm khác với nhãn dữ liệu.

**Vì sao bỏ câu hỏi về miền?** Quy tắc cũ trong [places.py](../src/neo_timeline/places.py) dùng tọa độ và độ cao nên xếp núi Bà Đen vào Tây Nguyên. [Ban quản lý khu du lịch núi Bà Đen](https://khudulichnuibaden.tayninh.gov.vn/gioi-thieu-nui-ba-den) và [Cơ sở dữ liệu ngành Du lịch](https://csdl.vietnamtourism.gov.vn/dest/?item=99) xác định đây là núi ở Nam Bộ. Dùng cùng quy tắc sai để tạo đáp án và chấm có thể che mất lỗi này. Tạm bỏ câu về miền ở cả hai cách chọn, kể cả trong danh sách gợi ý của `neo solve` thông thường. Muốn mở lại cần dữ liệu vùng đã xác minh.

## Thiết kế chốt trước khi đo

- Dùng `simulate.make_trip` với 100 chuyến cho mỗi seed. Bốc theo trọng số ở seed 9–12 và bốc đều ở seed 13–16. Tách hai dãy để không dùng lại cùng chuỗi ngẫu nhiên. Mỗi chuyến chạy hai lần, có danh sách gốc và gỡ đúng mã nơi thật. Giữ nguyên mọi manh mối. Chọn câu riêng từng lần, trước khi dùng đáp án để mô phỏng người trả lời.
- So trên cùng chuyến bốn cách gồm không hỏi, hỏi quãng đường một chiều, ưu tiên số bit như báo cáo cũ (tối thiểu 0,1 bit) và ưu tiên tăng xác suất chọn đúng hạng nhất (chỉ hỏi khi mức tăng dương). Dùng chung quy tắc cập nhật và cùng bộ câu có thể hỏi. Chỉ thay đổi thứ hạng trong bảng hiện có.
- **Phép so chính** là chênh lệch tỷ lệ đúng hạng nhất giữa hai cách chọn câu, tính trên cả 800 chuyến có danh sách gốc, kể cả khi máy không hỏi hoặc người đi bỏ qua. Báo riêng hai kiểu bốc. So cả với không hỏi để biết có nên hỏi.
- Giả định 20% bỏ qua, trong số trả lời có 10% chọn nhầm, chia đều giữa các đáp án sai. Máy luôn tính với giả định 10% nhầm. Tính trung bình theo trọng số của mọi câu trả lời, không bốc ngẫu nhiên một câu. Thử thêm người không nhầm và người nhầm 30%, vẫn bỏ qua 20%. Tất cả là giả định để thử độ nhạy.
- Theo dõi thêm số lần sai thành đúng, đúng thành sai, ba hạng đầu, tỷ lệ đứng đầu đạt 80% và số sai ở ngưỡng này. Đo cả khi thiếu đích. So với quy tắc thận trọng chỉ ghi nhận nếu cùng mã đứng đầu và đạt ngưỡng cả trước lẫn sau. Ngưỡng 80% dùng để so với [đợt trước](kiem-dinh-2026-12-26.md).
- Một chuyến vẫn là một đơn vị. Hai lượt giữ và gỡ đích, các câu trả lời giả định và các cách chấm trên cùng chuyến không làm tăng cỡ mẫu. Dùng lại dữ liệu đường đi và thời tiết của bộ giải để tạo đáp án, nên kết quả này cần kiểm tiếp trên người thật.

### Đợt xác nhận

Sau khi phát hiện lỗi phân miền ở đợt đầu, loại câu hỏi về miền ở cả hai cách chọn và giữ nguyên các tham số khác. Đo lại trên seed 9–16 rồi kiểm bằng 800 chuyến mới, seed 17–20 theo trọng số và 21–24 bốc đều. Phép so chính giữ nguyên. Ước lượng khoảng 95% cho chênh lệch theo cặp bằng cách bốc lại có hoàn lại riêng trong từng nhóm, 10.000 lần. Đo thêm mức tăng so với không hỏi. Không gộp đợt chỉnh và đợt xác nhận thành một tập nghiệm thu.

Mỗi chuyến đóng góp một hiệu giữa hai xác suất đúng sau khi tính cả các khả năng bỏ qua và nhớ nhầm. [Bootstrap theo cặp](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html) lấy lại các hiệu này, giữ 400 chuyến mỗi nhóm trong từng lần bốc. Dùng phân vị 2,5% và 97,5%, seed 20261226. Khoảng này mô tả dao động khi bốc lại chuyến từ bộ sinh, chưa bao gồm sai số của giả định về trí nhớ, dữ liệu hay mô hình.

## Đợt đầu với seed 9–16

**Đọc số thập phân trong bảng.** Có 800 chuyến. Nếu câu có ba lựa chọn, chuyến đó đóng góp 0,20 lượt cho trường hợp bỏ qua, 0,72 lượt cho lựa chọn đúng và 0,04 lượt cho mỗi lựa chọn sai. Vì vậy 122,64 là số lượt đúng kỳ vọng trên 800, tương đương 15,33%. Không có ai được phỏng vấn trong phép đo này.

| Cách chọn | Số câu hỏi | Đúng đầu theo trọng số / 400 | Đúng đầu bốc đều / 400 | Đúng đầu / 800 | Trong ba / 800 | Sai thành đúng | Đúng thành sai |
|---|---:|---:|---:|---:|---:|---:|---:|
| Không hỏi | 0 | 69 | 28 | 97 | 176 | 0 | 0 |
| Luôn hỏi quãng đường | 800 | 77,56 | 35,76 | 113,32 | 208,28 | 20,88 | 4,56 |
| Theo bit | 800 | 81,32 | 39,28 | 120,60 | 219,56 | 28,80 | 5,20 |
| Theo hạng nhất | 783 | 84,16 | 38,48 | 122,64 | 213,00 | 30,96 | 5,32 |

Chọn theo hạng nhất nhỉnh hơn 0,255 điểm phần trăm so với theo bit khi tính chung. Riêng nhóm bốc đều thì theo bit lại cao hơn. Trong 783 câu theo hạng nhất, 393 câu hỏi loại nơi, 355 câu hỏi quãng đường và 35 câu hỏi mưa. Bộ sinh chỉ cho một điểm xuất phát nên chưa thử khả năng phân biệt nhiều điểm đi ngoài kiểm thử tự động.

Trước khi bỏ câu về miền, máy chọn nó ở 35 chuyến theo hạng nhất và 17 chuyến theo bit. Kết quả đúng đầu kỳ vọng là 124,93 và 122,08. Đây là cùng 800 chuyến với bảng trên. Mức giảm khi bỏ câu hỏi có nhãn không đáng tin không cho biết tác động ngoài đời.

**Rủi ro khi điểm cao.** Trên danh sách gốc, số sai trong số đạt 80% là 3/17 trước khi hỏi, 1,36/21,04 theo bit và 3,52/23,92 theo hạng nhất. Khi gỡ mã thật, số lượt vẫn đạt 80% lần lượt là 7, 7,48 và 10,56. Nếu chỉ giữ cùng một mã đứng đầu đạt ngưỡng cả hai lần thì còn 7, 3,24 và 5,48. Mọi lượt được chọn khi gỡ đích đều sai. Bộ lọc thận trọng giảm số lần đưa ra kết luận, cũng có thể bỏ qua những lần sửa đúng.

**Sáu đích đã rơi khỏi bảng trước khi hỏi**, đều ở nhóm bốc đều. Cả sáu mất tại bước chỉ giữ các phương án dẫn đầu có tổng điểm đạt 99,5%. Từ nay [Answer.removed](../src/neo_timeline/trip.py) lưu lý do theo mã nơi. Nơi còn đường đi từ một điểm xuất phát khác vẫn được coi là còn trong bảng. Không tính 800 lượt chủ động gỡ đích là lỗi của bước lọc.

## Cách kiểm lại

[Chương trình đo](../examples/hoi_mot_cau.py) dùng dữ liệu đường đi và thời tiết đã có trên máy. Cần chuẩn bị trước dữ liệu cho 15/01 và 15/04/2026 với bốn điểm đi Hà Nội, Hòa Lạc, Đà Nẵng và TP.HCM. `neo fetch` chỉ lấy danh sách nơi. `neo score` có thể tải thêm dữ liệu khi có mạng. Bản thân chương trình đo dùng `record.offline()` và dừng nếu thiếu dữ liệu cần tải.

```bash
uv run python -m pytest -q
uv run python examples/hoi_mot_cau.py --jobs 4 --seed-dau 9
uv run python examples/hoi_mot_cau.py --jobs 4 --seed-dau 17
```

Dùng `--so-chuyen 1` để thử nhanh tám chuyến, mỗi seed một chuyến. Chạy thử seed 17–24 với một và bốn tiến trình cho kết quả giống nhau. Mặc định là 100 chuyến mỗi seed. Bốn số sau mỗi seed lần lượt là số đúng đầu kỳ vọng khi không hỏi, hỏi quãng đường, chọn theo bit và chọn theo hạng nhất. Trong bảng, “cao” là điểm đầu đạt 80%, “mới cao” là lượt đạt ngưỡng nhưng trước đó nơi này chưa đứng đầu ở mức đó, “ổn định” là lượt cùng mã đứng đầu đạt ngưỡng cả hai lần, “ngoài” là câu trả lời không khớp phương án nào. Các cột từ `n` trở đi đều là số lượt.

Hai đợt dùng Python 3.12.14, cùng 648 nơi, dữ liệu `places_vn.txt` có SHA-256 `e23fb295287381ff585c29260699896f7ac6cd98550e5c785cc4b1dab86c56e3`. Sau khi bỏ câu về miền, mã đợt đầu có dấu `002d83220f40`. Đợt xác nhận dùng `3ee9358e36e8`, bổ sung cách gọi theo bit từ dòng lệnh và khoảng bootstrap trong chương trình đo, giữ nguyên cách tính. Các dấu này là tiền tố `record.CODE` của mã nguồn, không phải mã commit.

Bộ kiểm thử đạt 361/361 trên từng bản Python 3.11.15, 3.12.14 và 3.14.7. Có 23 ca mới, gồm kiểm tra việc cộng theo đích khi có nhiều điểm xuất phát, thiếu dữ liệu mưa, người dùng bỏ qua, câu trả lời lạ, chuyển hạng và trường hợp biết trước mọi đáp án có thể có nhưng chưa biết người dùng sẽ chọn gì. Khi lấy trung bình tất cả các bảng sau trả lời theo xác suất của chúng, phải thu lại đúng bảng trước khi hỏi.
