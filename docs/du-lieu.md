# Nguồn dữ liệu

Repo không chứa văn bản *Toàn thư* hay dữ liệu VHE. Văn bản *Toàn thư* được tải bằng `uv run neo-fetch`, luôn dùng cùng một phiên bản để kết quả chạy lại được.

| Nguồn | Dùng để | Tình trạng |
|---|---|---|
| [Toàn thư, Bản kỷ quyển 5](https://zh.wikisource.org/wiki/大越史記全書/本紀卷之五), Wikisource, [phiên bản 2060893](https://zh.wikisource.org/w/index.php?oldid=2060893) | Nguồn chính | Đang dùng. Nguyên tác thuộc phạm vi công cộng |
| [VHE](https://github.com/hoangthuytruc/vhe-dataset) ([bài báo](https://aclanthology.org/2024.paclic-1.59/)) | Sự kiện đã gán nhãn từ bản dịch tiếng Việt | Chưa ghép. Giấy phép Apache 2.0 |
| [Nguyên sử quyển 209, phần An Nam](https://zh.wikisource.org/w/index.php?oldid=14171986), Wikisource, phiên bản 14171986 | Đối chiếu | Đã tìm thấy toàn văn, chưa tải. Wikisource ghi mức soát lỗi 50% |

Bản dịch tiếng Việt hiện đại có thể còn bản quyền, nên dự án làm trên bản chữ Hán và không đăng lại toàn văn bản dịch.

## Lỗi đã tìm thấy

### Tiêu đề sai can chi

Trong 68 tiêu đề của quyển 5, năm tiêu đề có can chi không khớp với niên hiệu và thứ tự năm:

| Năm | Dòng | Tiêu đề ghi | Can chi đúng |
|---|---|---|---|
| 1255 | 290 | 丁卯五年, Đinh Mão | 乙卯, Ất Mão |
| 1265 | 404 | 乙酉八年, Ất Dậu | 乙丑, Ất Sửu |
| 1268 | 436 | 壬辰十一年, Nhâm Thìn | 戊辰, Mậu Thìn |
| 1288 | 698 | 壬子四年, Nhâm Tý | 戊子, Mậu Tý |
| 1292 | 758 | 壬寅八年, Nhâm Dần | 壬辰, Nhâm Thìn |

Mỗi chỗ chỉ sai một chữ. Chưa đối chiếu với bản khắc in, nên chưa biết lỗi có từ sách gốc hay do người gõ lại.

### Chú thích niên hiệu nhà Tống

Phần lớn tiêu đề kèm chú thích niên hiệu Tống hoặc Nguyên. Đây là manh mối thứ tư, script chưa dùng tới. Kiểm tra một lần bằng tay cho thấy hai chỗ lệch:

| Năm | Chú thích ghi | Đúng ra là |
|---|---|---|
| 1236 | 端平元年, Đoan Bình năm đầu (1234) | 端平三年, năm thứ 3 |
| 1252 | 淳祐十三年, Thuần Hựu năm thứ 13 (1253) | 淳祐十二年, năm thứ 12 |

### VHE

Câu `dvsktt-s4136` ghi "Bính Tuất, Kiến Trung năm thứ 2 [ 1266]". Bính Tuất và Kiến Trung năm thứ 2 đều là 1226.

## VHE trong giai đoạn này

Các câu `dvsktt-s4126` đến `dvsktt-s5459` có 284 sự kiện nhưng chỉ 8 nhãn trước–sau (`BEFORE`), nên phải tự gán thêm quan hệ. VHE làm trên bản dịch tiếng Việt, còn dự án làm trên bản chữ Hán, vì vậy hai bên phải ghép bằng tay hoặc theo năm và tên nhân vật.

## Tài liệu tham khảo

- [Dechter, Meiri, Pearl: Temporal constraint networks, 1991](https://ftp.cs.ucla.edu/pub/stat_ser/r113-L-reprint.pdf)
- [Buck, Juarez: Bayesian radiocarbon modelling for beginners, 2024](https://eprints.whiterose.ac.uk/id/eprint/212885/)
- [Guérin và cộng sự, Geochronology, 2026](https://gchron.copernicus.org/articles/8/191/2026/)
- [Kaše và cộng sự: Modeling Temporal Uncertainty in Historical Datasets](https://ceur-ws.org/Vol-3558/paper5123.pdf)
- [ChronoSense, 2025](https://ar5iv.labs.arxiv.org/html/2501.03040)
- [Trích sự kiện lịch sử bằng LLM từ Thucydides](https://arxiv.org/html/2506.07042v3)
