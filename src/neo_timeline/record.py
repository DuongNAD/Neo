"""Hồ sơ của một lượt điều tra: đủ mọi thứ lấy từ bên ngoài, để chạy lại ra đúng kết quả cũ.

AI và trang web có thể trả lời khác đi mỗi lần, nên muốn tái hiện thì phải lưu lại câu trả lời
của AI, chữ trên các trang đã mở, thời tiết, đường đi, danh sách địa điểm và thiết lập đã dùng.
Lúc chạy lại, máy không hỏi AI và không lên mạng; thiếu thứ gì thì báo lỗi chứ không tự lấy bản mới.
"""

import hashlib
import json
import math
import shutil
import tempfile
import urllib.request
from contextlib import contextmanager
from dataclasses import asdict
from datetime import date
from pathlib import Path

from . import investigate, journal, places, sitemap, sources, story
from . import keep as files
from .ai import AIError, Assistant, guessed_cost
from .places import Place
from .webcheck import page_text, within

FOLDER = "ho_so"
SHELF = Path("nguon") / "kho.json"  # các nguồn đã tra được, tích luỹ qua các lần chạy
STALE_DAYS = 180  # quá chừng này ngày thì tra lại, vì giá vé có thể đã đổi
ALLOWED = 0.03  # chạy lại từ đầu thì mỗi lượt được lệch khỏi trung bình tối đa chừng này
WHOLE = 1 - 1e-9  # bảng xác suất cộng được chừng này là đủ mọi nơi, phần thiếu chỉ do máy làm tròn
COST_LINE = "Lượt gọi AI mới"  # dòng duy nhất trong báo cáo được phép khác khi chạy lại


class NotRecorded(ValueError):
    """Hồ sơ không có thứ đang cần. Không phải lỗi AI, nên không nơi nào được âm thầm bỏ qua."""


@contextmanager
def offline():
    """Chặn hẳn đường lên mạng trong lúc chạy lại, để thiếu số liệu thì lộ ra ngay."""

    def refuse(request, *args, **kwargs):
        raise NotRecorded("hồ sơ thiếu số liệu thời tiết hoặc đường đi, nên không chạy lại được")

    real, urllib.request.urlopen = urllib.request.urlopen, refuse
    try:
        yield
    finally:
        urllib.request.urlopen = real


class Tape:
    """Ghi lại các trang web, độ cao và phần kho đã dùng. Có `saved` thì chỉ phát lại, không lên mạng."""

    def __init__(self, saved: dict | None = None, open_page=page_text, height=places.ground_height, store: dict | None = None, chart=sitemap.fetch, data: Path = Path("data")):
        self.frozen = saved is not None
        self.kept = saved or {"trang": {}, "do_cao": {}, "kho": {}, "so_do": {}}
        self._open, self._height, self._store, self._chart = open_page, height, store or {}, lambda place: chart(place, data / "maps")

    def _get(self, shelf: str, key: str, fetch):
        if key not in self.kept[shelf]:
            if self.frozen:
                raise NotRecorded(f"hồ sơ không có {key}; mã nguồn hoặc manh mối đã đổi so với lúc ghi")
            self.kept[shelf][key] = fetch()
        return self.kept[shelf][key]

    def refuse(self, sites) -> None:
        """Coi các trang thuộc những tên miền này như không mở được, kể cả khi bị chuyển hướng tới, và như chưa vụ nào từng tra ra."""
        opened = self._open
        if opened is page_text:
            self._open = lambda url: page_text(url, blocked=sites)
        else:
            self._open = lambda url: None if within(url, sites) else opened(url)
        for url in self.kept["trang"]:
            if within(url, sites):
                self.kept["trang"][url] = None
        self._store = {key: _without(entry, sites) for key, entry in self._store.items()}
        self.kept["kho"] = {key: _without(entry, sites) for key, entry in self.kept["kho"].items()}

    def page(self, url: str) -> str | None:
        return self._get("trang", url, lambda: self._open(url))

    def height(self, lat: float, lon: float) -> int:
        return self._get("do_cao", f"{lat},{lon}", lambda: self._height(lat, lon))

    def chart(self, place: Place) -> dict | None:
        """Bản đồ mở quanh một nơi, đã rút gọn."""
        return self._get("so_do", place.spot, lambda: self._chart(place))

    def shelf(self, key: str) -> dict:
        return self._get("kho", key, lambda: self._store.get(key, sources.EMPTY))


