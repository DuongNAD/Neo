import json
import os
import subprocess
import sys
import threading
import time
from types import SimpleNamespace

import pytest

from neo_timeline import search_guard
from neo_timeline.ai import TEXT, AIError, Assistant, Leaked, record

ASK = record(tra_loi=TEXT)


def done(cost=0.01, *events):
    last = {"type": "result", "structured_output": {"tra_loi": "Bà Đen"}, "total_cost_usd": cost}
    return SimpleNamespace(stdout="\n".join(json.dumps(e, ensure_ascii=False) for e in (*events, last)), stderr="")


def test_many_calls_at_once_do_not_run_past_the_cap(tmp_path):
    started = []

    def slow(command, **kwargs):
        started.append(1)
        time.sleep(0.02)
        return done(0.25)

    ai = Assistant(tmp_path, total=5.0, run=slow)
    ai.cost = 4.9
    refused = []

    def one(number):
        try:
            ai.ask(f"việc {number}", ASK)
        except AIError as error:
            refused.append(str(error))

    threads = [threading.Thread(target=one, args=(n,)) for n in range(12)]
    [t.start() for t in threads]
    [t.join(10) for t in threads]
    assert len(started) == 1 and len(refused) == 11 and ai.cost == pytest.approx(5.15)


def test_far_from_the_cap_calls_still_run_side_by_side(tmp_path):
    together = threading.Barrier(6, timeout=5)

    def wait(command, **kwargs):
        together.wait()  # chỉ qua được khi cả sáu lượt cùng chạy
        return done()

    ai = Assistant(tmp_path, run=wait)
    threads = [threading.Thread(target=ai.ask, args=(f"việc {n}", ASK)) for n in range(6)]
    [t.start() for t in threads]
    [t.join(10) for t in threads]
    assert ai.calls == 6


def test_a_failed_call_gives_its_share_of_the_cap_back(tmp_path):
    def broken(command, **kwargs):
        raise subprocess.TimeoutExpired("claude", 1)

    ai = Assistant(tmp_path, run=broken)
    with pytest.raises(AIError):
        ai.ask("việc", ASK)
    assert ai._spent["held"] == 0 and ai._spent["searching"] == 0


def test_claude_is_always_talked_to_in_utf8_and_a_cut_answer_is_asked_again(tmp_path):
    seen = []

    def run(command, **kwargs):
        seen.append(kwargs["encoding"])
        return done()

    Assistant(tmp_path, run=run).ask("việc", ASK)
    [saved] = tmp_path.glob("*.json")
    saved.write_text(saved.read_text(encoding="utf-8")[:9], encoding="utf-8")  # máy tắt lúc đang ghi
    assert Assistant(tmp_path, run=run).ask("việc", ASK) == {"tra_loi": "Bà Đen"} and seen == ["utf-8", "utf-8"]


def search(address):
    return (
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "t1", "name": "WebSearch", "input": {"query": "blog.vn"}}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t1", "content": f'Links: [{{"url":"{address}"}}]'}]}},
    )


@pytest.mark.parametrize(
    ("address", "leaked"),
    [("https://blog.vn/bai-goc", True), ("https://m.blog.vn/x", True), ("https://khongphaiblog.vn/x", False), ("https://blog.vn.khac.com/x", False)],
)
def test_an_answer_that_saw_a_blocked_site_in_the_search_results_is_thrown_away(tmp_path, address, leaked):
    ai = Assistant(tmp_path, run=lambda command, **kwargs: done(0.02, *search(address)))
    ai.blocked = ("blog.vn",)
    if leaked:
        with pytest.raises(AIError, match="trang bị cấm"):
            ai.ask("tra giúp", ASK, web=True)
        assert ai.cost == pytest.approx(0.02) and not list(tmp_path.glob("*.json"))
    else:
        ai.ask("tra giúp", ASK, web=True)


def test_blocked_sites_are_added_to_every_search_by_a_real_hook_process(tmp_path):
    commands = []
    ai = Assistant(tmp_path, run=lambda command, **kwargs: commands.append(command) or done())
    ai.blocked = ("blog.vn", "b.com")
    ai.ask("tra giúp", ASK, web=True)
    ai.ask("không tra", ASK)
    settings = json.loads(commands[0][commands[0].index("--settings") + 1])
    [rule] = settings["hooks"]["PreToolUse"]
    assert rule["matcher"] == "WebSearch" and "--settings" not in commands[1]
    ran = subprocess.run(  # bảng mã mặc định của Windows không đọc được chữ "Đ"
        [sys.executable, search_guard.__file__, "blog.vn"], input=json.dumps({"tool_input": {"query": "Điện Biên"}}, ensure_ascii=False),
        capture_output=True, text=True, encoding="utf-8", check=True, env=os.environ | {"PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"},
    )
    assert json.loads(ran.stdout)["hookSpecificOutput"]["updatedInput"] == {"query": "Điện Biên", "blocked_domains": ["blog.vn"]}, ran.stderr


