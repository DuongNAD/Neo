"""Hai thang 100 cho từng nhận định. Người duyệt đọc nguồn, Neo kiểm phiếu và tính điểm."""

import argparse
import hashlib
import json
import re
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from statistics import median

from . import movement, notebook, timeline

VERSION = "neo-100-v1"
WEIGHTS = {
    "T1": ("Truy vết và chất lượng nguồn", 20),
    "T2": ("Mức trực tiếp", 24),
    "T3": ("Độc lập nguồn", 24),
    "T4": ("Khớp chi tiết", 16),
    "T5": ("Đối chiếu phản chứng", 16),
    "K1": ("Thời gian", 24),
    "K2": ("Không gian và di chuyển", 20),
    "K3": ("Nguồn lực và điều kiện vật chất", 20),
    "K4": ("Trình tự và cơ chế", 20),
    "K5": ("Độ bền khi đổi giả định", 16),
}
AXES = {"T": "Tin cậy", "K": "Khả thi"}
BANDS = {"T": ("rất yếu hoặc bị bác bỏ", "hạn chế", "có căn cứ", "mạnh", "rất mạnh"),
         "K": ("khó khả thi", "cần giả định đáng kể", "có điều kiện", "cao", "rất cao")}


def band(prefix, score):
    if score is None:
        return None
    return BANDS[prefix][sum(score >= n for n in (40, 60, 75, 90))]


def _check(test, message):
    if not test:
        raise ValueError(message)


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _ids(items, allowed, where):
    _check(isinstance(items, list) and all(_text(i) and i in allowed for i in items)
           and len(items) == len(set(items)), f"{where} cần danh sách mã hợp lệ, không lặp")
    return set(items)


@dataclass(frozen=True)
class Question:
    title: str
    refs: set[str]
    criteria: tuple[str, ...]
    blocked: str
    omit: dict
    alternative: str


