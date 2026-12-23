-- Linker /8 (approved 2026-12-23): user_paste_prebet research links, kept in their own table.
-- A ticket the strict linker could not credit may be linked to a user-pasted run (no Bovada quote time or IDs).
-- These rows are never in ticket_sheet_links, so they can never be a primary link, a signal_links cash row or a
-- strict segment. Append-only like every link table: a relink is a new link run.

CREATE TABLE ticket_paste_links (
 link_run_id INTEGER NOT NULL REFERENCES link_runs(link_run_id),
 bovada_reference TEXT NOT NULL,
 link_no INTEGER NOT NULL,                   -- 1..n per ticket (one per release view, D3)
 attribution_class TEXT NOT NULL CHECK (attribution_class IN (
   'PASTE_SIGNAL_EXACT', 'PASTE_SIGNAL_PRICE_DIFF', 'PASTE_SCORED_NOT_SIGNAL')),
 reason_code TEXT NOT NULL CHECK (reason_code IN (
   'PASTE_SIGNAL_EXACT', 'PASTE_SIGNAL_PRICE_DIFF', 'PASTE_AGAINST_MODEL_EV', 'PASTE_AGAINST_MODEL_PASS',
   'PASTE_AGAINST_MODEL_RESEARCH_EV', 'PASTE_MISSING_PROBABILITY')),
 reason TEXT,
 attribution_basis TEXT NOT NULL CHECK (attribution_basis = 'user_paste_prebet'),
 strict_reason_code TEXT NOT NULL,           -- the ticket's primary result in ticket_sheet_links (unchanged)
 sport TEXT NOT NULL, event_id TEXT, market TEXT, side TEXT, away TEXT, home TEXT,
 placed_utc TEXT NOT NULL, settled_utc TEXT, ticket_status TEXT, result TEXT,
 risk_cents INTEGER, net_pnl_cents INTEGER,
 line_placed REAL, price_placed REAL,
 run_key TEXT NOT NULL, row_no INTEGER, run_dir TEXT,
 ledger_sha256 TEXT,                         -- the pasted run's scored ledger
 archive_status TEXT NOT NULL CHECK (archive_status = 'USER_PASTE_UNAUTHENTICATED'),
 row_source TEXT NOT NULL CHECK (row_source IN ('MODELDATA_PIN', 'UNSEALED_FILE')),
 chronology TEXT NOT NULL CHECK (chronology = 'INGEST_BOUNDED'),   -- run time <= placement < kickoff
 quote_as_of_utc TEXT CHECK (quote_as_of_utc IS NULL),             -- unknown: the run time only bounds it
 score_as_of_utc TEXT NOT NULL,              -- the run's ingest / scoring time
 release_id TEXT, release_role TEXT, signal_basis TEXT, segment TEXT,
 line_scored REAL, price_scored REAL, ev_scored REAL,
 p_win_scored REAL, p_push_scored REAL, ev_placed REAL,
 probability_basis TEXT, p_win_decisive_scored REAL, ev_conditional_placed REAL, expectation_status TEXT,
 PRIMARY KEY (link_run_id, bovada_reference, link_no)
);

CREATE VIEW latest_ticket_paste_links AS
 SELECT * FROM ticket_paste_links WHERE link_run_id = (SELECT link_run_id FROM latest_link_run);

CREATE TRIGGER ticket_paste_links_no_update BEFORE UPDATE ON ticket_paste_links BEGIN SELECT RAISE(ABORT, 'append-only'); END;
CREATE TRIGGER ticket_paste_links_no_delete BEFORE DELETE ON ticket_paste_links BEGIN SELECT RAISE(ABORT, 'append-only'); END;
