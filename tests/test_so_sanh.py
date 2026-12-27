import hashlib
import json
import math
import random
import re
import runpy
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_investigate import GOOD, LOW, NEAR, READINGS, TRIP, TWIN, FakeAI, offline  # noqa: F401
from test_record import go

from neo_timeline import grade, journal, record, roads, weather
from neo_timeline.ai import AIError, Assistant

SCRIPT = Path(__file__).parents[1] / "examples" / "so_sanh.py"
tool = runpy.run_path(str(SCRIPT))
inside = tool["chay"].__globals__  # các hàm đọc biến ở đây; `tool` chỉ là bản sao nên sửa vào đó không có tác dụng
look, score, blend, Goal = tool["look"], tool["score"], tool["blend"], tool["Goal"]
DIRECT, SEARCHING, NEO, AVERAGE, MIXED, MIXED_CUT, ARMS = (tool[x] for x in ("DIRECT", "SEARCHING", "NEO", "AVERAGE", "MIXED", "MIXED_CUT", "ARMS"))
LOADERS = ((weather, weather.load), (roads, roads.load))  # bản thật, vì `offline` thay chúng trong mọi bài thử

CLUES = ("Sáng thuê xe máy đi từ Hà Nội, đi hai người.", "Gần 7h tối mới về tới nhà.")
SECRET = "BIMAT"  # chỉ có trong các file đáp án
TRUTH = """[chuyen]
noi_xa_nhat = "{name}"
ten_khac = ["Tản Viên BIMAT"]
lat = {lat}
lon = {lon}
noi_o_lau_nhat = "{name}"
da_ghe = [{{ten = "{name}", lat = {lat}, lon = {lon}}}]
ngay_chac = true

[[su_viec]]
ma = "di"
loai = "viec"
noi_dung = "cả nhóm đi chơi BIMAT"
"""
SOURCE = 'url = "https://www.goc.vn/bai"\nchan = ["goc.vn", "chep.vn"]\nngay_ke = 2024-03-03\nnam_dang = 2024\nngon_ngu = "vi"\n'


@pytest.fixture(autouse=True)
def awake(monkeypatch):
    monkeypatch.setitem(inside, "GRACE", 0)
    tool["HALTED"].clear()


@pytest.fixture
def data(tmp_path):
    """Thư mục data có danh sách nơi, đường đi, thời tiết, và cả những thứ không được phép chép vào lượt chạy."""
    folder = tmp_path / "data"
    for name in ("roads", "weather", "ai"):
        (folder / name).mkdir(parents=True)
        (folder / name / "cu.json").write_text("{}", encoding="utf-8")
    (folder / "nguon.json").write_text('{"kho": "cũ"}', encoding="utf-8")
    towns = [("Sơn Tây", 21.14, 105.50, "PPLA2", 20), ("Hòa Bình", 20.81, 105.34, "PPLA", 25), ("Phủ Lý", 20.54, 105.91, "PPLA", 5)]
    rows = ["\t".join([str(n), name, "", "", str(lat), str(lon), "", code, *[""] * 8, str(high), "", ""]) for n, (name, lat, lon, code, high) in enumerate(towns, 1)]
    (folder / "places_vn.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")
    return folder


def case(root, name, clues=CLUES, spot=("Núi Ba Vì", 21.06, 105.36), source=SOURCE):
    folder = root / "vu" / name
    folder.mkdir(parents=True)
    for number, text in enumerate(clues, 1):
        (folder / f"{number:02d}.txt").write_text(text, encoding="utf-8")
    (folder / "dap_an.toml").write_text(TRUTH.format(name=spot[0], lat=spot[1], lon=spot[2]), encoding="utf-8")
    (folder / "nguon.toml").write_text(source, encoding="utf-8")
    (folder / "su_that.md").write_text("1. Cả nhóm đi chơi BIMAT\n2. Tối mới về\n", encoding="utf-8")
    return folder


def start(out, data, *folders, more=("--gia",)):
    tool["main"](["chay", str(out), *map(str, folders), "--du-lieu", str(data), *more])


def played(monkeypatch, act=lambda trip, home, opts, run: None):
    """Thay mọi nhánh bằng `act`, để thử riêng phần điều phối. Trả về các lượt đã chạy, theo thứ tự."""
    seen = []

    def arm(trip, home, opts, run):
        seen.append(f"{trip.id}/{home.name}")
        act(trip, home, opts, run)

    monkeypatch.setitem(inside, "WAYS", dict.fromkeys(ARMS, arm))
    monkeypatch.setitem(inside, "ask_again", lambda *_: None)
    return seen


def fail(trip, home, opts, run):
    raise RuntimeError("hỏng ở Núi Ba Vì")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


# --- Cả quy trình bằng AI bịa ---------------------------------------------------------------------------------


def test_the_three_steps_run_end_to_end_blind_and_without_the_answers(tmp_path, data, monkeypatch, capsys):
    out = tmp_path / "kq"
    folders = [case(tmp_path, "t_1"), case(tmp_path, "t_2", ("Bọn mình đi chơi một ngày.",), ("Tràng An", 20.25, 105.89), SOURCE.replace("2024\nngon_ngu = \"vi\"", "2025\nngon_ngu = \"en\""))]
    start(out, data, *folders)
    tool["main"](["cham", str(out)])
    lines = capsys.readouterr().out.splitlines()
    done = [re.fullmatch(r"(t_\d) \| (\w+) \| (xong|hỏi thêm 2 lần|đã chấm) \| \d+ giây \| \d+\.\d\d USD", line) for line in lines]
    ran = [(DIRECT, "xong"), (DIRECT, "hỏi thêm 2 lần"), (SEARCHING, "xong"), (NEO, "xong")]
    assert all(done) and [m.groups() for m in done] == [(t, *x) for jobs in (ran, [(arm, "đã chấm") for arm in sorted(ARMS)]) for t in ("t_1", "t_2") for x in jobs]

    for path in [p for name in ("t_1", "t_2") for p in (out / name).rglob("*") if p.is_file()]:
        assert path.name not in tool["SECRETS"] and str(folders[0].parent) not in (text := path.read_text(encoding="utf-8", errors="ignore"))
        assert SECRET not in text or path.name == "cham.json"  # phiếu chấm có chép lại sự việc thật, và chỉ được viết sau khi chạy xong
    settings = read(out / "t_1" / NEO / "ho_so" / "thiet_lap.json")
    assert settings["chan"] == ["goc.vn", "chep.vn"] and settings["ngay_ke"] == "2024-03-03"
    ranking = read(out / "t_1" / NEO / "noi.json")
    assert ranking == [{k: row[k] for k in ("ten", "lat", "lon", "p")} for row in settings["bang_day_du"]] and len(ranking) > 4
    run = read(out / "t_1" / NEO / "chay.json")
    assert run["luot_ai"] > 5 and run["usd"] == pytest.approx(0.01 * run["luot_ai"], abs=0.006) and run["ma_nguon"] == record.CODE
    assert read(out / "t_1" / NEO / "cham.json")["diem"] == 1 and not (out / "dang_chay.khoa").exists()

    def online(*_, **__):
        raise AssertionError("bước tinh không được hỏi AI hay lên mạng")

    for where, what in ((Assistant, "_call"), (subprocess, "run"), (urllib.request, "urlopen")):
        monkeypatch.setattr(where, what, online)
    for module, load in LOADERS:
        monkeypatch.setattr(module, "load", load)
    tool["main"](["tinh", str(out)])
    assert capsys.readouterr().out.count("\n") == 1
    found, tables = read(out / "so_lieu.json"), (out / "bang.md").read_text(encoding="utf-8")
    assert list(found["nhanh"]) == [DIRECT, AVERAGE, SEARCHING, NEO, "neo_bo_ghep", "neo_bo_mang", "neo_bo_ca_hai", MIXED, MIXED_CUT] and "khong_tinh_lai" not in str(found)
    first, second = (found["vu"][name]["nhanh"] for name in ("t_1", "t_2"))
    assert (first[DIRECT]["hang"], first[DIRECT]["p"]) == (1, 0.45) and (second[DIRECT]["hang"], second[DIRECT]["p"]) == (None, 0)
    assert first[MIXED]["p"] == pytest.approx((first[DIRECT]["p"] + first[NEO]["p"]) / 2)
    assert first["neo_bo_mang"]["p"] == pytest.approx(first[NEO]["p"])  # AI bịa không tra ra trang nào, nên gỡ đi cũng không đổi gì
    assert list(found["vu"]["t_1"]["hoi_lai"]) == ["2", "3"]
    assert {"Bài gốc tiếng en", "Bài gốc tiếng vi", "Đăng trước 2025", "Đăng từ 2025", "Có kể giờ về", "Không kể giờ về"} == set(found["nhom"])
    assert "số liệu bịa" in tables and "| Hỏi thẳng | 1/2, 50% (9–91) |" in tables and "không dùng chung" not in tables
    judged = sum(read(path)["usd"] for path in out.glob("t_*/*/cham.json"))
    assert judged > 0.01 * grade.JUDGES and f"Các câu hỏi thêm của hỏi thẳng tốn 0.04 USD, đã tính vào dòng trung bình nhiều lượt. Ngoài bảng này: {judged:.2f} USD để chấm chuyện." in tables


