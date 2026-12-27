# Đề cương bài báo

Bản 1 · 27/12/2026 · [Bản nháp](ban-nhap-bai-bao.md) · [Bảng số thô](thu-nguon-va-dong-ho.txt) · [Mã chạy lại](../examples/thu_nguon_va_dong_ho.py)

## Bài này nói điều gì?

**Một câu.** Khi dựng niên biểu từ vài nguồn mâu thuẫn, kiểm nhất quán chỉ bắt được một phần nhỏ lỗi đồng hồ. Kết quả còn trông vững hơn thực tế nếu rút nguồn mà không tính lại những gì nguồn ấy đã sinh ra.

**Loại bài.** Phương pháp và phân tích lỗi trên ca đã biết. Không tuyên bố Neo dựng sử đúng hơn người hay hơn AI.

## Đã có ai làm chưa?

Từng phần đều đã có người làm. Nhận định "chưa ai làm" không đứng được. Phần còn có thể là đóng góp nằm ở **phép đo** trên các ca sử thật.

| Phần của Neo | Công trình gần nhất đã tìm thấy | Đã đọc đến đâu |
|---|---|---|
| Mốc và khoảng cách thành mạng ràng buộc | [Dechter, Meiri, Pearl 1991](https://doi.org/10.1016/0004-3702(91)90006-6) | Kiến thức nền, chưa đọc lại |
| Kiểm nhất quán và siết khoảng trong khảo cổ | [Levy và cs. 2021, ChronoLog](https://doi.org/10.1016/j.jas.2020.105225) | Bản thảo của tác giả |
| **Nguồn gốc dữ liệu đi cùng ràng buộc thời gian** | [Migliorini, Quintarelli, Belussi 2022](https://doi.org/10.1145/3480956) | Mới đọc tóm tắt. **Bài sát nhất, phải đọc toàn văn trước khi nộp** |
| Đường thời gian riêng cho từng nguồn | [Dreier và cs. 2024](https://doi.org/10.1016/j.fsidi.2024.301755), pháp y số | Mới đọc tóm tắt |
| Mốc neo ngoài để kiểm đồng hồ | [Vanini và cs. 2024](https://doi.org/10.1016/j.fsidi.2024.301759), pháp y số | Mới đọc tóm tắt |
| Nới ràng buộc ít nhất để hết mâu thuẫn | [Yu và cs. 2017](https://doi.org/10.1613/jair.5431), lập lịch | Mới đọc tóm tắt |
| Nhận ra nguồn chép nhau | [Dong, Berti-Équille, Srivastava 2009](https://lunadong.com/publication/dependence_vldb.pdf) | Đã đọc phần chính |
| AI dựng mốc thời gian có dẫn nguồn | [AI Historian 2026](https://arxiv.org/abs/2608.29133) | Mới đọc tóm tắt |

Chưa tìm thấy bài nào đo cùng lúc trên ca sử thật: (1) rút nguồn kiểu gạch mục khác dựng lại bao nhiêu, (2) cần mấy nguồn nối nhau mới biết đồng hồ của ai sai, (3) mỗi loại mốc ngoài còn để lọt bao nhiêu mức lệch của cả chuỗi. Đợt tìm có khoảng 15 lượt, chủ yếu tiếng Anh. "Chưa tìm thấy" chưa phải "chưa có".

## Ba câu hỏi và câu trả lời hiện có

1. **Rút một nguồn thì phải tính lại đến đâu?** Rút *An Nam chí lược* ở ca 1288, 24/29 mốc còn lại đổi khoảng so với cách chỉ gạch mục.
2. **Có biết được đồng hồ của ai sai không?** Trên ba ca thật, chỉ 93/602 lượt cài lệch gây mâu thuẫn. Chỉ ra đúng một nhóm được 27/93, đều ở ca 1288.
3. **Cả chuỗi cùng sai thì sao?** Không quan hệ nội bộ nào thấy được. Can chi ngày để lọt 1.216 mức trong ±100 năm, đủ bốn lớp mốc ngoài thì không còn mức nào.

## Bố cục

1. Đặt vấn đề, mở bằng ví dụ ngày 16/4/1288 vẫn "chính xác" sau khi đã rút nguồn dựng lịch
2. Công trình liên quan, nêu thẳng ba bài đã đi trước
3. Phương pháp
4. Dữ liệu và mức đã đối chiếu nguồn
5. Kết quả của năm phép thử
6. Phân tích lỗi và kết quả âm
7. Giới hạn
8. Kết luận

## Còn thiếu gì trước khi nộp?

| Việc | Vì sao bắt buộc | Ai làm |
|---|---|---|
| Đọc nốt Migliorini 2022 | Đã đọc phần lõi của cả ba bài gần nhất (Migliorini 16/34 trang, Vanini, Dreier). Câu "đóng góp" vẫn đứng được | Làm được, [bản miễn phí](https://iris.univr.it/bitstream/11562/1061617/1/000_main.pdf) đòi người truy cập tự bấm xác minh |
| Kiểm bốn câu trích từ bảng tuổi gỗ của Kimura | Bài về truy vết nguồn không thể trích thứ chưa đọc | Người có quyền truy cập Wiley, hoặc xin tác giả bản PDF |
| Tìm số *Nhân Dân Nhật báo* ngày 24/7/1989 | Giờ đèn ở mục 5.6 mới đọc qua lời dẫn | Người có kho báo |
| Ít nhất 12 hồ sơ mới, khóa đề trước khi chạy | Bốn ca hiện có đều dùng để sửa phương pháp | Người dựng và người giữ đáp án phải khác nhau |
| Hai người am hiểu sử liệu gán nhãn độc lập | Hiện chỉ có AI và một người đọc | Cần mời |
| So với ChronoLog hoặc OxCal trên cùng dữ liệu | Người phản biện sẽ hỏi | Làm được, không tốn phí |

**Nơi có thể gửi.** *Journal on Computing and Cultural Heritage* (nơi đăng bài của Migliorini), *Digital Scholarship in the Humanities*, hội nghị *Computational Humanities Research*. Chưa kiểm yêu cầu, phí và hạn hiện tại của từng nơi.
