# Mở lại các địa điểm bị lọc sớm

Ngày 26/12/2026. Tiếp nối [thử hỏi một câu](hoi-mot-cau.md) trên phần tính toán của Neo.

**Giữ bước lọc 99,5% khi chạy thường.** Trong 800 chuyến, cả 5 đích bị lọc đều trở lại bảng mở, nhưng đích xếp cao nhất chỉ đứng thứ 49 trước khi hỏi. Nếu mở sau mỗi câu được trả lời, số lần đúng hạng nhất không đổi. Số lần đúng trong ba hạng đầu tăng chưa đến một chuyến theo kỳ vọng. Chỉ dùng `--mo-rong` để kiểm tra một trường hợp cụ thể.

[Bảng số liệu đầy đủ](mo-rong-25-32.txt) · [Chương trình đo](../examples/mo_rong.py) · [Kiểm thử](../tests/test_expand.py)

## Thiết kế trước khi đo

**Câu hỏi chính** là khi giữ nguyên một câu hỏi và câu trả lời, bỏ bước thu hẹp 99,5% có làm tăng số chuyến tìm đúng đích trong ba hạng đầu không? Đích vào lại bảng và đích lên ba hạng đầu là hai kết quả khác nhau. Chấm theo mã địa điểm chính.

- Bốc mới 800 chuyến với `simulate.make_trip`. Mỗi seed tạo 100 chuyến. Seed 25–28 theo trọng số, seed 29–32 bốc đều. Giữ nguyên danh sách, ngày, điểm đi, tốc độ và mọi manh mối giữa hai bản giải. Chấm thêm hai tình huống trên chính các chuyến này. Một tình huống gỡ mã thật trước khi giải. Tình huống còn lại giữ danh sách gốc và cài một manh mối sai bằng `simulate.lie` với bộ sinh độc lập, seed cộng 10.000.
- Bản thường giữ các phương án có tổng điểm sơ bộ đạt 99,5%. Bản mở xét mọi phương án qua ràng buộc cứng, giữ cùng quy tắc tải thời tiết. Không đưa lại nơi bị gỡ khỏi đầu vào hay vi phạm thời gian đi về. Nếu thời tiết là manh mối thì vẫn cần số liệu đủ giờ.
- Đo trước khi hỏi. Sau đó chọn một câu theo `--hoi` trên bảng thường, dùng lại đúng câu đó và cùng phương án trả lời trên bảng mở. Giữ giả định bỏ qua 20% và nhầm nhóm 10% trong các lượt có trả lời. Tính kỳ vọng bằng cách cộng có trọng số mọi nhánh, mỗi chuyến có tổng trọng số bằng 1. Khi không hỏi, bỏ qua hoặc không thể đối chiếu cùng câu trên bảng mở, giữ kết quả của bảng thường cho phần so sau hỏi.
- So ba cách sau hỏi. Một là giữ bảng thường. Hai là chỉ mở nếu không phương án nào trong bảng thường khớp câu trả lời. Ba là mở sau mọi câu được trả lời. Đếm số lượt phải tính thêm, có lại đích, đúng hạng nhất, trong ba, sửa đúng và làm sai, cùng số sai ở ngưỡng 80%. Đếm riêng các lần đổi từ đúng sang sai và ngược lại so với bảng thường **đã nhận cùng câu trả lời**.
- Đo chi phí bằng số lượt cần giải thêm và số phương án phải tính, không suy ra giá dịch vụ. Đánh giá tốc độ trên một bộ nhỏ riêng để số lần chạy song song không ảnh hưởng kết quả. Các lần gỡ đích và cài sai là phép thử theo cặp, không làm tăng số chuyến độc lập.

## Mở khi nào thì có ích?

Mỗi hàng tính trên cùng 800 chuyến gốc. Các số lẻ là số lượt kỳ vọng, kể cả phần trọng số của người bỏ qua. Cột cuối đếm số lần hạng nhất sai dù có điểm từ 80% trở lên.

| Cách làm | Lượt giải thêm | Bảng còn đích | Đúng đầu | Trong ba | Sai từ 80% |
|---|---:|---:|---:|---:|---:|
| Trước hỏi, bảng thường | 0 | 795 | 79 | 159 | 0 |
| Trước hỏi, mở hết | 800 | 800 | 79 | 157 | 0 |
| Sau hỏi, bảng thường | 0 | 795 | 107,96 | 208,44 | 2,96 |
| Chỉ mở khi không khớp | 2,20 | 795,04 | 107,96 | 208,44 | 2,96 |
| Mở sau mọi câu được trả lời | 631,20 | 799 | 107,96 | 209,12 | 2,96 |

- **Trước hỏi**, năm đích quay lại đứng thứ 49, 144, 154, 178 và 219. Tổng số cặp điểm đi và đích được chấm ở bước cuối tăng từ 109.887 lên 157.456, tức tăng 43,29%. Nếu so hai bảng, còn phải tính lại cả những cặp cũ. Việc tính lại thời tiết và các điểm có thể ghé cũng có thể làm đổi thứ tự giữa những nơi vốn đã có.
- **Khi không khớp**, không có lần nào bảng mở bổ sung được phương án đúng với nhãn trả lời, kể cả ở hai phép thử bên dưới. Có thêm 0,04 lượt chứa đích thật vì người kể có thể nhớ sai nhãn. “Có đích trong bảng” và “có phương án khớp lời kể” là hai chỉ số riêng.
- **Sau hỏi**, có 789 câu đủ điều kiện, tương đương 631,20 câu được trả lời. Mở sau mọi câu đã trả lời đưa thêm 1,44 lượt vào ba hạng đầu và đẩy 0,76 lượt đúng ra ngoài. Mức tăng ròng là **0,68/800**, từ 26,055% lên 26,140%, tức **+0,085 điểm phần trăm**. Chỉ seed 27 có thay đổi ròng. Lợi ích quan sát được quá nhỏ để bật tự động.