def _without(entry: dict, sites) -> dict:
    """Một mục của kho khi không được dùng các tên miền này. Mất nguồn nào thì tính là chưa tra lần nào, để nơi đó được tra lại."""
    rows = [r for r in entry["nguon"] if r.get("url") and not within(r["url"], sites)]
    if len(rows) == len(entry["nguon"]):
        return entry
    return entry | {"nguon": rows, "so_lan": 0}


def shelf_path(data: Path, blocked) -> Path:
    """Các lượt có cùng danh sách chặn dùng chung kho riêng, kể cả khi chạy lặp."""
    if not blocked:
        return data / SHELF
    key = _print(sorted(set(blocked)))
    return (data / SHELF).with_name(f"kho-chan-{key}.json")


def load_shelf(path: Path, today: date) -> dict:
    """Mở kho. Nơi tra đã lâu thì phải tra lại, nhưng nguồn cũ vẫn giữ để so."""
    store = files.load(path, {})
    for entry in store.values():
        if (today - date.fromisoformat(entry["ngay"])).days > STALE_DAYS:
            entry["so_lan"] = 0
    return store


def save_shelf(path: Path, store: dict, dossier, today: date) -> None:
    """Cất các nguồn vừa tra được vào kho: giá vé theo nơi, dấu hiệu theo từng file manh mối và nơi."""
    shelves = [("", dossier.searched, dossier.fares)]
    shelves += [(f"{lead.origin}|", lead.searched, lead.sources) for lead in dossier.leads if lead.origin]
    new = {}
    for prefix, searched, found in shelves:
        for place, _ in dossier.answer.places:
            if place.id not in searched:
                continue
            key, rows = prefix + place.spot, [s for s in found if s.place == place.id]
            for source in rows:
                source.seen = source.seen or today.isoformat()
            new[key] = {
                "ten": place.name, "ngay": today.isoformat(), "so_lan": store.get(key, sources.EMPTY)["so_lan"] + 1,
                "nguon": [sources.to_row(s) for s in rows],
            }
    for place, _ in dossier.answer.places:
        if place.id in dossier.inside:
            new[story.INSIDE_KEY + place.spot] = {"ten": place.name, "ngay": today.isoformat(), "so_lan": 1, "nguon": dossier.inside[place.id]}
    if dossier.toured_rows:
        key, name, rows = dossier.toured_rows
        new[key] = {"ten": name, "ngay": today.isoformat(), "so_lan": 1, "nguon": rows}
    if new:
        now = files.load(path, {})  # một vụ khác chạy cùng lúc có thể vừa ghi thêm
        store |= new
        files.save(path, store | now | new, indent=1)


class Replayer(Assistant):
    """Phát lại câu trả lời đã ghi, kể cả những lượt lúc đó bị lỗi."""

    def __init__(self, answers: dict[str, dict], model: str, effort: str):
        super().__init__(Path(FOLDER), model, effort)
        self.answers = answers

    def ask(self, prompt, schema, *, web=False, images=()):
        found = self.answers.get(self.key(prompt, schema, web, images))
        if found is None:
            raise NotRecorded("hồ sơ không có câu trả lời cho một lượt hỏi AI; mã nguồn hoặc manh mối đã đổi so với lúc ghi")
        if "loi" in found:
            raise AIError(found["loi"])
        return json.loads(json.dumps(found["tra_loi"]))  # bản sao, để nơi dùng có sửa cũng không hỏng hồ sơ


