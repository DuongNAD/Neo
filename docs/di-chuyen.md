# Có đủ thời gian để ghé một nơi?

Trong [phiếu Neo](../examples/so-khao-cuu.html), chọn **Có kịp ghé không?**. [Hồ sơ mô phỏng](../examples/di-chuyen.json) có hai lần quét cùng mã xe lúc 08:00 tại A và 09:00 tại B. Giữa hai mốc này có ba dấu vết chưa đủ để nhận diện xe. Mỗi điểm được thử riêng.

| Dấu vết | Giới hạn 30 km/h | Giới hạn 45 km/h |
|---|---|---|
| Chỉ hai đầu A và B | Cần ít nhất 38 phút | Cần ít nhất 25 phút |
| Sân C, giả định dừng ít nhất 10 phút | Cần 52 phút, có thể có mặt 08:21–08:39 | Cần 38 phút, có thể có mặt 08:15–08:46 |
| Cân D | Cần ít nhất 81 phút nên không kịp | Cần 54 phút, có thể có mặt 08:27–08:33 |
| Bãi E | Thiếu bán kính sai số vị trí | Vẫn thiếu bán kính |

Thay tốc độ trong **Dòng thời gian** để kiểm tra độ nhạy. Đặt 20 km/h thì đi thẳng vẫn chưa bị loại, còn ghé C với giả định dừng 10 phút sẽ không kịp. Tăng tốc độ chỉ thay đổi giả định. Biển số bị che vẫn chưa cho phép kết luận đó là xe X7.

## Tạo phiếu theo phút từ ảnh hoặc video

```bash
uv run neo timeline --media anh-a.jpg anh-b.heic phim.mov --xuat-phieu phieu-anh.json
uv run neo timeline --media anh-a.jpg anh-b.heic --mui-gio-anh=+07:00 --xuat-phieu phieu-gio-vn.json
uv run neo timeline phieu-gio-vn.json --doi-chieu anh-a.jpg anh-a.jpg --doi-chieu anh-b.heic anh-b.heic
```

Thay các tên ví dụ bằng tệp trên máy. Mỗi lệnh nhập tạo một phiếu mới khi có `--xuat-phieu`. Neo từ chối ghi đè và từ chối tên nguồn hoặc nội dung bị lặp trong cùng lần nhập. Lệnh cuối cần tên nguồn đúng như trong phiếu rồi đến đường dẫn tệp. Nó so dấu SHA-256, trường giờ, khoảng đã quy đổi, tọa độ và trích dẫn. Khi có sai khác, Neo rút mốc cùng các giả thuyết phụ thuộc trong lần dựng đó. Việc đối chiếu cho biết tệp và các trường đã trích có còn khớp, chưa xác minh ảnh gốc có bị can thiệp trước khi nhập hay đồng hồ có chạy đúng.

- Neo đọc siêu dữ liệu JPEG, HEIC, MP4 và MOV trong các cấu trúc được hỗ trợ. Dữ liệu thiếu hoặc hỏng có thể không đọc được. Với ảnh, `DateTimeOriginal` là giờ máy ghi. `OffsetTimeOriginal` hợp lệ được ưu tiên. Chỉ dùng `--mui-gio-anh` cho ảnh thiếu độ lệch và có căn cứ xác định múi giờ. Nếu ảnh không có múi giờ và chưa đưa ra giả định, giữ giờ máy trong trích dẫn, để trống cận thời gian. Giờ sửa ảnh không được dùng làm giờ chụp.
- Giờ tạo tệp theo `mvhd` được đọc với giả định UTC rồi đổi sang UTC+07:00. Cần bằng chứng riêng về giờ quay. Với cả ảnh và video, nếu giờ có giây lẻ, Neo bao ngoài đến hai phút kề nhau. Ví dụ 23:59:09 cho 23:59–00:00 hôm sau. Khoảng này chỉ phản ánh việc chuyển đơn vị. Sai lệch đồng hồ cần xem xét thêm.
- Tệp gốc ở máy. Phiếu giữ tên tệp, dấu kiểm, giờ và tọa độ đọc được. Cân nhắc thông tin cá nhân và vị trí nhạy cảm trước khi chia sẻ. Một ảnh khai quật có thể giúp dựng lại buổi khai quật. Muốn định năm hình thành lớp đất, cần chứng cứ địa tầng và định tuổi riêng.

## Thêm giả thuyết vào phiếu

