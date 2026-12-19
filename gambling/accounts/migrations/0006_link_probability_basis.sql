-- Linker /3 (PR #73 consolidation, 2026-12-14): keep unconditional and decisive-outcome probabilities apart.
-- Append-only: new nullable columns; existing link runs keep NULL (they were written by linker /2).
ALTER TABLE ticket_sheet_links ADD COLUMN probability_basis TEXT;      -- UNCONDITIONAL | CONDITIONAL_DECISIVE | NULL
ALTER TABLE ticket_sheet_links ADD COLUMN p_win_decisive_scored REAL;  -- P(win | decisive), conditional rows only
ALTER TABLE ticket_sheet_links ADD COLUMN ev_conditional_placed REAL;  -- EV per unit given a decisive result
ALTER TABLE ticket_sheet_links ADD COLUMN expectation_status TEXT;     -- AVAILABLE or the reason ev_placed is NULL
ALTER TABLE ticket_sheet_links ADD COLUMN row_source TEXT;             -- SEALED_FILE | RECORDED_ROWS