# --- chay ------------------------------------------------------------------------------------------------------


def test_the_direct_questions_are_word_for_word_the_ones_already_published():
    def print_(*parts):
        return hashlib.sha256(json.dumps(parts, ensure_ascii=False).encode()).hexdigest()[:16]

    # Tính từ kịch bản dùng cho mu_1 tới mu_6. Đổi một chữ là các con số đã công bố không còn so được nữa.
    assert print_(tool["ASK"], tool["STORY"]) == "90a16df4a36d6bcc" and print_(tool["FULL"], tool["SHORT"]) == "ca07bc26c11fcf81"


def test_each_arm_sees_only_the_clues_and_starts_with_empty_caches(tmp_path, data, monkeypatch):
    folder, seen = case(tmp_path, "t_1"), {}
    (folder / "03.jpg").write_bytes(b"anh")
    (folder / "ghi_chu.md").write_text("nháp", encoding="utf-8")
    (folder / "bang_chung").mkdir()
    (data / "roads" / ".dang_ghi_1").write_text("{", encoding="utf-8")

    def look_around(trip, home, opts, run):
        seen[home.name] = sorted(p.relative_to(home).as_posix() for p in home.rglob("*"))

    played(monkeypatch, look_around)
    start(tmp_path / "kq", data, folder)
    bare = ["01.txt", "02.txt", "03.jpg", "data", "data/ai", "data/places_vn.txt"]
    assert seen == {DIRECT: bare, SEARCHING: bare, NEO: sorted([*bare, "data/roads", "data/roads/cu.json", "data/weather", "data/weather/cu.json"])}


def test_a_finished_arm_is_not_run_again_even_when_it_failed(tmp_path, data, monkeypatch, capsys):
    folder, out = case(tmp_path, "t_1"), tmp_path / "kq"
    seen = played(monkeypatch, fail)
    start(out, data, folder, more=("--gia", "--nhanh", NEO))
    printed = capsys.readouterr().out
    assert re.fullmatch(r"t_1 \| neo \| hỏng \| 0 giây\n", printed)  # lời báo lỗi có tên nơi nên chỉ nằm trong file
    run = read(out / "t_1" / NEO / "chay.json")
    assert run["trang_thai"] == "hỏng" and run["ma_thoat"] == 1 and "Núi Ba Vì" in run["loi"] and run["bat_dau"] <= run["ket_thuc"]
    start(out, data, folder, more=("--gia", "--nhanh", NEO))
    assert seen == ["t_1/neo"] and capsys.readouterr().out == "t_1 | neo | đã có kết quả, bỏ qua\n"


def test_a_rerun_is_kept_beside_the_first_result_and_out_of_the_tables(tmp_path, data, monkeypatch, capsys):
    folder, out = case(tmp_path, "t_1"), tmp_path / "kq"

    def direct(trip, home, opts, run):
        rows = [{"ten": "Ba Vì", "lat": 21.06, "lon": 105.36, "p": 0.6 if run["chay_lai"] else 0.2}]
        (home / "noi.json").write_text(json.dumps(rows), encoding="utf-8")

    seen = played(monkeypatch, direct)
    start(out, data, folder, more=("--gia", "--chay-lai", DIRECT))
    assert not seen and "chưa có lượt đầu nên không chạy lại" in capsys.readouterr().out
    start(out, data, folder, more=("--gia", "--nhanh", DIRECT))
    first = (out / "t_1" / DIRECT / "chay.json").read_bytes()
    for _ in range(2):
        start(out, data, folder, more=("--gia", "--chay-lai", DIRECT))
    assert seen == ["t_1/hoi_thang", "t_1/hoi_thang.lai_1", "t_1/hoi_thang.lai_2"] and (out / "t_1" / DIRECT / "chay.json").read_bytes() == first
    assert [read(out / "t_1" / name / "chay.json")["chay_lai"] for name in (DIRECT, f"{DIRECT}.lai_1", f"{DIRECT}.lai_2")] == [False, True, True]
    found = tool["collect"](out)
    assert found["nhanh"][DIRECT]["n"] == 1 and found["vu"]["t_1"]["nhanh"][DIRECT]["p"] == 0.2
    assert [r["p"] for r in found["vu"]["t_1"]["chay_lai"].values()] == [0.6, 0.6]


def test_the_stop_file_lets_the_running_case_finish_and_opens_no_other(tmp_path, data, monkeypatch, capsys):
    out, folders = tmp_path / "kq", [case(tmp_path, "t_1"), case(tmp_path, "t_2")]
    seen = played(monkeypatch, lambda *_: (out / "DUNG").touch())
    start(out, data, *folders)
    assert seen == [f"t_1/{arm}" for arm in ARMS] and "Có file DUNG" in capsys.readouterr().out
    (out / "DUNG").unlink()
    played(monkeypatch)
    start(out, data, *folders)
    assert all((out / "t_2" / arm / "chay.json").exists() for arm in ARMS)


def test_three_failures_in_a_row_stop_everything_to_save_the_other_blind_cases(tmp_path, data, monkeypatch, capsys):
    seen = played(monkeypatch, fail)
    with pytest.raises(SystemExit):
        start(tmp_path / "kq", data, case(tmp_path, "t_1"), case(tmp_path, "t_2"))
    assert seen == [f"t_1/{arm}" for arm in ARMS] and "3 lượt liền đều hỏng" in capsys.readouterr().err
    assert not (tmp_path / "kq" / "t_2").exists() and not (tmp_path / "kq" / "dang_chay.khoa").exists()


def test_a_run_cut_short_is_not_a_result_and_is_counted_when_done_again(tmp_path, data, monkeypatch):
    folder, out = case(tmp_path, "t_1"), tmp_path / "kq"

    def interrupted(*_):
        tool["HALTED"].set()  # Ctrl-C giết luôn lượt AI đang chạy, nên nhánh này báo hỏng ngay sau đó
        raise RuntimeError("lượt AI bị giết")

    played(monkeypatch, interrupted)
    start(out, data, folder)
    assert [p.name for p in (out / "t_1").iterdir()] == [DIRECT] and not (out / "t_1" / DIRECT / "chay.json").exists()
    played(monkeypatch)
    start(out, data, folder)
    assert (out / "t_1" / DIRECT / "chay.json").exists() and (out / "t_1" / f"{DIRECT}.do_dang_1" / "01.txt").exists()
    assert tool["collect"](out)["vu"]["t_1"]["bi_ngat"] == 1


def test_only_one_command_works_in_a_folder_at_a_time(tmp_path, data, monkeypatch, capsys):
    out, seen = tmp_path / "kq", played(monkeypatch)
    out.mkdir()
    (out / "dang_chay.khoa").touch()
    with pytest.raises(SystemExit):
        start(out, data, case(tmp_path, "t_1"))
    assert not seen and "đang có lệnh khác chạy" in capsys.readouterr().err and (out / "dang_chay.khoa").exists()


def test_one_broken_case_does_not_stop_the_others_and_its_error_stays_in_a_file(tmp_path, data, monkeypatch, capsys):
    out, work = tmp_path / "kq", inside["run_arm"]
    played(monkeypatch)

    def broken(trip, *rest):
        if trip.id == "t_1":
            raise KeyError("Núi Ba Vì")
        return work(trip, *rest)

    monkeypatch.setitem(inside, "run_arm", broken)
    start(out, data, case(tmp_path, "t_1"), case(tmp_path, "t_2"))
    printed = capsys.readouterr().out
    assert "t_1 | - | lỗi ngoài dự tính (KeyError)" in printed and "Ba Vì" not in printed and "Núi Ba Vì" in (out / "loi.log").read_text(encoding="utf-8")
    assert all((out / "t_2" / arm / "chay.json").exists() for arm in ARMS)


def test_changed_clues_or_a_mix_of_real_and_fake_runs_are_refused(tmp_path, data, monkeypatch, capsys):
    folder, out = case(tmp_path, "t_1"), tmp_path / "kq"
    monkeypatch.setattr(shutil, "which", lambda _: "claude")
    seen = played(monkeypatch)
    start(out, data, folder, more=("--gia", "--nhanh", DIRECT))
    with pytest.raises(SystemExit):
        start(out, data, folder, more=("--nhanh", NEO))
    assert "không trộn hai loại" in capsys.readouterr().err
    (folder / "su_that.md").write_text("1. Đã sửa\n", encoding="utf-8")  # đáp án thì được sửa, nhưng bảng phải nói ra
    start(out, data, folder, more=("--gia", "--nhanh", NEO))
    assert "Đáp án hoặc thông tin nguồn đã sửa sau khi chạy lần đầu: t_1." in "\n".join(tool["notes"](tool["collect"](out)))
    (folder / "02.txt").write_text("Trưa đã về.", encoding="utf-8")
    with pytest.raises(SystemExit):
        start(out, data, folder, more=("--gia", "--nhanh", SEARCHING))
    assert "manh mối đã khác lần chạy trước" in capsys.readouterr().err and seen == ["t_1/hoi_thang", "t_1/neo"]


