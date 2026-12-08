# R59: Week 14 independent scoring replay

Executed the public R13 archive directly (not the GitHub daily presentation wrapper). Archive SHA-256 `01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247`; member checks passed.

Inputs: board SHA-256 `522b6f124029f3cfb177bc1d703ea4c8c2313274578d5ae8590676047795f8f6`, schedule SHA-256 `fce369d41d9a63edd18d8e8a537010128a9d2a2cb73cb43cb57496018e670d08`. Cutoff and declared source observation 2026-11-29T16:00:00+00:00. Retrospective only; timestamps and local provider identifiers not independently authenticated.

Command: `python tools/daily.py --date DATE --week 14 --board BOARD --schedule SCHEDULE --cutoff 2026-11-29T16:00:00+00:00 --source-observed 2026-11-29T16:00:00+00:00 --retrospective --output-dir NEW_OUTPUT`.

Dates 2026-12-04 and 2026-12-05 yielded 40 and 50 model rows, 4 and 5 feature matches, one positive unique contract each. Both receipts COMPLETE_RESEARCH_ONLY, production NO. Ledger hashes respectively `44e32cc9a6c9a9e9875d324cbadcff5ac55d2ae5e5ff9749b9cdc36202719dd8` and `000e98c0650309f80a1a155bd396369d99f9cc3aa51b716644deca258c50ef31`.

Compared with archived 90-row ledger by date, tip, matchup, period, market, side, selection, line, odds, model_version: all 90 keys matched. Maximum absolute errors: p_win 9.992007221626409e-16, p_push 1.1102230246251565e-16, ev 1.887379141862766e-15, full_kelly 2.112893193739751e-15. Feature-source strings differed for 90 rows; no other nonnumeric differences. No verified SP+ forecast matches. No model change.

Remaining: exact GitHub build_daily wrapper execution including HTML/JSON/XLSX, pasted-text parser integration, authenticated feature/quote provenance and native ChatGPT UI. This evidence does not certify those gates. Input files were local conversation artifacts; only their hashes and aggregate verification evidence are published here.
