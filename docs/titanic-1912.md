# Đêm Titanic chìm, 14–15/4/1912

**Đồng hồ trên Titanic chạy trước giờ New York bao nhiêu?** Mọi giờ trên tàu là giờ tàu, còn nhật ký điện báo của các tàu khác ghi theo giờ New York. Muốn xếp hai bên lên một dòng thời gian thì phải biết độ lệch này. Hai cuộc điều tra năm 1912 dùng hai con số khác nhau, và nghiên cứu sau này đưa ra con số thứ ba.

**Kết quả ngắn:** bằng chứng chia hai phía. Trí nhớ của Bride, Boxhall và nhật ký Virginian cho 1:42–1:53, chứa con số 1:50 của báo cáo Anh. Vị trí Mặt Trời và đồng hồ Californian cho 2:01–2:05, chứa con số 2:02 của nghiên cứu sau này. Nới mỗi lời khai thêm 5 phút thì cả hai phía cùng khớp ở **1:56–2:03**. Con số 1:33 của báo cáo Mỹ yếu nhất.

```bash
uv run python examples/thu_titanic.py
uv run neo timeline examples/titanic-1912.json --thu-dong-ho
```

[Phiếu 10 mốc](../examples/titanic-1912.json) giữ nguyên giờ như nguồn ghi. Khung gốc báo mâu thuẫn là đúng ý, vì hai loại đồng hồ chưa được đổi về một.

## Vì sao chọn ca này

- Lời khai có tuyên thệ và nhật ký điện báo đều đã công khai.
- Có nhiều đồng hồ lệch nhau thật, không phải lỗi do người thử cài vào.
- Có một phép kiểm không dựa vào lời kể: lúc Mặt Trời qua đỉnh ở kinh độ của tàu.

**Đây không phải phép thử mù.** Các con số để so đã biết trước khi lập phiếu, và có thể ước bằng tay từ vài mốc. Để hạn chế việc chỉnh theo kết quả, quy tắc sai số được chốt trước khi chạy: dòng nhật ký ±1 phút, giờ nhìn đồng hồ hoặc nhớ một mốc ±2 phút, khoảng thời gian nhớ lại ±5 phút.

**Có một chỗ sửa sau lần chạy đầu.** Phương án A ban đầu hiểu "10 phút" của Bride là tính từ lúc va chạm và cho 1:17–1:39. Đọc hết buổi khai thì thấy ông đính chính: 10 phút tính từ lúc ông thức dậy. Phiếu thêm mốc T4 và nối lại, vẫn theo quy tắc sai số cũ. Các mốc khác không đổi giờ, chỉ đổi nhãn đối tượng.

## Mỗi bằng chứng cho một khoảng

Phần chung chỉ dùng thứ tự chắc chắn: gọi cấp cứu sau khi va chạm, và không phát tín hiệu sau khi tàu chìm. Riêng phần này cho 1:12–2:29. Mỗi phương án thêm đúng một điều.

| Phương án | Thêm điều gì | Độ lệch |
|---|---|---|
| A | Bride dậy khoảng 23:55 đến 24:00, 10 phút sau thuyền trưởng xuống bảo gọi cấp cứu [1] [12] | 1:32–1:53 |
| B | Boxhall nhớ lệnh cấp cứu phát khoảng 35 phút sau va chạm [1] | 1:42–2:04 |
| C | Tín hiệu Virginian nghe lúc 12:27 giờ New York là của Titanic [2] | 1:12–1:56 |
| D | Con tàu khuất lúc 2:05 theo đồng hồ Californian là Titanic [3] | 2:01–2:14 |
| E | Đồng hồ Titanic chỉ 12:00 khi Mặt Trời qua đỉnh [4] [5] | 1:56–2:05 |

## Các con số có sẵn phải trả giá gì

Dấu x là phương án phải sai nếu con số ấy đúng.

| Con số | A | B | C | D | E |
|---|---|---|---|---|---|
| Báo cáo Mỹ, 1:33 [6] | được | x | được | x | x |
| Báo cáo Anh, 1:50 [7] | được | được | được | x | x |
| Bride nhìn hai đồng hồ, khoảng 2:00 [1] | x | được | x | x | được |
| Halpern, 2:02 [8] | x | được | x | được | được |

Báo cáo Anh không viết thẳng 1:50. Báo cáo ghi tín hiệu Virginian vào 2:17, trong khi nhật ký Virginian ghi 12:27 giờ New York. Báo cáo Mỹ lấy 11:46 giờ tàu là 10:13 giờ New York từ lời Boxhall. Ông nói thêm rằng mình không ghi lại đúng giờ va chạm.

Bride nói "about 2 hours", nên 2:00 chỉ là con số tròn. Lệch một phút so với phương án D không có ý nghĩa.

## Kiểm phép tính Mặt Trời trên tàu khác

Thuyền trưởng Lord của Californian khai cả hai số: kinh độ 47°25′ T và đồng hồ chạy trước New York 1 giờ 50 phút [9]. Hàm `sky.noon` tính ra **1 giờ 50 phút 02 giây**. Tàu này không tham gia phép tính cho Titanic. Phép đối chiếu này cho thấy thông lệ chỉnh đồng hồ theo giữa trưa đúng với ít nhất một tàu đêm đó.

