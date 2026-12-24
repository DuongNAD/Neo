CREATE TABLE IF NOT EXISTS sources (
    id       INTEGER PRIMARY KEY,
    name     TEXT NOT NULL UNIQUE,
    url      TEXT,
    revision TEXT,
    license  TEXT
);

CREATE TABLE IF NOT EXISTS events (
    id         TEXT PRIMARY KEY,
    source_id  INTEGER NOT NULL REFERENCES sources(id),
    lunar_year INTEGER,          -- năm âm lịch theo tiêu đề; NULL nếu chưa biết
    line       INTEGER,
    quote      TEXT NOT NULL,    -- câu gốc
    summary_vi TEXT
);

CREATE TABLE IF NOT EXISTS evidence (
    id        INTEGER PRIMARY KEY,
    kind      TEXT NOT NULL CHECK (kind IN
              ('year', 'can_chi', 'era', 'order', 'gap', 'same_time', 'season_month')),
    event_a   TEXT NOT NULL REFERENCES events(id),
    event_b   TEXT REFERENCES events(id),  -- chỉ dùng cho quan hệ giữa hai sự kiện
    value     TEXT,
    source_id INTEGER NOT NULL REFERENCES sources(id),
    quote     TEXT NOT NULL,
    p_wrong   REAL NOT NULL DEFAULT 0.05 CHECK (p_wrong BETWEEN 0 AND 1),
    CHECK ((kind IN ('order', 'gap', 'same_time')) = (event_b IS NOT NULL))
);
