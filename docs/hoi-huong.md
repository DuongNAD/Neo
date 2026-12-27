# Hỏi người đi về hướng của nơi đến

Ngày 26/12/2026. Sau khi [mở lại các nơi bị lọc](mo-rong.md), nhiều nơi quay lại bảng nhưng đứng rất xa hạng đầu. Một cách khác là hỏi về vị trí tương đối của đích so với điểm đi.

**Nên thử khi người đi nhớ hướng và muốn chọn ba nơi để kiểm tiếp.** Trong 800 chuyến mô phỏng, tỷ lệ đích đúng nằm trong ba hạng đầu tăng từ 28,05% với `--hoi` lên 32,34% với `--hoi-huong`. Chưa thấy lợi thế rõ ở hạng nhất. Khi nhớ lệch có hệ thống, tỷ lệ đúng đầu còn thấp hơn khi không hỏi. Neo giữ chế độ hỏi hướng ở dạng tự chọn.

[Bảng seed 33–40](hoi-huong-33-40.txt) · [Chương trình đo](../examples/hoi_huong.py) · [Cách tính hướng](../src/neo_timeline/compass.py) · [Kiểm thử](../tests/test_compass.py)

## Phép thử chốt trước khi đo

- Chỉ dùng chuyến giả lập mới, seed 33–36 theo trọng số, 37–40 bốc đều, 100 chuyến mỗi seed. Với từng chuyến, dùng cùng bảng thường 99,5% cho cả không hỏi, `--hoi` và `--hoi-huong`. Chạy thêm lượt gỡ đúng mã đích trước khi giải. Không chọn hoặc sửa câu dựa vào đích thật.
- **Phép so chính** là thay đổi tỷ lệ đúng đầu kỳ vọng giữa hỏi hướng và `--hoi` trên danh sách ban đầu. Tính trên cả 800 chuyến kể cả khi không có câu đáng hỏi hoặc người kể không nhớ. Đo thêm trong ba hạng đầu và số sai khi đạt 80% trên hai loại danh sách.
- Giữ giả định của đợt [hỏi một câu](hoi-mot-cau.md) cho `--hoi`. Với hướng, 20% bỏ qua. Nếu trả lời, 90% nhớ góc với sai số phân bố đều trong ±45°, 10% chọn ngẫu nhiên một trong tám hướng. Đích trong phạm vi 5 km của điểm đi được coi là quá gần để trả lời. Trong lúc dùng thật, người đi tự chọn bỏ qua nếu đích ở gần.
- Thử khi người đi nhớ tốt hơn (±22,5°), nhớ kém hơn (±90°), lệch có hệ thống (cộng 45° vào tâm của khoảng ±45°) hoặc bỏ qua 50% câu về hướng. Giữ nguyên cách cập nhật của máy trong mọi kịch bản. Các giả định này do dự án tự đặt, chưa được hiệu chỉnh bằng lời kể thật.
- Dùng cùng cách bốc lại chênh lệch theo cặp như đợt trước, 10.000 lần, giữ số chuyến mỗi nhóm. Mô phỏng hướng từ chính tọa độ máy đang dùng tạo lợi thế cho phương pháp này. Phép đo chỉ cho biết nên ưu tiên gì trong thử nghiệm với người thật.

## Kết quả

Mỗi dòng tính trên cùng 800 chuyến, cả những chuyến không hỏi. Hai cột cuối là số lượt kỳ vọng đổi đúng sai ở hạng nhất so với **không hỏi**. Mỗi chuyến được chia trọng số theo các lựa chọn trả lời và bỏ qua.

| Cách hỏi hoặc cách người đi nhớ | Đúng hạng nhất | Trong ba hạng đầu | Sửa đúng / 800 | Làm sai / 800 |
|---|---:|---:|---:|---:|
| Không hỏi | 12,375% | 22,500% | 0 | 0 |
| `--hoi` | 15,715% | 28,050% | 32,40 | 5,68 |
| Hướng, ±45° | 16,488% | 32,340% | 42,59 | 9,69 |
| Hướng, ±22,5° | 17,957% | 35,400% | 49,84 | 5,18 |
| Hướng, ±90° | 12,042% | 23,676% | 24,89 | 27,55 |
| Hướng, lệch phải 45° | 12,059% | 23,919% | 24,23 | 26,76 |
| Hướng, bỏ qua một nửa | 14,946% | 28,650% | 26,62 | 6,06 |

**Tiêu chí chính.** Trong kịch bản ±45°, chênh lệch đúng đầu so với `--hoi` là **+0,773 điểm phần trăm**. Khoảng bootstrap 95% từ −0,459 đến +2,037 chứa 0. Khi bốc theo trọng số phổ biến, tỷ lệ đúng đầu đi từ 20,47% lên 22,63%. Khi bốc đều, tỷ lệ này giảm từ 10,96% xuống 10,34%. Hai nhóm có 400 chuyến mỗi nhóm.

**Tiêu chí phụ.** Với ba hạng đầu, mức tăng là **+4,290 điểm phần trăm**. Cả nhóm theo trọng số (36,21% → 39,55%) và bốc đều (19,89% → 25,13%) đều tăng. Sau khi xem số liệu, dự án chạy lại cùng seed để bổ sung khoảng bootstrap 95% từ +2,726 đến +5,867. Các chỉ số đã báo cáo ở lần đầu đều trùng khớp. Đây là phân tích bổ sung trên cùng mẫu. Khoảng này chỉ phản ánh dao động do chọn chuyến trong mô phỏng, chưa phản ánh sai số do giả định cách con người nhớ hướng.