def run(folder: Path, told_on: date, candidates: list[Place], data: Path, ai: Assistant, agents: int = 0, say=print, keep: Path | None = None):
    """Điều tra rồi ghi báo cáo và hồ sơ. `keep` là thư mục hồ sơ, mặc định nằm cạnh các manh mối."""
    today = date.today()
    blocked = getattr(ai, "blocked", ())
    path = shelf_path(data, blocked)
    store = load_shelf(path, today)
    tape = Tape(store=store, data=data)
    if blocked:
        tape.refuse(blocked)

    def tell(text: str) -> None:
        ai.journal.append({"noi": text})  # xen lời báo tiến độ vào nhật ký, để thấy suy đoán đổi ra sao sau từng bước
        say(text)

    try:
        dossier = investigate.investigate(folder, told_on, candidates, data, ai, tell, tape.page, agents, tape.height, tape.shelf, tape.chart)
    finally:  # dừng giữa chừng thì những gì đã nghĩ vẫn còn
        if note := guessed_cost(ai):
            tell(f"  chi phí khoảng {ai.cost:.2f} USD{note}")
        thoughts = journal.report(ai.journal, ai.model, ai.effort)
        for place in (folder, keep or folder / FOLDER):
            place.mkdir(parents=True, exist_ok=True)
            (place / journal.FILE).write_text(thoughts, encoding="utf-8")
    text = investigate.report(dossier, ai)
    for name, picture in story.drawings(dossier).items():
        for place in (folder, keep or folder / FOLDER):
            place.mkdir(parents=True, exist_ok=True)
            (place / name).write_text(picture, encoding="utf-8")
    save(keep or folder / FOLDER, folder, told_on, candidates, data, ai, agents, tape, dossier, text)
    save_shelf(path, store, dossier, today)
    return dossier, text


def save(keep: Path, folder: Path, told_on: date, candidates, data: Path, ai: Assistant, agents: int, tape: Tape, dossier, text: str) -> None:
    keep.mkdir(parents=True, exist_ok=True)
    needed = [Path("weather") / f"{dossier.case.day.isoformat()}.json"]
    needed += [Path("roads") / f"{s.lat:.3f}_{s.lon:.3f}.json" for s in dossier.case.starts]
    for name in needed:
        if not (data / name).exists():
            say_why = "số liệu của ngày hôm nay chưa trọn nên chưa được lưu" if name.parts[0] == "weather" else "thiếu số liệu đường đi"
            dossier.log.append(f"hồ sơ chưa tái hiện được: {say_why}")
            continue
        (keep / name.parent).mkdir(exist_ok=True)
        shutil.copy(data / name, keep / name)
    for place in dossier.maps:  # ảnh bản đồ đã đọc, vì chạy lại phải thấy đúng ảnh đó
        if (data / investigate.CHARTS / place).is_dir():
            shutil.copytree(data / investigate.CHARTS / place, keep / investigate.CHARTS / place, dirs_exist_ok=True)
    settings = {
        "ngay_ghi": date.today().isoformat(), "ngay_ke": told_on.isoformat(), "nhom": agents, "model": ai.model, "nghi": ai.effort,
        "chan": list(getattr(ai, "blocked", ())), "ma_nguon": CODE, "manh_moi": _clues(folder), "bao_cao": _print(_body(text)),
        "xac_suat": {p.id: x for p, x in dossier.answer.places[:4]}, "lech_uoc_tinh": dossier.wobble,
        # Bốn nơi đầu không cho biết nơi đúng đứng thứ mấy hay có nằm trong nhóm 80% không, nên giữ đủ mọi nơi và không làm tròn.
        "bang_day_du": [{"id": p.id, "ten": p.name, "lat": p.lat, "lon": p.lon, "p": x} for p, x in dossier.answer.places],
    }
    settings["dau_bang"] = _ranking_print(settings)
    for name, content in (
        ("ai.json", ai.used), ("mang.json", tape.kept), ("noi.json", [asdict(p) for p in candidates]), ("thiet_lap.json", settings),
    ):
        (keep / name).write_text(json.dumps(content, ensure_ascii=False, indent=1, sort_keys=name == "ai.json"), encoding="utf-8")
    (keep / "ket_qua.md").write_text(text, encoding="utf-8")


def _ranking_print(settings: dict) -> str:
    return _print([settings["bao_cao"], json.dumps(settings["bang_day_du"], sort_keys=True)])