Với Titanic, báo cáo Anh đặt tàu ở 43°50′ T lúc 9:00 và 45°50′ T lúc 13:42. Giữa trưa tàu phải ở giữa hai kinh độ ấy, nên giờ New York lúc đó là 09:55–10:04. Halpern dùng 44°31′ T, nằm trong khoảng này. Con số 2:02 của ông cũng tính từ Mặt Trời, nên việc nó khớp phương án E **không phải một xác nhận độc lập**.

## Chỗ kết quả dễ thay đổi

- **Bỏ phép tính Mặt Trời thì không phân định được.** Còn hai nhóm: A+B+C cho 1:42–1:53, B+D cho 2:01–2:04. Nhóm đầu đông hơn, nhưng A và B đều là trí nhớ về cùng một khoảng thời gian.
- **Với sai số đã chốt, không con số nào hợp cả năm phương án.** Nới thêm 4 phút vẫn chưa đủ, thêm 5 phút thì cả năm khớp ở 1:56–2:03. Phép tính Mặt Trời không được nới, nên cận dưới 1:56 là của riêng nó.
- **Lời Boxhall chỉ hợp với 2:02 nhờ khoảng giờ va chạm rộng.** Phiếu nới tới 23:48 để ôm con số 11:46 của chính ông. Nếu va chạm đúng 23:40 ±2 thì B chỉ cho 1:42–1:58, và 2:02 chỉ còn D và E ủng hộ.
- **Đồng hồ có thể đã bị vặn lùi trong đêm.** Hichens khai kế hoạch là lùi 47 phút, chia 23 và 24, nhưng không biết đã làm chưa [10]. Nếu đã lùi 23 phút trước khi tàu chìm thì Virginian khớp, còn con tàu Californian thấy không thể là Titanic.

## Điều chưa biết

1. Tín hiệu 12:27 có phải của Titanic không. Virginian không giải được nội dung, và Cottam trên Carpathia cho rằng ghi chép ấy sai [2].
2. Đồng hồ Titanic, hay đồng hồ của Pitman, có bị chỉnh giữa lúc va chạm và lúc chìm không.
3. Con tàu Californian thấy có phải Titanic không. Neo tự nhắc chỗ này vì hai mốc mang hai đối tượng khác nhau.
4. Đồng hồ giờ New York của từng phòng điện báo có đúng không. Phiếu coi các đồng hồ này chạy đúng, chỉ cho sai 1–2 phút.

Evans trên Californian khai 1 giờ 55 phút, khác 1 giờ 50 phút của Lord. Phương án D dùng cả hai số.

## Nguồn

Cả 18 câu trích trên phiếu khớp với bản chép của Titanic Inquiry Project, dò bằng máy ngày 27/12/2026. Chưa so với bản in năm 1912.

1. [Điều tra Mỹ, ngày 10, Bride và Boxhall](https://www.titanicinquiry.org/USInq/AmInq10Bride02.php)
2. [Điều tra Anh, ngày 15, Cottam, câu 17145–17147](https://www.titanicinquiry.org/BOTInq/BOTInq15Cottam01.php) và [nhật ký Virginian đọc trước tòa](https://www.titanicinquiry.org/BOTInq/BOTInq15Cottam02.php)
3. [Điều tra Anh, ngày 7, Gibson, câu 7565](https://www.titanicinquiry.org/BOTInq/BOTInq07Gibson01.php) và [ngày 8, Evans, câu 8935](https://www.titanicinquiry.org/BOTInq/BOTInq08Evans01.php)
4. [Điều tra Anh, ngày 13, Pitman, câu 15299](https://www.titanicinquiry.org/BOTInq/BOTInq13Pitman02.php), giờ chìm ở [câu 15096](https://www.titanicinquiry.org/BOTInq/BOTInq13Pitman01.php)
5. [Báo cáo Anh, các tin nhận được và vị trí tàu](https://www.titanicinquiry.org/BOTInq/BOTReport/botRepMessages.php)
6. [Điều tra Mỹ, ngày 10, Boxhall](https://www.titanicinquiry.org/USInq/AmInq10Boxhall02.php)
7. [Báo cáo Anh, phần gọi cứu nạn](https://www.titanicinquiry.org/BOTInq/BOTReport/botRepAssist.php)
8. [Samuel Halpern, 1 Hour and 33 Minutes](https://www.titanicology.com/Titanica/1hour33minutes.pdf)
9. [Điều tra Mỹ, ngày 8, Lord](https://www.titanicinquiry.org/USInq/AmInq08Lord01.php)
10. [Điều tra Mỹ, ngày 5, Hichens](https://www.titanicinquiry.org/USInq/AmInq05Hichens01.php), giờ va chạm ở [điều tra Anh, ngày 3, câu 946–947](https://www.titanicinquiry.org/BOTInq/BOTInq03Hichens01.php)
11. [Nhật ký điện báo Mount Temple](https://www.titanicinquiry.org/USInq/AmInq10PVMT01.php)
12. [Điều tra Mỹ, ngày 2, Bride](https://www.titanicinquiry.org/USInq/AmInq02Bride02.php), giờ ông thức dậy
