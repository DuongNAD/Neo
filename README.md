# Neo · Dựng lại một khoảng thời gian từ bằng chứng

Neo giúp trả lời **ai hoặc vật gì đã ở đâu, chuyện gì xảy ra, lúc nào và còn diễn biến nào khác phù hợp với bằng chứng**. Mục tiêu là dựng lại cả khoảng thời gian trong giới hạn của tư liệu. Mỗi mốc có thể được ghi nhận trực tiếp, suy từ các mốc khác hoặc chỉ đúng nếu chấp nhận một giả thuyết. Những đoạn chưa có căn cứ được để mở.

## Đối chiếu việc rời quảng trường Thiên An Môn năm 1989

[Kế hoạch nghiên cứu 12 tuần](docs/ke-hoach-nghien-cuu-neo.md) · [Phục dựng đêm 3 rạng sáng 4/6 và sổ nguồn](docs/thien-an-mon-1989.md) · [Phiếu 12 mốc](examples/thien-an-mon-1989.json).

Thử phân biệt thời điểm cả đoàn bắt đầu đi, lúc nhiều người ra khỏi quảng trường và chặng di chuyển của một nhân chứng. Thay đổi biên sai số để thấy khi nào hai lời kể có thể cùng đúng về thời gian.

```bash
uv run neo timeline examples/thien-an-mon-1989.json --thu-bo-nhom --thu-dong-ho
uv run python examples/thu_thien_an_mon.py
```

## Đêm Titanic chìm năm 1912

[Kết quả và nguồn](docs/titanic-1912.md) · [Phiếu 10 mốc](examples/titanic-1912.json). Giờ trên tàu và giờ New York trong nhật ký điện báo lệch nhau bao nhiêu? Neo so các con số trong hai báo cáo điều tra với từng lời khai và với vị trí Mặt Trời.

```bash
uv run python examples/thu_titanic.py
```

## Nguồn lệch đồng hồ, nguồn chép nhau

[Bản nháp bài báo](docs/ban-nhap-bai-bao.md) và [đề cương](docs/de-cuong-bai-bao.md) đo ba loại lỗi trên bốn ca sử. Khi rút *An Nam chí lược* khỏi ca 1288, 24 trong 29 mốc còn lại đổi khoảng nếu dựng lại lịch từ đầu. Trên ba ca thật, chỉ 93 trong 602 lượt cài lệch một nguồn gây ra mâu thuẫn. Cần ít nhất ba nhóm nguồn nối nhau mới biết đồng hồ của ai sai.

```bash
uv run python examples/thu_nguon_va_dong_ho.py
```

## Thử phục dựng cả một đoạn sử

Mở [ba-nguon-1288.html](examples/ba-nguon-1288.html), chọn **Che Toàn thư và tổng thuật** rồi bấm từng ngày. So 16 vấn đề trong chiến dịch Bạch Đằng giữa sử Việt, ghi chép Trung Quốc và nghiên cứu quốc tế. Dòng thời gian 30 ngày cho thấy phần có thể dựng từ tư liệu còn lại, những giả thuyết nối các địa điểm và những ngày còn thiếu.

Xem [phép thử và nguồn](docs/doi-su-1288.md). Để sửa giả thuyết, chọn **Bạch Đằng 1288** trong [sổ khảo cứu](examples/so-khao-cuu.html). Ngày 9/4 trên bảng theo lịch Julius tương ứng 16/4 trên phiếu theo lịch Gregorius kéo ngược.

```bash
uv run python examples/doi_su_1288.py
uv run neo timeline examples/bach-dang-1288.json --tam-bo-nguon T1
```

## Kiểm tra hai bản phản biện

Đọc [những điểm đã xác minh và giới hạn](docs/phan-bien-1288.md). Gửi riêng [đề vòng hai gồm 13 nhận định](examples/phan-bien-1288/Neo-1288-AI-v2.md) cho từng AI. Giữ nguyên bộ sáu câu cũ khi đối chiếu với các phiếu vòng đầu.