**Điểm cao vẫn có thể sai.** Trên danh sách gốc, số sai trong số lượt đạt 80% lần lượt là 4/16 khi không hỏi, 4,80/19,60 với `--hoi` và 3,78/19,17 khi hỏi hướng. Khi gỡ đích thật, mọi lượt đạt ngưỡng đều sai, tương ứng 7, 8,88 và 8,95 lượt trên 800. Nếu người đi nhớ lệch phải, con số cuối tăng lên 11,50. Yêu cầu cùng một nơi đứng đầu và đạt 80% cả trước lẫn sau khi hỏi hướng vẫn để lọt 7 lượt sai khi gỡ đích. Không dùng ngưỡng này để xác nhận đích.

## Câu hỏi và cách cập nhật

```bash
uv run neo solve examples/hoi_lai.toml --hoi-huong
uv run neo solve examples/hoi_lai.toml --hoi-huong --mo-rong
uv run python examples/hoi_huong.py --jobs 4
```

Neo hỏi hướng trên bản đồ từ điểm đi đến nơi xa nhất. Người đi có thể chọn 1–8 theo chiều kim đồng hồ từ Bắc. Nếu chỉ nhớ hướng đi của đoạn đường đầu tiên hoặc đích ở gần điểm xuất phát, hãy nhấn Enter. Máy chỉ hỏi nếu có đúng một điểm xuất phát và kỳ vọng cải thiện hạng nhất lớn hơn 0. Máy hỏi 786/800 chuyến trong đợt này, so với 783/800 của `--hoi`. Không chuyến nào trong bộ này có đích thật cách điểm đi từ 5 km trở xuống. Hành vi khi đích gần được kiểm riêng trong bộ kiểm thử.

Trong [ví dụ từ Hà Nội](../examples/hoi_lai.toml), chọn 7 (Tây) làm Ba Vì vượt Tam Đảo, từ 7,7% lên 18,5%. Khoang Xanh – Suối Tiên và Ao Vua cũng ở phía Tây, lần lượt đạt 14,4% và 10,7%. Mở thêm 110 nơi với cùng câu trả lời vẫn giữ ba nơi dẫn đầu. Ví dụ không có đáp án thật.

1. Neo tính góc phương vị ban đầu trên mặt cầu, từ Bắc theo chiều kim đồng hồ. Xem [công thức hình học, trang 56](https://www.jennessent.com/downloads/Graphics_Shapes_Manual_A4.pdf#page=56) và [quy ước góc của PostGIS](https://www.postgis.net/docs/manual-2.1/ST_Azimuth.html). Mỗi hướng chiếm một cung 45°, Bắc bao quanh mốc 0°.
2. Với mỗi đích, lấy độ dài phần giao giữa khoảng nhớ và mỗi cung. Chia cho độ rộng khoảng nhớ, nhân 0,9 rồi cộng 0,1/8. Chẳng hạn đích chính Bắc có 46,25% khả năng nhận câu “Bắc”, 23,75% cho từng câu “Đông Bắc” và “Tây Bắc”, 1,25% cho từng hướng còn lại. Xác suất 10% chọn ngẫu nhiên vẫn cho phép chọn trúng.
3. Nhân điểm cũ của từng nơi với khả năng nhận được câu trả lời rồi chuẩn hoá. Nơi trong vòng 5 km nhận mức trung bình có trọng số của các nơi xa, nên điểm của nó giữ nguyên. Nếu mọi nơi chỉ khớp nhờ phần chọn ngẫu nhiên thì giữ bảng cũ. Có `--mo-rong` thì kiểm cùng câu trên [bảng mở](mo-rong.md).

[Tversky, 1981](https://www.sciencedirect.com/science/article/pii/0010028581900165) ghi nhận người đọc bản đồ có thể nhớ lệch do căn thẳng hàng hoặc xoay trục. Vì vậy phép thử có cả trường hợp sai cùng chiều. Nghiên cứu đó không xác định các mức ±45°, 10% hay 20% cho người đi du lịch ở Việt Nam.

## Thử tiếp với người đi thật

Chọn trước các chuyến mới với một điểm xuất phát, giữ riêng mã đích do người đi xác nhận. Chia ngẫu nhiên hai nhóm nhận `--hoi` hoặc `--hoi-huong`, mỗi người chỉ thấy một câu trước khi biết kết quả. Giữ bảng gốc để chấm theo cặp trong từng nhóm. So hai nhóm bằng chênh lệch mức cải thiện, ghi rõ số chuyến mỗi nhóm. Không bỏ các lượt không có câu hỏi, không nhớ hoặc vắng đích.

Ghi mã chuyến ẩn danh, chế độ đã phân, có được hỏi hay không, lựa chọn hoặc bỏ qua, hạng thật trước và sau, mã hạng nhất và điểm trước và sau. Đo riêng nhóm nhớ hướng không dùng bản đồ và nhóm phải tra lại. Nếu người đi cho biết “không nhớ”, không ép họ đoán để đủ số. Chỉ tính sai lệch góc khi có hướng trả lời, biết đúng điểm đi và xác định được toạ độ đích.

Đợt mô phỏng dùng Python 3.12.14, mã `1439d08334ab` và [dữ liệu đã chuẩn bị](hoi-mot-cau.md#cách-kiểm-lại). Dùng `--so-chuyen 1` để kiểm nhanh tám chuyến. Cột “ngoài” đếm số lượt không có phương án khớp. Với câu hỏi hướng, chỉ tính là khớp nếu xác suất cao hơn mức chọn ngẫu nhiên. “Ổn định” đòi cùng đích đứng đầu và đạt 80% cả hai lần. Các dòng “gỡ” dùng lại chính chuyến đó với mã thật bị loại khỏi đầu vào.
