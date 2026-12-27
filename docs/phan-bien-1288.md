# Bạch Đằng 1288 · Kiểm tra hai bản phản biện

27/12/2026 · [Bản kể đã cập nhật](dien-bien-bach-dang-1288.md) · [Chứng cứ vòng hai](../examples/phan-bien-1288/ho-so-v2.json) · [Đề chấm độc lập](../examples/phan-bien-1288/Neo-1288-AI-v2.md)

**Ưu tiên tách những kết luận có thể đúng sai riêng rẽ.** Biết ngày giao chiến không cho phép chuyển nguyên điểm tin cậy sang vai trò của cọc, nhân vật có mặt hoặc ý định của người chỉ huy. Vòng hai chia các điểm tranh luận thành 13 nhận định, mỗi câu có mã chứng cứ và một cách lý giải khác để thử.

## Có thể dùng điểm của hai báo cáo đến đâu?

| Bản nhận xét | T/K công bố | Trung bình đều các hàng | Trung vị các hàng | Kết luận |
|---|---|---|---|---|
| 10 cụm trong tin nhắn | 76 / 81 | 78 / 83 | 82,5 / 86,5 | Tổng 5 tiêu chí từng trục cộng đúng. Cần biết cách nối điểm tổng với mười cụm. |
| 17 mục trong tệp | 61,1 / 81,8 | 61,1 / 81,8 | 59 / 85 | Tính lại được các tổng và thống kê công bố. Cần duyệt T3 ở E07 và E09a. |

Với trọng số 20, 24, 16, bước điểm tương ứng là 5, 6, 4. Trong bảng tổng 10 cụm, chỉ K5 = 12 khớp bước. Điểm lẻ có thể do lấy trung bình nhưng thiếu các mức gốc. Không tự làm tròn để ép khớp. Ở bảng 17 mục, E07 và E09a ghi trần một nhóm nhưng cho T3 mức 2. Nếu giữ giả định một nhóm và áp quy tắc v1, E07 từ 59 xuống 55, E09a vẫn 59 sau trần. Cần xem lại quan hệ nguồn trước khi sửa điểm.

Không gộp hai báo cáo vì cách chia sự kiện làm thay đổi trọng số ngầm của từng tình tiết. [Bảng số nhập lại](../examples/diem-phan-bien-1288.json) giữ nguyên điểm từng bên. Lệnh audit kiểm số học của bảng đã nhập. Người đọc vẫn cần chuyển điểm từ văn bản sang bảng JSON. Không coi hai bản này là hai phiếu assess cùng đề.

## Đọc lại sử liệu

### Vì sao quân Nguyên rút?

