-- Ticket -> bet-sheet row attribution (docs/betsheets/attribution-spec.md, approved 2026-12-09, D1-D5).
-- Account data, so it lives in the accounts database. Append-only: a re-link after a new import is a new link run.

CREATE TABLE link_runs (
 link_run_id INTEGER PRIMARY KEY,
 accounts_run_id INTEGER NOT NULL,          -- the accounts import (dq_runs.run_id) whose tickets were linked
 created_utc TEXT NOT NULL,
 linker TEXT NOT NULL,                       -- module/version
 scoring_db_sha256 TEXT,                     -- gambling.sqlite at link time (pipeline_runs / pipeline_sheet_rows)
 sports TEXT NOT NULL,                       -- JSON list of sports linked (D5: NBA, NFL first)
 counts_json TEXT NOT NULL                   -- tickets per class
);

CREATE TABLE ticket_sheet_links (
 link_run_id INTEGER NOT NULL REFERENCES link_runs(link_run_id),
 bovada_reference TEXT NOT NULL,
 link_no INTEGER NOT NULL,                   -- 1..n per ticket (one per credited release view, D3)
 is_primary INTEGER NOT NULL CHECK (is_primary IN (0, 1)),   -- exactly one per ticket: used for totals (no double count)
 attribution_class TEXT NOT NULL CHECK (attribution_class IN (
   'SHEET_SIGNAL_EXACT', 'SHEET_SIGNAL_PRICE_DIFF', 'SHEET_SCORED_NOT_SIGNAL',
   'NOT_ON_SHEET', 'MULTI_LEG', 'PRE_ARCHIVE')),
 reason_code TEXT NOT NULL CHECK (reason_code IN (
   'SIGNAL_EXACT', 'SIGNAL_PRICE_DIFF', 'AGAINST_MODEL_EV', 'AGAINST_MODEL_PASS', 'AGAINST_MODEL_RESEARCH_EV',
   'MISSING_PROBABILITY', 'MULTI_LEG', 'UNSUPPORTED_SPORT', 'LIVE_BET', 'NON_FULL_GAME', 'UNSUPPORTED_MARKET',
   'PRE_ARCHIVE', 'SEAL_BROKEN', 'CHRONOLOGY_UNVERIFIED', 'SCORED_AFTER_PLACEMENT', 'MISMATCHED_LINE_OR_SIDE',
   'MISSING_EVENT')),
 reason TEXT,
 attribution_basis TEXT CHECK (attribution_basis IS NULL OR attribution_basis = 'original_prebet'),
 sport TEXT, event_id TEXT, market TEXT, side TEXT, away TEXT, home TEXT,
 placed_utc TEXT, settled_utc TEXT, ticket_status TEXT, result TEXT,
 risk_cents INTEGER, net_pnl_cents INTEGER,
 line_placed REAL, price_placed REAL,
 run_key TEXT, row_no INTEGER, quote_id TEXT,                 -- the credited sheet row (D1: latest run before placement)
 run_dir TEXT, archive_status TEXT,
 chronology TEXT CHECK (chronology IS NULL OR chronology = 'VERIFIED'),   -- quote <= score <= placement
 release_id TEXT, release_role TEXT,
 signal_basis TEXT,                                           -- ORIGINAL_MODEL | RESEARCH_BROAD_V3 | NOT_SIGNAL:<basis>
 segment TEXT,                                                -- original tier, or research EV bucket (EV_0_2 ...)
 line_scored REAL, price_scored REAL, ev_scored REAL,
 p_win_scored REAL, p_push_scored REAL,                       -- the credited view's probabilities (NULL if none)
 ev_placed REAL,                                              -- push-aware EV at the ticket's own price
 quote_as_of_utc TEXT, score_as_of_utc TEXT,
 PRIMARY KEY (link_run_id, bovada_reference, link_no)
);
CREATE INDEX idx_ticket_links_segment ON ticket_sheet_links(release_id, market, segment);

CREATE VIEW latest_link_run AS SELECT max(link_run_id) AS link_run_id FROM link_runs;
CREATE VIEW latest_ticket_sheet_links AS
 SELECT * FROM ticket_sheet_links WHERE link_run_id = (SELECT link_run_id FROM latest_link_run);

CREATE TRIGGER link_runs_no_update BEFORE UPDATE ON link_runs BEGIN SELECT RAISE(ABORT, 'append-only'); END;
CREATE TRIGGER link_runs_no_delete BEFORE DELETE ON link_runs BEGIN SELECT RAISE(ABORT, 'append-only'); END;
CREATE TRIGGER ticket_sheet_links_no_update BEFORE UPDATE ON ticket_sheet_links BEGIN SELECT RAISE(ABORT, 'append-only'); END;
CREATE TRIGGER ticket_sheet_links_no_delete BEFORE DELETE ON ticket_sheet_links BEGIN SELECT RAISE(ABORT, 'append-only'); END;
