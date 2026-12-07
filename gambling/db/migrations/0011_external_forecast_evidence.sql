-- Append-only external forecast evidence. PuckCast remains a baseline/provenance
-- source and is never inserted into model_scores or granted model authority.
CREATE TABLE external_forecast_captures (
 capture_id TEXT PRIMARY KEY,
 provider TEXT NOT NULL CHECK (provider = 'PuckCast'),
 endpoint TEXT NOT NULL,
 response_url TEXT NOT NULL,
 http_status INTEGER NOT NULL,
 request_started_utc TEXT NOT NULL,
 captured_utc TEXT NOT NULL,
 generated_at_utc TEXT,
 model_version TEXT,
 status TEXT NOT NULL CHECK (status IN ('CAPTURED', 'BLOCKED_VALIDATION')),
 games INTEGER,
 raw_path TEXT NOT NULL,
 raw_sha256 TEXT NOT NULL,
 normalized_path TEXT,
 normalized_sha256 TEXT,
 receipt_json TEXT NOT NULL,
 ingested_utc TEXT NOT NULL
);

CREATE TABLE external_forecast_rows (
 capture_id TEXT NOT NULL REFERENCES external_forecast_captures(capture_id),
 provider_game_id TEXT NOT NULL,
 game_date TEXT NOT NULL,
 start_time_utc TEXT NOT NULL,
 home_team TEXT NOT NULL,
 away_team TEXT NOT NULL,
 home_win_prob REAL NOT NULL,
 away_win_prob REAL NOT NULL,
 grade TEXT NOT NULL CHECK (grade IN ('A', 'B', 'C')),
 PRIMARY KEY (capture_id, provider_game_id)
);

CREATE INDEX idx_external_forecast_game
 ON external_forecast_rows(provider_game_id, start_time_utc);
CREATE INDEX idx_external_forecast_capture_time
 ON external_forecast_captures(captured_utc, provider);

CREATE TRIGGER external_forecast_captures_no_update
 BEFORE UPDATE ON external_forecast_captures
 BEGIN SELECT RAISE(ABORT, 'external_forecast_captures is append-only'); END;
CREATE TRIGGER external_forecast_captures_no_delete
 BEFORE DELETE ON external_forecast_captures
 BEGIN SELECT RAISE(ABORT, 'external_forecast_captures is append-only'); END;
CREATE TRIGGER external_forecast_rows_no_update
 BEFORE UPDATE ON external_forecast_rows
 BEGIN SELECT RAISE(ABORT, 'external_forecast_rows is append-only'); END;
CREATE TRIGGER external_forecast_rows_no_delete
 BEFORE DELETE ON external_forecast_rows
 BEGIN SELECT RAISE(ABORT, 'external_forecast_rows is append-only'); END;