```sh
uv run neo audit examples/diem-phan-bien-1288.json
uv run neo timeline examples/phan-bien-1288/ho-so-v2.json --thu-bo-nhom --moc B0
uv run python examples/doi_su_1288.py --kiem-nguon
uv run neo chronicle wood examples/dong-ma-ngua.json --nam 1288
```

## Chấm mức tin cậy và khả thi trên thang 100

Mỗi nhận định có hai điểm riêng. [Thang chấm và quy tắc](docs/thang-diem-100.md) · [Đề gửi AI](docs/de-bai-ai-neo.md) · [Phiếu trống](examples/phieu-trong-1288.json) · [Ví dụ sáu nhận định](docs/ket-qua-cham-1288.md).

```sh
uv run neo assess examples/bach-dang-1288.json examples/nhan-dinh-1288.json examples/cham-mau-1288.json
```

Gửi [bộ đề một tệp, không kèm mã nguồn](examples/Neo-100-AI.md) cho từng AI ở lượt riêng. Tạo lại tệp bằng `uv run python examples/goi_cham_ai.py` nếu đổi đề.

Thay tệp chấm mẫu bằng một hoặc nhiều phiếu chấm độc lập. Dùng `--json` để lấy lý do và trung vị từng trục. Với hồ sơ mới, dùng `--tao-mau phieu-moi.json` thay danh sách phiếu.

## Dựng lại một buổi chiều từ những lời ghi khác nhau

Mở [so-khao-cuu.html](examples/so-khao-cuu.html) bằng trình duyệt và chọn **Điện Biên Phủ 1954**. [Hồ sơ ngày 7/5](examples/dien-bien-phu.json) tách giờ bắt tướng De Castries khỏi giờ báo cáo. Bảng **Mốc cần dựng** cho thấy cận suy được từ báo cáo, các giờ do từng nguồn ghi và mâu thuẫn khi ép hai mốc cùng đúng.

Trong ba cách đọc nhất quán đã thử, kết quả cho M0 là **16:20 hoặc 16:30–17:30**. Khoảng giữa hai kết quả được giữ trống. Đây là kết quả có điều kiện. [Đọc nguồn và thử rút từng căn cứ](docs/dien-bien-phu.md) trước khi diễn giải.

```bash
uv run neo timeline examples/dien-bien-phu.json
uv run neo timeline examples/kien-k7.json --moc M5
```

## Tự đề xuất diễn biến còn thiếu

Mở [so-khao-cuu.html](examples/so-khao-cuu.html) và chọn **Dựng đoạn còn thiếu**. Trong [hồ sơ H03 mô phỏng](examples/nhap-kho.json), chỉ biết lúc tiếp nhận và nhập kho hiện vật. Neo dùng hai lượt trước để đề xuất hai trình tự khác nhau. Nhấn **Mốc gốc** để xem phần thực sự có trong nhật ký, chọn **Theo H01** hoặc **Theo H02** rồi mở **Xem căn cứ** để kiểm tra từng gợi ý.

Bạn cũng có thể mở **Đề tài → Nhập một hoặc nhiều nhật ký từ máy**. Mỗi dòng có dạng `2026-09-12 10:00 | H03 | Tiếp nhận`. [Hướng dẫn và kết quả thử che mốc](docs/dung-doan-thieu.md) giải thích khi nào nên để trống và vì sao ngày ước tính có thể sai.

```bash
uv run neo timeline --nhat-ky examples/nhat-ky-H01.txt examples/nhat-ky-H02.txt examples/nhat-ky-H03.txt --luot H03
```

## Thử dựng một giờ

Mở [so-khao-cuu.html](examples/so-khao-cuu.html) và chọn **Thử hai hành trình**. Mẫu mô phỏng một kiện hàng rời kho A, tới kho B và có thể đi qua trạm C. Chọn **Bằng chứng đã kiểm tra**, **Qua trạm C** rồi **Đi thẳng**. Quan sát giờ đến kho thay đổi và xem mã căn cứ ngay dưới mỗi mốc.

