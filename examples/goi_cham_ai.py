"""Gộp đề, hồ sơ và phiếu trống thành một tệp cho AI không mở được ZIP."""

import json
from pathlib import Path

from neo_timeline.chronicle import notebook, scoring

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs"


def packet():
    data = notebook.read(HERE / "bach-dang-1288.json")
    questions = notebook.read(HERE / "nhan-dinh-1288.json")
    prompts, _, fingerprint = scoring.prepare(data, questions)
    blank = scoring.template(prompts, fingerprint)
    brief = (DOCS / "de-bai-ai-neo.md").read_text(encoding="utf-8").split("## Vòng 2")[0]
    brief = brief.split("- Có thể chạy lại")[0]
    guide = (DOCS / "thang-diem-100.md").read_text(encoding="utf-8").split("- Chạy từ thư mục Neo")[0]
    blocks = [brief.strip(), ("Tất cả bốn tài liệu của vòng 1 có ngay trong tệp này. "
              "Đọc các phần bên dưới thay cho việc mở tệp ngoài. "
              "Chỉ chấm bằng những gì được cung cấp, không tự nhận đã chạy mã hoặc truy cập đường dẫn."),
              guide.strip()]
    for name, content in [("nhan-dinh-1288.json", questions), ("bach-dang-1288.json", data),
                          ("phieu-trong-1288.json", blank)]:
        blocks.append(f"## {name}\n\n```json\n{json.dumps(content, ensure_ascii=False, indent=2)}\n```")
    blocks.append("Trả lại một đối tượng JSON theo phiếu trống trên, điền reviewer và từng nhận định. "
                  "Giữ nguyên dấu kiểm input. Không kèm văn bản ngoài JSON.")
    return "\n\n".join(blocks) + "\n"


if __name__ == "__main__":
    (HERE / "Neo-100-AI.md").write_text(packet(), encoding="utf-8")