def prepare(data, sheet):
    """Khóa cùng bộ dữ kiện, phạm vi và phương án cho mọi người chấm."""
    header, views, _ = timeline.build(data)
    base = views[0]
    branches = {v.name: v for v in views}
    _check(isinstance(sheet, dict) and set(sheet) == {"rubric", "questions"}
           and sheet["rubric"] == VERSION and isinstance(sheet["questions"], list)
           and sheet["questions"], "cần bộ câu hỏi " + VERSION)
    questions = {}
    for item in sheet["questions"]:
        _check(isinstance(item, dict) and {"id", "claim", "refs"} <= item.keys()
               <= {"id", "claim", "refs", "scenario", "scope", "via", "omit", "alternative"}, "sai cấu trúc nhận định")
        key = item["id"]
        _check(_text(key) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,31}", key)
               and key not in questions and _text(item["claim"]), "mã hoặc nội dung nhận định thiếu, sai hoặc lặp")
        refs = _ids(item["refs"], base.rows, key)
        _check(refs, f"{key} thiếu mốc đã đối chiếu")
        name = item.get("scenario", "")
        _check(isinstance(name, str) and name in branches, f"{key} không dựng được phương án")
        view = branches[name]
        scope = _ids(item.get("scope", item["refs"]), view.rows, key)
        _check(scope, f"{key} cần mốc để kiểm tra")
        omit = item.get("omit", {})
        _check(isinstance(omit, dict) and set(omit) <= {"K2", "K3"} and all(map(_text, omit.values())),
               f"{key} chỉ được miễn K2 hoặc K3 có lý do")
        blocked = []
        for conflict in view.analysis.conflicts:
            if scope.intersection(conflict.members):
                blocked.append("mâu thuẫn thời gian " + ", ".join(conflict.refs))
        if "via" in item:
            via = item["via"]
            _check(_text(via) and via in scope and view.rows[via].get("routeRole") == "via" and "K2" not in omit,
                   f"{key} cần điểm ghé trong phạm vi và tiêu chí K2")
            journey, _ = movement.assess(data, header, view)
            if journey:
                for trial in journey.tests:
                    if trial.via == via and trial.status == "ruled_out":
                        blocked.append("không kịp qua " + via + " ở tốc độ đã cho")
        criteria = tuple(k for k in WEIGHTS if k not in omit)
        if "alternative" in item:
            _check(_text(item["alternative"]), f"{key} cần nội dung giả thuyết cạnh tranh")
        questions[key] = Question(item["claim"], refs, criteria, " · ".join(blocked), omit, item.get("alternative", ""))
    raw = json.dumps([data, sheet], ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return questions, timeline.families(base), hashlib.sha256(raw.encode()).hexdigest()


def template(questions, fingerprint):
    return {"rubric": VERSION, "input": fingerprint, "reviewer": "",
            "answers": {key: {"support": [], "against": [], "marks": dict.fromkeys(q.criteria)}
                        for key, q in questions.items()}}


def _round(value):
    return int(value + Fraction(1, 2))


def _axis(marks, prefix, cap, blocked):
    keys = [k for k in marks if k.startswith(prefix)]
    total = sum(WEIGHTS[k][1] for k in keys)
    known = sum(WEIGHTS[k][1] for k in keys if marks[k] is not None)
    points = sum(WEIGHTS[k][1] * marks[k][0] for k in keys if marks[k] is not None)

    def normalized(p):
        return min(cap, _round(Fraction(100 * p, 4 * total)))

    low, high = normalized(points), normalized(points + 4 * (total - known))
    # Không coi điểm bị chặn nhưng còn trống là một phiếu đã chấm xong.
    score = low if known == total else None
    if blocked:
        score = low = high = 0
    return {"score": score, "low": low, "high": high, "known": known, "total": total,
            "band": band(prefix, score)}


def _review(q, answer, families, where):
    _check(isinstance(answer, dict) and set(answer) == {"support", "against", "marks"},
           where + " cần support, against và marks")
    support = _ids(answer["support"], q.refs, where)
    against = _ids(answer["against"], q.refs, where)
    _check(not support & against, where + " trùng mã ủng hộ và phản bác")
    marks = answer["marks"]
    _check(isinstance(marks, dict) and set(marks) == set(q.criteria), where + " sai bộ tiêu chí, dùng null khi thiếu")
    for code, entry in marks.items():
        if entry is None:
            continue
        _check(isinstance(entry, list) and len(entry) == 3 and type(entry[0]) is int
               and 0 <= entry[0] <= 4 and _text(entry[2]), f"{where} {code} cần [mức 0–4, [mã], lý do]")
        cited = _ids(entry[1], q.refs, f"{where} {code}")
        _check(cited, f"{where} {code} thiếu dẫn chứng")
        if code == "T5":
            _check(against <= cited, where + " T5 phải xét các phản chứng đã khai")
    n = len({families[code] for code in support})
    cap, limits = 100, []
    effective = dict(marks)
    if not n:
        _check(not any(marks[k] and marks[k][0] for k in marks if k.startswith("T")),
               where + " không có nguồn ủng hộ, để trống điểm T hoặc ghi 0 có lý do")
        limits.append("chưa có nguồn ủng hộ")
    if n == 1:
        cap = 59
        limits.append("một nhóm nguồn, trần T 59")
    if marks["T3"]:
        cited_groups = {families[c] for c in support.intersection(marks["T3"][1])}
        max_level = (0, 1, 3, 4)[min(len(cited_groups), 3)]
        if marks["T3"][0] > max_level:
            effective["T3"] = [max_level, *marks["T3"][1:]]
            limits.append(f"T3 hạ xuống {max_level} theo nhóm nguồn dẫn trong T3")
    if marks["T2"] and marks["T2"][0] <= 1:
        cap = min(cap, 49)
        limits.append("chứng cứ gián tiếp yếu, trần T 49")
    if against:
        cap = min(cap, 49)
        limits.append("còn phản chứng trọng yếu, trần T 49")
    if q.blocked:
        limits.append("K bằng 0 theo điều kiện đang thử · " + q.blocked)
    return {"T": _axis(effective, "T", cap, False), "K": _axis(effective, "K", 100, q.blocked),
            "groups": n, "limits": limits, "effective": effective, "original": answer}


def evaluate(data, sheet, reviews):
    questions, families, fingerprint = prepare(data, sheet)
    reports = {key: {"claim": q.title, "omit": q.omit, "reviews": {}} for key, q in questions.items()}
    seen = set()
    _check(reviews, "cần phiếu đánh giá hoặc --tao-mau")
    for review in reviews:
        _check(isinstance(review, dict) and set(review) == {"rubric", "input", "reviewer", "answers"}
               and review["rubric"] == VERSION and review["input"] == fingerprint,
               "phiếu khác bộ dữ kiện, câu hỏi hoặc phiên bản tiêu chí")
        name = review["reviewer"]
        _check(_text(name) and name.strip().casefold() not in seen, "thiếu hoặc trùng tên người chấm")
        name = name.strip()
        seen.add(name.casefold())
        answers = review["answers"]
        _check(isinstance(answers, dict) and set(answers) == set(questions), f"{name} sai danh sách nhận định")
        for key, q in questions.items():
            reports[key]["reviews"][name] = _review(q, answers[key], families, f"{name} · {key}")
    for key, report in reports.items():
        rows = report["reviews"].values()
        weak = [k for k in ("T3", "T5") if any(r["effective"][k] and r["effective"][k][0] < 2 for r in rows)]
        report["weak"] = weak
        if weak:
            report["challenge"] = questions[key].alternative or (
                "Thử bỏ cả nhóm gốc. Liệu phần còn lại chỉ xác nhận bối cảnh hoặc một phần của nhận định?"
            )
        flags = []
        for prefix in AXES:
            values = [r[prefix]["score"] for r in rows if r[prefix]["score"] is not None]
            report[prefix] = {"n": len(values), "median": median(values) if values else None,
                              "low": min(values, default=None), "high": max(values, default=None)}
            if values and max(values) - min(values) >= 15:
                flags.append(prefix)
        for code in questions[key].criteria:
            levels = [r["effective"][code][0] for r in rows if r["effective"][code]]
            if levels and max(levels) - min(levels) >= 2:
                flags.append(code)
        if len({bool(r["original"]["against"]) for r in rows}) > 1:
            flags.append("phản chứng")
        report["disagreement"] = flags
    return {"rubric": VERSION, "input": fingerprint, "results": reports}


def label(axis):
    if axis["score"] is not None:
        return f'{axis["score"]}/100 ({axis["band"]})'
    if not axis["known"]:
        return "chưa chấm"
    return f'{axis["low"]}–{axis["high"]}/100 (đã chấm {axis["known"]}/{axis["total"]} trọng số)'


def render(result):
    lines = [f'{VERSION} · Điểm theo tiêu chí, không phải xác suất. T và K được giữ riêng.']
    for key, item in result["results"].items():
        lines += ["", key + " · " + item["claim"]]
        for k, reason in item["omit"].items():
            lines.append(f"  Miễn {k} · {reason}")
        for reviewer, row in item["reviews"].items():
            lines.append(f'  {reviewer} · Tin cậy {label(row["T"])} · Khả thi {label(row["K"])} · {row["groups"]} nhóm ủng hộ')
            lines.extend("    " + line for line in row["limits"])
            for code, mark in row["effective"].items():
                detail = f'{mark[0]}/4 [{", ".join(mark[1])}] · {mark[2]}' if mark else "chưa chấm"
                lines.append(f"    {code} {WEIGHTS[code][0]} · {detail}")
        if len(item["reviews"]) > 1:
            for prefix, title in AXES.items():
                stats = item[prefix]
                if stats["n"]:
                    lines.append(f'  {title} · trung vị {stats["median"]:g}/100 · khoảng {stats["low"]}–{stats["high"]}'
                                 f' · {stats["n"]}/{len(item["reviews"])} phiếu đủ điểm')
                else:
                    lines.append(f"  {title} · chưa có phiếu đủ điểm")
        if item["disagreement"]:
            lines.append("  CẦN ĐỐI CHIẾU · " + ", ".join(item["disagreement"]))
        if item["weak"]:
            lines.append("  THỬ PHẢN BIỆN · " + ", ".join(item["weak"]) + " · " + item["challenge"])
    return "\n".join(lines)


def arguments(parser):
    parser.add_argument("case", type=Path, help="phiếu dòng thời gian")
    parser.add_argument("questions", type=Path, help="bộ nhận định cần đánh giá")
    parser.add_argument("reviews", nargs="*", type=Path, help="mỗi người hoặc AI một tệp")
    out = parser.add_mutually_exclusive_group()
    out.add_argument("--tao-mau", type=Path, help="tạo phiếu trống gắn với bộ dữ kiện này")
    out.add_argument("--json", action="store_true", help="xuất báo cáo có cấu trúc")


def run(args):
    data, sheet = map(notebook.read, (args.case, args.questions))
    if args.tao_mau:
        _check(not args.reviews, "không dùng --tao-mau cùng phiếu đã chấm")
        questions, _, fingerprint = prepare(data, sheet)
        with args.tao_mau.open("x", encoding="utf-8") as f:
            json.dump(template(questions, fingerprint), f, ensure_ascii=False, indent=2)
            f.write("\n")
        print("Đã tạo " + str(args.tao_mau))
    else:
        result = evaluate(data, sheet, [notebook.read(path) for path in args.reviews])
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else render(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    arguments(parser)
    try:
        run(parser.parse_args())
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
