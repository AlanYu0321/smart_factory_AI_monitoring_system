CREATE TABLE IF NOT EXISTS operational_metrics (
    id TEXT PRIMARY KEY,
    metric_name TEXT NOT NULL,
    value REAL NOT NULL,
    unit TEXT NOT NULL,
    window_start TEXT NOT NULL,
    window_end TEXT NOT NULL,
    line_id TEXT,
    station_id TEXT,
    created_at TEXT NOT NULL
);
