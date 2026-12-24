# Dữ liệu

Các file ở đây sinh ra bằng lệnh nên không đưa lên git:

| File | Lệnh | Nội dung |
|---|---|---|
| `quyen5.wikitext`, `quyen5.json` | `uv run neo-fetch` | Văn bản gốc, kèm phiên bản, ngày tải và mã SHA-256 |
| `years.csv` | `uv run neo-years` | Bảng năm, trạng thái và lý do cần duyệt |
| `timeline.db` | `uv run neo-db` | Các bảng `sources`, `events`, `evidence` (đang trống) |