@pytest.mark.parametrize(
    "spoil, said",
    [
        (lambda f: (f / "ghi_chu_ba_vi.txt").write_text("nháp", encoding="utf-8"), "không được đánh số"),
        (lambda f: (f / "nguon.toml").write_text(SOURCE.replace('"goc.vn"', '"https://goc.vn/bai"'), encoding="utf-8"), "danh sách tên miền"),
        (lambda f: (f / "nguon.toml").write_text(SOURCE.replace('"goc.vn", ', ""), encoding="utf-8"), "không nằm trong các tên miền bị chặn"),
        (lambda f: (f / "nguon.toml").write_text(SOURCE.replace("2024-03-03", '"hôm qua"'), encoding="utf-8"), "ngay_ke"),
        (lambda f: (f / "dap_an.toml").write_text("[chuyen]\nnoi_xa_nhat = Ba Vì", encoding="utf-8"), "dap_an.toml không đọc được"),
        (lambda f: (f / "dap_an.toml").write_text('[chuyen]\nnoi_xa_nhat = "Ba Vì"', encoding="utf-8"), "còn thiếu lat, lon"),
        (lambda f: (f / "dap_an.toml").write_text(TRUTH.format(name="Ba Vì", lat=105.36, lon=21.06), encoding="utf-8"), "nằm ngoài Việt Nam"),
        (lambda f: (f / "su_that.md").unlink() or (f / "dap_an.toml").write_text(TRUTH.format(name="Ba Vì", lat=21, lon=105).split("[[")[0], encoding="utf-8"), "[[su_viec]]"),
        (lambda f: [p.unlink() for p in f.glob("0*")], "không có manh mối"),
    ],
)
def test_every_case_is_checked_before_money_is_spent_and_the_complaint_stays_blind(tmp_path, data, monkeypatch, capsys, spoil, said):
    seen, good, bad = played(monkeypatch), case(tmp_path, "t_1"), case(tmp_path, "t_2")
    spoil(bad)
    with pytest.raises(SystemExit):
        start(tmp_path / "kq", data, good, bad)
    error = capsys.readouterr().err
    assert not seen and "\nt_2: " in error and said in error and not re.search("Ba Vì|ba_vi|BIMAT|goc.vn", error)


def test_nothing_starts_without_claude_or_with_two_cases_of_one_name(tmp_path, data, monkeypatch, capsys):
    seen, folder = played(monkeypatch), case(tmp_path, "t_1")
    monkeypatch.setattr(shutil, "which", lambda _: None)
    with pytest.raises(SystemExit):
        start(tmp_path / "kq", data, folder, case(tmp_path / "khac", "t_1"), more=())
    error = capsys.readouterr().err
    assert not seen and "không thấy lệnh 'claude'" in error and "t_1: hai thư mục cùng tên" in error


def answered(places, **more):
    """Dòng kết quả mà lệnh `claude` in ra."""
    return SimpleNamespace(stdout=json.dumps({"type": "result", "structured_output": {"noi": places} | more, "total_cost_usd": 0.25}), stderr="")


def test_direct_arms_ask_once_and_only_the_web_arm_may_search_past_the_ban(tmp_path, data, monkeypatch):
    folder, out, calls = case(tmp_path, "t_1"), tmp_path / "kq", []
    (folder / "03.jpg").write_bytes(b"anh")
    guess = {"ten": "Ba Vì", "lat": 21.06, "lon": 105.36, "phan_tram": 60}

    def claude(command, *, input, timeout, cwd, **_):
        calls.append((command, input, timeout, [p.name for p in Path(cwd).iterdir()]))
        if "Lượt suy luận số 3" in input:
            raise subprocess.TimeoutExpired("claude", timeout)
        scenes = [{"gio": "8h", "o_dau": "trên đường", "lam_gi": "Chạy xe.", "vi_sao": "đoán"}]
        return answered([guess], canh=scenes, tai_sao=["Đi sớm."])

    monkeypatch.setattr(shutil, "which", lambda _: "claude")
    monkeypatch.setattr(subprocess, "run", claude)
    start(out, data, folder, more=("--nhanh", DIRECT, "--nhanh", SEARCHING, "--tran", "3", "--model", "m", "--nghi", "low"))
    calls[1:3] = sorted(calls[1:3], key=lambda call: call[1])  # hai câu hỏi thêm chạy cùng lúc nên câu nào tới trước cũng được
    (main, *_), (second, *_), (third, *_), (web, *_) = calls
    flags = [dict(zip(command, command[1:])) for command in (main, second, third, web)]
    assert [f["--tools"] for f in flags] == ["Read"] * 3 + ["WebSearch,WebFetch"] and {(f["--model"], f["--effort"]) for f in flags} == {("m", "low")}
    assert [f["--max-budget-usd"] for f in flags] == ["3", "0.6", "0.6", "3"]  # một câu hỏi được tiêu bằng cả một vụ của Neo
    assert "--disallowedTools" not in main and "goc.vn" in flags[3]["--disallowedTools"] and "chep.vn" in flags[3]["--disallowedTools"]
    asked = tool["ASK"].format(day="2024-03-03", clues="\n".join(f"- {c}" for c in CLUES), story=tool["STORY"], n=1)
    assert calls[0][1] == asked + "\nẢnh 1: ./anh_1.jpg" and calls[3][1] == asked + tool["SEARCH"]
    assert calls[1][1] == tool["ASK"].format(day="2024-03-03", clues="\n".join(f"- {c}" for c in CLUES), story="", n=2) + "\nẢnh 1: ./anh_1.jpg"
    assert [c[2] for c in calls] == [1800] * 4 and [c[3] for c in calls] == [["anh_1.jpg"]] * 3 + [[]]

    runs = [read(out / "t_1" / arm / "chay.json") for arm in (DIRECT, SEARCHING)]
    assert [(r["trang_thai"], r["usd"], r["luot_ai"], r["manh_moi_khong_dua"], r["model"], r["nghi"]) for r in runs] == [("xong", 0.25, 1, 0, "m", "low"), ("xong", 0.25, 1, 1, "m", "low")]
    assert read(out / "t_1" / DIRECT / "noi.json") == [{"ten": "Ba Vì", "lat": 21.06, "lon": 105.36, "p": 0.6}]
    extra = read(out / "t_1" / DIRECT / "them.json")  # hai câu hỏi thêm có hỏng cũng không làm hỏng nhánh, và tiền của chúng ghi riêng
    assert extra["luot"]["2"][0]["p"] == 0.6 and "1800 giây" in extra["luot"]["3"]["loi"] and extra["usd"] == 0.25
    assert not (out / "t_1" / SEARCHING / "them.json").exists()
    report = (out / "t_1" / DIRECT / "bao_cao.md").read_text(encoding="utf-8")
    assert "### Kịch bản 1: Ba Vì" in report and "- **8h**, trên đường: Chạy xe. Vì: đoán" in grade.told(report) and "- Đi sớm." in grade.told(report)


