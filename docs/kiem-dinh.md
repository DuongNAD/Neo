# Kiểm định Neo ngày 25/12/2026

**Kết luận cho bản `4657ff7` trên `main`** — Neo hữu ích để thu hẹp danh sách nơi đến, phát hiện điều cần hỏi và xem lại căn cứ. Với sáu mẩu kể không có tên nơi, chưa đủ bằng chứng để nói Neo dựng đúng phần lớn một ngày. Nên giữ dự án ở giai đoạn 2, ưu tiên làm phép thử mù đáng tin và kiểm tra từng khẳng định trước khi thêm nhiều cảnh.

| Câu hỏi | Trả lời ngắn |
|---|---|
| Có thể tìm đúng nơi không? | Có trong một số vụ. Bốn lượt blog mù cũ đúng đầu 1/4, đúng trong ba nơi đầu 2/4. Đây là hai phiên bản cũ, hiện đều dùng để chỉnh. |
| Có thể suy ra phần lớn diễn biến chưa? | Chưa có bằng chứng đó trên đầu vào thưa. Trong 66 sự việc thật, 39 bị bỏ qua và chỉ 1 được xếp mức nêu đúng hoàn toàn. |
| Yếu tố nào đáng thu thập trước? | Điểm xuất phát và khoảng thời gian đi. Sau đó là một dấu hiệu phân biệt như chỗ đổi xe, tên trên biển hoặc giá vé có thể đối chiếu. |
| Mức tin cao có bảo đảm đúng không? | Không. Khi chủ động gỡ đích thật, 6/800 lượt vẫn cho một đích khác ít nhất 80%. |
| Nên bật thêm agent hay đổi model? | Chưa có so sánh cùng dữ liệu, cùng mã và cùng ngân sách chứng minh lợi ích. Giữ `--nhom` tắt mặc định. |
| Đã qua mốc 1 chưa? | Chưa thể đánh giá chính thức. Chưa có đủ 10 chuyến thật giữ riêng để chấm, có đáp án và cùng điều kiện chạy. |

[Phân tích và nguồn nghiên cứu](nghien-cuu.md) · [Quy trình thử mù](thu-mu.md) · [Bảng điểm các phiên bản trước](cham-diem.md)

## Phạm vi và cách kiểm

- Python 3.12.14. Bộ kiểm thử gốc đạt 289/289. Sau khi thêm sáu kiểm thử cho [công cụ và mẫu đáp án](../tests/test_examples.py), tổng cộng **295/295 đạt**. Dùng danh sách 648 mã nơi khác nhau sau khi lọc 67.173 dòng GeoNames và ghép 48 điểm chọn tay.
- Chạy trực tiếp `trip.solve`, `stress.run`, `simulate.run` và `simulate.run_lies` với đường đi, thời tiết đã lưu. Bốn điểm xuất phát là Hà Nội, Hòa Lạc, Đà Nẵng và TP.HCM, hai ngày giả lập là 15/01 và 15/04/2026. Chặn truy cập mạng trong các phép đo này bằng `record.offline()`. Không gọi model hay chấm lại bằng dịch vụ trả phí.
- Với blog, chỉ dùng **bốn báo cáo và bảng chấm đã hoàn thành** của hai đợt công bố. Đã kiểm tra mã băm của tệp manh mối và phần báo cáo được lưu, rồi đối chiếu từng dòng điểm với sự việc trong đáp án. Không coi các lần chạy lại là chuyến mới.
- Không có dữ liệu để kết luận model nào tốt nhất, tỷ lệ đúng ngoài đời của bản hiện tại, độ lệch `--lan 5` trên vụ mới hay hiệu quả của một câu trả lời thật trên tập độc lập.

## Đo lại trên 800 chuyến mô phỏng

Dùng các giá trị khởi tạo ngẫu nhiên (`seed`) từ 1 đến 4, mỗi giá trị tạo 100 chuyến cho mỗi cách chọn đích. Chọn trong các nơi kịp đi về. Bốc theo trọng số ưu tiên nơi nổi tiếng, còn bốc đều cho các nơi đủ điều kiện cơ hội ngang nhau. **Mỗi dòng trong một cách bốc dùng cùng 400 chuyến.** Nhóm 80% lấy từ đầu bảng tới khi tổng điểm đạt 0,8. Cỡ nhóm và khoảng cách là trung vị gộp, khoảng cách tính từ nơi đứng đầu đến nơi thật.