def ranking(settings: dict) -> tuple[dict[str, float], bool]:
    """Đọc theo thứ tự gốc, kể cả khi bằng điểm. Cờ thứ hai cho biết hồ sơ có lưu toàn bảng."""
    short = settings["xac_suat"]
    if "bang_day_du" not in settings:
        if "dau_bang" in settings:
            raise ValueError("hồ sơ mất bảng đầy đủ")
        return short, False
    rows = settings["bang_day_du"]
    if not isinstance(rows, list) or not rows:
        raise ValueError("bảng đầy đủ bị trống hoặc sai định dạng")
    table = {}
    previous = 1.0
    for row in rows:
        key, p = row["id"], row["p"]
        if not isinstance(key, str) or not key.strip() or key in table:
            raise ValueError("bảng đầy đủ có mã trống hoặc trùng")
        if type(p) not in (float, int) or not 0 <= p <= previous:
            raise ValueError("xác suất không hợp lệ hoặc sai thứ tự")
        table[key] = previous = p
    if abs(math.fsum(table.values()) - 1.0) > 1e-12:
        raise ValueError("tổng xác suất của bảng đầy đủ khác 1")
    if list(short.items()) != list(table.items())[:4]:
        raise ValueError("bốn hạng đầu không khớp bảng đầy đủ")
    if "dau_bang" in settings and settings["dau_bang"] != _ranking_print(settings):
        raise ValueError("dấu kiểm tra bảng xếp hạng không khớp báo cáo")
    return table, True


def replay(folder: Path, keep: Path | None = None, say=lambda _: None) -> tuple[dict, dict[str, float], list[str]]:
    """Chạy lại từ hồ sơ. Trả về thiết lập cũ, xác suất mới của mọi nơi và các chỗ khác với bản cũ, trong báo cáo hoặc bảng xếp hạng."""
    keep = keep or folder / FOLDER
    if not (keep / "thiet_lap.json").exists():
        raise ValueError(f"chưa có hồ sơ trong {keep}, hãy chạy 'neo investigate' trước")

    def read(name):
        return json.loads((keep / name).read_text(encoding="utf-8"))

    old = read("thiet_lap.json")
    archived, full = ranking(old)
    before = _body((keep / "ket_qua.md").read_text(encoding="utf-8"))
    if _print(before) != old["bao_cao"]:
        raise NotRecorded("báo cáo không khớp với hồ sơ đã lưu")
    if old["manh_moi"] != _clues(folder):
        raise NotRecorded("các file manh mối đã đổi so với lúc ghi hồ sơ")
    known = [Place(**row | {"nearby": tuple(row["nearby"])}) for row in read("noi.json")]
    tape, ai = Tape(read("mang.json")), Replayer(read("ai.json"), old["model"], old["nghi"])
    ai.blocked = tuple(old.get("chan", ()))  # tên miền bị cấm nằm trong khoá của câu trả lời; hồ sơ cũ không ghi mục này thì khoá cũng không có
    if ai.blocked:
        tape.refuse(ai.blocked)
    with offline():
        dossier = investigate.investigate(
            folder, date.fromisoformat(old["ngay_ke"]), known, keep, ai, say, tape.page, old["nhom"], tape.height, tape.shelf, tape.chart
        )
    after = _body(investigate.report(dossier, ai))
    changed = [b for a, b in zip(before, after) if a != b] + after[len(before):] + before[len(after):]
    current = {p.id: x for p, x in dossier.answer.places}
    keys = list(current) if full else list(current)[:4]
    if list(archived) != keys or any(abs(archived[k] - current[k]) > 1e-12 for k in keys):
        changed.append("Thứ tự hoặc xác suất địa điểm đã thay đổi.")
    return old, current, changed