def neo_cli(log, code=0, **files):
    """Lệnh `neo investigate` giả: ghi nhật ký và các file như lệnh thật rồi thoát."""
    calls = []

    def run(command, *, cwd, stdout, **_):
        calls.append((command, cwd))
        stdout.write(log.encode())
        for name, text in files.items():
            path = cwd / {"ho_so": "ho_so/thiet_lap.json", "ket_qua": "ket_qua.md", "suy_nghi": journal.FILE}[name]
            path.parent.mkdir(exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return SimpleNamespace(returncode=code)

    return run, calls


def test_the_neo_arm_is_the_real_command_in_its_own_folder(tmp_path, data, monkeypatch):
    folder, out = case(tmp_path, "t_1"), tmp_path / "kq"
    table = [{"id": "a", "ten": "Ba Vì", "lat": 21.06, "lon": 105.36, "p": 0.7}, {"id": "b", "ten": "Tam Đảo", "lat": 21.46, "lon": 105.64, "p": 0.3}]
    run, calls = neo_cli("vòng 1\n\nĐã ghi, 31 lượt gọi AI mới, khoảng 1.87 USD theo giá API\n", ho_so=json.dumps({"ma_nguon": "m1", "bang_day_du": table}), ket_qua="# Báo cáo\n")
    monkeypatch.setattr(shutil, "which", lambda _: "claude")
    monkeypatch.setattr(subprocess, "run", run)
    start(out, data, folder, more=("--nhanh", NEO, "--tran", "2.5", "--model", "m", "--nghi", "low"))
    [(command, cwd)] = calls
    assert command[0] == sys.executable and " ".join(command[1:]) == "-m neo_timeline.cli investigate . --ngay-ke 2024-03-03 --tran 2.5 --model m --nghi low --chan goc.vn --chan chep.vn"
    home = out / "t_1" / NEO
    found = read(home / "chay.json")
    assert cwd == home.resolve() and (found["trang_thai"], found["luot_ai"], found["usd"], found["ma_nguon"]) == ("xong", 31, 1.87, "m1") and "usd_it_nhat" not in found
    assert read(home / "noi.json") == [{k: v for k, v in row.items() if k != "id"} for row in table] and (home / "bao_cao.md").read_text(encoding="utf-8") == "# Báo cáo\n"
    assert not list(home.glob("*.log.txt")) and sorted(p.name for p in home.glob("*.txt")) == ["01.txt", "02.txt"]  # nhật ký mà đuôi .txt thì Neo đọc nó như manh mối


def test_a_crashed_neo_run_keeps_its_log_and_the_money_it_is_known_to_have_spent(tmp_path, data, monkeypatch, capsys):
    folder, out = case(tmp_path, "t_1"), tmp_path / "kq"
    thoughts = "### Lượt 1 (0.20 USD)\n\n### Lượt 2\n\n### Lượt 3 (0.35 USD)\n"
    run, _ = neo_cli("Traceback ở Núi Ba Vì\nKeyError\n", code=3, suy_nghi=thoughts)
    monkeypatch.setattr(shutil, "which", lambda _: "claude")
    monkeypatch.setattr(subprocess, "run", run)
    start(out, data, folder, more=("--nhanh", NEO))
    found = read(out / "t_1" / NEO / "chay.json")
    assert (found["trang_thai"], found["ma_thoat"], found["luot_ai"], found["usd"], found["usd_it_nhat"]) == ("hỏng", 3, 3, pytest.approx(0.55), True)
    assert "KeyError" in found["loi"] and "KeyError" in (out / "t_1" / NEO / "nhat_ky.log").read_text(encoding="utf-8")
    assert "Ba Vì" not in capsys.readouterr().out and not (out / "t_1" / NEO / "noi.json").exists()


# --- cham ------------------------------------------------------------------------------------------------------


@pytest.fixture
def written(tmp_path, data, monkeypatch):
    """Một vụ đã chạy xong hai nhánh hỏi thẳng bằng AI bịa, chưa chấm. Kèm danh sách mọi câu hỏi mà người chấm nhận được."""
    out, heard, answer = tmp_path / "kq", [], inside["Fake"]._call
    start(out, data, case(tmp_path, "t_1"), more=("--gia", "--nhanh", DIRECT, "--nhanh", SEARCHING))
    monkeypatch.setattr(inside["Fake"], "_call", lambda self, prompt, *rest: heard.append(prompt) or answer(self, prompt, *rest))
    return out, heard


def test_judges_are_not_told_which_arm_they_read_and_each_arm_is_graded_once(written, monkeypatch, capsys):
    (out, heard), given = written, []
    assert "Hỏi thẳng AI có tra mạng" in (out / "t_1" / SEARCHING / "bao_cao.md").read_text(encoding="utf-8")
    for name in ("grade", "claims"):
        monkeypatch.setattr(grade, name, lambda text, *rest, real=getattr(grade, name): given.append(text) or real(text, *rest))
    tool["main"](["cham", str(out)])
    assert len(given) == 4 and all(text.startswith("\n| Nơi | Khả năng |") for text in given)  # dòng tiêu đề gọi tên nhánh không tới tay `grade`
    assert len(heard) >= grade.JUDGES and all("Kịch bản 1: Núi Ba Vì" in prompt for prompt in heard)
    assert not any(re.search(r"hỏi thẳng|hoi_thang|tra mạng|không qua Neo|t_1", prompt, re.IGNORECASE) for prompt in heard)
    marks = read(out / "t_1" / DIRECT / "cham.json")
    assert (marks["trang_thai"], marks["diem"], marks["model"]) == ("đã chấm", 1, grade.MODEL) and marks["y"]["khang_dinh"]["tong"] + marks["y"]["doan"]["tong"] == marks["y"]["moi"]
    asked = len(heard)
    capsys.readouterr()
    tool["main"](["cham", str(out)])
    assert len(heard) == asked and capsys.readouterr().out == ""


def test_an_arm_without_a_story_counts_as_zero_and_is_shown_apart(written):
    out, _ = written
    (out / "t_1" / DIRECT / "bao_cao.md").write_text("| Nơi | Khả năng |\n\n## Tại sao\n\n- Đi sớm.\n", encoding="utf-8")
    (out / "t_1" / SEARCHING / "bao_cao.md").unlink()  # lượt hỏng giữa chừng thì không có cả file này
    tool["main"](["cham", str(out)])
    assert read(out / "t_1" / DIRECT / "cham.json") == {"trang_thai": "không có câu chuyện", "diem": 0, "usd": 0} and not (out / "t_1" / SEARCHING / "cham.json").exists()
    totals = tool["collect"](out)["nhanh"]
    assert [(totals[arm]["chuyen"], totals[arm]["n_chuyen"], totals[arm]["khong_chuyen"], totals[arm]["chuyen_khi_co"]) for arm in (DIRECT, SEARCHING)] == [(0, 1, 1, None)] * 2


def test_a_judge_who_cannot_answer_leaves_the_arm_for_the_next_try(written, monkeypatch, capsys):
    out, _ = written
    with monkeypatch.context() as down:
        down.setattr(inside["Fake"], "_call", lambda *_: (_ for _ in ()).throw(AIError("hết hạn mức")))
        tool["main"](["cham", str(out)])
    assert "chưa chấm xong" in capsys.readouterr().out and not list(out.glob("t_1/*/cham.json"))
    assert tool["collect"](out)["nhanh"][DIRECT]["n_chuyen"] == 0  # chưa chấm thì để ngoài mẫu số, không phải 0 điểm
    tool["main"](["cham", str(out)])
    assert len(list(out.glob("t_1/*/cham.json"))) == 2


def test_grading_still_works_when_grade_has_no_claims_yet(written, monkeypatch, capsys):
    out, _ = written
    monkeypatch.delattr(grade, "claims", raising=False)
    tool["main"](["cham", str(out)])
    assert "chưa có hàm claims" in capsys.readouterr().out
    assert read(out / "t_1" / DIRECT / "cham.json")["y"] is None and "Chưa có số liệu về các ý mới" in "\n".join(tool["notes"](tool["collect"](out)))


# --- tinh: chấm một bảng xếp hạng ----------------------------------------------------------------------------------

HERE = Goal(frozenset({"ba vi", "nui ba vi"}), 21.06, 105.36)  # 0,1 độ vĩ là 11 km
AWAY = Goal(frozenset({"trang an"}), 20.25, 105.89)


def row(name, p, north=0.0, lat=21.06, lon=105.36):
    return {"ten": name, "lat": lat + north, "lon": lon, "p": p}


OTHER = {"lat": 21.46, "lon": 105.64}  # Tam Đảo


@pytest.mark.parametrize(
    "name, same",
    [
        ("Vườn quốc gia Ba Vì", "Núi Ba Vì (Hà Nội)"), ("BA VI – đỉnh Vua", "Ba Vì, Hà Nội"), ("Ba Vi National Park", "Ba Vì"), ("Đray-Nur", "Thác Dray Nur (xã Dray Sáp)"),
        ("Vinh Moc tunnels", "Địa đạo Vịnh Mốc"), ("Khu du lịch sinh thái Tràng An", "Tràng An - Bái Đính"), ("Thác Pongour", "Pongour Falls"), ("(Khu) Tràng An", "Tràng An"),
    ],
)
def test_names_are_compared_without_accents_brackets_and_generic_words(name, same):
    assert tool["core"](name) == tool["core"](same)


@pytest.mark.parametrize("name, other", [("Núi Trầm", "Hồ Trầm"), ("Hồ Tây", "Tây Hồ"), ("Hang Múa", "Múa rối"), ("Phong Nha", "Kẻ Bàng"), ("Biển Hồ", "Biển Đông")])
def test_a_name_is_not_cut_down_to_one_common_syllable(name, other):
    assert tool["core"](name) != tool["core"](other)


def test_a_place_is_right_by_distance_or_by_name_and_doubtful_when_the_two_disagree():
    def right(entry, **decided):
        return tool["is_truth"](entry, (HERE,), {tool["tag"](entry): v for v in decided.values()})

    assert right(row("Đền Thượng", 1, 0.04)) is True and right(row("Đền Thượng", 1, 0.05)) is False  # 4,4 km và 5,6 km
    assert right(row("Vườn quốc gia Ba Vì", 1, 0.17)) is True  # 18,9 km
    far = row("Vườn quốc gia Ba Vì", 1, 0.19)  # 21,1 km
    assert right(far) is None and right(far, xem=True) is True and right(far, xem=False) is False
    assert right(row("Tam Đảo", 1, 0.19), xem=True) is False  # quyết định tay chỉ dùng cho các nơi trùng tên


def test_the_truth_gets_the_sum_of_its_rows_and_ranks_below_only_likelier_places():
    table = [row("Tam Đảo", 0.3, **OTHER), row("Đền Thượng", 0.2, 0.04), row("Ba Vì", 0.1, 0.1), row("Hồ Tây", 0.29, lat=21.05, lon=105.82), row("Côn Sơn", 0.11, lat=21.15, lon=106.4)]
    found = look(table, (HERE,), {})
    assert found["p"] == pytest.approx(0.3) and found["hang"] == 1 and found["dau"]  # ngang nhau thì không đẩy nơi thật xuống
    assert not found["dong_dau"] and found["trong_10"] and found["brier"] == pytest.approx(0.49) and found["log"] == pytest.approx(math.log(0.3))
    assert [look([row("Tam Đảo", x, **OTHER), row("Ba Vì", 0.35), row("Đền Thượng", 0.1, 0.04)], (HERE,), {})["hang"] for x in (0.45, 0.46)] == [1, 2]  # 0,35 + 0,1 trên máy nhỏ hơn 0,45 một chút
    table[1]["p"] = 0.15
    table[3]["p"] = 0.34
    found = look(table, (HERE,), {})
    assert (found["hang"], found["dau"], found["ba"], found["brier"]) == (3, False, True, pytest.approx(0.34**2)) and found["dau_bang"][0]["noi"] == "Hồ Tây (21.050, 105.820)"


def test_one_place_written_twice_pushes_the_truth_down_once():
    table = [row("Tam Đảo", 0.3, **OTHER), row("Thị trấn Tam Đảo", 0.25, **OTHER), row("Tam Đảo", 0.22, lat=20.0, lon=105.64), row("Ba Vì", 0.2)]
    assert look(table[:2] + table[3:], (HERE,), {})["hang"] == 2 and look(table, (HERE,), {})["hang"] == 3  # nơi thứ ba cùng tên mà cách 160 km


@pytest.mark.parametrize("table", [None, [], [row("Ba Vì", 0)]])
def test_a_missing_ranking_is_wrong_with_probability_zero(table):
    found = look(table, (HERE,), {})
    assert (found["p"], found["hang"], found["dau"], found["ba"], found["trong_25"], found["trong_80"]) == (0, None, False, False, False, False)
    assert found["log"] == math.log(0.005) and found["brier"] is None and found["co_80"] is None
    assert look([row("Ba Vì", 0.001), row("Tam Đảo", 0.9, **OTHER)], (HERE,), {})["log"] == math.log(0.005)


def test_the_80_percent_group_includes_the_row_that_reaches_it():
    def group(*chances):
        rows = [row(f"Nơi {n}", p, lat=20 + n / 10) for n, p in enumerate(chances)]
        found = look([*rows, row("Ba Vì", 0.05)], (HERE,), {})
        return found["trong_80"], found["co_80"], found["du_80"]

    assert group(0.5, 0.3, 0.1) == (False, 2, True) and group(0.7, 0.1, 0.1) == (False, 2, True)  # 0,7 + 0,1 lệch 0,8 một chút vì số máy
    assert group(0.5, 0.2, 0.1) == (False, 3, True) and group(0.5, 0.2) == (True, 3, False)


def test_a_direct_answer_over_100_percent_is_scaled_and_one_below_keeps_its_gap():
    over, under = look([row("Ba Vì", 0.9), row("Tam Đảo", 0.6, **OTHER)], (HERE,), {}), look([row("Ba Vì", 0.4), row("Tam Đảo", 0.3, **OTHER)], (HERE,), {})
    assert over["p"] == pytest.approx(0.6) and under["p"] == pytest.approx(0.4) and not under["du_80"]


def test_nearby_misses_and_the_place_stayed_longest_are_scored_apart():
    table = [row("Tràng An", 0.5, lat=20.25, lon=105.89), row("Ba Vì", 0.4)]
    found = score(table, (HERE, AWAY), {})
    assert (found["dau"], found["hang"], found["dau_rong"], found["hang_rong"], found["p_rong"]) == (False, 2, True, 1, pytest.approx(0.9))
    near = [look([row("Suối Hai", 0.9, north), row("Ba Vì", 0.05)], (HERE,), {}) for north in (0.08, 0.2, 0.25)]  # 8,9 km, 22 km và 28 km
    assert [(f["dau"], f["trong_10"], f["trong_25"]) for f in near] == [(False, True, True), (False, False, True), (False, False, False)]


def test_doubtful_places_are_listed_and_counted_wrong_until_someone_decides(tmp_path, data, monkeypatch, capsys):
    folder, out = case(tmp_path, "t_1"), tmp_path / "kq"
    rows = [row("Ba Vì", 0.7, 0.5), row("Tam Đảo", 0.2, **OTHER)]
    played(monkeypatch, lambda trip, home, opts, run: (home / "noi.json").write_text(json.dumps(rows), encoding="utf-8"))
    start(out, data, folder, more=("--gia", "--nhanh", DIRECT))
    before = tool["collect"](out)
    assert before["vu"]["t_1"]["nhanh"][DIRECT]["p"] == 0 and "| t_1 | Hỏi thẳng | Ba Vì (21.560, 105.360) |" in "\n".join(tool["case_tables"](before))
    (out / "xem_tay.json").write_text('{"t_1": {"Ba Vì (21.560, 105.360)": true}}', encoding="utf-8")
    after = tool["collect"](out)
    assert after["vu"]["t_1"]["nhanh"][DIRECT]["p"] == 0.7 and "Cần xem tay" not in "\n".join(tool["case_tables"](after))
    (out / "xem_tay.json").write_text("{", encoding="utf-8")
    capsys.readouterr()
    with pytest.raises(SystemExit):
        tool["main"](["tinh", str(out)])
    assert "không phải JSON" in capsys.readouterr().err


def test_the_longest_stop_is_found_by_name_among_the_places_visited(tmp_path):
    folder = case(tmp_path, "t_1")
    main, longest = tool["read_goals"](folder)
    assert longest is main and main.names == {"ba vi", "nui ba vi", "tan vien bimat"}
    text = (folder / "dap_an.toml").read_text(encoding="utf-8").replace('noi_o_lau_nhat = "Núi Ba Vì"', 'noi_o_lau_nhat = "Làng cổ Đường Lâm"')
    (folder / "dap_an.toml").write_text(text, encoding="utf-8")
    assert tool["read_goals"](folder) == (main, None)
    (folder / "dap_an.toml").write_text(text.replace("da_ghe = [", 'da_ghe = [{ten = "Đường Lâm (Sơn Tây)", lat = 21.15, lon = 105.47}, '), encoding="utf-8")
    assert (tool["read_goals"](folder)[1].lat, tool["read_goals"](folder)[1].lon) == (21.15, 105.47)


# --- tinh: trộn hai bảng ------------------------------------------------------------------------------------------


def shares(table):
    return {r["ten"]: r["p"] for r in table}


def test_the_mixture_halves_both_lists_and_joins_the_same_place():
    direct = [row("Đền Thượng", 0.5, 0.04), row("Tam Đảo", 0.2, **OTHER), row("Đồ Sơn", 0.1, lat=20.7, lon=106.8)]  # còn 20% không gán cho nơi nào
    neo = [row("Ba Vì", 0.6), row("Thị trấn Tam Đảo", 0.3, lat=21.0, lon=105.64), row("Hồ Tây", 0.1, lat=21.05, lon=105.82)]
    mixed = shares(blend(direct, neo))  # hai nơi sát nhau, hai nơi trùng tên dù cách 51 km, và hai nơi chỉ một bên nêu
    assert mixed == pytest.approx({"Ba Vì": 0.55, "Thị trấn Tam Đảo": 0.25, "Hồ Tây": 0.05, "Đồ Sơn": 0.05}) and sum(mixed.values()) == pytest.approx(0.9)
    half = [shares(blend(*pair)) for pair in ((direct, None), (None, direct))]  # một bên hỏng thì phần của bên đó là "nơi khác"
    assert half == [pytest.approx({"Đền Thượng": 0.25, "Tam Đảo": 0.1, "Đồ Sơn": 0.05})] * 2 and blend(None, None) == []


def test_each_row_is_joined_once_and_by_name_before_distance():
    summit, park = row("Đền Thượng", 0.5), row("Vườn quốc gia Ba Vì", 0.2, 0.01)
    assert shares(blend([row("Ba Vì", 0.4)], [summit, row("Núi Ba Vì", 0.3, 0.03)])) == pytest.approx({"Đền Thượng": 0.25, "Núi Ba Vì": 0.35})
    assert shares(blend([row("Ba Vì", 0.4), park], [row("Núi Ba Vì", 0.3, 0.03)])) == pytest.approx({"Ba Vì": 0.2, "Núi Ba Vì": 0.25})


def test_the_truth_always_gets_the_average_of_the_two_lists():
    goals, direct, neo = (HERE,), [row("Ba Vì", 0.7, 0.5)], [row("Ba Vì", 0.4), row("Đầm Long", 0.3, 0.07)]  # bản hỏi thẳng ghi toạ độ lệch 56 km

    def share(decided):
        return look(blend(direct, neo, lambda r: tool["is_truth"](r, goals, decided)), goals, decided)

    assert share({})["p"] == pytest.approx(0.2) and share({})["xem_tay"] == ["Ba Vì (21.560, 105.360)"]
    assert share({"Ba Vì (21.560, 105.360)": True})["p"] == pytest.approx(0.55)
    edge = look(blend([row("Đền Hạ", 0.6, 0.04)], neo[1:], lambda r: tool["is_truth"](r, goals, {})), goals, {})  # cách nhau 3,3 km, một nơi trong 5 km, một nơi ngoài
    assert edge["p"] == pytest.approx(0.3)


# --- tinh: thống kê -------------------------------------------------------------------------------------------------


def test_the_sign_test_matches_hand_counts():
    assert [tool["sign_test"](*pair) for pair in ((5, 0), (0, 5), (8, 1), (3, 3), (0, 0))] == [0.0625, 0.0625, 0.0390625, 1.0, 1.0]


def test_wilson_intervals_match_known_values():
    pairs = [((0, 10), (0, 0.2775)), ((10, 10), (0.7225, 1)), ((5, 10), (0.2366, 0.7634)), ((0, 0), (0, 1))]
    assert all(tool["wilson"](*given) == pytest.approx(wanted, abs=1e-4) for given, wanted in pairs)
    assert tool["share"](7, 10) == "7/10, 70% (40–89)" and tool["share"](0, 0) == "–"


def test_the_bootstrap_agrees_with_the_binomial_and_does_not_depend_on_the_moment():
    # Trung bình của một lần bốc là k/10 với k theo nhị thức(10; 0,2): P(k = 0) = 0,107, P(k ≤ 4) = 0,967, P(k ≤ 5) = 0,994.
    assert tool["bootstrap"]([1.0] * 2 + [0.0] * 8) == (0.0, 0.5) and tool["bootstrap"]([-1.0] * 2 + [0.0] * 8) == (-0.5, 0.0)
    assert tool["bootstrap"]([0.25] * 4) == (0.25, 0.25) and tool["DRAWS"] == 10_000
    found = set()
    for seed in (1, 2):
        random.seed(seed)
        found.add(tool["bootstrap"]([0.13, -0.2, 0.37, 0.05, 0.61, -0.11, 0.29]))
    assert len(found) == 1


def outcome(p=0.0, story=None, status="xong", **more):
    """Kết quả một vụ của một nhánh, nơi thật được `p` và một nơi sai được phần còn lại."""
    table = [row("Ba Vì", p), row("Tam Đảo", 0.9 - p, **OTHER)] if status == "xong" else None
    told = {"chuyen": story, "chuyen_la": "chưa chấm" if story is None else "đã chấm" if story else "không có câu chuyện"}
    return tool["NO_RUN"] | {"trang_thai": status} | score(table, (HERE, HERE), {}) | told | more


def test_arms_are_compared_only_on_trips_both_have_run():
    ours = {"a": outcome(0.8, 0.9), "b": outcome(0.6, 0.5), "c": outcome(0.1), "d": outcome(0.7)}
    theirs = {"a": outcome(0.2, 0.4), "b": outcome(0.6, 0.7), "c": outcome(status="hỏng", story=0.0), "e": outcome(0.8)}
    found = tool["versus"](ours, theirs)
    assert found["n"] == 3 and found["dau"] == {"hon": 1, "kem": 0, "p": 1.0} and found["ba"] == {"hon": 1, "kem": 0, "p": 1.0}  # lượt hỏng vẫn là một lượt thua
    assert found["log"]["chenh"] == pytest.approx((math.log(0.8 / 0.2) + 0 + math.log(0.1 / 0.005)) / 3)
    assert found["chuyen"]["n"] == 2 and found["chuyen"]["chenh"] == pytest.approx((0.5 - 0.2) / 2) and found["chuyen"]["khoang"] == pytest.approx((-0.2, 0.5))
    assert tool["versus"](ours, {})["log"] is None


def test_failed_runs_stay_in_the_denominator():
    claims = {"khang_dinh": {"dung": 3, "trai": 1, "khong_kiem_duoc": 2, "tong": 6}, "doan": {"dung": 0, "trai": 0, "khong_kiem_duoc": 4, "tong": 4}}
    rows = [outcome(0.5, 0.8, usd=1.0, giay=60, y=claims, trai=2), outcome(0.3, 0.6, usd=2.0, giay=120, y=claims), outcome(status="hỏng", story=0.0, usd=0.5, giay=30)]
    total = tool["summary"](rows)
    assert (total["n"], total["hong"], total["dau"], total["ba"]) == (3, 1, 1, 2) and total["log"] == pytest.approx((math.log(0.5) + math.log(0.3) + math.log(0.005)) / 3)
    assert total["brier"] == pytest.approx((0.5**2 + 0.6**2) / 2) and total["n_brier"] == 2  # lượt hỏng không nêu mức tin nào, nên không được 0 điểm phạt
    assert total["chuyen"] == pytest.approx(1.4 / 3) and total["chuyen_khi_co"] == pytest.approx(0.7) and total["khong_chuyen"] == 1
    assert total["p"] == pytest.approx(0.8 / 3) and total["so_chu"] is None
    assert total["y"] == {"khang_dinh": {"dung": 6, "trai": 2, "khong_kiem_duoc": 4}, "doan": {"dung": 0, "trai": 0, "khong_kiem_duoc": 8}} and total["cau_trai"] == 2
    assert (total["usd"], total["tong_usd"], total["phut"]) == (pytest.approx(3.5 / 3), 3.5, pytest.approx(3.5 / 3))


# --- tinh: chia nhóm, tìm chỗ mất, tính lại Neo ------------------------------------------------------------------------


@pytest.mark.parametrize(
    "text, told",
    [
        ("Gần 7h tối mới về tới nhà.", True), ("Khuya mới về tới Sài Gòn", True), ("5h chiều bắt đầu về, 8h tới nhà", True), ("Got back to Hanoi around 7pm", True),
        ("3h chiều bắt đầu quay về, đường đông", False), ("Về nhà mệt rã rời", False), ("7h sáng xuất phát", False), ("Trời tối. Về tới nhà ai cũng đói", False), ("mua 3 gói mì đem về nhà", False),
        ("Bắt đầu về nhà lúc 5h chiều", False), ("We started heading back to Hanoi at 4pm", False),
    ],
)
def test_clues_that_tell_when_they_got_home_are_recognised(text, told):
    assert tool["tells_return"](["Đi chơi.", text]) is told


def test_trips_are_grouped_and_the_answer_file_may_overrule_the_return_time(tmp_path, data, monkeypatch):
    out, folder = tmp_path / "kq", case(tmp_path, "t_1")
    played(monkeypatch)
    start(out, data, folder, more=("--gia", "--nhanh", DIRECT))
    assert set(tool["collect"](out)["nhom"]) == {"Bài gốc tiếng vi", "Đăng trước 2025", "Có kể giờ về"}
    path = folder / "dap_an.toml"
    path.write_text(path.read_text(encoding="utf-8").replace("ngay_chac = true", "ke_gio_ve = false"), encoding="utf-8")
    (folder / "nguon.toml").write_text(SOURCE.replace("nam_dang = 2024", "nam_dang = 2025"), encoding="utf-8")
    assert set(tool["collect"](out)["nhom"]) == {"Bài gốc tiếng vi", "Đăng từ 2025", "Không kể giờ về"}


def test_where_neo_lost_the_truth_is_told_apart(tmp_path):
    (tmp_path / "ho_so").mkdir()

    def lost(start, p=0.0, top=False, status="xong"):
        (tmp_path / "ho_so" / "noi.json").write_text(json.dumps([{"lat": 21.06 + north, "lon": 105.36} for north in start]), encoding="utf-8")
        return tool["where_lost"](tmp_path, {"trang_thai": status, "ba": top, "p": p}, HERE)

    assert lost([0.04], 0.4, True) == ("nằm trong ba nơi đầu", True) and lost([0.04], 0.01) == ("có trong bảng cuối nhưng ngoài ba nơi đầu", True)
    assert lost([0.04]) == ("có trong danh sách ban đầu nhưng không còn trong bảng cuối", True) and lost([0.05]) == ("không có trong danh sách ban đầu", False)
    assert lost([0.05], 0.4, True) == ("nằm trong ba nơi đầu", False) and lost([0.04], status="hỏng") == ("lượt Neo hỏng", True)


CALM = {"temperature_2m": [12] * 24, "relative_humidity_2m": [70] * 24, "precipitation": [0] * 24, "cloud_cover_low": [100] * 24, "weather_code": [3] * 24}
SIGN = {"noi": "gan", "muc": "khớp rõ", "cau_trich": "có bậc thang đá xanh", "url": "https://bac.vn", "giai_thich": ""}
IDEA = {"ten": "Núi Đôi", "lat": 21.2, "lon": 105.4, "loai": "nui", "khop": ["K2"]}


@pytest.fixture
def neo_run(tmp_path, monkeypatch):
    """Chạy Neo thật với AI giả rồi xếp hồ sơ như một lượt của nhánh neo. `whole` là nơi AI ghép ra, `web` là có tra được trang nào không."""

    def make(name, whole=(IDEA,), web=True, stored=(NEAR, TWIN, LOW), more=()):
        folder, data = tmp_path / name, tmp_path / f"{name}_data"
        folder.mkdir(), (data / "weather").mkdir(parents=True), (data / "roads").mkdir()
        for number, text in enumerate([*TRIP, "có bậc thang đá", *more], 1):
            (folder / f"{number:02d}.txt").write_text(text, encoding="utf-8")
        (data / "weather" / "2026-12-23.json").write_text(json.dumps({p.spot: CALM for p in stored}), encoding="utf-8")
        (data / "roads" / "21.000_105.500.json").write_text("{}", encoding="utf-8")
        monkeypatch.setattr(FakeAI, "whole", list(whole))
        monkeypatch.setattr(FakeAI, "signs", [SIGN] if web else [])
        dossier, _ = go(folder, data, tmp_path / f"{name}_ai", monkeypatch, found=GOOD if web else [])
        assert bool(dossier.fares) is web and any(lead.sources for lead in dossier.leads) is web and bool(dossier.hunches)
        (folder / "noi.json").write_text(json.dumps(read(folder / "ho_so" / "thiet_lap.json")["bang_day_du"]), encoding="utf-8")
        return folder, {p.name: x for p, x in dossier.answer.places}

    return make


def test_each_ablation_equals_a_run_that_never_had_that_evidence(neo_run):
    folder, full = neo_run("du")
    again = tool["ablate"](folder)
    without = {"neo_bo_ghep": neo_run("ghep", whole=())[1], "neo_bo_mang": neo_run("mang", web=False)[1], "neo_bo_ca_hai": neo_run("ca_hai", whole=(), web=False)[1]}
    for arm, wanted in without.items():
        assert {r["ten"]: r["p"] for r in again["bang"][arm]} == pytest.approx(wanted, abs=1e-12), arm
        assert max(abs(wanted[name] - full[name]) for name in wanted) > 0.01, arm  # bằng chứng bị gỡ phải thật sự có trọng lượng
    assert again["thieu"] == dict.fromkeys(without, {"noi": 0, "p": 0, "bo": 0})


def test_places_whose_weather_was_never_fetched_are_counted_not_guessed(neo_run):
    folder, _ = neo_run("du", stored=(NEAR, LOW))
    again = tool["ablate"](folder)
    twin = next(r["p"] for r in again["bang"]["neo_bo_ghep"] if r["ten"] == TWIN.name)
    assert again["thieu"]["neo_bo_ghep"] == {"noi": 1, "p": pytest.approx(twin), "bo": 0} and twin > 0


def test_a_table_that_dropped_places_for_want_of_weather_is_left_out(neo_run, monkeypatch, tmp_path):
    monkeypatch.setitem(READINGS, "trời lạnh", {"lanh": {"cau": "trời lạnh"}})
    folder, full = neo_run("du", stored=(NEAR, LOW), more=("trời lạnh",))
    again = tool["ablate"](folder)
    assert TWIN.name in full and again["thieu"]["neo_bo_mang"] == {"noi": 1, "p": 0, "bo": 1}  # Neo bỏ hẳn nơi thiếu số đo khi lời kể nhắc thời tiết
    again["thieu"]["neo_bo_ghep"]["bo"] = 0
    found = {"nhanh": {NEO: outcome(0.5)}, "dich": (HERE, HERE)}
    tool["derive"](tmp_path, "t_1", found, again, {})
    assert "neo_bo_ghep" in found["nhanh"] and "neo_bo_mang" not in found["nhanh"] and "1 nơi chưa có số đo" in found["khong_tinh_lai"]["neo_bo_mang"]


def test_a_record_that_no_longer_gives_the_same_table_is_not_ablated(neo_run):
    folder, _ = neo_run("du")
    path = folder / "noi.json"
    rows = read(path)
    rows[0]["p"] -= 1e-6
    path.write_text(json.dumps(rows), encoding="utf-8")
    assert "không ra đúng bảng" in tool["ablate"](folder)["loi"]
    (folder / "02.txt").write_text("cao 900 m", encoding="utf-8")
    assert "manh mối đã đổi" in tool["ablate"](folder)["loi"]


def test_ablations_follow_a_failed_neo_run_and_skip_an_unreadable_one(tmp_path, data, monkeypatch):
    out, folders = tmp_path / "kq", [case(tmp_path, "t_1"), case(tmp_path, "t_2")]
    rows = [row("Ba Vì", 0.8), row("Tam Đảo", 0.2, **OTHER)]

    def act(trip, home, opts, run):
        if home.name == NEO and trip.id == "t_1":
            raise RuntimeError("sập")
        (home / "noi.json").write_text(json.dumps(rows), encoding="utf-8")  # t_2 có bảng mà không có hồ sơ

    played(monkeypatch, act)
    start(out, data, *folders)
    found = tool["collect"](out)
    first, second = (found["vu"][name]["nhanh"] for name in ("t_1", "t_2"))
    assert all(first[arm]["trang_thai"] == "hỏng" and first[arm]["p"] == 0 for arm in tool["CUTS"]) and not set(tool["CUTS"]) & set(second)
    assert first[MIXED]["p"] == pytest.approx(0.4) and first[MIXED]["trang_thai"] == "xong" and second[MIXED]["p"] == pytest.approx(0.8)
    assert first[MIXED_CUT]["p"] == pytest.approx(0.4) and MIXED_CUT not in second  # không gỡ được bước ghép thì cũng không trộn với bản đã gỡ
    assert found["mat"] == {"lượt Neo hỏng": 1, "nằm trong ba nơi đầu": 1} and found["nhanh"][NEO]["hong"] == 1
    assert "Không tính lại được Neo khi gỡ bằng chứng" in "\n".join(tool["notes"](found)) and "| t_1 | vi | 2024 | có | 1 (80.0%) | 1 (80.0%) | hỏng |" in "\n".join(tool["case_tables"](found))


# --- Các phép so thêm vào sau khi đọc tài liệu về so sánh công bằng ---------------------------------------


def leaky(times, money=0.25):
    """AI mà `times` lượt tra đầu tiên đều có kết quả tìm lọt trang bị cấm."""
    left = [times]

    def claude(command, *, input, **_):
        if "WebSearch" in dict(zip(command, command[1:]))["--tools"] and left[0]:
            left[0] -= 1
            shown = [
                {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "t", "name": "WebSearch", "input": {"query": "ba vì"}}]}},
                {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t", "content": "https://goc.vn/bai"}]}},
            ]
            done = answered([], canh=[], tai_sao=[])
            return SimpleNamespace(stdout="\n".join([*map(json.dumps, shown), done.stdout]), stderr="")
        return answered([{"ten": "Ba Vì", "lat": 21.06, "lon": 105.36, "phan_tram": 60}], canh=[], tai_sao=[])

    return claude


