from neo_timeline.chronicle.events import clean, sentences, split_events

TEXT = """丙戌建中二年{{annotate|宋寳慶二年}}春正月，冊昭皇為皇-{后}-。

二月，定律令條例。
:史臣吳士連曰：此不可法。
丁亥三年{{annotate|宋寳慶三年}}秋八月十日，守度弑惠宗。先是，李上皇嘗出逰東市，曰：「拔。則拔。」至是，令人排辨香花。

十月，遣使如元。明年正月，元世祖崩，
成宗立。"""


def rows():
    return [(e.id, e.year, e.kind, e.season, e.month, e.day) for e in split_events(TEXT)]


def test_splits_by_paragraph_and_keeps_heading_year():
    assert rows()[:2] == [
        ("q5-0001-1", 1226, "main", "春", 1, None),
        ("q5-0003-1", 1226, "main", "", 2, None),
    ]


def test_flashback_does_not_get_heading_year_and_narrative_resumes():
    assert [(r[1], r[2]) for r in rows()[2:5]] == [(1227, "main"), (None, "flashback"), (1227, "main")]
    assert rows()[2][3:] == ("秋", 8, 10)


def test_next_year_does_not_get_heading_year_and_joins_wrapped_line():
    event = split_events(TEXT)[-1]
    assert (event.year, event.kind) == (None, "next_year")
    assert event.quote.endswith("成宗立。")


def test_historian_comment_is_not_an_event():
    assert not any("史臣" in e.quote for e in split_events(TEXT))


def test_every_quote_is_verbatim():
    assert all(e.quote in TEXT for e in split_events(TEXT))


def test_sentences_rejoin_to_the_original_and_keep_speech_whole():
    raw = "守度曰：「拔則拔。深根。」惠宗撥起。{{annotate|時人。謂之}}出柩。"
    assert "".join(sentences(raw)) == raw
    assert sentences(raw)[0].endswith("」")


def test_clean_removes_nested_wiki_marks():
    assert clean("假道征-{-{占}-}-城[34b*7*16]{{annotate|注}}") == "假道征占城"
