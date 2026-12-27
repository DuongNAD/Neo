"""Lệnh `neo`: tải dữ liệu, dựng lại chuyến đi, chấm điểm và chạy bộ thử Toàn thư."""

import argparse
import json
import sys
from datetime import date
from functools import partial
from pathlib import Path

from . import ai, followup, gemini, webcheck

DATA = Path("data")
PLACES = DATA / "places_vn.txt"


def _site(text: str) -> str:
    try:
        return webcheck.domain(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from None


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="neo", description="Dựng lại một khoảng thời gian từ vài manh mối")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("fetch", help="tải danh sách địa điểm từ GeoNames vào data/")
    solve = commands.add_parser("solve", help="trả lời một vụ, ví dụ examples/hom_qua.toml")
    solve.add_argument("case", type=Path)
    ask = solve.add_mutually_exclusive_group()
    ask.add_argument("--hoi", action="store_true", help="hỏi tối đa một câu để cải thiện hạng nhất rồi hiện ba nơi đứng đầu")
    ask.add_argument("--hoi-bit", action="store_true", help="hỏi theo số bit thông tin rồi hiện ba nơi đứng đầu")
    ask.add_argument("--hoi-huong", action="store_true", help="thử hỏi hướng của nơi xa nhất so với điểm xuất phát trên bản đồ")
    solve.add_argument("--mo-rong", action="store_true", help="so với bảng bỏ bước lọc 99,5%%, chỉ dùng dữ liệu đã lưu cho lượt giải thêm")
    hunt = commands.add_parser("investigate", help="tự điều tra từ thư mục bằng chứng thô (chữ, ảnh, video)")
    hunt.add_argument("folder", type=Path)
    hunt.add_argument("--ngay-ke", type=date.fromisoformat, default=date.today(), help="ngày viết lời kể, mặc định hôm nay")
    hunt.add_argument("--ai", choices=["claude", "gemini"], default="claude", help="gemini cần khoá trong file .env")
    hunt.add_argument("--model", default=ai.MODEL, help="model Claude; model Gemini ghi trong .env")
    hunt.add_argument("--nghi", choices=ai.EFFORTS, help=f"mức suy nghĩ của model, mặc định {ai.EFFORT} với Claude và {gemini.EFFORT} với Gemini")
    hunt.add_argument("--tran", type=float, default=ai.TOTAL, help="số USD tối đa cho một lượt điều tra, tính theo giá API")
    hunt.add_argument("--chan", action="append", default=[], type=_site, metavar="TÊN_MIỀN", help="không cho mở trang này, dùng khi chấm bằng chuyện đã có trên mạng; ghi được nhiều lần")
    hunt.add_argument("--nhom", type=int, choices=range(6), default=0, help="số agent cùng suy đoán rồi phản biện nhau, 0 là tắt")
    hunt.add_argument("--lan", type=int, default=1, help="điều tra mấy lần để đo độ lệch; ba lần đầu của một vụ mới còn bồi kho nguồn, nên dùng từ 5 trở lên")
    again = commands.add_parser("replay", help="chạy lại từ hồ sơ đã lưu, không hỏi AI và không lên mạng, để kiểm có ra đúng kết quả cũ không")
    again.add_argument("folder", type=Path)
    reply = commands.add_parser("answer", help="trả lời câu mà báo cáo hỏi lại; câu trả lời thành manh mối tiếp theo")
    reply.add_argument("folder", type=Path)
    reply.add_argument("loi_ke", nargs="?", default="", help="câu trả lời, để trống thì chỉ in câu hỏi")
    mark = commands.add_parser("grade", help="chấm câu chuyện trong báo cáo với lời kể thật ghi ở dap_an.toml, và su_that.md nếu có")
    mark.add_argument("folder", type=Path)
    mark.add_argument("--bao-cao", default="ket_qua.md", help="tên file báo cáo trong thư mục, mặc định ket_qua.md")
    stress = commands.add_parser("stress", help="cài thông tin sai vào một vụ đã biết đáp án")
    stress.add_argument("case", type=Path)
    stress.add_argument("--dap-an", required=True, help="mã của nơi đúng, ví dụ ba-vi-dinh")
    score = commands.add_parser("score", help="chấm điểm trên các chuyến đi giả lập")
    score.add_argument("--trips", type=int, default=200)
    score.add_argument("--seed", type=int, default=1)
    from .chronicle import scoring

    scoring.arguments(commands.add_parser("assess", help="chấm tin cậy và khả thi trên hai thang 100, đối chiếu nhiều phiếu"))
    audit = commands.add_parser("audit", help="kiểm phép cộng, bước điểm và trần của các bảng đánh giá ngoài Neo")
    audit.add_argument("file", type=Path, help="bảng JSON theo mẫu examples/diem-phan-bien-1288.json")
    timeline = commands.add_parser("timeline", help="dựng lại một khoảng thời gian từ những bằng chứng đã kiểm tra")
    inputs = timeline.add_mutually_exclusive_group(required=True)
    inputs.add_argument("file", nargs="?", type=Path, help="phiếu JSON của Neo")
    inputs.add_argument("--nhat-ky", type=Path, nargs="+", metavar="TỆP", help="đọc thời điểm | mã lượt | tên bước")
    inputs.add_argument("--media", type=Path, nargs="+", metavar="TỆP", help="đọc siêu dữ liệu JPEG, HEIC, MP4, MOV trên máy")
    timeline.add_argument("--mui-gio-anh", help="giả định cho ảnh thiếu OffsetTimeOriginal, ví dụ +07:00")
    timeline.add_argument("--xuat-phieu", type=Path, help="lưu phiếu JSON mới khi nhập ảnh, video hoặc nhật ký")
    timeline.add_argument("--luot", help="mã lượt cần dựng từ những lượt trước")
    timeline.add_argument("--moc", help="mã mốc cần so giữa các phương án, ví dụ M2")
    timeline.add_argument("--tam-bo-nguon", action="append", default=[], metavar="MÃ",
                          help="tạm rút mọi mục cùng tên nguồn với mã này, có thể lặp")
    timeline.add_argument("--thu-bo-nhom", action="store_true",
                          help="lần lượt bỏ cả nhóm nguồn và bản chép, so lại mốc trong từng phương án")
    timeline.add_argument("--thu-dong-ho", action="store_true",
                          help="tính đồng hồ của từng nhóm nguồn được lệch bao nhiêu thì mỗi phương án còn khớp")
    timeline.add_argument("--toc-do", help="thử giới hạn tốc độ di chuyển (km/h) cho riêng lần dựng này")
    timeline.add_argument("--source", help="đối chiếu các mục mang đúng tên nguồn này")
    timeline.add_argument("--text", type=Path, help="bản văn UTF-8 để loại các trích dẫn chưa khớp")
    timeline.add_argument("--doi-chieu", action="append", nargs=2, default=[], metavar=("NGUỒN", "TỆP"),
                          help="so với tệp văn bản UTF-8, ảnh hoặc video, lặp lại cho từng nguồn")
    chronicle = commands.add_parser("chronicle", help="đối chiếu phiếu khảo cứu và xử lý Toàn thư")
    steps = chronicle.add_subparsers(dest="step", required=True)
    wood = steps.add_parser("wood", help="so năm sự kiện với các dải tuổi vòng gỗ đã hiệu chỉnh")
    wood.add_argument("file", type=Path, help="bảng mẫu gỗ JSON")
    wood.add_argument("--nam", required=True, type=int, help="năm sử dụng giả định, âm nếu trước Công nguyên")
    wood.add_argument("--tre", default=0, type=int, help="tối thiểu bao nhiêu năm từ vòng gỗ đến lúc dùng")
    steps.add_parser("fetch", help="tải bản quyển 5 đã chọn")
    steps.add_parser("years", help="đọc tiêu đề năm")
    steps.add_parser("db", help="tạo kho SQLite")
    check = steps.add_parser("check", help="kiểm tra niên đại và dấu vết nguồn trên phiếu JSON")
    check.add_argument("file", type=Path, help="phiếu đã lưu từ so-khao-cuu.html")
    check.add_argument("--source", help="đúng tên nguồn ghi trên phiếu")
    check.add_argument("--text", type=Path, help="bản văn UTF-8 dùng để đối chiếu các dòng L1, L2…")
    args = parser.parse_args()
    try:
        _run(args, parser)
    except (ValueError, OSError, ai.AIError) as error:
        parser.error(str(error))