@pytest.mark.parametrize(("times", "status", "usd"), [(0, "xong", 0.25), (2, "xong", 0.75), (3, "hỏng", 0.75)])
def test_the_web_arm_is_asked_again_when_the_search_tool_slips_and_pays_for_it(tmp_path, data, monkeypatch, times, status, usd):
    monkeypatch.setattr(shutil, "which", lambda _: "claude")
    monkeypatch.setattr(subprocess, "run", leaky(times))
    start(tmp_path / "kq", data, case(tmp_path, "t_1"), more=("--nhanh", SEARCHING))
    run = read(tmp_path / "kq" / "t_1" / SEARCHING / "chay.json")
    assert (run["trang_thai"], run["lot_trang_cam"]) == (status, times) and run["usd"] == pytest.approx(usd)


def test_only_a_slip_of_the_search_tool_earns_a_second_question(tmp_path, data, monkeypatch):
    asked = []
    monkeypatch.setattr(shutil, "which", lambda _: "claude")
    monkeypatch.setattr(subprocess, "run", lambda command, **_: asked.append(1) or SimpleNamespace(stdout="", stderr="hỏng"))
    start(tmp_path / "kq", data, case(tmp_path, "t_1"), more=("--nhanh", SEARCHING))
    assert len(asked) == 1 and read(tmp_path / "kq" / "t_1" / SEARCHING / "chay.json")["trang_thai"] == "hỏng"


