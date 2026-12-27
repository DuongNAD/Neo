# Dữ liệu

Không file nào ở đây được đưa lên git, trừ chính file này:

| File | Lệnh | Nội dung |
|---|---|---|
| `vu_viec/<tên>/` | Bạn tự tạo | Bằng chứng thô của từng vụ, và `ket_qua.md` do máy ghi |
| `vu_viec/<tên>/dap_an.toml` | Chép từ đáp án đã khoá sau khi máy đoán, xem [mẫu](../examples/dap_an_mau.toml) | Lời kể thật, chỉ để `neo grade` chấm. Bước điều tra không đọc file này |
| `vu_viec/danh_sach.md` | Ghi tay | Chuyến nào đã dùng để sửa máy, chuyến nào còn để chấm |
| `vu_viec/<tên>/so_do_*.svg` | `uv run neo investigate` | Sơ đồ nơi đến kèm thứ tự các cảnh |
| `vu_viec/<tên>/ho_so/` | `uv run neo investigate` | Câu trả lời của AI, chữ trên các trang đã mở, thời tiết, đường đi và thiết lập để `neo replay` đối chiếu khi còn đủ dữ liệu và mã tương thích |
| `vu_viec/<tên>/ho_so_lap/`, `do_lech.md` | `uv run neo investigate --lan 5` | Hồ sơ của từng lượt lặp và bảng đo độ lệch |
| `nguon/kho.json` | `uv run neo investigate` | Nguồn đã tra về giá vé, dấu hiệu, sơ đồ bên trong và lịch trình |
| `nguon/kho-chan-*.json` | `uv run neo investigate --chan ten-mien.vn` | Kho riêng theo tập miền bị chặn, vẫn dùng lại giữa các vụ có cùng cấu hình |
| `vu_viec/<tên>/ho_so/thiet_lap.json` | `uv run neo investigate` | Thiết lập, miền chặn, bốn hạng đầu và toàn bộ bảng có toạ độ, xem [cách chấm](../docs/thu-mu.md) |
| `ai/*.json` | `uv run neo investigate` | Câu trả lời của AI, để chạy lại không tốn thêm lượt |
| `places_vn.txt` | `uv run neo fetch` | Địa điểm Việt Nam của GeoNames |
| `maps/*.json` | `uv run neo investigate` | Bản đồ mở quanh nơi đến, đã rút gọn |
| `ban_do/<mã nơi>/` | Bạn tự đặt vào, không bắt buộc | Ảnh bản đồ du lịch của nơi đó |
| `roads/*.json` | `uv run neo solve`, `neo score` | Quãng đường và giờ lái xe từ mỗi điểm xuất phát |
| `weather/*.json` | `uv run neo solve`, `neo score` | Thời tiết từng giờ, mỗi ngày một file |
| `quyen5.wikitext`, `quyen5.json` | `uv run neo chronicle fetch` | Văn bản *Toàn thư*, kèm phiên bản và mã SHA-256 |
| `years.csv` | `uv run neo chronicle years` | Bảng năm, trạng thái và lý do cần duyệt |
| `timeline.db` | `uv run neo chronicle db` | Kho bằng chứng, đang trống |

Xem [quy trình thử mù](../docs/thu-mu.md) để tách bộ đệm, lời kể và đáp án. `neo grade` gửi nội dung chấm cùng đáp án cho Claude.

`vu_viec/`, `ai/` chứa chuyện riêng, còn tên file trong `roads/` là toạ độ điểm xuất phát và có thể lộ nơi ở. Đừng gửi các thư mục này cho người khác.
