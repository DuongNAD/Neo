import sqlite3

import pytest

from neo_timeline.chronicle.db import connect


@pytest.fixture
def db():
    connection = connect(":memory:")
    connection.execute("INSERT INTO sources (id, name) VALUES (1, 'Toàn thư')")
    connection.executemany(
        "INSERT INTO events (id, source_id, quote) VALUES (?, 1, ?)", [("a", "甲"), ("b", "乙")]
    )
    yield connection
    connection.close()


def add(db, kind, event_b):
    db.execute(
        "INSERT INTO evidence (kind, event_a, event_b, source_id, quote) VALUES (?, 'a', ?, 1, 'x')",
        (kind, event_b),
    )


def test_accepts_relation_and_defaults_to_5_percent_wrong(db):
    add(db, "order", "b")
    assert db.execute("SELECT p_wrong FROM evidence").fetchone() == (0.05,)


@pytest.mark.parametrize("kind, event_b", [("order", None), ("year", "b"), ("guess", None), ("order", "zzz")])
def test_rejects_malformed_evidence(db, kind, event_b):
    with pytest.raises(sqlite3.IntegrityError):
        add(db, kind, event_b)
