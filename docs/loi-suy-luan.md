# Các lỗi suy luận đã thấy

Rút ra từ hai chuyến của người dùng (Ba Vì 23/12/2026, Hồ Gươm 24/12/2026) và chín chuyến lấy từ blog. Mười một chuyến vẫn là ít, nên đây là danh sách để kiểm tiếp, chưa phải kết luận. Xem [phân tích theo loại sự việc](kiem-dinh.md#kể-thiếu-ở-đâu).

## Phần trăm của máy đáng tin tới đâu

Báo cáo có 17 câu bỏ ngỏ mà nay đã biết đáp án. `neo grade` tự so khi `dap_an.toml` có các mục `[[tra_loi]]`.

| | Số câu | Cách xếp đầu đúng | Máy tự tin trung bình | Máy cho cách đúng |
|---|---|---|---|---|
| Ba Vì (Sonnet 5.6, `low`) | 8 | 0 | 51% | 14% |
| Hồ Gươm (Opus 5.6, `high`) | 9 | 4 | 54% | 42% |
| Cộng | 17 | 4 (24%) | 53% | 29% |

Trên vụ Ba Vì, chia đều cho mọi cách còn sát đáp án hơn là tin máy. Hỏi lại vụ đó bằng Opus 5.6 `high` (4 người chấm) thì đúng 1/8 và tự tin 45%, tức đổi model không chữa được.

## Danh sách lỗi

| Lỗi | Đã thấy ở đâu | Đã làm gì | Có đỡ không |
|---|---|---|---|
| Tưởng danh sách khả năng là đủ | Vincom được ghé hai lần, còn danh sách chỉ cho ghé mỗi chỗ một lần. Phần "chưa biết" luôn quanh 5% | Thêm cách "ghé rồi quay lại"; phần "chưa biết" tăng lên khoảng 7–12% | Cách đúng được 11–22%, vẫn chưa đứng đầu |
| Tự tin quá mức | Bảng ở trên | Kéo phần trăm bớt về mức chia đều (`BLEND` trong `story.py`) | Đỡ ở cả hai báo cáo cũ; với Opus thì đỡ rất ít |
| Thích câu chuyện gọn và quen thuộc | Trong 13 câu đoán trượt, 5 câu là vì ngày thật nhiều việc hơn: leo thêm một đền, nhóm tách đôi, ăn giữa buổi, ghé hai lần, dừng ăn dọc đường | Dặn người chấm đừng cộng điểm cho cách gọn nhất | Sát đáp án hơn một chút ở cả hai chuyến, số câu đúng không tăng |
| Coi cả nhóm là một khối | Cả hai chuyến đều có lúc tách ra: hai người ngồi chờ, một người về xe ôm. Máy chỉ cho 6% và 15–18% | Hỏi thêm mọi người về bằng cách nào khi xe hỏng | Chưa |
| Thấy vô lý rồi để đó | Phần soát tính ra lượng pin sạc chỉ đủ 16–25 km, nhưng không hỏi tiếp là còn thiếu việc gì | Thử một bước tìm việc bị bỏ sót | Rất ít: xem mục dưới |
| Để AI tự làm số học | Người chấm cho 79–81% là chỉ sạc một lần, dù các con số nói điều đó khó xảy ra | Mã nguồn tính sẵn mỗi giờ sạc thêm được bao nhiêu km | Ít: cách đúng từ 9% lên 14% |
| Coi số giả định là sự thật | Mỗi lần dừng tính 15 phút, kể cả chờ người tới cứu, nên khung giờ về sai cả tiếng | Hỏng xe, hết điện, chờ sạc tính trung bình 1 tiếng | Giờ về thật đã nằm trong khung |
| Nhiều bản nhưng chung một lỗi | Cả ba kịch bản đều cho rời đi quanh 18h30, vì cùng dùng một khung giờ sai | Dặn các bản sau chọn giờ khác trong khung | Có: ba bản mới cho rời đi lúc 17h15, 17h30 và 18h15, thật là 17h |
| Lấy điểm nổi tiếng lấp chỗ trống | Cầu Thê Húc được đưa vào chỉ vì có trên bản đồ; họ chụp ảnh ngay đối diện quán | Dặn đặt việc chưa rõ chỗ ở gần nơi đã biết chắc | Chưa rõ: bản mới không còn cầu Thê Húc, nhưng lần này máy đã được kể họ chụp ở đâu |
| Suy quá xa từ một con số | Tổng 200k bị hiểu là bữa chưa kể phải rẻ; thật ra bữa đó chiếm một nửa | Dặn đừng suy như vậy | Chưa rõ: bản mới không còn câu đó, nhưng lần này máy đã được kể bữa ấy là phở |
| Lấy lý do của lần ghé này gán cho lần ghé khác | Kể "tới Vincom để sạc" và "12h tới Vincom thay đồ", máy gộp thành 12h vừa thay đồ vừa sạc. Thật ra lúc đó xe chỉ gửi dưới hầm | Một chỗ được kể ở nhiều câu, câu có giờ câu không, thì máy phải hỏi việc không giờ thuộc lần ghé nào (`visits` trong `story.py`) | Có, thử trên đúng chuyến đó: cảnh 12h nay ghi "chưa rõ xe đã được cắm sạc chưa", nghiêng về lần ghé sau (48% so với 34%). Mới thử một chuyến, và là chuyến đã biết đáp án |
| Việc làm ở nơi đến bị tính vào giờ đi đường | Hai lần ghé Vincom bị cộng thêm 75 phút vào đường đi, làm giờ tới nơi trông có vẻ đúng nhờ may | Dừng ở chính nơi đến thì không tính là dừng dọc đường (`road_stops` trong `trip.py`) | Có |
| Không dùng giờ được kể | Kể "12h đến Vincom" mà máy vẫn tính tới nơi lúc 10:30–11:30 | Giờ kể ở nơi đến chặn giờ tới và giờ rời (`heard` trong `trip.py`), chỉ khi tả diễn biến, không dùng để xếp hạng | Có: tới nơi 11:00–12:00 (thật 12h). Giờ rời 17:15–19:15 còn lệch mép (thật khoảng 17h) |
| Mỗi lượt đọc bỏ sót một kiểu | Lượt đọc sau không xếp "xe hết điện, phải nhờ bạn cứu" vào các lần dừng, làm mất một tiếng | Mã nguồn tự nhặt lại chuyện hỏng xe trong lời kể | Có |
| Cho rằng cả ngày chỉ có một nơi đến | Chuyến Hải Vân ghé bốn chỗ. Máy bắt một nơi phải khớp cả bậc đá, đường tàu sát biển lẫn suối lạnh, nên Bà Nà đứng đầu dù chẳng khớp hẳn điều gì | Mỗi manh mối chỉ cần khớp một chỗ trong ngày (`route.py`) | Xem [ba chuyến lấy từ mạng](cham-diem.md#ba-chuyến-lấy-từ-mạng) |
| Tra ngược chiều | Nghe "chèo thuyền bằng chân", máy lấy bốn nơi đang nghi ra hỏi "ở đây có không?" thay vì hỏi "ở đâu có?". Chính AI đã nhắc tới Tam Cốc trong lúc nghĩ mà mã nguồn không dùng | Hỏi nơi nào có dấu hiệu đó trước, rồi mới tra (`propose.py`) | Có: Tam Cốc và Hang Múa được nêu ngay lượt đầu |
| Coi điều hiếm như điều thường | Tra ra câu trích cho một dấu hiệu độc nhất cũng chỉ kéo nơi đó lên 1,25 lần, vì mọi nơi chưa tra đều được cho 50% | Nơi chưa tra được cho đúng mức hiếm chung của dấu hiệu đó | Có, trong phép tính: từ mười tới vài chục lần |
| Tiêu tiền vào manh mối vô dụng | Máy tra "sáng xe đón ở khách sạn" cho từng nơi, rồi hết tiền trước khi tới dấu hiệu đắt giá nhất | Tra dấu hiệu hiếm trước, bỏ hẳn điều hơn 20% số nơi đều có. Một lượt tra sắp vượt phần để dành thì không được bắt đầu | Có |
| Tính bằng chứng cho nhầm nơi | Hỏi về Tam Cốc, AI đưa về trang nói "Hang Múa có gần 500 bậc đá", và máy cộng điểm đó cho Tam Cốc. Hang Múa ở ngay cạnh thì bị coi như thừa | Câu trích và địa chỉ trang gọi tên nơi nào thì tính cho nơi đó (`_rehome` trong `investigate.py`) | Có, tính lại trên cùng bằng chứng: khả năng đã ghé Hang Múa từ 7% lên 24% |
| Kết luận treo vào một trang | Chuyến Hải Vân: bỏ đúng một bài báo thì đèo Hải Vân tụt từ 34% xuống 10%. Đó là gần hết độ lệch 28 điểm của báo cáo | Bỏ một trang mà nơi đứng đầu đổi quá 10 điểm thì máy đi tìm nguồn thứ hai, cho mọi nơi còn nghi như nhau (`second_source`) | Chưa đo riêng |
| Tưởng một nguồn là chắc chắn | Khi cả kết luận chỉ có một trang, máy báo độ lệch 0, vì không có trang nào khác để so | Chỉ có một nguồn thì lấy luôn mức đổi khi mất nguồn đó | Có |
| Đòi đúng một kiểu lời kể | Chuyến thử mù 1 kể "3 rưỡi chiều thì bắt đầu quay về". Máy đòi giờ về tới nhà, không có thì bỏ cuộc, dù đã đủ để tính | Chấp nhận giờ bắt đầu quay về (`quay_ve`), và tính tốc độ theo loại xe (`xe_di`) | Đã chạy được; xem [hai chuyến thử mù](cham-diem.md#hai-chuyến-thử-mù) |
| Nhầm số 0 với "không có" | Chuyến thử mù 2 tới bãi biển cao 0 m. Máy coi như thiếu số liệu độ cao rồi sập lúc vẽ sơ đồ | Phân biệt 0 mét với chưa tra được (`sitemap.py`) | Có |
| Nơi đến là chính chỗ xuất phát | Kể "đạp xe từ Hà Nội đi chơi", máy xếp Hoàn Kiếm đầu bảng, cách chỗ đi 1 km, rồi kể họ ở đó suốt bảy tiếng | Nói rời một thành phố thì phố phường trong vòng 10 km chỉ còn 5% khả năng (`_left_city` trong `trip.py`) | Có, tính lại trên cùng bằng chứng |
| Một nơi mang ba tên | "Làng muối", "Đồng muối" và "Cánh đồng muối" Lý Nhơn chia nhau phần trăm của một chỗ | Bỏ chữ chỉ loại ở đầu tên rồi mới so (`_core` trong `sitemap.py`) | Có |
| Đúng vùng mà báo như sai | Bốn nơi quanh Vàm Sát cộng lại 32%, cao hơn mọi vùng khác, nhưng bảng chỉ cho thấy từng nơi lẻ | Báo cáo cộng thêm theo vùng 10 km (`areas` trong `trip.py`) | Có |
| Bỏ phí mốc giờ trên đường | "11 giờ trưa chân tay mỏi rã rời" cho biết họ đã đạp ba tiếng, tức khoảng 40–50 km. Máy chỉ coi đó là chuyện kể thêm | Đổi mốc "lúc đó vẫn chưa tới nơi" ra quãng đường tối thiểu (`chua_toi` trong `trip.py`, `factors.py`) | Có, tính lại trên cùng bằng chứng: các nơi sát Hà Nội rời nhóm đầu, vùng quanh nơi thật từ 3,0% lên 4,9%. Vẫn chưa đủ để đứng đầu |
| Nơi đúng không có trong danh sách | Nhà thờ Sở Kiện không có trên danh sách, và AI cũng không nêu ra, vì manh mối nào cũng chỉ được xét riêng | Ba người đọc mọi manh mối cùng lúc rồi nêu nơi (`together` trong `propose.py`) | Một phần. Trên 8 chuyện ngắn mới, nơi nêu đầu tiên đúng ở 7. Riêng chuyến Phủ Lý vẫn không ai nêu nhà thờ Sở Kiện, chỉ nêu được thành phố cách đó 8 km |
| Xuống núi mà tưởng về nhà | Chuyến Chứa Chan kể "3h kém 15 mới bắt đầu quay xuống". Máy hiểu là lên xe về, nên núi gần hơn bị coi là về quá sớm và tụt chừng 5 lần | Dặn người đọc: xuống núi chưa phải là về, kể xuống mất bao lâu thì cộng thêm (`quay_ve` trong `investigate.py`) | Có: AI đọc lại ra 17:45. Tính lại thì Chứa Chan từ 5% lên 30% |
| Xe nào cũng chạy như ô tô | Cũng chuyến đó đi hai chuyến xe buýt, máy vẫn lấy giờ của ô tô | Thêm tốc độ xe buýt 28–45 km/h (`SPEEDS` trong `trip.py`, số tự chọn) | Giờ hợp lý hơn, nhưng Chứa Chan lại xuống 23% |
| Hai nơi giống nhau mà chọn hẳn một | Bà Đen và Chứa Chan cùng có lối leo theo cột điện. Không manh mối nào phân biệt được, nhưng vài lệch nhỏ nhân vào nhau thành 95% | Tra điều chỉ một nơi có, rồi hỏi lại câu tách được hai nơi; chưa tách được thì ghi "Chưa ngã ngũ" (`apart.py`) | Một phần. Tra thêm gần như không đổi gì; trả lời câu hỏi thì nơi đúng lên 96%, xem [số đo](cham-diem.md#hai-nơi-giống-nhau) |
| Nơi nổi tiếng được cộng điểm hai lần | Bà Đen có nhiều trang viết hơn và được nêu tên trước, dù cả hai núi khớp cùng những manh mối | Mọi trang cộng lại chỉ kéo được tới một mức (`SAID` trong `sources.py`); nơi khớp ngần ấy manh mối thì chia đều (`_shares` trong `propose.py`) | Có: Chứa Chan 23% → 35%, vẫn đứng sau Bà Đen |
| Nghe tên chỗ đổi xe mà không suy ra hướng đi | "Đổi xe ở ngã tư Vũng Tàu, Biên Hòa" là đi về phía đông, còn Bà Đen ở tây bắc. Máy chỉ chép câu đó lại | Nơi mà phải đi vòng mới qua được chỗ đã kể thì giảm còn một phần mười (`_by_the_road` trong `investigate.py`) | Có: Chứa Chan 36% → 75% |
| Không ai kể giờ về thì bỏ cuộc | Chuyến Núi Trầm: biết ngày, giờ đi, giờ tới, nhưng thiếu giờ về nên máy không đoán gì | Lấy tạm 8h hoặc 18h và cho lệch 2–3 tiếng (`fill_hours` trong `trip.py`) | Có đoán, nhưng vẫn sai nơi |
| Ba người cùng nghĩ tới nơi nổi tiếng | Cũng chuyến đó, manh mối và nguồn đã đưa Núi Trầm lên đầu; bước ghép mọi manh mối đẩy nó xuống hạng 5, sau Đền Sóc | Chưa sửa, vì cùng bước đó đã giúp chuyến Vịnh Mốc và chuyến Dray Nur. Cần nhiều chuyến hơn để quyết | |
| Đọc được đáp án khi tìm web | Chuyến mù thứ sáu: bài gốc bị cấm mở, nhưng tiêu đề của nó vẫn hiện trong kết quả tìm | Lọc tên miền bị cấm khỏi mọi lượt tìm (`search_guard.py`), và bỏ câu trả lời nếu vẫn thấy địa chỉ bị cấm | Có: thử với một trang chắc chắn hiện thì từ 6 lần còn 0 |
| Bỏ oan câu trích thật | Chữ in đậm giữa câu, như "Giá vé: **60.000đ**.", để lại dấu cách nên không khớp với câu AI chép | So hai câu mà không xét khoảng trắng (`webcheck.py`) | Có, bằng bài kiểm thử; chưa đo trên vụ thật |
| Tưởng thời gian chạy là giờ trong ngày | "chạy 2h mới tới" bị hiểu là tới lúc 14h | Số giờ đứng sau "chạy", "mất", "leo"... thì hiểu là kéo dài (`told_hour` trong `trip.py`) | Có, bằng bài kiểm thử |
| Đổ cho nơi chưa biết | Khi mới cho ghé nhiều chỗ, tiền vé khớp dở cũng "giải thích" được bằng một nơi chưa tra giá | Nơi chưa biết gì thì không được dùng để giải thích manh mối | Có, bài kiểm thử cài vé sai lại bắt được |
| Kết luận đúng nhờ lý do sai | "Trọ của bạn ấy" từng được dùng để đoán có hai người, trong khi "bạn ấy" là nhân vật chính | Chưa có cách tự phát hiện; phải hỏi người kể về cả lý do | |

## Nghiên cứu nói gì

- **Thứ bị bỏ khỏi danh sách thì ít ai nhận ra.** [Fischhoff, Slovic và Lichtenstein (1978)](https://www.gwern.net/doc/statistics/prediction/1978-fischhoff.pdf) cho người ta xem danh sách lý do xe không nổ máy rồi giấu bớt vài nhánh. Mục "lý do khác" đáng lẽ phải lên 47%, họ chỉ cho 14%; nhóm kia đáng lẽ 61%, chỉ cho 23%. Thợ sửa xe cũng mắc như vậy. Nhắc họ để ý phần còn thiếu thì con số tăng lên 22% và 35%, vẫn thấp xa. Neo mắc đúng lỗi này.
- **Chỗ trống trong câu chuyện là chỗ cần đi tìm.** [Bex và Verheij (2013)](https://www.ai.rug.nl/~verheij/publications/pdf/ail2013.pdf) gọi việc được giả định mà chưa có bằng chứng trực tiếp là khoảng trống bằng chứng, và dùng nó để biết phải điều tra gì tiếp.
- **Người kể hay quên chỗ ghé ngắn.** So nhật ký đi lại với GPS thì người đi nhiều, ghé nhiều chỗ trong một chuyến hay khai thiếu ([Jin, Asgari và Hossan 2014](https://discovery.fiu.edu/display/pub131363), [báo cáo của FHWA](https://www.fhwa.dot.gov/ohim/lextrav.pdf)). Mức thiếu khác nhau nhiều giữa các nghiên cứu. *Mới đọc qua phần tóm tắt.*
- **Kể theo trục giờ thì nhớ được nhiều hơn.** Người chứng kiến được yêu cầu xếp việc theo thứ tự, ghi ai làm gì, thì kể đúng nhiều chi tiết hơn và ít lẫn thứ tự hơn so với kể tự do, mà không sai thêm ([Hope, Mullis và Gabbert 2013](https://research.gold.ac.uk/id/eprint/10669)). Một nghiên cứu sau thấy lợi thế này ở người Anh nhưng không thấy ở người Liban, nên chưa rõ với người Việt ra sao. *Mới đọc qua phần tóm tắt.*
- **Bảng so các giả thuyết (ACH) chưa chắc có ích.** Các thử nghiệm cho kết quả trái nhau ([Dhami và cộng sự 2024](https://link.springer.com/article/10.1186/s41235-024-00560-y)), nên Neo không thêm bước này. *Mới đọc qua phần tóm tắt.*

## Đã thử mà chưa dùng được

**Hỏi AI "việc nào đã xảy ra mà không ai kể".** Bước này đọc các chỗ chưa ổn, nêu tối đa 5 việc, rồi 4 người chấm cho phần trăm.

- Chuyến Hồ Gươm: 4 việc được nêu, **1 việc đúng**: mua xôi ở chỗ khác rồi mang vào quán (52%). Người kể xác nhận khi được hỏi lại. Bốn việc bị bỏ sót lớn hơn thì nó không nghĩ ra: ăn phở dọc đường, tới Vincom thay đồ, sạc thêm dọc đường, một người về bằng xe ôm.
- Chuyến Ba Vì: 3 việc được nêu, cũng không trúng việc nào đã biết.
- Việc được chấm cao nhất vẫn chưa biết đúng sai: ghé một quán có tượng đặt ngón tay lên môi (73%).

Đúng 1 trong 7 việc là quá ít để đưa thẳng vào câu chuyện, nên bước này vẫn tắt. Nhưng việc đúng lại nằm trong hai việc được chấm trên 50%, nên nếu việc về bức tượng cũng đúng thì đáng thử lại, chỉ để gợi ý câu hỏi.

## Hỏi lại một câu thì được gì

Máy tự chọn [một câu để hỏi lại](thiet-ke.md#hỏi-lại-một-câu). Phép so dùng câu trả lời thật của người kể, 4 người chấm mỗi lần. Con số là phần trăm trung bình máy cho cách đúng, trên mọi câu bỏ ngỏ:

| Hỏi câu nào | Hồ Gươm, 9 câu | Ba Vì, 8 câu |
|---|---|---|
| Không hỏi | 41% | 22% |
| Câu đóng mà máy phân vân nhất | 46% | 32% |
| **Đoạn trống nhất (máy chọn)** | **51%** | **52%** |
| Đoạn trống thứ hai | 54% | |

- **Hỏi cả đoạn được nhiều hơn hỏi một câu đóng**, vì một lần trả lời gỡ được 3–4 câu. Ở chuyến Hồ Gươm, đoạn thứ hai còn hơn đoạn máy chọn một chút.
- **Máy không suy rộng ra được.** Trừ các câu đã được trả lời thẳng, phần còn lại không khá lên: Ba Vì 27% → 26%, Hồ Gươm 44% → 36%.
- **Biết thêm có khi lại đoán sai chỗ khác.** Nghe "12h tới Vincom thay quần áo", máy cho là họ sạc xe luôn lúc đó, nên câu về lần sạc tụt từ 63% xuống 28%.

Chạy trọn vụ Hồ Gươm với câu trả lời thì điểm từ 47% lên 72%, xem [cách chấm điểm](cham-diem.md#hỏi-lại-một-câu-rồi-chạy-lại).

## Điều nên làm tiếp

**Thử mù trên 15–20 chuyến mới, với ba bản.** Trên sáu chuyến đã thử, Neo [chưa giỏi hơn hỏi thẳng AI](cham-diem.md#thử-mù-lần-ba-và-so-với-hỏi-thẳng-ai). Cần khoá mã rồi so hỏi thẳng AI, Neo không có bước ghép, và Neo đầy đủ. Trong lúc đó không thêm quy tắc mới, vì mỗi quy tắc gần đây chỉ rút ra từ một hai chuyến.

**Nếu Neo không giỏi hơn ở việc tìm nơi thì dồn sức cho câu hỏi lại.** Một câu trả lời đúng chỗ đã đưa Chứa Chan từ 36% lên 96%, điều mà hỏi thẳng một lượt không làm được.

**Kể được nhiều hơn khi đã đúng nơi.** Chuyến Vịnh Mốc đúng nơi mà câu chuyện chỉ được 27%, vì máy chỉ kể quanh những gì đã nghe. Máy đã tra lịch trình thường gặp. Cần đo [bao nhiêu điểm ghé thêm thực sự đúng](nghien-cuu.md) và kiểm tra nhãn suy đoán.

**Thêm chuyến đã biết chuyện thật.** Mức kéo phần trăm mới dựa trên hai chuyến, cần khoảng mười chuyến mới chỉnh cho đúng được.

Phép so ở trang này dùng chính hai chuyến đã biết đáp án, mỗi lần 4 người chấm, nên chênh lệch nhỏ có thể chỉ là ngẫu nhiên.