| Căn cứ đang dùng | Ra khỏi A | Tới B |
|---|---|---|
| Các ghi nhận đã đối chiếu trong mẫu | 08:05–08:15 | 08:40–08:55 |
| Nếu đi qua C theo thời gian giả định | 08:05–08:10 | 08:50–08:55 |
| Nếu đi thẳng theo thời gian giả định | 08:10–08:15 | 08:40–08:45 |

Giờ ra khỏi A có thể trùng nhau. Giờ tới B giúp phân biệt hai phương án. [Cách dựng và kiểm thử](docs/dong-thoi-gian.md) giải thích vì sao đoạn phim ở C chưa đủ để nhận diện kiện hàng.

## Kiểm tra một điểm ghé và nhập tệp gốc

Chọn **Có kịp ghé không?** rồi đổi tốc độ từ 30 sang 45 km/h. Xem khoảng có thể có mặt tại từng điểm, căn cứ loại một giả thuyết và dữ liệu còn thiếu. [Hướng dẫn](docs/di-chuyen.md) có cách nhập ảnh hoặc video, quy đổi múi giờ, lưu phiếu và kiểm lại với tệp gốc. Hai lệnh đầu chạy được ngay với dữ liệu mô phỏng. Lệnh cuối cần thay tên ảnh bằng tệp của bạn.

```bash
uv run neo timeline examples/di-chuyen.json --doi-chieu SoTram examples/so-tram.txt
uv run neo timeline examples/di-chuyen.json --toc-do 45
uv run neo timeline --media anh-a.jpg anh-b.jpg --xuat-phieu phieu-anh.json
```

## Dùng hồ sơ riêng

Mở [so-khao-cuu.html](examples/so-khao-cuu.html) bằng trình duyệt. **Mọi câu đều được phép để trống.** Phiếu chạy ngoại tuyến, không cần cài Python hay đăng nhập. Nhấn **Lưu JSON** để giữ dữ liệu trên máy. Dùng **Mở phiếu** để làm tiếp.

- **Đề tài** chọn độ chi tiết theo năm, ngày hoặc phút, khoảng cần dựng và mốc muốn so giữa các phương án.
- **Tư liệu** giữ riêng từng mốc, nguyên văn, nguồn, vị trí, bối cảnh và cách định niên đại.
- **Liên kết** ghi quan hệ thời gian, sao chép, địa tầng, ủng hộ hoặc phản bác.
- **Dòng thời gian** tách khung bằng chứng đã kiểm tra, các phương án, mốc mâu thuẫn và đoạn trống. Có thể kiểm tra nguyên văn theo dòng trong tệp bạn chọn.

Xem [bộ câu hỏi](docs/khao-cuu.md), [hành trình K7](examples/kien-k7.json), [Nhật Hiệu trong Toàn thư](examples/nhat-hieu.json) và [lớp đất giả lập](examples/lop-dat.json). Neo dựa vào cách kiểm tra do người nhập ghi. Máy chưa tự xác thực nguồn, hiện vật hoặc danh tính.

```bash
uv run neo timeline examples/kien-k7.json
uv run neo chronicle check examples/lop-dat.json
uv run neo chronicle check examples/nhat-hieu.json
uv run neo chronicle fetch
uv run neo chronicle check examples/nhat-hieu.json --source TT5 --text data/quyen5.wikitext
uv run python examples/kiem_nien_dai.py
```

`chronicle fetch` tải bản văn quyển 5 đã chọn từ Wikisource. Nếu đã có bản văn đúng phiên bản, có thể bỏ qua lệnh này. Các lệnh kiểm tra sử dụng tệp tại máy.

## Nhánh thử nghiệm với chuyến đi