1. Dùng **Mở phiếu** để nạp JSON, hoặc tạo phiếu trống và chọn **Phút** trong **Đề tài**. Các mốc phải dùng cùng hệ giờ. Với phiếu từ ảnh, hệ giờ hiển thị là UTC+07:00.
2. Trong **Tư liệu → Vị trí và khả năng di chuyển**, chọn đúng một **Mốc đi** và một **Mốc đến** cho cùng đối tượng. Ghi căn cứ nhận diện ở phần diễn giải. Neo không tự nhận diện người hay vật trong ảnh.
3. Chọn **Điểm ghé cần thử** cho mỗi dấu vết khác. Nhập tọa độ theo độ và bán kính sai số theo mét. Để trống bán kính khi chưa biết. Số 0 có nghĩa là chủ động thử tọa độ chính xác. Chỉ nhập thời gian dừng nếu có căn cứ hoặc muốn kiểm tra một giả định cụ thể.
4. Xem **Dòng thời gian**. Kết quả có ba mức. **Chưa bị loại** vẫn cần kiểm đường thực tế và danh tính. **Không kịp theo giả định** cho biết các điều kiện không thể đồng thời đúng. **Chưa đủ dữ kiện** chỉ ra trường còn thiếu, mốc chưa kiểm hoặc nhóm đang mâu thuẫn.

```bash
uv run neo timeline examples/di-chuyen.json --doi-chieu SoTram examples/so-tram.txt
uv run neo timeline examples/di-chuyen.json --toc-do 45
uv run python -m pytest -q tests/chronicle/test_movement.py tests/test_media.py
```

## Cách tính và giới hạn

Neo tính khoảng cách cung ngắn trên mặt cầu bán kính 6.371 km, trừ bán kính sai số hai đầu rồi lấy tối thiểu là 0. Chia khoảng cách còn lại cho tốc độ tối đa để có thời gian tối thiểu. Đây là mô hình gần đúng. Chưa xét đường vòng, địa hình, phương tiện, thời gian chờ hay thay đổi tuyến qua các thời kỳ. Với điểm ghé có vùng sai số, hai chặng có thể dùng hai vị trí khác nhau trong vùng. Kết quả vì thế có thể quá lạc quan.

Gọi A, X, B là thời điểm đi, có mặt tại điểm ghé và đến. Gọi p, q, d là số phút di chuyển tối thiểu chưa làm tròn cho A–X, X–B, A–B và s là số phút dừng. [Bộ thử](../src/neo_timeline/chronicle/movement.py) thêm đồng thời ba điều kiện vào [mạng thời gian](../src/neo_timeline/chronicle/logic.py).

- X − A ≥ ⌈p⌉
- B − X ≥ ⌈q⌉
- B − A ≥ ⌈max(d, p + q)⌉ + s

X có thể nằm ở bất kỳ lúc nào trong lần dừng. Thời gian dừng được tính một lần. Các mốc trên trục phút rời rạc vẫn phải thỏa từng chặng. Chênh lệch giữa hai cận ngoài có thể rộng hơn thời lượng thực sự được phép, nên Neo giải lại cùng toàn bộ quan hệ thời gian cho từng điểm. Kết quả thử không sửa mốc gốc.

[Bộ kiểm thử](../tests/chronicle/test_movement.py) so 150 trường hợp với mọi tổ hợp phút trong miền thử và so Python với JavaScript trên 154 phiếu. [Kiểm tra tệp](../tests/test_media.py) dùng dữ liệu mô phỏng, gồm giờ qua ngày, múi giờ sai, thiếu GPS, giờ sửa ảnh, tệp thay đổi và các phiên bản tiêu đề video.

## Tài liệu tham khảo

- Harvey J. Miller, [Time geography and space–time prism](https://cpb-us-w2.wpmucdn.com/u.osu.edu/dist/a/390/files/2017/03/Miller-time-geography-and-space-time-prism-1rp3u1q.pdf), về giới hạn không gian và thời gian giữa các mốc.
- Rina Dechter, Itay Meiri và Judea Pearl, [Temporal constraint networks](https://ftp.cs.ucla.edu/pub/stat_ser/r113-L-reprint.pdf), về suy luận thời gian bằng mạng ràng buộc.
- [Danh mục trường EXIF của ExifTool](https://exiftool.sourceforge.net/TagNames/EXIF.html) và [định nghĩa giờ tạo trong tiêu đề QuickTime của Apple](https://developer.apple.com/documentation/quicktime-file-format/movie_header_atom/creation_time).