def _run(args: argparse.Namespace, parser: argparse.ArgumentParser) -> None:
    if args.command == "fetch":
        from . import places

        places.fetch(PLACES)
        print(f"Đã lưu {PLACES} ({len(places.load(PLACES))} nơi có thể đến)")
    elif args.command == "replay":
        from . import record

        old, new, changed = record.replay(args.folder)
        for place, chance in old["xac_suat"].items():
            print(f"  {place}: lúc ghi {chance:.2%}, chạy lại {new.get(place, 0):.2%}")
        if old["ma_nguon"] != record.CODE:
            print("Mã nguồn đã đổi so với lúc ghi hồ sơ.")
        if changed:
            print(f"CHƯA tái hiện được, phát hiện {len(changed)} khác biệt:\n  " + "\n  ".join(changed[:5]))
            sys.exit(1)
        print("Tái hiện đúng phần báo cáo ngoài chi phí và các hạng đã lưu.")
    elif args.command == "answer":
        question = followup.read((args.folder / "ket_qua.md").read_text(encoding="utf-8"))
        if not question:
            print("Báo cáo không hỏi lại câu nào.")
        elif args.loi_ke.strip():
            print(f"Đã ghi {followup.answer(args.folder, question, args.loi_ke)}. Chạy lại 'neo investigate {args.folder}' để máy dùng câu trả lời.")
        else:
            print(question)
    elif args.command == "grade":
        from . import grade

        told, sheet = grade.read_report(args.folder / args.bao_cao), args.folder / f"cham_{Path(args.bao_cao).stem}.md"
        truth = grade.read_truth(args.folder / grade.ANSWER)
        known = grade.trust(told, grade.read_answers(args.folder / grade.ANSWER))  # đáp án ghi sai thì báo trước khi tốn lượt gọi nào
        assistant = ai.Assistant(DATA / "ai", grade.MODEL, grade.EFFORT)
        text = grade.report(*grade.grade(told, truth, assistant))
        if known:
            text += "\n\n" + grade.trust_report(known)
        sheet.write_text(text + "\n", encoding="utf-8")  # ghi trước, để bước sau có hỏng thì bảng này vẫn còn
        print(text, flush=True)
        more = grade.claims_report(grade.claims(told, args.folder, grade.read_clues(args.folder), assistant))
        sheet.write_text(f"{text}\n\n{more}\n", encoding="utf-8")
        print(f"\n{more}\n\n{assistant.calls} lượt gọi AI mới, khoảng {assistant.cost:.2f} USD theo giá API")
    elif args.command == "audit":
        from .chronicle import audit, notebook

        print(audit.report(notebook.read(args.file)))
    elif args.command == "assess":
        from .chronicle import scoring

        scoring.run(args)
    elif args.command == "timeline":
        from .chronicle import captures, logs, notebook, timeline

        docs = [(name, Path(path)) for name, path in args.doi_chieu]
        if args.mui_gio_anh is not None and not args.media:
            raise ValueError("--mui-gio-anh chỉ áp dụng khi nhập --media")
        if args.xuat_phieu and args.file:
            raise ValueError("--xuat-phieu dùng cùng --media hoặc --nhat-ky")
        if args.media:
            data = captures.read(args.media, args.mui_gio_anh or "")
        else:
            data = logs.read(args.nhat_ky) if args.nhat_ky else notebook.read(args.file)
        if not isinstance(data, dict):
            raise ValueError("cần phiếu Neo phiên bản 1")
        settings = {"target": args.luot, "focus": args.moc, "speed": args.toc_do}
        trial = data | {key: value for key, value in settings.items() if value is not None}
        report = timeline.report(trial, args.source, args.text, documents=docs,
                                 omit_sources=args.tam_bo_nguon, test_families=args.thu_bo_nhom, test_clocks=args.thu_dong_ho)
        if args.xuat_phieu:
            with args.xuat_phieu.open("x", encoding="utf-8") as stream:
                json.dump(data, stream, ensure_ascii=False, indent=2)
                stream.write("\n")
            print(f"Đã lưu phiếu nguồn · {args.xuat_phieu}")
        print(report)
    elif args.command == "chronicle":
        from .chronicle import db, fetch, notebook, years

        if args.step == "wood":
            from .chronicle import wood

            print(wood.report(notebook.read(args.file), args.nam, args.tre))
            return
        if args.step == "check":
            print(notebook.report(notebook.read(args.file), args.source, args.text))
            return
        {"fetch": fetch.main, "years": lambda: years.main([]), "db": db.main}[args.step]()
    else:
        if not PLACES.exists():
            parser.error(f"chưa có {PLACES}, hãy chạy 'uv run neo fetch' trước")
        from . import journal, places, recheck, record, simulate, stress, trip, weigh

        candidates = places.load(PLACES)
        if args.command == "solve":
            case = trip.read_case(args.case)
            answer = trip.solve(case, candidates, DATA)
            asking = args.hoi or args.hoi_bit or args.hoi_huong
            if asking or args.mo_rong:
                from . import clarify

                def compare(plan=None, choice=None):
                    if not answer.pruned:
                        print("Bước lọc 99,5% không bỏ phương án nào. Không cần mở rộng.")
                        if not asking:
                            clarify.show_top(answer.places)
                        return
                    try:
                        with record.offline():
                            expanded = trip.solve(case, candidates, DATA, full_pool=True)
                    except (record.NotRecorded, OSError):
                        print("Chưa thể mở rộng bằng dữ liệu có trên máy. Giữ bảng thường.")
                        if not asking:
                            clarify.show_top(answer.places)
                        return
                    print(clarify.comparison(answer, expanded, plan, choice))

                if asking:
                    clarify.interactive(answer, prefer_bits=args.hoi_bit, ask_direction=args.hoi_huong, compare=compare if args.mo_rong else None)
                else:
                    compare()
                return
            print(trip.report(answer))
            if case.scenarios:
                print("\n" + trip.compare_scenarios(case, candidates, DATA))
            scale = weigh.Scale(answer, candidates, DATA)
            print("\n" + recheck.report(recheck.check(scale)))
            print("\n" + weigh.report(scale))
        elif args.command == "investigate":
            say = partial(print, flush=True)

            def new_ai(cache: Path) -> ai.Assistant:
                assistant = ai.Assistant(cache, args.model, args.nghi or ai.EFFORT, args.tran)
                assistant.blocked = tuple(args.chan)
                if args.ai == "gemini":
                    assistant = gemini.Gemini(cache, args.nghi or gemini.EFFORT, gemini.settings(), searcher=assistant)
                    assistant.total, assistant.blocked = args.tran, tuple(args.chan)
                    if assistant.blocked and assistant.own_search:
                        raise ValueError(gemini.NO_FILTER)
                return assistant

            if args.lan > 1:
                table, text = record.repeat(args.folder, args.ngay_ke, candidates, DATA, new_ai, args.lan, args.nhom, say)
                (args.folder / "do_lech.md").write_text(table + "\n", encoding="utf-8")
                (args.folder / "ket_qua.md").write_text(text, encoding="utf-8")
                print(f"\n{table}\nĐã ghi báo cáo của lượt cuối vào {args.folder / 'ket_qua.md'}")
                return
            assistant = new_ai(DATA / "ai")
            _, text = record.run(args.folder, args.ngay_ke, candidates, DATA, assistant, args.nhom, say)
            target = args.folder / "ket_qua.md"
            target.write_text(text, encoding="utf-8")
            if question := followup.read(text):
                print(f"\nCâu đáng hỏi lại nhất: {question}\nTrả lời bằng: neo answer {args.folder} \"...\"\n")
            print(f"Phần suy nghĩ của máy nằm ở {args.folder / journal.FILE}")
            print(f"Đã ghi {target}, {assistant.calls} lượt gọi AI mới, khoảng {assistant.cost:.2f} USD theo giá API{ai.guessed_cost(assistant)}")
        elif args.command == "stress":
            truth = next((p for p in candidates if p.id == args.dap_an), None)
            if truth is None:
                parser.error(f"không có nơi nào mang mã {args.dap_an}")
            print(stress.report(stress.run(trip.read_case(args.case), truth, candidates, DATA), truth))
        else:
            for even, name in ((False, "NƠI ĐẾN BỐC THEO MỨC NỔI TIẾNG (lạc quan)"), (True, "NƠI ĐẾN BỐC ĐỀU (bi quan)")):
                print(f"{name}\n{simulate.report(simulate.run(candidates, DATA, args.trips, args.seed, even))}\n")
            lies = simulate.run_lies(candidates, DATA, args.trips, args.seed)
            print(simulate.report_lies(lies))


if __name__ == "__main__":
    main()