def test_the_direct_question_can_be_repeated_and_averaged(tmp_path, data, monkeypatch):
    out, wrong = tmp_path / "kq", {"ten": "Tam Đảo", "lat": 21.46, "lon": 105.64}

    def claude(command, *, input, **_):
        number = int(re.search(r"Lượt suy luận số (\d+)", input)[1])
        if number == 4:
            raise subprocess.TimeoutExpired("claude", 1)
        sure = {1: 10, 2: 40, 3: 70, 5: 0}[number]
        return answered([{"ten": "Ba Vì", "lat": 21.06, "lon": 105.36, "phan_tram": sure}, wrong | {"phan_tram": 20}], canh=[], tai_sao=[])

    monkeypatch.setattr(shutil, "which", lambda _: "claude")
    monkeypatch.setattr(subprocess, "run", claude)
    start(out, data, case(tmp_path, "t_1"), case(tmp_path, "t_2"), more=("--nhanh", DIRECT, "--them", "4"))
    row_ = tool["collect"](out)["vu"]["t_1"]["nhanh"]
    assert row_[AVERAGE]["p"] == pytest.approx((0.1 + 0.4 + 0.7 + 0) / 4) and row_[AVERAGE]["so_luot"] == 4  # lượt hỏng không tính là một phiếu 0%
    assert row_[DIRECT]["p"] == pytest.approx(0.1) and row_[AVERAGE]["usd"] == pytest.approx(0.25 * 4) and row_[DIRECT]["usd"] == pytest.approx(0.25)
    start(tmp_path / "kq2", data, case(tmp_path / "x", "t_3"), more=("--nhanh", DIRECT, "--them", "0"))
    assert AVERAGE not in tool["collect"](tmp_path / "kq2")["nhanh"]