Chỉ với vài mẩu lời kể, một tấm ảnh hay một hoá đơn, có thể suy ra người đó đã ở đâu và phần lớn chuyện đã xảy ra không?

Bạn bỏ bằng chứng thô vào một thư mục. Neo tự đọc, tra cứu, đặt giả thuyết rồi xâu chuỗi thành vài kịch bản. Neo không ngắt lượt điều tra để hỏi thêm. Cuối báo cáo có thể có một câu hỏi để bạn bổ sung manh mối nếu muốn.

**Trạng thái thử nghiệm.** Neo đang được kiểm tra trên chuyến đi trong ngày ở Việt Nam. Trên sáu cặp báo cáo blog đã có, điểm kể chuyện trung bình là 17,25% cho Neo và 21,13% cho hỏi thẳng AI. Các lượt này dùng nhiều phiên bản mã, có lượt chạy lại và đã dùng để chỉnh máy. Chưa đủ dữ liệu để kết luận trên chuyến đi thật độc lập.

Trong [thử nghiệm hỏi thêm một câu](docs/hoi-mot-cau.md) trên 800 chuyến giả lập giữ riêng, tỷ lệ chọn đúng hạng nhất kỳ vọng tăng từ 12,38% lên 14,47%. Khi gỡ đích thật khỏi danh sách, số lần dự đoán sai vẫn đạt ít nhất 80% tăng từ 6 lên 11. Cần kiểm thêm bằng chứng khi câu trả lời làm một địa điểm mới vượt ngưỡng.

Hai đợt tiếp theo dùng 800 chuyến giả lập mới mỗi đợt. [Mở rộng danh sách](docs/mo-rong.md) lấy lại 5 đích bị lọc, nhưng không tăng tỷ lệ đúng hạng nhất. [Hỏi hướng](docs/hoi-huong.md) nâng tỷ lệ đúng trong ba hạng đầu từ 28,05% lên 32,34% so với `--hoi` khi sai số nhớ hướng ở mức giả định. Hiệu quả giảm mạnh khi nhớ lệch. Cả hai tính năng đều cần người dùng chủ động bật.

Xem [kiểm tra khi thiếu đích và lời kể sai](docs/kiem-dinh-2026-12-26.md), [đợt đầu](docs/kiem-dinh.md), [giải đáp câu hỏi nghiên cứu](docs/nghien-cuu.md) và [quy trình thử mù](docs/thu-mu.md).

## Cách dùng cho chuyến đi

