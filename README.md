# Neo: dựng lại một khoảng thời gian từ vài manh mối

*Reconstructs a past period (where, when, what happened, why) from a few raw clues. It reads the clues, searches the web, checks every quote, and keeps several competing scenarios with probabilities.*

**Câu hỏi:** chỉ với vài mẩu lời kể, một tấm ảnh hay một hoá đơn, có thể suy ra người đó đã ở đâu và phần lớn chuyện đã xảy ra không?

Bạn bỏ bằng chứng thô vào một thư mục. Neo tự đọc, tự tra cứu, tự đặt giả thuyết rồi xâu chuỗi thành vài kịch bản có xác suất. Neo không hỏi lại bạn: thứ gì không suy ra được thì ghi là không biết.

**Trạng thái:** bản thử cho chuyến đi trong ngày ở Việt Nam. Có ảnh, giá vé hay tên nơi thì máy tìm được nơi đến và dựng lại được phần lớn diễn biến. Chỉ có vài mẩu kể ngắn thì lúc được lúc không: bốn chuyến [thử mù](docs/cham-diem.md#thử-mù-lần-hai) mới đúng nơi đến một chuyến, và câu chuyện chỉ được 9–27%.

## Cách dùng

Cần [uv](https://docs.astral.sh/uv/), Python 3.11 trở lên và [Claude Code](https://code.claude.com/docs) đã đăng nhập.

```
uv run neo fetch                                  # tải danh sách địa điểm Việt Nam vào data/
uv run neo investigate data/vu_viec/chuyen_1      # điều tra tự động, ghi ket_qua.md và suy_nghi.md vào chính thư mục đó
```

Mỗi file `.txt` hoặc ảnh trong thư mục là một manh mối. Máy nhận từng cái theo thứ tự tên file, nên hãy đặt tên `01.txt`, `02.jpg`, `03.txt`:

```
01.txt   hôm qua tôi đi chơi cùng bạn, từ 12h đến 6h tối
02.txt   1000 m so với mực nước biển
03.txt   vé đi 2 xe hết 260k gồm 10k 1 xe
04.jpg
```

| Tuỳ chọn | Ý nghĩa |
|---|---|
| `--ngay-ke 2026-12-24` | Ngày viết lời kể, để hiểu đúng "hôm qua", "sáng nay". Mặc định là hôm nay |
| `--model claude-sonnet-5-6` | Đổi model Claude. Mặc định là `claude-opus-5-6` |
| `--nghi low` | Mức suy nghĩ của model: `low`, `medium`, `high`. Mặc định là `high` với Claude, `low` với Gemini |
| `--tran 12` | Số USD tối đa cho một lượt điều tra, tính theo giá API. Mặc định là 5 |
| `--nhom 5` | Cho 5 agent đoán riêng rồi phản biện nhau. Tốn thêm lượt gọi AI, mặc định tắt |
| `--lan 5` | Điều tra 5 lần để đo xác suất lệch bao nhiêu. Nên dùng khi cần con số chắc: vài lượt đầu của một vụ mới còn dao động |
| `--ai gemini` | Dùng Gemini thay Claude, xem [bên dưới](#dùng-gemini) |

## Máy trả về gì

- **Đã ghé những đâu:** nơi xa nhất, và khả năng đã ghé từng chỗ khác trong ngày.
- **Các kịch bản song song,** mỗi kịch bản có xác suất, 8–12 cảnh theo giờ và điểm yếu nhất. Mỗi cảnh ghi ở khu nào, ai làm gì, vì sao, trong người ra sao và khả năng khác là gì. Kịch bản hợp lý nhất chưa chắc đã đúng, nên không bỏ các kịch bản còn lại.
- **Sơ đồ nơi đến:** bãi xe, hàng ăn, các khu phải leo, số phút lên xuống, kèm thứ tự các cảnh.
- **Chỗ lời kể bỏ ngỏ:** nhóm có tách ra không, đã ăn gì chưa, đổi lái lúc đi hay lúc về; mỗi câu có vài cách trả lời kèm phần trăm.
- **Câu chuyện có hợp lý không:** giờ giấc, số người, số tiền có khớp nhau từ đầu đến cuối không, chỗ nào còn gượng.
- **Câu đáng hỏi lại nhất:** một câu hỏi mở. Khi hai nơi đến còn ngang nhau, báo cáo ghi "Chưa ngã ngũ" và câu này là để tách hai nơi đó.
- **Tại sao:** vì sao 12h mới đi, vì sao phải chờ nhau, kèm vài nguyên nhân có xác suất và chuỗi nhân quả.
- **Kiểm lại bằng chứng:** từng manh mối tin được tới đâu, cái nào có thể sai, và nếu sai thì thật ra có thể là gì.
- **Chất lượng nguồn:** từng trang web được chấm có đúng nơi, có chính thức, có mới không.
- **Cân manh mối:** manh mối nào quan trọng nhất, cái nào dễ sai, và bộ ít manh mối nhất đủ để ra đáp án.
- **Căn cứ:** mỗi ý đều có mã trỏ về lời kể, ảnh, trang web hoặc phép tính.

File `suy_nghi.md` nằm cạnh báo cáo, ghi theo đúng thứ tự: suy đoán đổi ra sao sau từng manh mối, rồi từng lượt AI được giao việc gì, đã nghĩ gì, tra gì và trả lời ra sao. Phần nghĩ là bản tóm tắt do Claude trả về, thường bằng tiếng Anh; nguyên văn thì không lấy được. Có lượt dễ quá thì AI trả lời luôn, không kèm phần nghĩ.

Tính theo giá API, vụ thử Ba Vì (10 mẩu lời kể, 8 ảnh) tốn khoảng 4 USD với Sonnet 5.6 mức `low` khi kho nguồn đã đầy, và ước tính tới 10 USD với Opus 5.6 mức `high`. Vụ nhỏ hơn thì rẻ hơn. Chạm trần thì máy vẫn ra báo cáo, ghi ngay đầu trang phần nào còn thiếu; chạy lại lệnh cũ để làm nốt. Mỗi lượt lưu một hồ sơ, nên `neo replay` chạy lại ra đúng từng chữ mà không tốn lượt gọi nào.

| Mã | Nghĩa |
|---|---|
| K, A | Lời kể, ảnh do bạn đưa vào |
| T | Tra được trên web. Mã nguồn đã mở lại trang và thấy đúng câu trích |
| M | Máy tính ra, chỉ đúng nếu kịch bản đó đúng |
| G | Máy suy đoán ở chỗ lời kể không nói |

Có bản đồ du lịch của nơi đó thì đặt ảnh vào `data/ban_do/<mã nơi>/` (ví dụ `data/ban_do/ba-vi-dinh/`), máy sẽ đọc thêm. Không có cũng chạy được, vì sơ đồ chính lấy từ OpenStreetMap.

## Các lệnh khác

```
uv run neo investigate data/vu_viec/chuyen_1 --chan blog-goc.vn   # thử bằng chuyện đã có trên mạng thì cấm mở trang gốc
uv run neo answer data/vu_viec/chuyen_1 "9h ghé chợ, 10h..."    # trả lời câu máy hỏi lại, rồi chạy investigate lần nữa
uv run neo replay data/vu_viec/chuyen_1                         # chạy lại từ hồ sơ đã lưu, xem có ra đúng kết quả cũ không
uv run neo grade data/vu_viec/chuyen_1                          # chấm câu chuyện với lời kể thật ghi trong dap_an.toml
uv run neo solve examples/hom_qua.toml                          # tính một vụ đã viết sẵn thành file, không gọi AI
uv run neo stress examples/hom_qua.toml --dap-an ba-vi-dinh     # cài thông tin sai xem máy có bị lừa không
uv run neo score                                                # chấm điểm trên chuyến đi giả lập
uv run pytest
```

## Dùng Gemini

Chép `.env.example` thành `.env`, điền khoá, rồi thêm `--ai gemini`. Có thể gọi thẳng Google hoặc qua một router kiểu OpenAI, và điền nhiều khoá: mỗi agent dùng một khoá, khoá nào lỗi thì tự chuyển. Khoá trong `NEO_GEMINI_KEYS` và `API_KHAC` được gộp lại, khoá trùng tự bỏ. Google tính hạn mức theo dự án, và điều khoản API không cho lách hạn mức này.

Gói Gemini miễn phí không có Google Search, nên việc tra web mặc định vẫn do Claude làm. Google cũng [dùng nội dung gửi qua gói miễn phí để cải thiện sản phẩm](https://aistudio.google.com/docs/pricing), nên đừng dùng gói này với ảnh hay chuyện riêng tư.

## Riêng tư

- **Lời kể và ảnh được gửi tới nhà cung cấp AI:** Anthropic khi dùng Claude, Google và router của bạn khi dùng Gemini.
- **Lượt tra web không kèm ảnh.** Câu lệnh cấm AI đưa thông tin về người vào ô tìm kiếm, nhưng đây là lời dặn chứ không phải chốt chặn bằng mã.
- **Neo gửi toạ độ và ngày** tới dịch vụ bản đồ và thời tiết để tính đường đi, thời tiết và vẽ sơ đồ nơi đến.
- **`neo solve` không gọi AI,** nên lời kể ở lại trên máy.
- Thư mục `data/` và file `.env` không đưa lên git.

## Tài liệu

- [Thiết kế hệ thống](docs/thiet-ke.md): vòng điều tra, cách tính và vai trò của AI
- [Cách chấm điểm](docs/cham-diem.md): kết quả hiện có và giới hạn của từng phép thử
- [Các lỗi suy luận đã thấy](docs/loi-suy-luan.md): máy hay nghĩ sai ở đâu, đã sửa gì và có đỡ không
- [Lộ trình](docs/lo-trinh.md): việc đã xong, việc tiếp theo và rủi ro
- [Nguồn dữ liệu và dự án liên quan](docs/du-lieu.md)
- [Bộ thử Toàn thư](docs/toan-thu.md): dùng sử liệu 1226–1293 làm bài thử có đáp án

## Giấy phép

Mã nguồn dùng giấy phép [MIT](LICENSE). Dữ liệu tải về theo giấy phép của từng nguồn; sơ đồ dùng dữ liệu © những người đóng góp OpenStreetMap (ODbL). Repo không chứa văn bản *Toàn thư* hay dữ liệu VHE.
