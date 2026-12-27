import io
import json
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import pytest

from neo_timeline import gemini
from neo_timeline.ai import TALK_COST, WEB_COST, AIError, Assistant, guessed_cost

SCHEMA = {"type": "object", "properties": {"noi": {"type": "string"}, "gio": {"anyOf": [{"type": "integer"}, {"type": "null"}]}}}
GOOD = '{"noi": "Ba Vì", "gio": null}'


class Searcher:
    cost, asked = 0.0, 0

    def ask(self, prompt, schema, *, web):
        assert web
        self.asked += 1
        self.cost += 0.02
        return {"noi": "từ Claude", "gio": 1}


def google(text):
    steps = [{"type": "thought"}, {"type": "model_output", "content": [{"type": "text", "text": text}]}]
    return {"steps": steps, "usage": {"total_input_tokens": 1_000_000, "total_output_tokens": 0, "total_thought_tokens": 0}}


def router(text):
    return {"choices": [{"message": {"content": text}}], "usage": {"prompt_tokens": 10, "completion_tokens": 5}}


def assistant(tmp_path, replies, **config):
    """`replies` là câu trả lời lần lượt của máy chủ; số nguyên là mã lỗi HTTP, "treo" là không trả lời."""
    sent = []

    def server(request, timeout):
        sent.append(request)
        reply = replies[len(sent) - 1]
        if reply == "treo":
            raise TimeoutError
        if isinstance(reply, int):
            raise urllib.error.HTTPError(request.full_url, reply, "", {}, io.BytesIO(b"khoa-1 da het luot"))
        return io.BytesIO(json.dumps(reply).encode())

    config = {"NEO_GEMINI_KEYS": "khoa-1, khoa-2"} | config
    return gemini.Gemini(tmp_path, "low", config, Searcher(), open_url=server), sent


def test_reads_the_answer_from_google_and_does_not_let_it_store_the_request(tmp_path):
    ai, sent = assistant(tmp_path, [google(GOOD)])
    assert ai.ask("hỏi", SCHEMA) == {"noi": "Ba Vì", "gio": None}
    body = json.loads(sent[0].data)
    assert body["store"] is False and body["generation_config"] == {"thinking_level": "low"} and "tools" not in body
    assert ai.cost == pytest.approx(1.5) and "khoa" not in sent[0].full_url


def test_next_key_is_used_when_one_runs_out_and_keys_never_leak(tmp_path):
    ai, sent = assistant(tmp_path, [429, google(GOOD), google(GOOD)])
    ai.ask("một", SCHEMA)
    ai.ask("hai", SCHEMA)
    assert [r.get_header("X-goog-api-key") for r in sent] == ["khoa-1", "khoa-2", "khoa-2"]
    ai, _ = assistant(tmp_path, [429, 429])
    with pytest.raises(AIError) as stop:
        ai.ask("ba", SCHEMA)
    assert "429" in str(stop.value) and "khoa-1" not in str(stop.value)


def test_hung_request_is_retried_but_not_forever(tmp_path):
    ai, sent = assistant(tmp_path, ["treo", google(GOOD)])
    assert ai.ask("một", SCHEMA)["noi"] == "Ba Vì" and len(sent) == 2
    ai, sent = assistant(tmp_path, ["treo"] * 9)
    with pytest.raises(AIError, match="không có trả lời"):
        ai.ask("hai", SCHEMA)
    assert len(sent) == gemini.MAX_HANGS


def test_router_gets_openai_style_request_and_answers_in_a_code_block_are_read(tmp_path):
    photo = tmp_path / "a.png"
    photo.write_bytes(b"x")
    ai, sent = assistant(
        tmp_path, [router(f"```json\n{GOOD}\n```")], NEO_ROUTER_URL="http://may-toi/v1/", NEO_ROUTER_KEYS="r1", NEO_GEMINI_MODEL="ten/khac"
    )
    assert ai.ask("tả ảnh", SCHEMA, images=[photo])["noi"] == "Ba Vì"
    body = json.loads(sent[0].data)
    assert sent[0].full_url == "http://may-toi/v1/chat/completions" and body["model"] == "ten/khac"
    assert body["messages"][0]["content"][1]["image_url"]["url"].startswith("data:image/png;base64,")


def test_web_search_stays_with_claude_unless_told_otherwise(tmp_path):
    ai, sent = assistant(tmp_path, [google(GOOD)])
    assert ai.ask("tra", SCHEMA, web=True)["noi"] == "từ Claude" and not sent
    assert ai.cost == pytest.approx(0.02)
    ai, sent = assistant(tmp_path, [google(GOOD)], NEO_TIM_MANG="gemini")
    ai.ask("tra tiếp", SCHEMA, web=True)
    assert {t["type"] for t in json.loads(sent[0].data)["tools"]} == {"google_search", "url_context"}


def test_a_ban_leaves_behind_the_old_answers_of_gemini_and_of_the_claude_that_searches_for_it(tmp_path):
    ran, last = [], {"type": "result", "structured_output": {"noi": "từ Claude", "gio": 1}, "total_cost_usd": 0.02}

    def look(*blocked):
        claude = Assistant(tmp_path, run=lambda command, **kwargs: ran.append(command) or SimpleNamespace(stdout=json.dumps(last), stderr=""))
        ai = gemini.Gemini(tmp_path, "low", {"NEO_GEMINI_KEYS": "khoa-1"}, claude)
        ai.blocked = claude.blocked = blocked
        ai.ask("tra", SCHEMA, web=True)
        return len(ran)

    assert look() == look() == 1 and look("blog.vn") == look("blog.vn") == 2
    ai, sent = assistant(tmp_path, [google(GOOD)] * 2, NEO_TIM_MANG="gemini")
    ai.ask("tự tra", SCHEMA, web=True)
    ai.blocked = ("blog.vn",)
    with pytest.raises(AIError, match="chưa hỗ trợ --chan"):  # không lấy câu trả lời cũ, mà cũng không tra khi chưa lọc được
        ai.ask("tự tra", SCHEMA, web=True)
    assert len(sent) == 1