Cần [uv](https://docs.astral.sh/uv/) và Python 3.11 trở lên. Để điều tra theo mặc định hoặc chấm câu chuyện, cần thêm [Claude Code](https://code.claude.com/docs) đã đăng nhập. Có thể thử `neo solve` và chạy kiểm thử mà không dùng AI.

```
uv run neo fetch                                  # tải danh sách địa điểm Việt Nam vào data/
uv run neo investigate data/vu_viec/chuyen_1      # điều tra tự động, ghi ket_qua.md và suy_nghi.md vào chính thư mục đó
```

Mỗi file `.txt` hoặc ảnh trong thư mục là một manh mối. Máy đọc theo thứ tự tên file và có thể xem chung nhiều ảnh liền nhau. Hãy đặt tên `01.txt`, `02.jpg`, `03.txt` theo thứ tự mong muốn.

```
01.txt   hôm qua tôi đi chơi cùng bạn, từ 12h đến 6h tối
02.txt   1000 m so với mực nước biển
03.txt   vé đi 2 xe hết 260k gồm 10k 1 xe
04.jpg
```

Để dựng được chuyến đi, máy cần xác định được ngày, lúc xuất phát và lúc về đến nhà hoặc lúc bắt đầu quay về. `--ngay-ke` giúp hiểu mốc tương đối như “hôm qua”.

| Tuỳ chọn | Ý nghĩa |
|---|---|
| `--ngay-ke 2026-12-24` | Ngày viết lời kể, để hiểu đúng "hôm qua", "sáng nay". Mặc định là hôm nay |
| `--model claude-sonnet-5-6` | Đổi model Claude. Mặc định là `claude-opus-5-6` |
| `--nghi low` | Mức suy nghĩ của model: `low`, `medium`, `high`. Mặc định là `high` với Claude, `low` với Gemini |
| `--tran 12` | Ngân sách ước tính theo giá API cho mỗi lượt điều tra, mặc định 5 USD. Chi phí thực có thể vượt mức này |
| `--nhom 5` | Cho 5 agent đoán riêng rồi phản biện nhau. Tốn thêm lượt gọi AI, mặc định tắt |
| `--lan 5` | Điều tra 5 lần với kho nguồn được bổ sung dần. Đo dao động, mỗi lần có ngân sách riêng |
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

Tính theo giá API, vụ thử Ba Vì (10 mẩu lời kể, 8 ảnh) tốn khoảng 4 USD với Sonnet 5.6 mức `low` khi kho nguồn đã đầy, và ước tính tới 10 USD với Opus 5.6 mức `high`. Một số lỗi cho phép xuất báo cáo thiếu phần, lỗi ở bước đọc đầu vào có thể dừng cả lượt. Chạy lại có thể phát sinh thêm chi phí. `neo replay` dùng hồ sơ tại máy, cần đúng manh mối, dữ liệu và phiên bản mã tương thích. Khi so báo cáo, máy bỏ qua dòng chi phí.

| Mã | Nghĩa |
|---|---|
| K, A | Lời kể, ảnh do bạn đưa vào |
| T | Nguồn ngoài như trích dẫn web hoặc bản đồ. Kiểm tra riêng xem nguồn có chứng minh được việc đã xảy ra không |
| M | Máy tính ra, chỉ đúng nếu kịch bản đó đúng |
| G | Máy suy đoán ở chỗ lời kể không nói |

Có bản đồ du lịch của nơi đó thì đặt ảnh vào `data/ban_do/<mã nơi>/` (ví dụ `data/ban_do/ba-vi-dinh/`), máy sẽ đọc thêm. Không có cũng chạy được, vì sơ đồ chính lấy từ OpenStreetMap.

## Thử hỏi một câu về nơi đến

Sau khi tải danh sách bằng `uv run neo fetch`, chọn một cách hỏi với [ví dụ từ Hà Nội](examples/hoi_lai.toml).

```bash
uv run neo solve examples/hoi_lai.toml --hoi
uv run neo solve examples/hoi_lai.toml --hoi-bit
uv run neo solve examples/hoi_lai.toml --hoi-huong
```

| Tuỳ chọn | Khi nào dùng |
|---|---|
| `--hoi` | Muốn cải thiện hạng nhất. Máy chỉ hỏi nếu dự kiến có lợi. |
| `--hoi-bit` | Muốn câu hỏi giúp phân chia các khả năng còn lại theo điểm hiện có. |
| `--hoi-huong` | Nhớ vị trí tương đối trên bản đồ so với một điểm xuất phát rõ ràng. Bỏ qua nếu ở gần, chỉ nhớ hướng chạy xe hoặc không chắc. |

Neo hỏi trước khi in tên địa điểm. Chọn một số hoặc nhấn Enter để bỏ qua. Máy hiện ba nơi dẫn đầu, giữ nguyên tệp và không lưu câu trả lời. Hai chế độ đầu giả định 10% số câu trả lời nhầm nhóm. Chế độ hướng giả định 90% nhớ trong ±45°, 10% chọn ngẫu nhiên. Đây đều là giả định để thử. Điểm cao vẫn có thể sai nếu nơi thật nằm ngoài bảng.

Thêm `--mo-rong` để xem những địa điểm đã bị lọc ở bước 99,5% có làm đổi kết quả hay không. Dùng riêng để so trước khi hỏi, hoặc kết hợp với một cách hỏi để so sau khi trả lời.

```bash
uv run neo solve examples/hoi_lai.toml --mo-rong
uv run neo solve examples/hoi_lai.toml --hoi-huong --mo-rong
```

Lượt giải ban đầu có thể tải đường đi và thời tiết. Lượt so thêm chỉ dùng dữ liệu có trên máy. Nếu bỏ qua câu hỏi thì không chạy lượt thêm. Chạy `neo solve` không kèm tuỳ chọn để xem báo cáo đầy đủ. Với bằng chứng thô và câu trả lời tự do, dùng `neo investigate` và `neo answer` như trước.

## Các lệnh khác

```
uv run neo investigate data/vu_viec/chuyen_1 --chan blog-goc.vn   # thử bằng chuyện đã có trên mạng: giấu trang gốc, dùng kho nguồn riêng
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

Mặc định Claude phụ trách tra web kể cả khi chọn Gemini. Khi gọi Google trực tiếp, có thể đặt `NEO_TIM_MANG=gemini` nếu [gói và model hỗ trợ](https://aistudio.google.com/docs/pricing). Chế độ tra trực tiếp này chưa hỗ trợ `--chan` nên Neo dừng trước khi điều tra nếu bật cả hai. [Điều khoản Google](https://aistudio.google.com/docs/terms#data-use-unpaid) yêu cầu không gửi dữ liệu cá nhân, bí mật hoặc nhạy cảm qua dịch vụ không trả phí.

## Riêng tư

- **Phiếu khảo cứu và `neo chronicle check`** chạy tại máy. Tệp JSON và bản in có thể chứa tư liệu riêng, nên kiểm tra nội dung trước khi chia sẻ. `neo chronicle fetch` là lệnh tải bản văn công khai riêng.
- **Khi điều tra**, lời kể và ảnh có thể được gửi tới Anthropic, Google hoặc router tuỳ cấu hình. Chỉ dùng dữ liệu của chính bạn hoặc được phép chia sẻ.
- **Lượt tra web không kèm ảnh.** Câu lệnh cấm AI đưa thông tin về người vào ô tìm kiếm, nhưng đây là lời dặn chứ không phải chốt chặn bằng mã.
- **Neo gửi toạ độ và ngày** tới dịch vụ bản đồ và thời tiết để tính đường đi, thời tiết và vẽ sơ đồ nơi đến.
- **`neo grade` gửi cả đáp án và phần chuyện trong báo cáo cho Claude.** Chỉ thực hiện khi có quyền chia sẻ những nội dung đó.
- **`neo solve` không gọi AI.** Lời kể ở lại máy, nhưng khi thiếu dữ liệu, chương trình có thể tra đường đi và thời tiết qua mạng.
- Thư mục `data/` và file `.env` không đưa lên git.

## Tài liệu

- [Thiết kế hệ thống](docs/thiet-ke.md): vòng điều tra, cách tính và vai trò của AI
- [Cách chấm điểm](docs/cham-diem.md): kết quả hiện có và giới hạn của từng phép thử
- [Các lỗi suy luận đã thấy](docs/loi-suy-luan.md): máy hay nghĩ sai ở đâu, đã sửa gì và có đỡ không
- [Lộ trình](docs/lo-trinh.md): việc đã xong, việc tiếp theo và rủi ro
- [Nguồn dữ liệu và dự án liên quan](docs/du-lieu.md)
- [Bộ thử Toàn thư](docs/toan-thu.md) dùng niên đại 1226–1293 làm chuẩn đối chiếu nội bộ

## Giấy phép

Mã nguồn dùng giấy phép [MIT](LICENSE). Dữ liệu tải về theo giấy phép của từng nguồn. Sơ đồ dùng dữ liệu © những người đóng góp OpenStreetMap (ODbL). Ví dụ sử liệu có một số trích đoạn ngắn từ [bản Wikisource 2060893](https://zh.wikisource.org/w/index.php?oldid=2060893). Toàn văn và dữ liệu VHE không đi kèm kho mã.