def test_the_average_of_many_lists_gives_every_list_the_same_say():
    lists = [[row("Ba Vì", 0.9)], [row("Vườn quốc gia Ba Vì", 0.3), row("Tam Đảo", 0.6, **OTHER)], [row("Tam Đảo", 0.6, **OTHER)]]
    total = shares(tool["average"](lists))
    assert total == {"Vườn quốc gia Ba Vì": pytest.approx(0.4), "Tam Đảo": pytest.approx(0.4)} or total == {"Ba Vì": pytest.approx(0.4), "Tam Đảo": pytest.approx(0.4)}
    assert shares(tool["average"]([[], [row("Ba Vì", 0.8)]])) == {"Ba Vì": pytest.approx(0.4)}  # lượt không nêu nơi nào vẫn là một lượt


def test_flipping_signs_and_holm_match_hand_counts():
    flip, holm = tool["flip_test"], tool["holm"]
    assert flip([1.0] * 6) == pytest.approx(2 / 64, abs=0.006) and flip([1, -1]) == 1 and flip([0.0] * 5) == 1
    assert flip([-0.2] * 12) < 0.01 and flip([0.3, -0.1, 0.2]) == flip([0.3, -0.1, 0.2])
    assert holm([0.03, 0.02]) == pytest.approx([0.04, 0.04]) and holm([0.01, 0.9]) == pytest.approx([0.02, 0.9]) and holm([0.8]) == [0.8] and holm([0.7, 0.6]) == [1.0, 1.0]


