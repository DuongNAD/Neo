"""Tạo một bộ đề mới. Giữ nguyên phiếu, mã kiểm và bài chấm thử của vòng đầu."""

import json
from pathlib import Path

from neo_timeline.chronicle import notebook, scoring, wood

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs"
OTHER = {
    "Y129": "https://zh.wikisource.org/wiki/元史/卷129",
    "Y131": "https://zh.wikisource.org/wiki/元史/卷131",
    "X251": "https://zh.wikisource.org/zh-hant/新元史/卷251",
    "AN_SK": "https://zh.wikisource.org/wiki/安南志略_%28四庫全書本%29/卷04",
}

# Chỉ gắn thời điểm nếu đã có phép định ngày riêng. Đoạn văn liền nhau không bảo đảm cùng ngày.
ADDED = [
    ("GY1", "Y209", "Chí Nguyên 25, tháng Hai", "米十一萬三千餘石", "Đoạn về A Bát Xích ghi thu hơn 113.000 thạch gạo."),
    ("GY2", "Y209", "Chí Nguyên 25, tháng Hai", "得米四萬餘石", "Đoạn về Ô Mã Nhi ghi thu hơn 40.000 thạch."),
    ("GY3", "Y209", "Lời tướng ở Vạn Kiếp", "且天時已熱，恐糧盡師老", "Trời đã nóng, lo hết lương và quân kiệt sức."),
    ("GY4", "Y209", "Hồi thuật tháng Chạp", "乃沉米於海，趨瓊州", "Văn Hổ bỏ gạo xuống biển rồi đi Quỳnh Châu."),
    ("GY5", "Y209", "Sau đoạn hồi thuật", "風不得進", "Gió cản đoàn Phí Củng Thìn. Đoàn Từ Khánh cũng trôi dạt."),
    ("GY6", "Y129", "Truyện Lai A Bát Xích", "會將士多疫不能進", "Nhiều tướng sĩ mắc dịch, không tiến được."),
    ("GY7", "Y129", "Truyện Lai A Bát Xích", "所得關阨皆失守，乃議班師", "Mất các cửa ải đã chiếm, rồi bàn việc rút quân."),
    ("GY8", "Y15", "Chí Nguyên 25, Nhâm Ngọ tháng Hai", "命烏馬兒、樊楫將水兵先還", "Lệnh cho hai tướng đưa thủy quân về trước."),
    ("GY9", "Y166", "Truyện Phàn Tiếp", "楫與烏馬兒將舟師還", "Ô Mã Nhi và Phàn Tiếp dẫn thủy quân trở về."),
    ("GY10", "Y166", "Truyện Phàn Tiếp", "賊鈎執毒殺之", "Kể việc bắt rồi giết bằng độc, không ghi riêng ngày chết."),
    ("GY11", "Y131", "Truyện Áo Lỗ Xích", "奧魯赤轉戰以出", "Áo Lỗ Xích đánh mở đường ra."),
    ("GA1", "AN_SK", "Quyển 4, sau Trúc Động", "却由白藤江遇敵", "Gặp đối phương khi đi đường sông Bạch Đằng."),
    ("GA2", "AN_SK", "Quyển 4, trước khi lui", "地熱水濕糧匱", "Đất nóng, nước ẩm, thiếu lương. Đoạn tiếp nói quân mệt."),
    ("GF1", "F9", "Hành trạng Phàn Tiếp", "至竹洞賊復大至", "Có giao chiến tại Trúc Động trước khi tới Bạch Đằng."),
    ("GF2", "F9", "Sau đoạn bị bắt", "明年使者至求公等", "Kể việc sứ giả đến vào năm sau."),
    ("GF3", "F9", "Sau đoạn sứ giả tới", "公已被毒", "Hành trạng cho rằng Phàn Tiếp bị đầu độc."),
    ("GX1", "X251", "Lời biểu được dẫn lại", "樊參政病卒", "Lời biểu nói Phàn Tiếp chết bệnh."),
    ("GX2", "X251", "Lời biểu được dẫn lại", "烏馬兒參政途中舟覆", "Lời biểu báo thuyền Ô Mã Nhi lật trên đường."),
    ("GT1", "TT5", "L700", "迎張文虎等粮船，不遇", "Ghi đón thuyền lương Văn Hổ không gặp ở phần đầu mục trận đánh."),
    ("GT2", "TT5", "L700", "王已植樁於白藤", "Hưng Đạo vương đã cho đóng cọc trước khi giao chiến."),
    ("GT3", "TT5", "L700", "挑戰佯北，賊眾來追", "Ghi khiêu chiến, giả thua rồi bị đuổi theo."),
    ("GT4", "TT5", "L700", "擒平章奥魯赤", "Ghi bắt được Áo Lỗ Xích."),
    ("GT5", "TT5", "L712", "夜鑽船沉水", "Mục tháng Hai âm lịch 1289 thuật việc đục thuyền ban đêm."),
    ("GT6", "TT5", "L700", "文虎粮船閣樁上", "Ở đoạn sau, sử Việt kể thuyền lương Văn Hổ vướng cọc."),
]
TRIALS = [
    ("R01", "Thiếu tiếp tế đường biển là nguyên nhân duy nhất dẫn tới quyết định rút quân.",
     "Y1 Y3 GY1 GY2 GY3 GY4 GY5 GY6 GY7 GA2", "Lương, sức khỏe, thời tiết và việc mất cửa ải có thể cùng tác động."),
    ("R02", "Bệnh trong quân là một yếu tố khiến quân Nguyên phải tính chuyện rút.",
     "GY3 GY6 GY7 GA2 Y3", "Bệnh có thể chỉ được ghi với một bộ phận quân, chưa rõ tác động đến quyết định chung."),
    ("R03", "Thoát Hoan ra lệnh cho thủy quân rút trước.",
     "Y4 GY8 GY9 GA1 GA2 GT1", "Một lệnh rút chung vẫn có thể đi kèm nhiệm vụ phụ tại cửa sông."),
    ("R04", "Ngày giao chiến tại Bạch Đằng, thủy quân Nguyên còn tìm thuyền lương.",
     "GY8 GY9 GT1 GT6 GA1 Y2 A1 T1 T8", "Chi tiết đón lương có thể thuộc đợt trước hoặc một nhiệm vụ trong lúc rút."),
    ("R05", "Đích thân Văn Hổ có mặt tại Bạch Đằng vào ngày giao chiến.",
     "GT1 GT6 GY4 GY5 Y1 T8 T1", "Có thể nhắc một đoàn khác hoặc kể lại một chuyến đã diễn ra trước đó."),
    ("R06", "Quân Trần chuẩn bị trận địa cọc trước trận Bạch Đằng.",
     "GT2 GT6 B1 B2 F2 F3 DM02 DM05 DM06 DM07", "Một số cọc có thể thuộc thời điểm hoặc công năng khác."),
    ("R07", "Cả bốn cọc được lấy mẫu trong bảng 1 đều đã được sử dụng từ năm 1288.",
     "GT2 DM02 DM05 DM06 DM07", "Các cọc có thể thuộc nhiều lần xây dựng, hoặc chưa rõ địa tầng."),
    ("R08", "Quân Trần có động tác giả lui tại Bạch Đằng.",
     "GT3 B0 B1 F1 F2 T3 T4", "Đợt rút cục bộ có thể được diễn giải thành nghi binh sau trận."),
    ("R09", "Trận Trúc Động là một bước định trước trong kế dẫn dụ tới Bạch Đằng.",
     "A3 A4 GF1 GA1 GT3 F1 T3", "Có thể là cuộc truy kích bị đẩy lui, còn kế giả lui chỉ diễn ra tại Bạch Đằng."),
    ("R10", "Áo Lỗ Xích từng bị bắt trong trận.",
     "GT4 Y7 GY11 T1", "Một người có thể thoát sau khi bị bắt, hoặc người chép có thể nhầm danh tính."),
    ("R11", "Phàn Tiếp chết ngay tại Bạch Đằng trong ngày giao chiến.",
     "B3 GY10 GF2 GF3 GX1", "Truyện có thể thuật gọn nhiều việc cách nhau một thời gian."),
    ("R12", "Phàn Tiếp chết do bị đầu độc.",
     "B3 GY10 GF2 GF3 GX1", "Lời biểu cho rằng ông chết bệnh. Cần phân biệt ngày chết và nguyên nhân chết."),
    ("R13", "Thuyền đưa Ô Mã Nhi về bị cố ý đánh chìm.",
     "T6 GT5 GX2", "Một bản báo thuyền lật chưa phân biệt được tai nạn và chủ ý."),
]


