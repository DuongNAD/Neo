# Neo: suy luận dòng thời gian từ bằng chứng

*Infers when historical events happened from textual evidence, with uncertainty and the source sentence behind every answer. First target: the Vietnamese chronicle Đại Việt sử ký toàn thư, 1226–1293.*

**Câu hỏi:** từ các mẩu bằng chứng rời rạc trong sử liệu (năm ghi, can chi, niên hiệu, "ba năm sau", "cùng năm"), có thể suy ra năm của từng sự kiện, kèm độ chắc chắn và chỉ ra mốc nào ghi sai không?

**Trạng thái:** mới có phần đọc tiêu đề năm. Bộ suy luận xác suất chưa được viết.

## Phạm vi bản đầu

- *Đại Việt sử ký toàn thư*, Bản kỷ quyển 5, bản chữ Hán: đời Trần Thái Tông, Thánh Tông, Nhân Tông.
- Độ mịn là năm âm lịch, chưa tính tháng và ngày.
- Chỉ xếp năm cho sự kiện mà nguồn có ghi, không tạo ra sự kiện mới.
- LLM chỉ trích bằng chứng. Việc tính năm do luật và mô hình xác suất làm, để kiểm tra lại được.
- Khi bằng chứng mâu thuẫn, hệ thống báo để người đọc duyệt, không tự sửa.

## Chạy thử

Cần [uv](https://docs.astral.sh/uv/) và Python 3.11 trở lên.

```
uv run neo-fetch    # tải quyển 5 từ Wikisource vào data/
uv run neo-years    # xuất data/years.csv và in các chỗ cần duyệt
uv run neo-db       # tạo kho bằng chứng SQLite trống
uv run pytest
uv run python examples/moc_sai_1266.py
```

## Kết quả hiện có

Trên [phiên bản 2060893 của Wikisource](https://zh.wikisource.org/w/index.php?oldid=2060893), script đọc được 68 tiêu đề, đủ các năm 1226–1293. Năm tiêu đề có can chi không khớp với niên hiệu và thứ tự năm:

| Năm | Bản Wikisource ghi | Can chi đúng của năm đó |
|---|---|---|
| 1255 | 丁卯 Đinh Mão | 乙卯 Ất Mão |
| 1265 | 乙酉 Ất Dậu | 乙丑 Ất Sửu |
| 1268 | 壬辰 Nhâm Thìn | 戊辰 Mậu Thìn |
| 1288 | 壬子 Nhâm Tý | 戊子 Mậu Tý |
| 1292 | 壬寅 Nhâm Dần | 壬辰 Nhâm Thìn |

Chưa đối chiếu với bản khắc in, nên chưa biết lỗi có từ sách gốc hay do người gõ lại.

## Tài liệu

- [Thiết kế hệ thống](docs/thiet-ke.md): các loại bằng chứng, ba tầng suy luận, kho dữ liệu
- [Cách chấm điểm](docs/cham-diem.md): ba bài thử, cách so sánh, điều kiện đi tiếp
- [Lộ trình](docs/lo-trinh.md): năm giai đoạn, việc đã xong và rủi ro
- [Nguồn dữ liệu](docs/du-lieu.md): nguồn, giấy phép và các lỗi đã tìm thấy

## Giấy phép

Mã nguồn dùng giấy phép [MIT](LICENSE). Repo không chứa văn bản *Toàn thư* hay dữ liệu VHE.