def test_a_model_without_a_known_price_is_charged_at_the_highest_one_and_stops_at_the_cap(tmp_path, monkeypatch):
    monkeypatch.setattr(gemini, "PRICES", {"dat-luc-vao": (3.0, 7.0), "dat-luc-ra": (1.0, 9.0)})
    million = {"usage": {"total_input_tokens": 1_000_000, "total_output_tokens": 1_000_000}}
    ai, sent = assistant(tmp_path, [google(GOOD) | million] * 2, NEO_GEMINI_MODEL="gemini-la")
    ai.total = 11.0
    ai.ask("một", SCHEMA)
    assert ai.cost == pytest.approx(3.0 + 9.0)
    assert guessed_cost(ai) == ", trong đó 12.00 USD là ước tính vì chưa biết giá của gemini-la nên tính theo giá cao nhất trong bảng giá"
    with pytest.raises(AIError, match="hết 11 USD .có phần chỉ là ước tính"):
        ai.ask("hai", SCHEMA)
    assert len(sent) == 1


def test_estimates_cover_failed_calls_and_agents_asking_at_once_but_not_the_known_part(tmp_path):
    ai, _ = assistant(tmp_path, [google("không phải JSON"), *[google(GOOD)] * 6], NEO_GEMINI_MODEL="gemini-la")
    ai.total = 100.0
    with pytest.raises(AIError, match="sai khuôn"):
        ai.ask("hỏng", SCHEMA)
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda number: ai.agent(number).ask(f"việc {number}", SCHEMA), range(6)))
    ai.ask("tra", SCHEMA, web=True)  # lượt này do Claude làm nên biết giá thật
    guessed = 7 * max(price for price, _ in gemini.PRICES.values())  # mỗi lượt đúng một triệu token vào
    assert ai.cost == pytest.approx(guessed + 0.02) and list(ai.guessed.values()) == [pytest.approx(guessed)]


def test_a_known_price_is_not_called_an_estimate_but_a_hidden_token_count_is(tmp_path):
    hidden = [google(GOOD) | {"usage": usage} for usage in (None, {"total_input_tokens": None})]
    ai, _ = assistant(tmp_path, [google(GOOD), *hidden])
    ai.ask("một", SCHEMA)
    assert ai.cost == pytest.approx(1.5) and guessed_cost(ai) == ""
    ai.ask("hai", SCHEMA), ai.ask("ba", SCHEMA)
    assert ai.cost == pytest.approx(1.5 + 2 * TALK_COST) and "0.20 USD là ước tính vì máy chủ không báo số token" in guessed_cost(ai)
    ai, _ = assistant(tmp_path / "tra", [google(GOOD) | {"usage": None}], NEO_TIM_MANG="gemini")
    ai.ask("tra", SCHEMA, web=True)
    assert ai.cost == pytest.approx(WEB_COST)  # lượt tra mạng đắt hơn lượt thường


@pytest.mark.parametrize("text", ["không phải JSON", '{"noi": 5, "gio": null}', '{"noi": "x"}'])
def test_answer_in_the_wrong_shape_is_refused(tmp_path, text):
    ai, _ = assistant(tmp_path, [google(text)])
    with pytest.raises(AIError):
        ai.ask("hỏi", SCHEMA)


def test_env_file_is_read_and_blank_keys_are_refused(tmp_path, monkeypatch):
    for name in ("NEO_GEMINI_KEYS", "NEO_ROUTER_URL"):
        monkeypatch.delenv(name, raising=False)
    path = tmp_path / ".env"
    path.write_text("# ghi chú\nNEO_GEMINI_KEYS=\"a,b\"\nNEO_ROUTER_URL=\nKHAC=1\n", encoding="utf-8")
    assert gemini.settings(path) == {"NEO_GEMINI_KEYS": "a,b"}
    with pytest.raises(ValueError, match="NEO_GEMINI_KEYS"):
        gemini.Gemini(tmp_path, "low", {}, Searcher())


def test_each_agent_starts_with_its_own_key_but_shares_the_bill(tmp_path):
    ai, sent = assistant(tmp_path, [google(GOOD), google(GOOD)])
    ai.agent(0).ask("một", SCHEMA)
    ai.agent(1).ask("hai", SCHEMA)
    assert [r.get_header("X-goog-api-key") for r in sent] == ["khoa-1", "khoa-2"]
    assert ai.calls == 2 and ai.cost == pytest.approx(3.0)


def test_keys_from_both_fields_are_merged_without_duplicates(tmp_path, monkeypatch):
    for name in ("NEO_GEMINI_KEYS", "NEO_ROUTER_URL", "API_KHAC"):
        monkeypatch.delenv(name, raising=False)
    path = tmp_path / ".env"
    path.write_text('NEO_GEMINI_KEYS=a,b\n\nAPI_KHAC=b\nc,\n# ghi chú\n"a"\nd\nNEO_TIM_MANG=claude\n', encoding="utf-8")
    assert gemini.settings(path) == {"NEO_GEMINI_KEYS": "a,b,c,d", "NEO_TIM_MANG": "claude"}