def inputs():
    data = notebook.read(HERE / "bach-dang-1288.json")
    data["title"] = "Bạch Đằng · phản biện từng nhận định"
    data["question"] = "Các nguồn cho phép khẳng định tới đâu?"
    data["notes"] = "Trục ngày Gregorius kéo ngược. Phạm vi chỉ để tìm khoảng trống. Có ghi chép đến 1289."
    links = {r["source"]: r["method"] for r in data["records"]} | OTHER
    for code, source, loc, quote, title in ADDED:
        family = "Nguyên sử" if source.startswith("Y") else "AN4" if source == "AN_SK" else source
        data["records"].append({"id": code, "source": source, "family": family, "method": links[source],
                                    "locator": loc, "quote": quote, "title": title,
                                    "verification": "Đã so đoạn chữ Hán. Không tự gán ngày cho trích đoạn."})
    table = notebook.read(HERE / "dong-ma-ngua.json")
    wood.report(table, 1288)
    for row in table["samples"]:
        ranges = [level + "% " + " hoặc ".join(f"{a}–{b}" for a, b in row[level]) for level in ("68.2", "95.4")]
        data["records"].append({
            "id": "DM" + row["id"][-2:], "source": "Kimura", "family": "INA", "method": table["url"],
            "locator": "Bảng 1 · " + row["lab"], "quote": row["id"], "title": "Tuổi vòng gỗ · " + " · ".join(ranges),
            "verification": "Đọc hai dải năm hiệu chỉnh công bố. Không gán thành ngày đóng cọc."})
    sheet = {"rubric": scoring.VERSION, "questions": [
        {"id": k, "claim": claim, "refs": refs.split(), "alternative": alt}
        for k, claim, refs, alt in TRIALS]}
    return data, sheet


