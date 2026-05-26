CREATE TABLE IF NOT EXISTS product_images (
    id TEXT PRIMARY KEY,
    storage_path TEXT NOT NULL,
    original_filename TEXT NOT NULL,
    content_type TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    checksum TEXT NOT NULL,
    uploaded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS production_metadata (
    id TEXT PRIMARY KEY,
    product_id TEXT NOT NULL,
    production_status TEXT NOT NULL,
    line_id TEXT,
    station_id TEXT,
    captured_at TEXT NOT NULL,
    submitted_by TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS inspection_results (
    id TEXT PRIMARY KEY,
    image_id TEXT NOT NULL REFERENCES product_images(id),
    metadata_id TEXT NOT NULL REFERENCES production_metadata(id),
    classification TEXT NOT NULL,
    defect_location TEXT,
    confidence REAL NOT NULL,
    processing_time_ms INTEGER NOT NULL,
    model_version TEXT NOT NULL,
    rationale TEXT NOT NULL,
    review_state TEXT NOT NULL,
    reviewed_by TEXT,
    reviewed_at TEXT,
    review_feedback TEXT,
    created_at TEXT NOT NULL
);