| Cách chọn đích | Thông tin được dùng | Đúng đầu | Trong ba | Trong nhóm 80% | Cỡ nhóm | Lệch |
|---|---|---:|---:|---:|---:|---:|
| Theo trọng số | Chỉ độ cao | 21/400 | 40/400 | 341/400 | 350 | 593,2 km |
| Theo trọng số | Thêm điểm đi và giờ đi | 99/400 | 138/400 | 350/400 | 46 | 33,6 km |
| Theo trọng số | Thêm thời tiết | 96/400 | 141/400 | 347/400 | 45 | 35,4 km |
| Đều | Chỉ độ cao | 4/400 | 7/400 | 294/400 | 350 | 598,9 km |
| Đều | Thêm điểm đi và giờ đi | 28/400 | 59/400 | 337/400 | 54 | 56,5 km |
| Đều | Thêm thời tiết | 31/400 | 70/400 | 330/400 | 53 | 54,9 km |

**Điểm đi và giờ đi thu hẹp mạnh nhất.** Với đủ thông tin mô phỏng, nơi thật đứng đầu 24% khi bốc theo trọng số, 7,75% khi bốc đều. Nhóm 80% phủ được 86,75% và 82,5% số vụ nhưng cần tới 45 và 53 nơi ở trung vị. Một nhóm rộng không giải quyết được yêu cầu chỉ ra một nơi.

**Thời tiết có tác động hai chiều.** Thêm dấu hiệu lạnh, mưa, sương làm 2 vụ sai thành đúng và 5 vụ đúng thành sai ở bộ theo trọng số. Bộ bốc đều lần lượt là 6 và 3. So sánh này thay đổi các dấu hiệu **được kể**. `trip.solve` vẫn có thể nạp thời tiết cho phần tính đường khi còn ít ứng viên ngay cả khi người đi không nhắc thời tiết.

### Khi nơi thật bị gỡ khỏi danh sách

Dùng lại từng chuyến đã tạo, chỉ bỏ mã đích thật ở bước giải. Giữ nguyên các điểm lân cận, không cho AI bổ sung ứng viên. Bài này đo mức tin còn lại khi không thể trúng đúng mã. Không thể dùng 6/800 để dự báo tỷ lệ sai ngoài đời vì chưa biết tần suất đích vắng mặt ngoài đời.

| Cách chọn | Tập ứng viên | Điểm hạng nhất trung bình | Đúng / số lượt ≥50% | Đúng / số lượt ≥80% | Đúng / số lượt ≥95% |
|---|---|---:|---:|---:|---:|
| Theo trọng số | Đầy đủ | 16,67% | 26/34 | 15/16 | 2/2 |
| Theo trọng số | Bỏ đích thật | 13,70% | 0/23 | 0/5 | 0/2 |
| Đều | Đầy đủ | 12,70% | 3/13 | 3/4 | Không có lượt |
| Đều | Bỏ đích thật | 12,28% | 0/12 | 0/1 | 0/1 |

Các cột ngưỡng lồng nhau. Sau khi gỡ, 31/400 và 17/400 lượt vẫn chọn nơi trong bán kính 10 km. Khoảng lệch trung vị là 50,7 và 60,1 km. Khi giữ đích thật, Brier nhị phân cho biến cố “hạng nhất đúng” là 0,13727 và 0,07053. Hai tập có tỷ lệ đúng nền khác nhau, nên so các thuật toán trên cùng tập. Xem [cách đọc độ tin](nghien-cuu.md).

### Khi manh mối sai

Trong [ví dụ Ba Vì](../examples/hom_qua.toml), `trip.solve` xếp Ba Vì 93,36%, Tam Đảo 1,49%. Tiền vé còn 240.000 đồng sau khi trừ gửi xe, khớp 4 vé giá 60.000 đồng. File đã cho sẵn số người, điểm đi, nhận xét về ảnh và mức khớp theo nơi. Phép thử này không chứng minh AI tự đọc được ảnh hay suy ra số người từ đầu.

