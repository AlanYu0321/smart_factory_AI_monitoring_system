CREATE TABLE IF NOT EXISTS recommendations (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    affected_metric TEXT NOT NULL,
    likely_cause TEXT,
    suggested_action TEXT NOT NULL,
    confidence REAL NOT NULL,
    priority TEXT NOT NULL,
    status TEXT NOT NULL,
    evidence_window_start TEXT NOT NULL,
    evidence_window_end TEXT NOT NULL,
    created_at TEXT NOT NULL,
    reviewed_by TEXT,
    reviewed_at TEXT,
    feedback TEXT
);
