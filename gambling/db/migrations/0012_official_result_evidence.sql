-- Append-only completed NHL result evidence from the official score API.
-- These rows are historical observations; they do not alter frozen model scores.
CREATE TABLE official_result_captures (
 capture_id TEXT PRIMARY KEY,
 sport TEXT NOT NULL CHECK (sport = 'NHL'),
 date_ct TEXT NOT NULL,
 endpoint TEXT NOT NULL,
 response_url TEXT NOT NULL,
 http_status INTEGER NOT NULL,
 captured_utc TEXT NOT NULL,
 raw_sha256 TEXT NOT NULL,
 status TEXT NOT NULL CHECK (status IN ('CAPTURED', 'BLOCKED_VALIDATION')),
 games INTEGER,
 raw_path TEXT NOT NULL,
 normalized_path TEXT,
 normalized_sha256 TEXT,
 receipt_json TEXT NOT NULL,
 ingested_utc TEXT NOT NULL
);

CREATE TABLE official_result_rows (
 capture_id TEXT NOT NULL REFERENCES official_result_captures(capture_id),
 official_game_id TEXT NOT NULL,
 game_date TEXT NOT NULL,
 start_utc TEXT NOT NULL,
 away_team TEXT NOT NULL,
 home_team TEXT NOT NULL,
 away_score INTEGER NOT NULL,
 home_score INTEGER NOT NULL,
 game_state TEXT NOT NULL CHECK (game_state IN ('FINAL', 'OFF')),
 result_status TEXT NOT NULL,
 PRIMARY KEY (capture_id, official_game_id)
);

CREATE INDEX idx_official_result_game
 ON official_result_rows(official_game_id, game_date);
CREATE INDEX idx_official_result_capture_date
 ON official_result_captures(date_ct, captured_utc);

CREATE TRIGGER official_result_captures_no_update
 BEFORE UPDATE ON official_result_captures
 BEGIN SELECT RAISE(ABORT, 'official_result_captures is append-only'); END;
CREATE TRIGGER official_result_captures_no_delete
 BEFORE DELETE ON official_result_captures
 BEGIN SELECT RAISE(ABORT, 'official_result_captures is append-only'); END;
CREATE TRIGGER official_result_rows_no_update
 BEFORE UPDATE ON official_result_rows
 BEGIN SELECT RAISE(ABORT, 'official_result_rows is append-only'); END;
CREATE TRIGGER official_result_rows_no_delete
 BEFORE DELETE ON official_result_rows
 BEGIN SELECT RAISE(ABORT, 'official_result_rows is append-only'); END;
