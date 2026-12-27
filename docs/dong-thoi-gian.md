# Dựng lại diễn biến từ bằng chứng

Mở [phiếu Neo](../examples/so-khao-cuu.html), chọn **Thử hai hành trình** rồi đổi giữa ba chế độ xem. Hồ sơ [kiện K7](../examples/kien-k7.json) là dữ liệu mô phỏng. Mỗi mốc cho biết một việc xảy ra vào lúc nào, với đối tượng nào, ở đâu, dựa trên những mục nào. Một khoảng biểu diễn những thời điểm còn có thể xảy ra sự việc. Để mô tả thời lượng, hãy tách lúc bắt đầu và kết thúc thành hai mốc có liên kết.

## Dựng một giờ trong ví dụ K7

Máy quét ghi nhận K7 lúc 08:00 tại A. Người nhận ký lúc 09:00 tại B. Camera ở hai kho cho biết K7 ra cổng và vào kho, nhưng thiếu giờ chính xác. Camera C ghi một kiện cùng màu lúc 08:35, chưa đọc được mã. Lời truyền miệng về thời điểm 08:10 được lưu ở M7 để kiểm tra sau.

| Mốc cần dựng | Bằng chứng đã đối chiếu trong ví dụ | Nếu qua C | Nếu đi thẳng |
|---|---|---|---|
| M2, rời A | 08:05–08:15 | 08:05–08:10 | 08:10–08:15 |
| M4, camera tại C | Kiện cùng màu lúc 08:35 | Thử gán cho K7 qua M6 | Chưa xác định kiện nào |
| M5, đến B | 08:40–08:55 | 08:50–08:55 | 08:40–08:45 |

**Vì sao lại có khoảng 08:40–08:55?** M3 cho giờ ký 09:00. L2 cho thời gian đợi ký từ 5 đến 20 phút. Lấy 09:00 trừ 20 phút và trừ 5 phút được hai cận của M5. Nếu giả định qua C lúc 08:35 và cần 15–20 phút tới B, thời điểm đến phải đồng thời thỏa cả hai khoảng. Phần giao còn 08:50–08:55.

**Nên tìm thêm gì?** Hai phương án cho cùng khả năng rời A lúc 08:10. Khoảng giờ đến B tách rời nhau. Một bản ghi đáng tin của cổng B lúc 08:52 sẽ loại phương án đi thẳng với các thời lượng đang thử. Nếu bản ghi cho 08:47, cả hai phương án đều cần xem lại. Cả hai tình huống vẫn cần chứng cứ riêng để xác định danh tính kiện ở C.

Để thử, mở M5 và điền cùng một giá trị `2026-10-14 08:47` vào cả hai ô. Ghi rõ đây là dữ liệu cài thử trong ô cách kiểm tra. Khung cơ sở vẫn phù hợp. Mở từng phương án để xem các mã gây mâu thuẫn. Bấm lại **Thử hai hành trình** để nạp lại mẫu ban đầu.

## Nhập hồ sơ riêng