Chạy `stress.run` giữ Ba Vì đầu bảng **11/11**, báo nghi đúng câu cài **5/11**. Máy phát hiện cả hai biến thể độ cao 2.500 m, cả hai biến thể vé 400.000 đồng và câu đi biển. Nó bỏ lọt hai biến thể độ cao 300 m cùng bốn biến thể thời gian đi, đồng thời nghi câu sương mù cả 11 lần. [Bảng cũ](cham-diem.md#cài-câu-bịa-vào-vụ-này) ghi 7/11. Chưa tách được tác động của mã, dữ liệu và cấu hình giữa hai lần đo.

Trong phép thử riêng trên 400 chuyến giả lập, thay một lời về độ cao hoặc thời gian đi. Số đích đúng trong ba nơi đầu giảm từ **135/400 xuống 80/400**. Máy nghi đúng câu cài 237/400 lần, gồm 144/198 câu về độ cao và 93/202 câu về đường đi. Trước khi cài, 17/900 manh mối bị nghi. Không thể gọi cả 17 là nghi oan vì bộ sinh ban đầu đã có 5% khả năng nhớ nhầm ở mỗi trường độ cao và thời gian.

Trong những câu đã bắt và đoán lại được, sai số trung vị là 14 m với độ cao (144 câu) và 0,6 giờ với đường đi (68 câu). Đoán bằng trung vị của chính tập con đó cho 13 m và 0,6 giờ. Đối chứng này dùng đáp án của tập đang chấm, còn `simulate._error` dùng tốc độ trung bình theo mô hình thay cho tốc độ bốc ngẫu nhiên ban đầu. Nên giữ giờ thật khi sinh chuyến và tính số đoán cố định từ tập chỉnh. Mẫu 400 chuyến này có chuỗi rút ngẫu nhiên khác do xen bước cài sai, nên so trước và sau ngay trong cặp.

## Đối chiếu bốn chuyến blog đã chấm

Cả bốn hồ sơ đều ghi `claude-opus-5-6` mức `high` cho bước điều tra. Mỗi bảng điểm có chín phiếu AI. Hai lượt đầu dùng bản mã có dấu vân tay bắt đầu `8730a9bf`, hai lượt sau là `6e568d6c`. Không gộp chúng thành kết quả thử mù của `4657ff7`.

| Chuyến | Hạng đích thật | Nhóm 80% | Điểm chuyện đã công bố | Không nhắc / số việc |
|---|---:|---|---:|---:|
| Phủ Lý | Thiếu ứng viên | Ngoài | 16% | 9/15 |
| Vàm Sát | 8 | Trong, suy từ hạng đã công bố | 21% | 7/15 |
| Vịnh Mốc | 1 | Trong | 27% | 9/18 |
| Chứa Chan | 2 | Ngoài | 9% | 14/18 |

**Vì sao hạng 8 lại lọt nhóm còn hạng 2 thì không?** Ở Vàm Sát, bốn dòng đầu cộng 50,93%, dòng thứ tư là 8,82%. Các dòng 5–7 mỗi dòng không thể cao hơn dòng thứ tư. Tổng bảy dòng đầu tối đa 77,38% theo số chưa làm tròn, nên nếu [hạng 8 đã ghi](cham-diem.md#hai-chuyến-thử-mù) đúng thì nhóm 80% chắc chắn chứa Vàm Sát. Hồ sơ Vàm Sát thiếu phần đối chiếu bằng chứng cuối do hết ngân sách. Ở Chứa Chan, riêng Bà Đen đã chiếm 94,62%, nhóm dừng ngay ở hạng 1.

### Kể thiếu ở đâu?

| Loại sự việc trong đáp án | Số mục | Nêu đúng | Một phần | Không nhắc | Nói trái | Điểm trung bình |
|---|---:|---:|---:|---:|---:|---:|
| Nơi | 18 | 1 | 10 | 3 | 4 | 31,8% |
| Việc | 35 | 0 | 8 | 26 | 1 | 12,9% |
| Tại sao | 7 | 0 | 1 | 6 | 0 | 12,7% |
| Tâm lý | 5 | 0 | 1 | 4 | 0 | 10,0% |
| Giờ | 1 | 0 | 1 | 0 | 0 | 50,0% |
| **Tất cả** | **66** | **1** | **21** | **39** | **5** | **18,35%** |

Mỗi dòng khớp với `noi_dung` của đáp án theo thứ tự. Cột mức lấy nhãn thắng phiếu của `grade.grade`. Cột điểm lấy trung bình cả chín phiếu trên từng mục. Mỗi phiếu cho 0, 0,5 hoặc 1, nên có thể khôi phục số nửa điểm bằng `round(18 × điểm hiển thị)` từ số đã in hai chữ số thập phân. Bốn chuyến thu được 44, 57, 88 và 29 nửa điểm, tổng `218/(66 × 18)`. Đây là điểm bao phủ có trọng số, không phải tỷ lệ câu đúng. Có 12/66 mục mà người chấm AI không đồng thuận hoàn toàn.

- **Khó nhất là phần việc ngoài lời kể.** Chỉ riêng nhóm hành động đã có 26/35 mục bị bỏ qua. Gắn thêm các điểm du lịch không giúp xác nhận chuyện tình cờ như dừng mua hoa.
- **Điểm một phần có thể dễ dãi.** Ở Phủ Lý, báo cáo nhắc một nhà thờ khác mà vẫn được nửa điểm cho mô tả nhà thờ. Ở Vịnh Mốc, cùng một câu kể các điểm có thể ghé nhận nửa điểm cho hai mục. Cần tách địa danh, hành động và thứ tự khi viết đáp án.
- **Năm mục nói trái khác với chín câu trái sự thật** mà bốn báo cáo liệt kê riêng (4, 2, 2, 1). Một bên đếm theo sự việc thật, một bên theo câu đã viết. Cả hai đều thiếu mẫu số khẳng định đã biết của mốc 2. Chỉ một mục có nhãn riêng “giờ”, dù các mục khác có thể chứa giờ.

### Có tái hiện được không?

Cả bốn bộ manh mối và mã băm phần báo cáo khớp hồ sơ. Chạy `record.replay` bằng mã hiện tại dừng ở cả bốn với `NotRecorded` do không tìm được câu trả lời đã lưu cho lượt hỏi tương ứng. Dùng bản mã lưu cục bộ `thu_mu_3_4.tar.gz` khớp dấu vân tay, hai hồ sơ sau đều có **0 dòng khác** và bốn xác suất đầu khớp chính xác. Chưa có bản mã khớp để xác minh hai hồ sơ đầu. Phép so văn bản bỏ qua dòng chi phí theo `record._body`.

## Các rủi ro cần xử lý trước lượt thử mới

Bảng dưới ghi các rủi ro tại `4657ff7` trước đợt sửa ngày 26/12. Xem [những thay đổi đã kiểm tra](kiem-dinh-2026-12-26.md#những-gì-đã-sửa-trên-main) để phân biệt lỗi cũ với các giới hạn còn lại.

| Ưu tiên | Phát hiện có thể kiểm lại | Cách xử lý và tiêu chí kiểm |
|---|---|---|
| 1 | [`Tape.refuse`](../src/neo_timeline/record.py) chặn mở mới nhưng `shelf` vẫn trả mục có miền bị chặn. [`Assistant.key`](../src/neo_timeline/ai.py) cũng cho cùng khoá khi đổi `blocked`. | Thử mù với kho mới. Lọc miền trước khi dùng lại nguồn, đưa chính sách chặn vào khoá đệm. Cài trước một nguồn thuộc miền bị chặn, xác nhận nó không tham gia chấm hoặc được đưa cho AI. |
| 1 | [`record.save` và `repeat`](../src/neo_timeline/record.py) chỉ giữ bốn điểm đầu ở `xac_suat`. `spread_report` dùng 0 nếu nơi đó vắng khỏi bốn dòng một lượt. | Lưu đầy đủ thứ hạng và điểm chưa làm tròn. Thử một nơi từ hạng 4 xuống 5 còn 12%, bảo đảm độ lệch không tính như rơi về 0%. |
| 1 | [`story.tour` và `_clean`](../src/neo_timeline/story.py) nhận thứ tự điểm bị đảo khi tên và câu trích đều có trên trang. Cảnh chỉ dựa vào T từ lịch trình, nếu AI ghi “gần như chắc”, chỉ bị hạ xuống “có khả năng”. | Phân loại nguồn lịch trình, giữ thứ tự có dẫn chứng, buộc nhãn “chỉ là đoán” khi thiếu căn cứ cho việc người này đã ghé. Thử trang nêu A rồi B nhưng AI trả B rồi A. |
| 1 | [`grade.told`](../src/neo_timeline/grade.py) vẫn giữ mục “Tại sao” khi thiếu kịch bản 1. Một báo cáo chỉ có kịch bản 2 và phần lý do vẫn cho văn bản để chấm. | Kiểm tra sự hiện diện và nội dung của kịch bản 1 trước khi chấm. Đếm lỗi thiếu báo cáo riêng. |
| 2 | [`Assistant._ask`](../src/neo_timeline/ai.py) kiểm chi phí trước khi gọi. Giả lập đã tốn 4,90 USD, lượt sau tốn 0,75 USD, tổng thành 5,65 USD dù đặt 5. [`Gemini._read`](../src/neo_timeline/gemini.py) dùng đơn giá 0 cho model lạ. | Giữ trước ngân sách từng yêu cầu đang chạy, hiển thị “chưa biết giá” thay vì miễn phí. Thử cả gọi đồng thời, gọi lỗi và model chưa có giá. Đây là ví dụ giả lập, không phải hoá đơn. |
| 2 | [`trip.solve`](../src/neo_timeline/trip.py) thu hẹp đến 99,5% trước khi xét đủ thời tiết, rồi có thể bỏ nơi thiếu dữ liệu khi lời kể nhắc thời tiết. | Ghi nhật ký đích bị rơi ở đâu. So bỏ nơi với giữ nơi và cho thời tiết trung tính trên cùng tập. |
| 2 | [`propose.hunch`](../src/neo_timeline/propose.py) có mức khớp tối đa 0,9 so với 0,01. [`infer`](../src/neo_timeline/core.py) pha nhiễu trước khi nhân. | Với một manh mối, hai nơi đồng trọng số, `p_wrong = 0,1` và `noise = 0,01`, tỷ số điểm còn 15,70 lần. Thử bỏ riêng bước cộng điểm và vẫn giữ nơi do AI đề xuất để đo việc tính trùng. |

## Phần sử liệu

Trên bản quyển 5 có sẵn, `read_years` đọc 68 tiêu đề liên tiếp từ 1226 đến 1293, 63 bình thường và 5 cần duyệt. `split_events` cho 439 mã khác nhau, tất cả câu trích đều tìm được trong văn bản. Có 408 mục chính, 22 hồi cố, 7 tiểu sử, 2 nói năm sau. 31 mục ngoài dòng chính để trống năm. [Ví dụ mốc sai](../examples/moc_sai_1266.py) thu hẹp về 1226 khi thêm can chi.

Đó là kiểm tra bộ đọc. [Ba bài giấu năm](toan-thu.md#ba-bài-thử) chưa chạy. Trước khi giấu, thay cả mã dạng `q5-0012-1` vì nó chứa số dòng, tách lời chú và số tờ, giữ bảng ánh xạ riêng. Không dùng năm do chính bộ đọc suy ra làm đáp án độc lập cho những chỗ đang tranh cãi.

## Chạy lại phép đo

Từ thư mục gốc đã cài gói. `neo fetch` cung cấp danh sách nơi, còn `neo score --trips 1` có thể chuẩn bị dữ liệu đường và thời tiết qua mạng nếu máy chưa có. Không tải đè bản dữ liệu muốn giữ để đối chiếu. Khi kho đã đủ, dùng các lệnh sau.

```bash
uv run pytest -q
uv run neo solve examples/hom_qua.toml
uv run neo stress examples/hom_qua.toml --dap-an ba-vi-dinh
uv run python examples/kiem_dinh.py --jobs 4
uv run python examples/kiem_dinh.py --cai-sai --jobs 4
uv run python examples/moc_sai_1266.py
```

[Chương trình kiểm định](../examples/kiem_dinh.py) dùng lại bộ sinh và cách chấm của Neo, gộp theo từng chuyến, rồi chạy cặp đã gỡ đích. `--jobs` chỉ điều chỉnh số tiến trình CPU. Nếu thiếu dữ liệu, chương trình dừng thay vì gọi mạng. Lệnh `solve` và `stress` thông thường có thể tải đường hoặc thời tiết khi thiếu. Dữ liệu riêng và các hồ sơ blog không đi kèm repo.

- SHA-256 của `places_vn.txt` là `e23fb295287381ff585c29260699896f7ac6cd98550e5c785cc4b1dab86c56e3`.
- `record.CODE` là `63d8ad956c86abddb1f267a89ef2f144d495a6b11fb42eb8bda1d9c59be67951`. Nó chỉ bao gồm Python và CSV ngay dưới `src/neo_timeline/`. Cần giữ thêm commit và bản dữ liệu vì dữ liệu tải lại có thể đổi.