def test_a_web_answer_found_before_a_ban_is_not_reused_under_it(tmp_path):
    ran = []

    def ask(prompt, *blocked, web=True):
        ai = Assistant(tmp_path, run=lambda command, **kwargs: ran.append(prompt) or done())
        ai.blocked = blocked
        ai.ask(prompt, ASK, web=web)
        return len(ran)

    assert ask("tra giúp") == 1 and ask("tra giúp") == 1
    assert ask("tra giúp", "blog.vn") == 2  # câu trả lời cũ có thể lấy từ chính blog.vn
    assert ask("tra giúp", "blog.vn", "b.com") == 3 and ask("tra giúp", "b.com", "blog.vn", "b.com") == 3  # cùng một danh sách thì dùng lại được
    assert ask("không tra", web=False) == 4 and ask("không tra", "blog.vn", web=False) == 4


def test_a_ban_changes_only_the_keys_of_web_calls(tmp_path):
    ai, photo = Assistant(tmp_path, "mau", "low"), tmp_path / "a.png"
    photo.write_bytes(b"x")
    calls = [(False, []), (True, []), (False, [photo])]
    known = ["aa844a8be0f9fa90bd9069c2", "c73e178479964c7ddda01785", "090b6908ea4772735a468e2c"]  # khoá trong các hồ sơ đã ghi, đổi là không phát lại được
    assert [ai.key("tra giúp", ASK, *call) for call in calls] == known
    ai.blocked = ("blog.vn", "b.com")
    assert [ai.key("tra giúp", ASK, *call) for call in calls] == [known[0], "63b533d084174cc304730a17", known[2]]


def test_the_search_filter_respects_what_the_ai_already_asked_for():
    assert search_guard.guard({"query": "a", "blocked_domains": ["x.com"]}, ["blog.vn"])["blocked_domains"] == ["blog.vn", "x.com"]
    assert search_guard.guard({"query": "a", "allowed_domains": ["m.blog.vn", "y.vn"]}, ["blog.vn"]) == {"query": "a", "allowed_domains": ["y.vn"]}
    assert search_guard.guard({"query": "a", "allowed_domains": ["blog.vn"]}, ["blog.vn"]) == {"query": "a", "blocked_domains": ["blog.vn"]}


def test_a_leaked_search_can_be_told_from_other_failures(tmp_path):
    ai = Assistant(tmp_path, run=lambda command, **kwargs: done(0.02, *search("https://blog.vn/bai-goc")))
    ai.blocked = ("blog.vn",)
    with pytest.raises(Leaked):
        ai.ask("tra giúp", ASK, web=True)


def test_what_the_web_tools_showed_is_kept_beside_the_answer(tmp_path, monkeypatch):
    monkeypatch.setattr("neo_timeline.ai.SEEN", 40)
    opened = (
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "t2", "name": "WebFetch", "input": {"url": "https://b.com/x", "prompt": "đọc"}}]}},
        {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t2", "content": [{"type": "text", "text": "y" * 99}]}]}},
        {"type": "user", "message": {"content": "chữ thường, không phải kết quả của công cụ nào"}},
    )
    ran = []
    ai = Assistant(tmp_path, run=lambda command, **kwargs: ran.append(1) or done(0.02, *search("https://khac.vn/x"), *opened))
    ai.ask("tra giúp", ASK, web=True), ai.ask("nghĩ thôi", ASK)
    [kept] = tmp_path.glob("*.web.json")  # lượt không lên mạng thì không có gì để giữ
    looked, read = json.loads(kept.read_text(encoding="utf-8"))
    assert (looked["cong_cu"], looked["hoi"]) == ("WebSearch", "blog.vn") and "khac.vn" in looked["ra"]
    assert (read["cong_cu"], read["hoi"]) == ("WebFetch", "https://b.com/x") and len(read["ra"]) == 40
    assert "thay" not in ai.journal[0]
    ai.ask("tra giúp", ASK, web=True)
    assert len(ran) == 2  # file giữ thêm không làm hỏng bộ nhớ đệm


def test_budget_flag_never_exceeds_the_remaining_balance(tmp_path):
    sent = []
    ai = Assistant(tmp_path, total=5.0, run=lambda command, **kwargs: sent.append(command) or done())
    ai.cost = 4.9
    ai.ask("tiếp", ASK)
    assert float(sent[0][sent[0].index("--max-budget-usd") + 1]) == pytest.approx(.1)


def test_filter_catches_blocked_addresses_in_output_and_fetch(tmp_path):
    block = {"type": "tool_use", "id": "f", "name": "WebFetch", "input": {"url": "https://m.blog.vn./nguon"}}
    events = [
        {"type": "assistant", "message": {"content": [block]}},
        {"type": "result", "structured_output": {"url": "https://blog.vn/nguon"}},
    ]
    for number, event in enumerate(events):
        def fake_run(command, reply=event, **kwargs):
            return done(.01, reply)

        ai = Assistant(tmp_path, run=fake_run)
        ai.blocked = ("blog.vn",)
        with pytest.raises(AIError, match="trang bị cấm"):
            ai.ask(str(number), ASK, web=True)
    assert not list(tmp_path.glob("*.json"))