Mọi câu hỏi đều có thể để trống. [Bộ 40 câu hỏi](khao-cuu.md#bộ-câu-hỏi-có-thể-sao-chép) dùng cho chuyến đi, hồ sơ nghiệp vụ, văn bản, hiện vật và các khoảng thời gian khác. Nếu có nhiều lần ghi nhận cùng một quy trình, xem [cách tự dựng đoạn thiếu](dung-doan-thieu.md).

Trong **Đề tài**, chọn mốc M5 hoặc chạy `uv run neo timeline examples/kien-k7.json --moc M5`. Với hai hành trình đang thử, có thể đến lúc 08:40–08:45 hoặc 08:50–08:55. Khung gốc rộng hơn vẫn được giữ riêng. Có thể thử cách này trên [một hồ sơ lịch sử](dien-bien-phu.md) hoặc dùng [tọa độ và thời gian di chuyển](di-chuyen.md) để kiểm tra một điểm ghé.

1. Chọn **Tạo phiếu trống**. Chọn một đơn vị cho cả hồ sơ trước khi nhập thời điểm và liên kết. Nếu có nhiều đồng hồ, quy đổi về cùng múi giờ và ghi lại giờ gốc, sai lệch cùng cách quy đổi.
2. Tạo một mục cho từng sự việc. Ghi ai hoặc vật gì, hành động và địa điểm trong phạm vi bằng chứng cho phép. Nếu chỉ biết sớm nhất hoặc muộn nhất thì để trống cận còn lại. Nếu biết chính xác, nhập cùng giá trị hai lần.
3. Ghi nguồn, vị trí tra lại, nguyên văn hoặc điều quan sát được và cách đã kiểm tra. Những mục đủ thông tin này được dùng trong khung chính nếu không gắn với giả thuyết. Người nhập chịu trách nhiệm về việc xác thực. Việc điền đủ ô hoặc khớp một chuỗi ký tự chưa tự chứng minh nội dung đúng.
4. Nối các mốc. Chỉ chọn **Sớm hơn trong một khoảng** nếu biết A không muộn hơn B. Bỏ cận dưới và có cận trên thì khoảng tối thiểu là 0. Bỏ cận trên để ngỏ phía đó. Bỏ cả hai thì liên kết còn là nháp.
5. Với suy đoán, nhập tên phương án trong `scenario` và các mã căn cứ trong `basis`. Các mã phải thuộc khung đã kiểm tra. Cùng tên được thử chung. Mỗi phương án kế thừa khung gốc, không kế thừa phương án khác. Nếu một giả định thiếu căn cứ hoặc trỏ sang mốc riêng của phương án khác, cả phương án được giữ lại để sửa.
6. Xem **Dòng thời gian** rồi **Lưu JSON**. Mở lại bằng **Mở phiếu**. Phiếu lưu kết quả khai báo của người nhập. Tệp gốc và kết quả so tệp tạm thời không nằm trong JSON.

| Đơn vị `unit` | Dạng nhập | Ví dụ |
|---|---|---|
| `year`, mặc định | Năm lịch, không dùng năm 0 | `-65` là 65 TCN |
| `day` | Ngày Gregorius, năm 0001–9999 | `2024-02-29` |
| `minute` | Ngày và giờ địa phương đã chuẩn hóa | `2026-10-14 08:05` |

Giá trị `start` và `end` chỉ đặt khoảng cần tìm đoạn trống, không ép mọi bằng chứng nằm trong khoảng đó. Nếu không nhập, Neo dùng hai mốc chính xác ngoài cùng khi có. Mốc chỉ có một cận hoặc chưa rõ thời điểm vẫn được giữ. Các mốc có khoảng giao nhau có thể đổi thứ tự. Hai cách xếp sớm và muộn chỉ minh họa các mốc đủ hai cận, không gán xác suất. Đoạn trống cho biết chưa có mốc xác định ở độ phân giải đã chọn. Có thể còn sự kiện chưa ghi.

## Chạy và kiểm lại

```bash
uv run neo timeline examples/kien-k7.json
uv run neo timeline phieu-neo.json --source SoA --text so-a.txt
uv run python examples/thu_dong_thoi_gian.py
uv run python -m pytest -q tests/chronicle
```

Thêm `--thu-dong-ho` để hỏi đồng hồ của từng nhóm nguồn được lệch bao nhiêu thì mỗi phương án còn khớp. Cả nhóm lệch cùng một lượng, như khi ghi sai múi giờ. Nếu không lượng nào đủ, Neo báo mức nới nhỏ nhất cho từng mốc. Phép này cần ít nhất ba nhóm có mốc nối nhau mới chỉ được một nhóm lệch, và không thấy gì khi mọi nguồn cùng lệch. [Kết quả đo](ban-nhap-bai-bao.md#5-kết-quả).

Thêm `--thu-bo-nhom` thì báo cáo có mục **Nghi chung gốc**, nêu các mục có câu trích gần giống, cùng địa chỉ hoặc nhắc tên nguồn kia. Neo không tự gộp. Nếu đúng, ghi cùng một ký hiệu ở ô nhóm gốc.

Lệnh thứ hai minh họa hồ sơ riêng. Với `--source SoA`, Neo so đúng dòng `L1`, `L2`… của những mục ghi nguồn `SoA` trong tệp UTF-8 đã chọn. Trích dẫn sai, thiếu hoặc không thể định vị bị loại trong lần dựng này. Những giả thuyết dựa vào chúng cũng bị giữ lại. Nguồn khác vẫn theo khai báo của người nhập. Tệp được băm SHA-256 để nhận ra khi đổi phiên bản. Không tự mở đường dẫn trong phiếu.

## Đã thử đến đâu

- [Thử che giờ](../examples/thu_dong_thoi_gian.py) dùng ba commit có sẵn trong Git của Neo. Giữ ngày 25/12/2026 của `57a6390`, che giờ và phút. Chỉ dựa vào ngày còn 1.440 phút ứng viên. Nếu đồng hồ giữa hai thế hệ commit không chạy ngược, mốc hợp nhất lúc 09:47 thu khoảng còn 00:00–09:47, gồm 588 phút. Thời điểm lưu 09:46 nằm trong khoảng. Quan hệ cha con trong Git không đảm bảo giờ máy chính xác. Phép thử kiểm tra giới hạn suy luận, chưa đo được độ chính xác tổng quát.
- [Kiểm thử](../tests/chronicle/test_timeline.py) so 300 mạng ba mốc với mọi lịch rời rạc có thể trong miền 1–8. Thử các cận có đủ hai đầu, một phía, trùng mốc, qua nửa đêm, ngày nhuận và giao TCN/CN. So thêm 121 hồ sơ giữa JavaScript và Python về khoảng suy ra, đoạn trống và câu hỏi phân biệt phương án.
- [Bộ dựng](../src/neo_timeline/chronicle/timeline.py) tái sử dụng [bộ giải](../src/neo_timeline/chronicle/logic.py). Quan hệ “cách từ a đến b” tạo hai bất đẳng thức. Cận nào chưa biết thì để mở theo quy ước nhập. Nhóm mâu thuẫn bị tạm dừng riêng. Khi một mốc có hai khoảng không giao nhau ở hai phương án nhất quán, Neo gợi ý kiểm tra thời điểm đó.

Neo tự tính các khoảng, hai cách xếp ở biên và có thể gợi ý bước từng thấy trong lượt có cùng trình tự. Những cách nhận diện và giả thuyết mới về đường đi vẫn cần nguồn hoặc người nhập cung cấp. Bản hiện tại chưa tự phát hiện toàn bộ diễn biến từ ảnh, chưa tự hiệu chỉnh đồng hồ hay suy động cơ. [Phép thử che mốc giữa](dung-doan-thieu.md#thử-che-mốc-có-đáp-án) đo sai số ngày trên một quy trình lặp.