def judged(ours, theirs):
    """Phần "Hai câu hỏi chính" khi Neo và hỏi thẳng có các kết quả (phần cho nơi thật, điểm chuyện) này."""
    arms = [{str(n): outcome(p, story) for n, (p, story) in enumerate(side)} for side in (ours, theirs)]
    return "\n".join(tool["main_questions"]({"cap": {DIRECT: {NEO: tool["versus"](*arms)}}}))


def test_the_verdict_follows_the_rule_written_before_the_run():
    clear = judged([(0.7, 0.6)] * 9, [(0.2, 0.3)] * 9)
    assert clear.count("| Neo hơn |") == 2 and "chỉ Neo đúng 9, chỉ hỏi thẳng đúng 0" in clear
    assert judged([(0.2, 0.3)] * 9, [(0.7, 0.6)] * 9).count("| Neo kém |") == 2
    mixed = judged([(0.7, 0.5), (0.2, 0.3)] * 5, [(0.2, 0.3), (0.7, 0.5)] * 5)
    assert mixed.count("| chưa rõ |") == 2 and "không có nghĩa là hai bên ngang nhau" in mixed
    # Neo đỡ sai nặng ở nhiều vụ nhưng lại đúng dòng đầu ít vụ hơn: hai con số trái chiều thì không được chọn số đẹp.
    split = judged([(0.44, 0.3)] * 3 + [(0.4, 0.3)] * 9, [(0.47, 0.3)] * 3 + [(0.01, 0.3)] * 9)
    assert "chưa rõ, vì điểm log và số vụ đúng dòng đầu trái chiều nhau" in split and split.count("| chưa rõ |") == 1
    assert tool["main_questions"]({"cap": {}}) == []


def test_pages_that_copy_the_original_post_are_found_wherever_they_were_seen(tmp_path, data, monkeypatch, capsys):
    out, folder = tmp_path / "kq", case(tmp_path, "t_1")
    start(out, data, folder, case(tmp_path, "t_2"))
    post = "Sáng hôm đó bọn mình dậy từ năm giờ, chạy xe qua cầu rồi ghé quán bánh cuốn đầu làng trước khi leo lên đền trên đỉnh núi."
    home = out / "t_1"
    seen = [{"cong_cu": "WebFetch", "hoi": "https://chep-lai.com/x", "ra": f"Bài sưu tầm. {post}"}, {"cong_cu": "WebSearch", "hoi": "bánh cuốn", "ra": 'Links: [{"url":"https://m.goc.vn/bai"}]'}]
    (home / SEARCHING / "data" / "ai" / "a.web.json").write_text(json.dumps(seen), encoding="utf-8")
    web = home / NEO / "ho_so" / "mang.json"
    web.write_text(json.dumps(read(web) | {"trang": {"https://sao-chep.vn/y": post.upper(), "https://ve.vn": "Giá vé tham quan núi Ba Vì là sáu mươi nghìn đồng một người lớn", "https://hong.vn": None}}), encoding="utf-8")
    book = read(out / "vu.json")
    (out / "vu.json").write_text(json.dumps(book | {"gia": False}), encoding="utf-8")
    assert "Chưa soát xem các nhánh có tra mạng" in "\n".join(tool["notes"](tool["collect"](out)))
    monkeypatch.setitem(inside, "page_text", lambda url: post if url == "https://www.goc.vn/bai" and not opened.append(url) and len(opened) == 1 else None)
    opened = []
    capsys.readouterr()
    tool["main"](["soat", str(out)])
    screen, found = capsys.readouterr().out, read(out / "soat_lo.json")
    assert "t_1 | hoi_thang_mang | đã xem 2, trùng bài gốc 1, trang bị cấm 1" in screen and ".vn" not in screen and ".com" not in screen
    assert list(found["t_1"]["nhanh"][SEARCHING]["chep_lai"]) == ["https://chep-lai.com/x"] and found["t_1"]["nhanh"][SEARCHING]["trang_cam"] == ["https://m.goc.vn/bai"]
    assert list(found["t_1"]["nhanh"][NEO]["chep_lai"]) == ["https://sao-chep.vn/y"] and found["t_1"]["nhanh"][DIRECT]["da_xem"] == 0
    warned = "\n".join(tool["notes"](tool["collect"](out)))
    assert "Có thể đã lộ đáp án" in warned and "t_1 hoi_thang_mang 1, t_1 neo 1" in warned and "chưa soát được có lộ hay không: t_2" in warned


def test_length_and_missing_parts_are_recorded_for_every_story(tmp_path, data, monkeypatch):
    out, folder = tmp_path / "kq", case(tmp_path, "t_1")
    start(out, data, folder)
    tool["main"](["cham", str(out)])
    found = tool["collect"](out)
    assert all(found["nhanh"][arm]["so_chu"] > 5 for arm in ARMS) and "Neo tự ghi là báo cáo còn thiếu" not in "\n".join(tool["notes"](found))
    path = out / "t_1" / NEO / "chay.json"
    path.write_text(json.dumps(read(path) | {"con_thieu": True, "lot_trang_cam": 3}), encoding="utf-8")
    text = "\n".join(tool["notes"](tool["collect"](out)))
    assert "báo cáo còn thiếu phần, vì có bước hỏng hay hết tiền: t_1" in text and "lọt trang bị cấm: t_1 neo 3" in text


def test_the_second_mixture_uses_neo_without_the_joining_step(tmp_path, data, monkeypatch):
    out, share = tmp_path / "kq", {NEO: 0.2, "neo_bo_ghep": 0.6, "neo_bo_mang": 0.4, "neo_bo_ca_hai": 0.0}
    tables = {arm: [row("Ba Vì", p), row("Tam Đảo", 0.9 - p, **OTHER)] for arm, p in share.items()}

    def act(trip, home, opts, run):
        (home / "noi.json").write_text(json.dumps(tables[NEO] if home.name == NEO else [row("Ba Vì", 0.1)]), encoding="utf-8")

    played(monkeypatch, act)
    start(out, data, case(tmp_path, "t_1"))
    monkeypatch.setitem(inside, "ablate", lambda home: {"bang": tables, "thieu": {arm: {"noi": 0, "p": 0, "bo": 0} for arm in tables}})
    told = tool["collect"](out)["vu"]["t_1"]["nhanh"]
    assert told[MIXED]["p"] == pytest.approx((0.1 + 0.2) / 2) and told[MIXED_CUT]["p"] == pytest.approx((0.1 + 0.6) / 2)