- **[FACT · nguồn ghi]** [Nguyên sử 209](https://zh.wikisource.org/wiki/元史/卷209) kể có hai khoản gạo thu được trong tháng Hai, hơn 113.000 và hơn 40.000 thạch. Các tướng vẫn lo thuyền lương không tới, trời nóng và sức quân giảm. Chưa biết tồn kho tại ngày quyết định rút, mức tiêu thụ hay khả năng phân phối.
- **[FACT · nguồn ghi]** [Nguyên sử 129](https://zh.wikisource.org/wiki/元史/卷129), truyện Lai A Bát Xích, phân biệt lời cảnh báo trước với đoạn kể quân có dịch, không tiến được, mất cửa ải và sau đó bàn lui. Đây là căn cứ bổ sung cho yếu tố bệnh trong quân. Quyển 129 và 209 vẫn tính chung một nhóm khi thử bỏ nguồn.
- **[FACT · nguồn ghi, bổ sung 27/12]** Cùng [Nguyên sử 209](https://zh.wikisource.org/wiki/元史/卷209) ghi tổng tổn thất của các đoàn vận tải là 220 quân, 11 thuyền, hơn 14.300 thạch, tức khoảng 8% của 170.000 thạch được giao. Đề vòng hai chưa có chi tiết này. Nó làm yếu câu "đoàn lương bị tiêu diệt" ở R01, nhưng không làm yếu câu "lương không tới nơi".
- **[INFERENCE]** Giải thích đa nguyên nhân phù hợp hơn cách quy mọi việc cho trận đánh thuyền lương. Không có căn cứ gán tỷ trọng từng yếu tố. Giả thuyết B và H2 có phần giao ở đây. Chưa thể suy từ đó rằng trận Bạch Đằng chủ yếu là một phục kích ứng biến.

```mermaid
flowchart TD
    A[Đoàn vận tải gặp đánh chặn] --> C[Tiếp tế biển gián đoạn]
    B[Đoàn khác gặp gió bất lợi] --> C
    C --> D[Lo thiếu lương dài hạn]
    E[Thu được gạo tại chỗ] -. Có thể bù một phần .-> D
    D --> F[Bàn rút quân]
    G[Nóng và quân mệt] --> F
    H[Dịch trong quân và mất ải] --> F
    F --> I[Thủy quân về trước]
    F --> J[Cánh bộ về phía bắc]
    I --> K[Bạch Đằng]
    J --> L[Nội Bàng rồi Tư Minh]
```

Mũi tên biểu diễn cách nối sự kiện đang xét. Cánh của Thoát Hoan không được ghép vào một hành trình thủy quân qua Bạch Đằng rồi tới Tư Minh.

### Những kết luận vượt quá bằng chứng

| Vấn đề | Phán đoán sau đối chiếu |
|---|---|
| Đón lương và rút quân | [Bản kỷ 15](https://zh.wikisource.org/wiki/元史/卷015) ghi lệnh rút thủy quân trước. [Toàn thư, dòng 700](https://zh.wikisource.org/w/index.php?oldid=2060893) đặt việc đón lương ở Bạch Đằng. Cần xét nhiệm vụ phụ, nhiều chuyến và khả năng hồi thuật. Chưa thể kết luận chắc chắn sử quan ghép nhầm. |
| Trương Văn Hổ ở Bạch Đằng | [An Nam chí lược 4](https://zh.wikisource.org/wiki/安南志畧/卷四) ghi ông đã mất lương ở cửa An Bang và chạy về Khâm Châu. Nguyên sử 209 ghi ông về Quỳnh Châu từ tháng Chạp. Hai nơi đến mâu thuẫn, nhưng cùng làm yếu việc ông có mặt ngày 9/4 (R05). Đề vòng hai chưa nêu điểm này. |
| Trúc Động | [An Nam chí lược](https://zh.wikisource.org/wiki/安南志略_%28四庫全書本%29/卷04) có ngày Tân Mão và việc Lưu Khuê đánh trả. [Hành trạng Phàn Tiếp](https://zh.wikisource.org/wiki/傅與礪詩文集_%28四庫全書本%29/文集卷09) cũng kể giao chiến tại đây. Hai văn bản có thể chia sẻ tư liệu. Chưa xác lập được chủ ý dẫn dụ từ trước. |
| Giả lui và cọc | Sử Việt ghi trực tiếp hai chi tiết. Những đoạn phía Nguyên nhấn mạnh nước rút và thuyền kẹt. Sự im lặng chưa bác bỏ cọc. Thuyền mắc bãi và một số thuyền vướng cọc có thể cùng xảy ra. |
| Áo Lỗ Xích | [Truyện quyển 131](https://zh.wikisource.org/wiki/元史/卷131) mô tả ông thoát ra. Việc được giao dẫn quân và việc từng bị bắt trong thời gian ngắn là hai mệnh đề khác nhau. |
| Phàn Tiếp | [Quyển 166](https://zh.wikisource.org/wiki/元史/卷166) có cụm “鈎執毒殺之”, không ghi riêng ngày chết. Không đủ để nói ông chết ngay trên sông. Hành trạng kể sang năm sau. [Lời biểu dẫn trong Tân Nguyên sử 251](https://zh.wikisource.org/zh-hant/新元史/卷251) báo chết bệnh. Cần tách thời điểm khỏi nguyên nhân. |
| Ô Mã Nhi | Sử Việt kể việc uống rượu trên thuyền ngự, một chi tiết đơn nguồn. Chưa có cơ sở gán tỷ lệ hư cấu. Lời biểu báo thuyền lật không tự phủ định khả năng bị đục. |
| Khoảng thời gian | Phiếu cũ có mốc chính xác ở 8/30 ngày, tức 26,7%. Không thể dùng tỷ lệ này làm phần trăm câu chuyện đã phục dựng. Từ ngày ghi lệnh đến ngày giao chiến cũng không phải toàn bộ thời gian tàu chạy. |

## Phép thử bỏ nguồn và dựng lại ngày

Khi rút AN4, bản trước bỏ dòng của Lê Tắc nhưng vẫn dùng 11 mốc ấy để đổi lịch. Đã sửa ở trình dựng hồ sơ từ dữ kiện gốc. Lượt che Toàn thư trước đây vẫn cố ý giữ AN4, nên phát hiện này không tự bác bỏ kết quả của lượt đó.

| Dữ kiện rút khỏi phép định ngày | Theo lịch tương đối | Nếu thêm mốc Giáp Tý 27/1/2019 |
|---|---|---|
| Không rút, rút riêng Toàn thư, hoặc rút riêng hành trạng | 9/4 | 9/4 |
| Rút An Nam chí lược | 8, 9 hoặc 10/4 | 9/4 |
| Rút An Nam chí lược và Toàn thư | 1/4–2/5 | 9/4, tương ứng mùng 7, 8 hoặc 9 tùy đầu tháng |
| Rút An Nam chí lược và hành trạng | 8, 9 hoặc 10/4 | 8, 9 hoặc 10/4 |
| Rút cả hai lời ghi trực tiếp ngày trận | Chưa định ngày | Chưa định ngày |

Ngày trong bảng dùng lịch Julius 1288. Cả hai phép đều giữ [mốc đầu năm Nguyên](https://ytliu0.github.io/ChineseCalendar/table_period_chinese.html?period=yuan), sáu tháng liên tiếp và giả định cùng một trận. Cột phải dùng thêm quy tắc [vòng can chi ngày liên tục](https://ytliu0.github.io/ChineseCalendar/sexagenary). Đây là phép kiểm lịch độc lập với đoạn AN4. Khi rút AN4, chỉ gạch mục trên phiếu thì ngày trong hành trạng (F1) vẫn hiện đúng một ngày. Dựng lại từ dữ kiện gốc thì khoảng ấy rộng 32 ngày, và 24 trong 29 mốc còn lại đổi khoảng. [Bảng đo](thu-nguon-va-dong-ho.txt). Phép thử chỉ xét ngày trận theo hai trích đoạn trực tiếp F1 và T1. Không tính các khả năng lịch như những nhân chứng độc lập.

## Kiểm tra C14 tại Đồng Má Ngựa

[Bảng 1 của Kimura và cộng sự](https://doi.org/10.1111/1095-9270.12033) có bốn mẫu. [Báo cáo INA, trang 48](https://nauticalarch.org/wp-content/uploads/2016/02/INA-Annual-2010-1.pdf#page=50) có ba mẫu trùng với bảng sau. Không cộng thành bảy mẫu.

| Mẫu | Dải 68,2% | Dải 95,4% | So với 1288 |
|---|---|---|---|
| 09.DMN-02 | 1280–1390 | 1270–1390 | Nằm trong cả hai |
| 09.DMN-05 | 1295–1390 | 1280–1400 | Chỉ nằm trong dải rộng |
| 09.DMN-06 | 1315–1410 | 1300–1420 | Cả hai dải muộn hơn |
| 09.DMN-07 | 1280–1390 | 1270–1400 | Nằm trong cả hai |

Tuổi vòng gỗ có thể sớm hơn lúc sử dụng. Nếu thử độ trễ tối thiểu 10 năm, hạn muộn nhất của vòng lấy mẫu là 1278. Khi ấy dải 95,4% của mẫu 05 cũng bắt đầu sau hạn. Mười năm chỉ là một tình huống thử. Chưa biết khoảng cách từ vòng lấy mẫu đến vỏ và thời gian tái sử dụng. [Hướng dẫn lấy mẫu](https://historicengland.org.uk/images-books/publications/radiocarbon-dating-chronological-modelling/the-bayesian-process/) giải thích việc ghi nhận các thông tin này.

Chưa tính lại đường cong hiệu chuẩn, mật độ xác suất, mực triều cổ hay tác dụng từng cọc. Không thể dùng riêng các biên khoảng để suy xác suất một cọc đã dựng năm 1288. Phạm vi hiện tại chỉ gồm Đồng Má Ngựa, không suy sang Cao Quỳ hay Đầm Thượng.

## Chạy lại

```sh
uv run neo audit examples/diem-phan-bien-1288.json
uv run neo timeline examples/phan-bien-1288/ho-so-v2.json --thu-bo-nhom --moc B0
uv run python examples/doi_su_1288.py --kiem-nguon
uv run neo chronicle wood examples/dong-ma-ngua.json --nam 1288 --tre 10
uv run python examples/phan_bien_1288.py
uv run neo assess examples/phan-bien-1288/ho-so-v2.json examples/phan-bien-1288/de-v2.json ai-1.json ai-2.json
```

Lệnh timeline thử trên khoảng đã nhập. Riêng phép thử lịch phải chạy trình dựng gốc. Lệnh cuối dùng các phiếu thực nhận theo [đề vòng hai](../examples/phan-bien-1288/Neo-1288-AI-v2.md). Nếu có người chấm T3 hoặc T5 dưới mức 2, Neo nêu phương án đối chứng trong đề. Cảnh báo không tự trừ thêm điểm. Việc gán nguồn, câu hỏi và quan hệ nhân quả do người biên tập kiểm soát. Không có cơ chế tự động phạt mọi sử liệu biên soạn muộn.

## Đính chính liên kết · 27/12/2026

Hai địa chỉ trong đề vòng một và vòng hai đã hỏng. Các tệp đề được giữ nguyên vì phiếu chấm gắn với dấu kiểm của chúng.

- *An Nam chí lược* quyển 4: dùng [安南志畧/卷四](https://zh.wikisource.org/wiki/安南志畧/卷四) thay cho địa chỉ `安南志略/卷四`. Bốn câu trích từ quyển này đã dò lại và khớp.
- Bản ISEAS `nscwps25.pdf` trả về lỗi 404. Đọc thay ở [bản sao trên locjkt.or.id](https://www.locjkt.or.id/application/docliblcjkt/upload/nscwps25.pdf#page=48), cùng tên bài và số Working Paper 25. Câu trích W1 khớp nguyên văn, ở trang 47.
