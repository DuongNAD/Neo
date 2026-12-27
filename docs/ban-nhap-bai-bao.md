# Rút nguồn thì phải tính lại đến đâu? Đo lỗi đồng hồ và phụ thuộc nguồn khi dựng niên biểu lịch sử

*Bản nháp 1 · 27/12/2026 · Chưa qua phản biện · Tên tác giả để trống*

## Tóm tắt

Niên biểu lịch sử thường được dựng từ vài nguồn mâu thuẫn, có nguồn chép nhau và có nguồn cung cấp luôn cách đổi lịch cho nguồn khác. Chúng tôi biểu diễn mốc và quan hệ thời gian thành mạng ràng buộc hiệu, gắn mỗi ràng buộc với nguồn, rồi đo ba loại lỗi trên bốn ca sử Việt Nam và Trung Quốc. Thứ nhất, gạch một nguồn khỏi bảng mà không dựng lại phép đổi lịch làm kết quả trông vững hơn thực tế. Ở ca Bạch Đằng 1288, 24 trong 29 mốc còn lại đổi khoảng khi dựng lại. Thứ hai, trên ba ca thật chỉ 93 trong 602 lượt cài lệch đồng hồ một nguồn gây ra mâu thuẫn, và chỉ 27 trong 93 lượt đó cho biết đích danh nguồn lệch. Thứ ba, khi cả chuỗi cùng lệch thì mọi quan hệ nội bộ đều không thấy gì. Can chi ngày, sóc, tiết khí và can chi năm lần lượt thu số mức lệch còn lọt trong ±100 năm từ 73.050 xuống 1.216, 120, 10 và 0. Các thành phần kỹ thuật đều đã có tiền lệ. Đóng góp của bài là phép đo và phân tích lỗi trên ca thật.

## Abstract

Historical chronologies are often built from a few conflicting sources, some of which copy one another or supply the calendar conversion used to date the rest. We encode dated events and temporal relations as difference constraints, tie every constraint to its source, and measure three kinds of error on four Vietnamese and Chinese cases. First, deleting a source without rebuilding the calendar derived from it overstates robustness: in the 1288 Bạch Đằng case, 24 of the 29 remaining events change their interval once the calendar is rebuilt. Second, on three real cases only 93 of 602 injected single-source clock shifts produce any inconsistency, and only 27 of those 93 identify the shifted source uniquely. Third, a shift shared by the whole chain is invisible to every internal relation. Adding the sexagenary day, new moon, solar term and sexagenary year reduces the undetected shifts within ±100 years from 73,050 to 1,216, 120, 10 and 0. Each technical component has precedents. The contribution is the measurement and error analysis on real cases.

## 1. Đặt vấn đề

Trận Bạch Đằng được *Đại Việt sử ký toàn thư* ghi vào mùng 8 tháng Ba năm Mậu Tý. Hành trạng Phàn Tiếp ghi ngày Nhâm Thìn tháng Ba. Muốn biết hai cách ghi có cùng một ngày không, cần biết tháng Ba bắt đầu ngày nào. Trong hồ sơ của chúng tôi, phép đổi ấy dựa vào các cặp ngày và can chi trong *An Nam chí lược*.

Một người kiểm tra cẩn thận sẽ thử bỏ *An Nam chí lược* xem kết luận có đổi không. Nếu chỉ gạch các dòng của sách này, ngày trong hành trạng vẫn hiện chính xác là 16/4/1288 theo lịch Gregorius kéo ngược. Trông như kết luận không phụ thuộc vào sách ấy. Thực ra ngày này đã được tính từ chính sách vừa bị gạch. Dựng lại từ dữ kiện gốc, khoảng của nó là 8/4–9/5.

Bài này hỏi ba câu. Rút một nguồn thì phải tính lại đến đâu? Nếu đồng hồ hoặc cách tính ngày của một nguồn bị lệch, có biết được đó là nguồn nào không? Nếu mọi nguồn cùng lệch, thứ gì ngoài các lời kể có thể phát hiện?

## 2. Công trình liên quan

