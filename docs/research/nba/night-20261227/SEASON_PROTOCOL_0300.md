# Season and eligibility metadata — December 28, 2026, 3 AM Central

Night 20261227, N27-03. Resume d72f9f84b5885d9b7c27e264fde736af0b5b3359, both prior CI checks pass. Opening plan unchanged.

Hypothesis: source Season and eligibility flags describe a partition consistent with the authority's declared 7,588 development and 1,321 2024/25 validation records. Baseline 8,909 records, all Date/_date pairs valid/equal, coverage 2018-10-16–2025-06-22; season encoding and flags uninspected. This is metadata consistency, not actual training membership.

Pinned original CSV SHA256 f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485, header 7c8dd930f10c3c91c273afb58ef18fcf010c9d1e744d4d16b72dba86623550cb. Exact names only: Season (position1), Date (2), Holdout_2024_25 (40), Training_Eligible (57), Holdout_Flag (58). Preserve leading underscores elsewhere. No other column values interpreted. CSV framing traverses other fields but discards them. No score, market, feature, account, wager or outcome semantics.

All fixed source records, no row exclusion. Limits 20,000 rows, 1 MiB logical record, 61 exact unique names; 25 Season categories, 8 categories per flag, 256 combined groups. Flags remain raw bounded categorical strings, no truthiness coercion. Allow season values only year/year-range forms; flag values limited to blank/boolean/0/1/0.0/1.0 variants and fail if unexpected. Publish category counts and Date minima/maxima per Season and combined flag group only, no individual row identities.

Do not assume an October/calendar boundary or fit cutoff. First observe raw Season encodings, then compare only explicitly matching 2024/25 labels and raw flag groups to declared counts. Missing/ambiguous categories are reported without choosing based on outcomes. Agreement supports source-declared partition consistency; it does not prove fitted rows, chronological fold membership, untouched OOS or execution timing.

Test synthetic grouping with mismatched/blank flags, category rejection, bounded categories, deterministic repeat and unchanged source. Deliver reproducible aggregate function, safe manifest, discrepancy/decision report, checkpoint and exact next task. No fitting, scoring, promotion or Plan A change.
