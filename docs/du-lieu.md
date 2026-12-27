# Nguồn dữ liệu

Các nguồn dưới đây không cần khoá API. Dữ liệu tải về nằm trong `data/` và không đưa lên git. Phần AI cần tài khoản riêng, xem [README](../README.md).

## Cho chuyến đi

| Nguồn | Dùng để | Giấy phép, giới hạn |
|---|---|---|
| [GeoNames](https://www.geonames.org/), bản Việt Nam | Tên, toạ độ, độ cao; 67.173 điểm, lọc rồi gộp với `spots.csv` thành 648 nơi có thể đến | CC BY 4.0 |
| `spots.csv` trong repo | 48 điểm du lịch chọn tay, trong đó 18 điểm đi trong ngày quanh Hà Nội mới thêm | Toạ độ gần đúng, độ cao theo mô hình địa hình |
| `tickets.csv` trong repo | Giá vé người lớn của Ba Vì, Tam Đảo, Yên Tử, kèm nguồn và ngày; chỉ `neo solve` dùng | Chép tay từ các trang web, có thể đã đổi |
| Trang web bất kỳ do AI tìm | Giá vé, mô tả từng nơi; chỉ `neo investigate` dùng | Báo cáo chỉ ghi câu trích ngắn kèm địa chỉ. Chữ trên trang được giữ trong `ho_so/` trên máy để chạy lại |
| [Open-Meteo](https://open-meteo.com/) | Nhiệt độ, độ ẩm, mưa, mây thấp, mã thời tiết theo giờ và tầm nhìn khi dùng nguồn gần đây | CC BY 4.0; bản miễn phí chỉ cho mục đích phi thương mại, dưới 10.000 lượt mỗi ngày |
| [OSRM](http://project-osrm.org), máy chủ thử nghiệm | Quãng đường và thời gian lái xe | Dữ liệu OpenStreetMap, [ODbL](https://opendatacommons.org/licenses/odbl/); [không được dùng quá mức](https://github.com/Project-OSRM/osrm-backend/wiki/Api-usage-policy) |
| [OpenStreetMap](https://www.openstreetmap.org/) qua [Overpass](https://overpass-api.de/) | Sơ đồ bên trong nơi đến: bãi xe, hàng ăn, đền chùa, đỉnh núi, lối đi, bậc thang | © những người đóng góp OpenStreetMap, [ODbL](https://opendatacommons.org/licenses/odbl/); máy chủ công cộng hay bận nên Neo thử lại vài lần |
| Ảnh bản đồ du lịch do bạn tự đặt vào `data/ban_do/<mã nơi>/` | Đối chiếu độ cao, tên khu với bản đồ mở | Bản quyền của người vẽ, nên chỉ giữ trên máy |

Neo lưu kết quả để dùng lại. Thời tiết ngày hiện tại chưa được lưu vì ngày chưa trọn. Khi thiếu dữ liệu, `neo replay` có thể dừng, xem [điều kiện tái hiện](kiem-dinh.md#có-tái-hiện-được-không).

### Chỗ còn yếu

- **Thời tiết là số liệu mô hình theo ô lưới,** không phải trạm đo. Ngày 23/12/2026, ảnh chụp có sương dày nhưng số liệu chỉ ghi độ ẩm 73–79% ở Ba Vì.
- **`tickets.csv` mới có 3 nơi.** Giá người lớn ở Ba Vì là 60k theo [Dân trí, 17/10/2026](https://dantri.com.vn/du-lich/ba-vi-tu-choi-ban-ve-cho-khach-boc-dau-xe-lang-lach-khi-di-ngam-hoa-da-quy-20261017162730550.htm). Giá Tam Đảo lấy từ ba trang ghi khác nhau: miễn phí, 30k và 40k.
- **Câu trích thật chưa chắc là thông tin đúng.** Mã nguồn kiểm câu đó có trên trang. Độ tin của trang do AI chấm theo loại nguồn, độ mới và có đúng nơi không, nên vẫn có thể chấm sai.
- **Thời gian của OSRM là khi đường thoáng.** Tắc đường và đường đèo được bù bằng hệ số chậm.
- **Nơi xa đường ô tô hơn 2 km** dùng ước lượng: đường chim bay nhân 1,4 và 55 km/h.
- **Danh sách nơi thiên về chỗ nổi tiếng.** Điểm trong `spots.csv` có trọng số 6, là con số tự chọn.
- **OpenStreetMap ghi không đều.** Đỉnh Ba Vì có đủ bãi xe, hàng ăn, hai đền và bậc thang. Tam Đảo thiếu bãi xe gần trung tâm, Yên Tử thiếu lối lên Chùa Đồng, nên phần đó chỉ là ước lượng.
- **Độ cao theo mô hình địa hình thấp hơn đỉnh thật,** ví dụ 1227 m ở đền thờ Bác Hồ trong khi đỉnh Vua ngay cạnh cao 1296 m. Neo ghi cả hai số thành một khoảng.
- **Một khu núi rộng chỉ có một điểm đại diện.** Chọn sai điểm thì kết quả lệch, như Ba Vì ở bản đầu.

## Ảnh và video

Neo đọc giờ và vị trí trong JPEG, HEIC, MP4 và MOV ngay trên máy. Ảnh gửi qua ứng dụng nhắn tin hay mạng xã hội thường đã mất các thông tin này. Không đưa ảnh cá nhân vào repo.

## Cho bộ thử Toàn thư

| Nguồn | Tình trạng |
|---|---|
| [Toàn thư, Bản kỷ quyển 5](https://zh.wikisource.org/w/index.php?oldid=2060893), Wikisource, phiên bản 2060893 | Đang dùng. Nguyên tác thuộc phạm vi công cộng |
| Ảnh bản khắc in, kho của [Hội Bảo tồn Di sản chữ Nôm](https://www.nomfoundation.org/) (liên kết tới trang chủ) | Đã đối chiếu 7 tiêu đề |
| [VHE](https://github.com/hoangthuytruc/vhe-dataset) ([bài báo](https://aclanthology.org/2024.paclic-1.59/)) | Chưa ghép. Giấy phép Apache 2.0 |
| [Nguyên sử quyển 209, phần An Nam](https://zh.wikisource.org/w/index.php?oldid=14171986), Wikisource, phiên bản 14171986 | Chưa tải. Wikisource ghi mức soát lỗi 50% |

Repo không chứa văn bản *Toàn thư* hay dữ liệu VHE. Lỗi tìm thấy trong các nguồn này nằm ở [Bộ thử Toàn thư](toan-thu.md).

## Dự án liên quan

[Phần nghiên cứu bổ sung](nghien-cuu.md) đối chiếu số liệu tuyến đi, kỹ thuật gợi nhớ, cách đo độ tin và chất lượng trích dẫn.

Chưa tìm thấy dự án nào đi từ vài manh mối rời tới nhiều kịch bản có xác suất như Neo. Phần tìm mới khoảng mười lăm lượt, nên kết luận còn tạm. Neo tham khảo ý tưởng, không chép mã nguồn của dự án nào.

| Dự án | Làm gì | Neo học được gì |
|---|---|---|
| [Vlek và cộng sự, 2013](https://webspace.science.uu.nl/~prakk101/pubs/icail13vlek.pdf) | Đặt nhiều kịch bản vụ án vào một mạng xác suất để so | Giữ nhiều kịch bản cùng lúc để tránh chỉ nhìn một hướng. Tác giả cũng nêu điểm khó: các con số phải tự ước lượng |
| [VeriScene, 2026](https://arxiv.org/html/2609.08342) ([mã nguồn](https://github.com/fuchuanpu/VeriScene), Apache 2.0) | Ghép ảnh và lời khai thành dòng thời gian có dẫn chứng, trên 25 hiện trường giả lập | Mọi bằng chứng phải được dùng hoặc được nêu là chưa dùng. Neo ghi mục "chưa giúp được gì" |
| [ClueProbe, 2026](https://arxiv.org/html/2611.34126) ([mã nguồn](https://github.com/suat-llm/ClueProbe), MIT) | Đo xem model có phân biệt được điều chắc chắn, điều đoán được và điều không thể biết | Model hay nói điều đoán được như sự thật, nên nhãn "suy đoán" do mã nguồn gắn |
| [Kalokyri và cộng sự, 2020](https://arxiv.org/abs/2012.14803) | Ghép email, giao dịch, tin nhắn thành các lần đi ăn ngoài, theo kịch bản mẫu | Kịch bản mẫu cho hoạt động quen thuộc, dự định làm ở giai đoạn 3 |
| [FEVER, 2018](https://arxiv.org/abs/1811.10971) | Cuộc thi kiểm chứng câu nói bằng Wikipedia | Trả lời đúng mà không đưa đủ bằng chứng thì không được điểm |
| [AVeriTeC, 2024](https://arxiv.org/abs/2410.23850) | Cuộc thi kiểm chứng tin thật bằng bằng chứng trên web | Chấm riêng phần tìm bằng chứng, chỉ xét câu trả lời khi bằng chứng đủ tốt |
| [CONFACT, 2025](https://arxiv.org/abs/2505.17762) | Thử AI khi các nguồn nói trái nhau | Tính thêm độ uy tín của nguồn thì kết quả tốt lên rõ rệt |
| [RA-RAG](https://arxiv.org/abs/2410.22954) | Ước lượng độ tin của nguồn bằng cách đối chiếu nhiều nguồn | Không để một nguồn quyết định |
| [Dừng tìm theo ước lượng Chao, 2024](https://arxiv.org/abs/2404.01176) | Đoán còn sót bao nhiêu tài liệu để biết khi nào dừng tìm | Nhiều mức giá chỉ gặp một lần thì tra thêm |
| [Bellingcat, 2026](https://www.bellingcat.com/resources/how-tos/2026/10/22/can-llms-supercharge-geolocations-our-tests-show-big-improvements-but-humans-remain-key/) | Thử nhiều model đoán nơi chụp của 52 ảnh chưa từng đăng | Model giỏi thu hẹp vùng nhưng có thể sai mà vẫn rất tự tin, nên phải kiểm lại |
| [GeoCLIP, 2023](https://arxiv.org/abs/2309.16020) (MIT) | Đoán toạ độ từ ảnh | Chưa dùng. Có thể thêm làm một manh mối độc lập |
| [ShadowFinder](https://github.com/bellingcat/ShadowFinder) (MIT) | Dùng bóng nắng để loại bớt nơi | Chưa dùng. Cần ảnh có nắng |