**Mạng ràng buộc thời gian.** Mô hình dùng ở đây là bài toán thời gian đơn giản của [Dechter, Meiri và Pearl](https://doi.org/10.1016/0004-3702(91)90006-6). Nhiều nghiên cứu đã tìm tập ràng buộc gây mâu thuẫn, như [Liffiton và cs.](https://ijcai.org/proceedings/2005/153), và tính mức nới ít nhất để hết mâu thuẫn, như [Yu và cs.](https://doi.org/10.1613/jair.5431).

**Niên đại khảo cổ.** [ChronoLog](https://doi.org/10.1016/j.jas.2020.105225) kiểm nhất quán và siết khoảng cho mạng niên đại. [Migliorini, Quintarelli và Belussi](https://doi.org/10.1145/3480956) gắn mỗi ràng buộc thời gian mờ với các tác giả và mức đóng góp của họ, rồi cập nhật mức này sau từng bước suy ra. Đây là công trình gần nhất với bài này. Mục đích của họ là biết ai góp vào một khoảng đã siết. Trong các phần chúng tôi đọc, họ không rút một nguồn để tính lại và không đo nguồn sai gây hậu quả gì. Họ minh họa trên dữ liệu khảo cổ Verona.

**Đồng hồ lệch.** Pháp y số đã nêu rõ vấn đề này. [Vanini và cs.](https://doi.org/10.1016/j.fsidi.2024.301759) định nghĩa mốc neo là dấu vết mang cả giờ máy lẫn giờ từ một nguồn ngoài đáng tin, và tính độ lệch tại đúng thời điểm ấy. [Dreier và cs.](https://doi.org/10.1016/j.fsidi.2024.301755) tách từng nguồn thành miền thời gian riêng, nối chúng bằng quan hệ trùng lúc và trước sau, và coi vòng trong thứ tự là dấu hiệu mâu thuẫn. Đồng hồ riêng từng nguồn trong bài này dùng cùng ý tưởng cho lời kể và sử liệu. Họ cũng đề xuất bỏ thử từng miền, miền nào bỏ đi mà hết mâu thuẫn thì nguyên nhân nằm trong đó. Bài của họ không đo cách này chỉ đúng bao nhiêu lần. Mục 5.2 và 5.3 cho thấy nhiều miền thường cùng thỏa điều kiện ấy, nên cách này thu hẹp danh sách nghi hơn là chỉ ra thủ phạm. Họ cũng nêu rằng chia quá nhiều miền làm các phần rời nhau, hợp với việc 85% lượt ở mục 5.2 không gây mâu thuẫn.

**Nguồn chép nhau.** [Dong, Berti-Équille và Srivastava](https://lunadong.com/publication/dependence_vldb.pdf) phát hiện quan hệ chép giữa các nguồn dữ liệu lớn bằng mô hình xác suất. Hồ sơ sử thường chỉ có vài nguồn, nên chúng tôi chỉ nêu nghi vấn cho người đọc.

**AI và sử liệu.** [AI Historian](https://arxiv.org/abs/2608.29133) dùng tác tử AI gom mốc thời gian theo nhân vật và giữ câu gốc. Bài này không đánh giá mô hình ngôn ngữ.

## 3. Phương pháp

**Mạng ràng buộc.** Mỗi mốc có cận sớm và cận muộn, cả hai có thể để trống. Quan hệ gồm trước, không muộn hơn, cùng lúc và cách nhau trong một khoảng. Mỗi ràng buộc mang mã nguồn. Đường ngắn nhất cho khoảng siết của từng mốc. Vòng âm cho danh sách mã gây mâu thuẫn. Giả thuyết được thử trong từng phương án riêng và không sửa khung bằng chứng.

**Rút nguồn.** Mục được gộp thành nhóm theo tên nguồn, gốc chung do người đọc khai và quan hệ chép. Rút một nhóm là rút mọi mục của nhóm và dựng lại từ dữ kiện gốc cả những phép đổi lịch dựa vào nó.

**Đồng hồ riêng.** Với một nhóm nguồn, các cận của nhóm được nối vào một gốc thời gian riêng thay vì gốc chung. Hiệu giữa hai gốc là mức lệch chưa biết. Đường ngắn nhất cho ngay khoảng mức lệch còn khớp. Nếu vẫn có vòng âm thì không mức lệch chung nào đủ, và chúng tôi tìm thêm mức nới nhỏ nhất cho từng mốc.

**Mốc ngoài.** Giờ sóc, kinh độ Mặt Trời và giờ mặt trời mọc được tính từ công thức thiên văn rút gọn. Hai lần sóc đối chiếu lệch dưới 5 phút so với giờ đã công bố.

**Phạm vi số liệu.** Mỗi con số đi kèm đối tượng, nơi, khoảng thời gian và tổng chứa nó. Khác phạm vi thì không so, phần nằm trong tổng thì không cộng.

## 4. Dữ liệu

| Ca | Đơn vị | Mốc | Nguồn | Vai trò |
|---|---|---:|---|---|
| Quyển 5 *Toàn thư*, 1226–1293 | năm | 68 | 1 | Chuỗi năm thật để cài lỗi có đáp án |
| Bạch Đằng 1288 | ngày | 33 | 9 | Sử Việt, sử Nguyên, hành trạng, *An Nam chí lược*, khảo cổ |
| Điện Biên Phủ 7/5/1954 | phút | 8 | 3 | Giờ sự việc và giờ báo cáo |
| Thiên An Môn 3–5/6/1989 | phút | 12 | 6 | Lời chứng, báo cáo chính quyền, tổ chức nhân quyền, báo chí |

Trong 73 câu trích gắn với mốc của hai ca 1288 và 1989, 69 câu khớp nguyên văn khi dò lại ngày 27/12/2026. Bốn câu chưa kiểm được, đều lấy từ bảng tuổi gỗ của Kimura và cs. ở ca 1288, vì bài này cần quyền truy cập. Trong bốn câu trích gắn với số liệu thương vong ở ca 1989, một câu sai nguyên văn. Phiếu ghi "at least 1,000", nguồn viết "At least a thousand civilians". Con số không đổi và câu đã sửa. Cả bốn ca đều đã dùng để sửa phương pháp, nên không phải tập kiểm định.

## 5. Kết quả

### 5.1 Rút nguồn

| Nguồn bị rút ở ca 1288 | Mốc còn lại | Mốc đổi khoảng khi dựng lại |
|---|---:|---:|
| *An Nam chí lược* | 29 | 24 |
| Hành trạng Phàn Tiếp | 30 | 0 |
| *Toàn thư* | 21 | 0 |
| *Nguyên sử*, ba quyển | 22 | 0 |

Sai lệch chỉ xuất hiện ở nguồn cấp dữ kiện cho nguồn khác, và ở đó nó rất lớn. Ngày của hành trạng từ một ngày thành 32 ngày. Ngày của *Toàn thư* từ một ngày thành ba ngày.

### 5.2 Một nguồn lệch đồng hồ, trên ca thật

Dịch từng nhóm nguồn theo 14 mức, trong mọi phương án vốn đang khớp.

| Ca | Lượt | Có mâu thuẫn | Nguồn lệch nằm trong danh sách nghi | Chỉ ra đúng một nguồn |
|---|---:|---:|---:|---:|
| Bạch Đằng | 224 | 67 (30%) | 67/67 | 27/67 |
| Điện Biên Phủ | 168 | 20 (12%) | 20/20 | 0/20 |
| Thiên An Môn | 210 | 6 (3%) | 6/6 | 0/6 |

Danh sách nghi luôn chứa nguồn lệch. Điều này suy ra từ cách dựng, vì trả nguồn về chỗ cũ luôn hết mâu thuẫn. Phần đáng chú ý là 85% lượt không gây mâu thuẫn nào. Lời kể ở các ca này ít nối với nhau đến mức một nguồn lệch cả ngày vẫn có thể không ai biết.

### 5.3 Một nguồn lệch đồng hồ, khi biết đáp án

Chia năm của quyển 5 cho vài nhân chứng giả định, 200 lượt mỗi dòng. Mức lệch là 1, 2, 5, 12 hoặc 60 năm.

| Điều kiện | Nhân chứng | Đúng người | Nhiều nghi phạm | Không thấy |
|---|---:|---:|---:|---:|
| Đủ 68 năm, biết khoảng cách | 2 | 0 | 200 | 0 |
| Đủ 68 năm, biết khoảng cách | 3 | 200 | 0 | 0 |
| 20 năm, chỉ biết trước sau, mốc ±1 năm | 2 | 0 | 110 | 90 |
| 20 năm, chỉ biết trước sau, mốc ±1 năm | 3 | 110 | 4 | 86 |
| 20 năm, chỉ biết trước sau, mốc ±1 năm | 5 | 107 | 4 | 89 |

Với hai nhân chứng, không bao giờ biết ai sai, vì dịch người này xuống cũng như dịch người kia lên. Cần ít nhất ba nhóm có mốc nối nhau. Khi mốc ghi rộng ±1 năm, hai mức lệch 1 và 2 năm nằm trong sai số nên phần lớn không thấy được.

**Đổ lỗi nhầm.** Khi chỉ một mốc bị chép sai chứ không phải cả nhân chứng, điều kiện dày cho kết quả đúng 200/200, tức không đồng hồ nào gỡ được. Ở điều kiện thưa với năm nhân chứng, 17 trong 93 lượt có mâu thuẫn vẫn gợi ý được một đồng hồ lệch, trong đó 2 lượt chỉ sang người vô can.

### 5.4 Cả chuỗi cùng lệch

| Lớp mốc ngoài thêm dần, ca 1288 | Mức lệch còn lọt trong ±100 năm | Mức gần nhất |
|---|---:|---:|
| Không có, chỉ quan hệ nội bộ | 73.050 | 1 ngày |
| Can chi ngày | 1.216 | 60 ngày |
| Mùng 1 rơi vào sóc, cho lệch 1 ngày | 120 | 60 ngày |
| Cốc vũ nằm trong tháng Ba, cho lệch 3 ngày | 10 | 3.660 ngày |
| Can chi năm | 0 | |

Mức lệch 60 ngày qua được cả can chi lẫn sóc, vì hai tháng âm lịch dài khoảng 59 ngày. Phải có mốc theo mùa mới loại được. Phép này giả định các chữ can chi được chép đúng.

### 5.5 Mặt trời mọc ở ca 1989

Phương Chính kể đoàn sinh viên bắt đầu rời đài khoảng 4 giờ. Báo cáo của thị trưởng đặt việc hàng nghìn người rời quảng trường khoảng 5 giờ. Nếu gán hai việc làm một, chỉ cần đồng hồ của ông chậm từ 30 đến 90 phút. Một giờ lệch giữa giờ chuẩn và giờ mùa hè nằm gọn trong khoảng đó.

Ông còn viết lúc khoảng 6 giờ thì "đã gần sáng". Hôm ấy ở Bắc Kinh mặt trời mọc khoảng 05:46 theo giờ mùa hè. Thêm điều kiện lúc đó chưa có mặt trời, không mức lệch nào còn khớp. Nhưng cụm từ được viết lại sau mười năm, và một nhân chứng khác ở cùng chỗ khai ngày 22/6/1989 rằng khoảng 6 giờ trời đã sáng. Mốc mặt trời vì thế chỉ kiểm được chữ "gần sáng", chưa loại được cách gộp hai việc.

### 5.6 Một việc có hai đồng hồ ghi lại, ca 1989

Các phép thử trên đều cài lỗi vào. Ca 1989 có một chỗ lệch thật mà nguồn tự nêu. Báo cáo của Amnesty ngày 14/8/1989, trang 10, ghi đèn quảng trường tắt lúc 04:00 và sáng lại khoảng 45 phút sau theo các nguồn riêng, còn *Nhân Dân Nhật báo* ghi ngay sau 04:25 và 05:30.

| Sai số cho giờ của nhân chứng | Mức giờ chính quyền muộn hơn để hai lần đèn cùng khớp |
|---|---|
| Dưới ±10 phút | Không mức nào |
| ±10 phút | 35 phút |
| ±15 phút | 30–40 phút |
| ±20 phút | 25–45 phút |
| ±35 phút | 10–60 phút |

Chênh lệch là 25 phút ở lần tắt và 45 phút ở lần bật, nên một độ lệch không đổi chỉ khớp khi chấp nhận thêm sai số riêng từng giờ. Mức 60 phút giữa giờ chuẩn và giờ mùa hè gần như bị loại cho cặp nguồn này. Hai nguồn không cho biết bên nào đúng, giống kết quả ở mục 5.3. Giờ của tờ báo là dẫn lại, chưa đối chiếu số báo gốc.

### 5.7 Nguồn chung gốc

Giấu phần khai gốc chung, bộ gợi ý tìm lại 4/4 cặp và nêu nhầm 0/50 cặp. Con số này không đo được khả năng tổng quát, vì ngưỡng đã được sửa trên chính ba ca này.

Phép khó hơn là thêm một bài đăng lại cho mỗi nhóm nguồn, 12 lượt mỗi kiểu. Bài chép nguyên câu bị nêu nghi vấn 10/12, bài kể lại có dẫn tên 6/12, bài kể lại không dẫn tên 3/12. Nếu người nhập không khai, bài đăng lại luôn bị đếm thành một nhóm mới. Khoảng thời gian không đổi trong cả 36 lượt, vì mạng ràng buộc lấy phần giao chứ không bỏ phiếu.

## 6. Kết quả âm

- **Không hơn nội suy trên chuỗi đều.** Trên 68 tiêu đề năm, nội suy theo thứ tự và Neo cho cùng quyết định ở cả năm điều kiện. Khi mọi mốc bị dịch một năm, cả hai sai 280/280 lượt mà không báo gì.
- **Không hơn hỏi thẳng AI ở nhánh chuyến đi.** Trên sáu chuyến, điểm kể chuyện trung bình là 17,25% cho Neo và 21,13% cho hỏi thẳng, thấp hơn ở năm trên sáu chuyến (p = 0,22). Nhánh này dùng bộ giải khác và không phải bằng chứng cho phần sử liệu.
- **Bỏ sót khi đọc.** Hai vòng phản biện ca 1288 đều không nêu tổng tổn thất đoàn lương mà *Nguyên sử* 209 tự ghi, khoảng 8% số được giao. Bộ kiểm chỉ xét điều đã nhập và không biết điều chưa ai nhập.

## 7. Giới hạn

- Bốn ca đều đã biết và đã dùng để chỉnh phương pháp. Chưa có tập kiểm định độc lập.
- Quan hệ thời gian do người và AI đọc rồi gán. Chưa đo độ đồng thuận giữa người đọc.
- Mỗi lần chỉ thử một nhóm lệch. Hai nhóm lệch cùng lúc có thể che nhau.
- Mức lệch được coi là không đổi. Trí nhớ sai dần theo thời gian không theo mô hình này. Ngay cặp giờ đèn ở mục 5.6 đã cần thêm sai số riêng từng giờ.
- Nhân chứng ở mục 5.3 là giả định, chỉ các năm là thật.
- Chưa so với ChronoLog hoặc OxCal trên cùng dữ liệu.
- Nhất quán không có nghĩa là đúng.

## 8. Kết luận

Ba thói quen có thể áp dụng mà không cần công cụ này. Khi thử bỏ một nguồn, hãy dựng lại cả những phép đổi lịch dựa vào nó. Khi hai lời kể lệch nhau, đừng vội chọn bên sai, vì cần ít nhất nguồn thứ ba nối với cả hai. Khi các nguồn khớp nhau, hãy tìm một mốc mà không ai trong số họ kể ra, như trăng non, mặt trời mọc hoặc vòng can chi.

## Mã, dữ liệu và cách dùng AI

Bảng ở mục 5 chạy lại bằng `uv run python examples/thu_nguon_va_dong_ho.py`, khoảng 5 giây, không cần mạng. Mã nguồn, phần chọn đoạn trích, gán quan hệ và bản nháp này có sự hỗ trợ của mô hình ngôn ngữ. Tác giả cần đọc lại từng nguồn và chịu trách nhiệm trước khi nộp.