## Khi lời kể sai hoặc thiếu hẳn địa điểm

| Tình huống sau hỏi | Số lượt mở | Có đích trước → sau mở | Đúng đầu trước → sau | Trong ba trước → sau | Sai từ 80% trước → sau |
|---|---:|---:|---:|---:|---:|
| Cài sai, chỉ mở khi không khớp | 2,04 | 765 → 765,04 | 52,32 → 52,32 | 113,32 → 113,32 | 15,64 → 15,64 |
| Cài sai, mở sau mọi câu trả lời | 623,20 | 765 → 793 | 52,32 → 52,32 | 113,32 → 113,32 | 15,64 → 15,60 |
| Gỡ đích, chỉ mở khi không khớp | 2,08 | 0 → 0 | 0 → 0 | 0 → 0 | 8,40 → 8,40 |
| Gỡ đích, mở sau mọi câu trả lời | 639,20 | 0 → 0 | 0 → 0 | 0 → 0 | 8,40 → 8,36 |

Với một manh mối bị cài sai, mở hết trước hỏi lấy lại 35 đích, tốt nhất ở hạng 38. Nếu mã thật vắng ngay từ đầu, mở rộng cũng không thể tạo lại mã đó. Việc chỉ kiểm tra xem câu trả lời có khớp nơi nào rất dễ bỏ sót trường hợp thiếu đích, vì một địa điểm khác có thể cùng loại, cùng khoảng cách hoặc cùng thời tiết.

[Lazic và cộng sự, bảng 1](https://aclanthology.org/Q15-1036.pdf) tách tỷ lệ giữ được đáp án ở bước tạo ứng viên khỏi chất lượng chọn đáp án sau đó. [Tài liệu về xếp hạng lại của Elastic](https://www.elastic.co/docs/reference/elasticsearch/rest-apis/rescore-search-results) mô tả cách giới hạn số kết quả được chấm lần hai. Neo chọn theo tổng điểm tích luỹ. Mốc 99,5% do dự án đặt, chưa bảo đảm giữ lại đích ở 99,5% chuyến thực tế.

## Cách dùng và kiểm tra lại

```bash
uv run neo solve examples/hoi_lai.toml --mo-rong
uv run neo solve examples/hoi_lai.toml --hoi --mo-rong
uv run python examples/mo_rong.py --jobs 4
uv run python examples/do_toc_do.py
```

Với [ví dụ Hà Nội](../examples/hoi_lai.toml), khi chưa hỏi, bảng tăng từ 195 lên 305 nơi. Tam Đảo vẫn đứng đầu với 8,16% → 8,14%. Nơi bổ sung tốt nhất đứng thứ 174. Đây là ví dụ minh hoạ chưa có đáp án. Dùng `--mo-rong` cùng một tuỳ chọn hỏi để so với cùng câu trả lời. Nếu không hỏi hoặc người dùng bỏ qua thì không giải thêm. Lượt đầu có thể tải dữ liệu công khai còn thiếu. Lượt mở chỉ đọc dữ liệu đã lưu và báo nếu thiếu dữ liệu để so.

Chương trình đo dùng [bộ dữ liệu đã chuẩn bị](hoi-mot-cau.md#cách-kiểm-lại), Python 3.12.14, 648 nơi. Dùng `--so-chuyen 1` để kiểm nhanh tám chuyến cho mỗi tình huống. Bảng đầy đủ ghi dấu mã `527811449086` trước khi thêm tính năng hỏi hướng. Cột “mở” đếm số lần cần giải thêm nếu triển khai từng cách riêng. Để đối chiếu, chương trình đã tính hai bảng cho mọi chuyến có bước lọc.

## Tốc độ giải một chuyến

Neo dùng lại kết quả mô phỏng thời gian đi về khi vừa tính điểm vừa xét khả năng ghé thêm nơi khác. Mỗi bước giải có bộ nhớ riêng, tính lại khi có thời tiết. Lời kể thứ hai về thời gian đi vẫn được chấm riêng. Các hệ số đi chậm, dừng và chờ được lấy một lần trước vòng lặp mô phỏng.

[Chương trình đo tốc độ](../examples/do_toc_do.py) chạy tuần tự 40 chuyến với seed 407, xen kẽ hai cách bốc, thêm một [ví dụ có sẵn](../examples/hom_qua.toml). Bốn chuyến có hai điểm đi và lời kể khác về thời gian. Chỉ tính thời gian trong `trip.solve` thường trên máy này với dữ liệu đã lưu. Không tính tạo chuyến, in báo cáo hay lượt mở rộng.

| Mã nguồn | Tổng 41 ca lần 1 | Tổng 41 ca lần 2 | Trung vị một ca lần 1 / lần 2 |
|---|---:|---:|---:|
| Trước, `3ee9358e36e8` | 17,7453 s | 17,1528 s | 0,4030 / 0,3860 s |
| Sau, `1439d08334ab` | 8,6907 s | 8,7020 s | 0,1887 / 0,1774 s |

Trung bình hai lượt giảm từ 17,45 giây xuống 8,70 giây, nhanh khoảng **2 lần** trên bộ này. Cả bốn lượt có cùng SHA-256 `2179eb273b9a2bb41756b4e67894d72769606c9c749432bcc4044ad84f809834` cho danh sách đích kèm điểm chưa làm tròn, câu hỏi, điểm tuyến, lý do loại và báo cáo. Hai lượt trên một máy chưa đủ để dự báo tốc độ trên máy khác hoặc độ trễ của `neo investigate`.
