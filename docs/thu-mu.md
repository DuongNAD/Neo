# Quy trình thử mù cho chuyến đi trong ngày

Mục tiêu là quyết định [hai mốc của Neo](cham-diem.md#mốc-kiểm-tra). Đơn vị chấm là **một chuyến do người đi xác nhận**. Các phiên bản cùng chuyến, ảnh bổ sung, câu trả lời thêm và các lượt `--lan` vẫn thuộc cùng một đơn vị. Giữ riêng bảng điểm blog và mô phỏng.

## Trước khi chạy

1. Chia 20 chuyến thành 10 để chỉnh và 10 để chấm. Cân đối thành phố, vùng núi, biển, một hoặc nhiều chỗ ghé, có và thiếu ảnh. Gom các bản kể lại của cùng một hành trình vào cùng phía. Nếu lặp người kể hoặc tuyến, ghi số nhóm riêng.
2. Dùng mã vụ trung tính. Người đi viết lời kể đầu trước khi mở ảnh hoặc tra bản đồ. Ghi ngày kể cho `--ngay-ke`. Đánh dấu chuyến nào đã gọi thẳng tên đích. Nếu mục tiêu là tìm nơi chưa biết, dành 10 chuyến không nêu đích cho mốc 1. Các chuyến nêu tên có ích để chấm phần kể.
3. Người giữ đáp án kiểm bằng nhật ký, ảnh gốc, vé hoặc lời xác nhận. Tách sự việc theo [mẫu TOML hư cấu](../examples/dap_an_mau.toml). Khoá cả nội dung lẫn cách chia sự việc trước khi xem báo cáo. Giữ riêng đáp án, đường dẫn bài gốc và ảnh đối chứng. Ghi rõ chỗ chưa xác minh.
4. Chọn **nơi xa nhất** làm đích tính điểm chính. Ghi riêng nơi ở lâu nhất và mọi điểm đã ghé. Nếu dùng thời gian đi một chiều làm thước đo độ xa như `route._stops`, phải chốt loại xe, điểm xuất phát và cách xử lý hai nơi ngang nhau. Khoá tên tương đương trước khi xem thứ hạng. Không đổi đích sang một điểm ghé trúng tình cờ.
5. Ghi commit, phiên bản Python, danh sách địa điểm, cấu hình AI, ngân sách từng lượt và điều kiện kho nguồn. Tách bộ đệm AI và kho nguồn cho từng vụ. Có thể dùng cùng một bản dữ liệu đường và thời tiết đã cố định. Chỉ đưa dữ liệu có sự đồng ý vào dịch vụ bên ngoài.

### Cách cô lập một lượt

Ví dụ dưới đây chạy trong thư mục trống trên máy. Dùng bản mã đã cài ở môi trường dự án và đường dẫn tuyệt đối tới **bản sao chỉ có manh mối**. Mỗi lần dùng một thư mục mới vì CLI ghi đè báo cáo. Bước `investigate` dùng AI và dịch vụ mạng, có thể phát sinh chi phí.

```bash
# Chạy từ thư mục gốc của repo đã có .venv và data/places_vn.txt
root="$PWD"
work="$(mktemp -d)"
mkdir -p "$work/data" "$work/vu"
cp "$root/data/places_vn.txt" "$work/data/"
# Ví dụ một vụ chỉ có chữ. Chọn đích danh các tệp đầu vào đã duyệt.
cp "$root/data/vu_viec/demo-01/01.txt" "$root/data/vu_viec/demo-01/02.txt" "$work/vu/"
(
  cd "$work" || exit 1
  "$root/.venv/bin/neo" investigate "$work/vu" --ngay-ke 2026-04-16 --tran 5
)
```

`demo-01` chỉ là tên ví dụ. Bản sao chưa có bộ đệm đường, bản đồ và thời tiết có thể phải tải lại. Lưu thư mục kết quả vào chỗ riêng được bảo vệ sau mỗi lượt. Đừng đưa thư mục vụ việc, tệp câu trả lời, nhật ký AI hay đáp án thật vào Git.

Với bài từ blog, thêm `--chan ten-mien-goc` và lặp lại cho từng miền sao chép đã biết. CLI nhận cả URL rồi chuẩn hoá về tên miền. Máy áp dụng cấu hình cho miền con, [lọc câu tìm của Claude](https://code.claude.com/docs/en/hooks#pretooluse), kiểm kết quả trả về và kiểm địa chỉ chuyển hướng khi Neo tự mở trang. Tra trực tiếp bằng Gemini chưa hỗ trợ bộ lọc này. Nếu dùng Gemini để suy luận, để Claude phụ trách tra web.

Danh sách miền đã chặn nằm trong `ho_so/thiet_lap.json`, trường `chan`. Cùng tập miền dùng chung một kho `data/nguon/kho-chan-*.json` và khoá đệm riêng cho lượt hỏi có web. Lượt không tra web vẫn dùng khoá cũ. Các vụ có cùng danh sách chặn vẫn có thể ảnh hưởng nhau. Giữ thư mục riêng như ví dụ trên và soát `ho_so/mang.json` cùng nhật ký. Trang sao chép, đoạn trích và dữ liệu mô hình đã học vẫn có thể tiết lộ đáp án.

## Khi kết thúc một lượt

- Ghi kết quả đầu tiên, kể cả sập, thiếu phần kể, dùng hết tiền hoặc không đủ giờ. Không chọn lượt đẹp nhất. Lưu riêng trạng thái hoàn thành và chi phí của mọi lần thử lại.
- Chạy `neo replay` bằng đúng mã lúc điều tra, trước khi thêm manh mối. So bản gốc với báo cáo trong `ho_so/`. Phép so của Neo bỏ qua dòng chi phí. Không dùng `replay` như một dự đoán độc lập.
- Sau khi khoá báo cáo, chép đáp án đã lập vào `dap_an.toml` trong **bản sao để chấm**. `neo grade` gửi phần chuyện và đáp án tới Claude, kể cả khi điều tra bằng Gemini. Chỉ chạy khi được phép gửi những nội dung ấy. Có thể dùng cùng thang điểm để người đi chấm tại máy và ghi rõ phương thức.
- Với `[[tra_loi]]`, trường `cau` cần khớp duy nhất một câu đã hỏi, `dung` là nguyên văn lựa chọn hoặc `"ngoài danh sách"`. Khoá câu trả lời thật trước, sau đó mới ánh xạ vào cách viết của báo cáo. Ghi cả số câu không ghép được. `grade.trust` bỏ qua câu không thấy.
- Nếu cần sửa mã sau khi xem kết quả, chuyển chuyến ấy sang tập chỉnh. Chấm phiên bản mới trên một đợt mới. Lưu lịch sử lần thất bại ban đầu.

## Mốc 1 — tìm nơi

Dùng **bảng nơi xa nhất**, không dùng bảng đã ghé, cụm bán kính 10 km hay ba bản kể cùng một nơi. Chấm trên số chưa làm tròn trong `ho_so/thiet_lap.json`.

```bash
# Ví dụ dùng hai hồ sơ blog cũ trên máy có dữ liệu riêng
uv run python examples/cham_noi.py \
  --vu data/vu_viec/mu_3 ai-17.075-107.109 \
  --vu data/vu_viec/mu_4 ai-10.943-107.388
```

[Chương trình đối chiếu](../examples/cham_noi.py) đọc tại máy, không dùng AI. Với hai hồ sơ trên, đúng đầu 1/2, trong ba 2/2, thuộc nhóm 80% 1/2. Mã `ai-…` có thể thay đổi theo lần đề xuất. Cần đối chiếu tên và mã ở chính hồ sơ đó. Chương trình nhận một mã đúng cho mỗi vụ, không tự nhận bí danh hay gộp các bản sao thư mục khác tên.

Hồ sơ mới giữ `xac_suat` cho bốn hạng đầu và `bang_day_du` cho tất cả ứng viên còn lại sau khi giải, gồm cả bốn hạng đầu. Mỗi dòng có `id`, `ten`, `lat`, `lon` và `p` chưa làm tròn. `dau_bang` gắn bảng với dấu kiểm tra báo cáo để phát hiện lẫn tệp hoặc thay đổi ngoài ý muốn. Đây không phải chữ ký xác nhận nguồn. Chương trình từ chối bảng đầy đủ bị trùng mã, sai tổng, sai thứ tự hoặc khác bốn hạng đầu.

Hồ sơ cũ chỉ có `xac_suat` vẫn đọc được. Khi bốn điểm cộng chưa đến 80%, một đích đã xuất hiện chắc chắn thuộc nhóm, còn đích chưa xuất hiện được ghi **chưa xác định**. Kích thước nhóm khi đó chỉ biết là trên bốn. Không tự điền 0 cho điểm bị cắt. [Ví dụ thực tế](kiem-dinh-2026-12-26.md#phát-lại-hồ-sơ-cũ) cần đến 12 hạng để chạm 80%.

| Điều kiện trên đúng 10 chuyến | Cách quyết định |
|---|---|
| Có ít nhất 5 đích thuộc ba nơi đầu | Đếm trực tiếp từ thứ hạng, không gộp vùng |
| Có ít nhất 7 đích thuộc nhóm 80% | Cộng từ trên xuống tới khi đạt 0,8. Lấy cả dòng chạm ngưỡng |
| Có kết quả chưa xác định | Ghi cận dưới là số chắc chắn trúng, cận trên cộng số chưa rõ. Nếu cận dưới < 7 và cận trên ≥ 7 thì chưa đủ dữ liệu kết luận |

Chỉ qua mốc khi **cả hai** điều kiện đạt. Một lượt không sinh được bảng xếp hạng vẫn ở mẫu số 10 và không tính trúng. Một lượt có bảng nhưng hồ sơ bị cắt ngắn cần ghi rõ thiếu dữ liệu. Kèm trung vị kích thước nhóm, sai số km và tỷ lệ không ra kết quả. Ví dụ nhóm 80% gồm 45 nơi vẫn có thể chứa đích dù địa điểm đứng đầu cách xa hàng chục km.

## Mốc 2 — diễn biến và khẳng định sai

Đề xuất cách đếm để thống nhất trước khi chạy. Hai ngưỡng vẫn theo lộ trình. Nếu thay đổi tiêu chí mốc 2 sau khi xem kết quả mốc 1, cần tập chấm mới để đánh giá độc lập. Nếu dùng cùng 10 chuyến như lộ trình, khoá cả hai phép chấm trước khi mở đáp án.

| Chỉ số | Tử số | Mẫu số |
|---|---|---|
| Ít nhất 70% mốc giờ trúng | Mốc thật nằm trong khoảng dự đoán đúng sự kiện, rộng tối đa hai giờ | Toàn bộ mốc thật có thể xác minh đã khoá, gồm mốc máy bỏ qua |
| Tối đa 10% khẳng định đã biết bị bác bỏ | Số ý khẳng định được người đi bác bỏ | Mọi ý được ghi là đã biết, tách riêng từng ý, bỏ trùng |
| Mức xác minh | Ý đã được xác nhận đúng hoặc sai | Mọi ý đã biết |
| Điểm câu chuyện | Tổng điểm trung bình các phiếu cho từng việc | Số sự việc thật đã khoá |

Mốc giờ nêu trực tiếp trong đầu vào phải có bảng riêng với mốc giờ cần suy ra. Nếu có nhiều khoảng cho một việc, chấm khoảng chính đã chọn trước. Không có mốc nào hoặc không khẳng định điều gì thì ghi “không đo được”. Khi còn ý chưa xác minh, báo cả tỷ lệ nếu tất cả ý ấy đều sai. Đừng kết luận đạt chỉ nhờ mẫu số lớn mà chưa kiểm chứng.

`neo grade` hỗ trợ hàng cuối và dừng trước khi gọi người chấm nếu kịch bản 1 trống hoặc thiếu. Ghi lượt đó vào số vụ không ra chuyện. Phần giải thích hoặc kịch bản 2 không thay thế được kịch bản 1. Bảng thứ hai của lệnh này tách kịch bản 1 thành từng ý và đếm ý đúng, trái hoặc không kiểm được. Người chấm ở đó là AI, có thể gộp hoặc tách ý khác người đi. Vẫn cần bảng riêng cho ba hàng đầu. Mẫu ghi một dòng cho mỗi đơn vị kiểm tra như sau.

| Mã chuyến | Mã việc | Đã có trong đầu vào | Giờ thật | Khoảng máy chọn | Điều máy khẳng định | Căn cứ | Người đi xác nhận |
|---|---|---|---|---|---|---|---|
| demo-01 | den_cho | Không | 09:10 | 09:00–09:30 | Tới chợ trước 09:30 | Vé gửi xe | Đúng |
| demo-01 | ve_som | Không | Chưa rõ | Không nêu | Về vì trời mưa | Không có | Sai |

Bảng minh hoạ dùng dữ liệu hư cấu. Trường `loai` của mẫu giúp tách nơi, việc, giờ và nguyên nhân. `grade.read_truth` yêu cầu `ma`, `loai`, `noi_dung`, còn `can_cu` và `co_trong_manh_moi` để người chấm theo dõi.

## Báo cáo kết quả

Công bố số vụ ban đầu, số được chấm, nguyên nhân bỏ dở, chi phí, các mẫu số và kết quả theo từng chuyến. Để cạnh nhau bản không hỏi và bản hỏi một câu. Nếu thử lặp, tách chạy lại với kho cố định và chạy liên tiếp có bồi kho. [Thiết kế nghiên cứu](nghien-cuu.md) nêu cách so độ tin, chất lượng nguồn và lợi ích của câu hỏi.