def build():
    data, sheet = inputs()
    questions, _, fingerprint = scoring.prepare(data, sheet)
    blank = scoring.template(questions, fingerprint)
    rubric = (DOCS / "thang-diem-100.md").read_text(encoding="utf-8").split("- Chạy từ thư mục Neo")[0]
    blocks = ["""# Neo · Phản biện độc lập Bạch Đằng · Vòng 2

Hãy chấm 13 nhận định R01–R13 ở cuối tệp theo thang dưới đây. Chỉ dùng tài liệu trong gói, không xem câu trả lời của AI khác. Giữ nguyên cấu trúc phiếu trống, dấu kiểm input và rubric. Ghi tên mô hình và lượt ở reviewer. Trả đúng một đối tượng JSON, không kèm lời dẫn hoặc hàng rào Markdown. Không tự đặt tổng điểm.

Mỗi ô đã chấm phải có dạng [mức nguyên 0–4, [mã mốc], lý do]. Các mã phải thuộc refs của chính câu. Để null nếu thiếu dữ kiện. Bằng chứng trái chiều khác với sự im lặng. Phân biệt đón lương và lệnh rút, hành động và ý đồ, việc bắt và thời gian giam, nguyên nhân chết và ngày chết. alternative là phương án để thử bác bỏ, không phải chứng cứ. Không xem nhãn do người nhập diễn giải là toàn văn nguồn. Không suy ra năm đóng cọc từ tuổi một vòng gỗ.

Y15, Y129, Y131, Y166, Y209 đều thuộc Nguyên sử. AN_SK và AN4 là các bản của An Nam chí lược. F9 là hành trạng Phàn Tiếp. TT5 là Toàn thư. GX1 và GX2 là lời biểu dẫn trong Tân Nguyên sử. Các mẫu gỗ khác nhau cùng một nghiên cứu không tạo ra bốn nguồn văn bản độc lập. Ngày 09/04/1288 Julius tương ứng 16/04/1288 trên trục Gregorius của hồ sơ.""", rubric.strip()]
    files = {"ho-so-v2.json": data, "de-v2.json": sheet, "phieu-v2.json": blank}
    for name, doc in files.items():
        body = json.dumps(doc, ensure_ascii=False, indent=2)
        blocks.append("## " + name + "\n\n```json\n" + body + "\n```")
    blocks.append("Điền phiếu trên. Không đưa các giả thuyết alternative vào trường support.")
    return files, "\n\n".join(blocks) + "\n"


if __name__ == "__main__":
    directory = HERE / "phan-bien-1288"
    directory.mkdir(exist_ok=True)
    files, prompt = build()
    for name, doc in files.items():
        (directory / name).write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (directory / "Neo-1288-AI-v2.md").write_text(prompt, encoding="utf-8")