def repeat(
    folder: Path, told_on: date, candidates: list[Place], data: Path, new_ai, times: int, agents: int = 0, say=print
) -> tuple[str, str]:
    """Điều tra lại nhiều lần, không dùng lại câu trả lời nào của AI, để đo xác suất lệch bao nhiêu.

    Kho nguồn vẫn được dùng và bồi thêm qua từng lượt, đúng như khi dùng thật. Trả về bảng đo và báo cáo của
    lượt cuối, là lượt có kho đầy đủ nhất.
    """
    rows, names, guesses, text = [], {}, {}, ""
    for number in range(1, times + 1):
        say(f"=== Lượt {number}/{times}")
        with tempfile.TemporaryDirectory() as empty:
            ai = new_ai(Path(empty))
            keep = folder / FOLDER if number == times else folder / f"{FOLDER}_lap" / str(number)
            dossier, text = run(folder, told_on, candidates, data, ai, agents, say, keep)
        settled = not (dossier.searched or any(lead.searched for lead in dossier.leads))
        rows.append((dict((p.id, x) for p, x in dossier.answer.places), settled, ai.calls, ai.cost))
        names |= {p.id: p.name for p, _ in dossier.answer.places}
        guesses |= ai.guessed
    note = f"\nCột USD có phần chỉ là ước tính, vì {' và '.join(guesses)}." if guesses else ""
    return spread_report(rows, names) + note, text


def spread_report(rows: list[tuple[dict[str, float], bool, int, float]], names: dict[str, str]) -> str:
    """Bảng độ lệch. Lượt còn phải lên mạng thì chưa đủ kho nguồn, nên được tính riêng.

    Nơi không có tên trong một bảng đủ mọi nơi là 0%. Hồ sơ cũ chỉ giữ bốn nơi đầu, nên không có tên ở đó chỉ là không rõ.
    """

    def chance(table: dict[str, float], place: str) -> float | None:
        return table.get(place, 0.0 if math.fsum(table.values()) >= WHOLE else None)

    order = sorted(names, key=lambda p: -sum(row[0].get(p, 0) for row in rows))[:3]
    lines = ["| Lượt | " + " | ".join(names[p] for p in order) + " | Nguồn | Lượt gọi AI | USD theo giá API |"]
    lines += ["|---" * (len(order) + 4) + "|"]
    for number, (table, settled, calls, cost) in enumerate(rows, 1):
        source = "đủ trong kho" if settled else "còn tra thêm"
        cells = ["không rõ" if (x := chance(table, p)) is None else f"{x:.1%}" for p in order]
        lines.append(f"| {number} | " + " | ".join(cells) + f" | {source} | {calls} | {cost:.2f} |")
    lines.append("")
    for label, some in (("mọi lượt", rows), ("các lượt đã đủ kho nguồn", [r for r in rows if r[1]])):
        if len(some) < 2:
            lines.append(f"Tính trên {label}: mới có {len(some)} lượt, chưa đo được độ lệch.")
            continue
        values = [chance(row[0], order[0]) for row in some]
        if None in values:
            lines.append(f"Tính trên {label}: {values.count(None)}/{len(some)} lượt không rõ {names[order[0]]} được bao nhiêu, nên chưa đo được độ lệch.")
            continue
        middle = sum(values) / len(values)
        far = max(abs(v - middle) for v in values)
        verdict = "đạt" if far <= ALLOWED else "CHƯA đạt"
        lines.append(
            f"Tính trên {label} ({len(some)}): {names[order[0]]} trung bình {middle:.1%}, lượt xa nhất cách trung bình "
            f"{100 * far:.1f} điểm phần trăm. Yêu cầu không quá {100 * ALLOWED:.0f} điểm: {verdict}."
        )
    return "\n".join(lines)


def code_print() -> str:
    """Dấu vân tay của mã nguồn, để biết hồ sơ được ghi bằng đúng bản này hay không."""
    root = Path(__file__).parent
    return _print([p.read_text(encoding="utf-8") for p in sorted(root.glob("*.py")) + sorted(root.glob("*.csv"))])


def _print(parts: list[str]) -> str:
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()


# Tính ngay lúc nạp chương trình: một lượt điều tra kéo dài nhiều phút, mã nguồn có thể bị sửa trong lúc đó.
CODE = code_print()


def _clues(folder: Path) -> dict[str, str]:
    kinds = investigate.IMAGES | investigate.MEDIA | {".txt"}
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.iterdir()) if p.suffix.lower() in kinds}


def _body(text: str) -> list[str]:
    return [line for line in text.splitlines() if not line.startswith(COST_LINE)]
