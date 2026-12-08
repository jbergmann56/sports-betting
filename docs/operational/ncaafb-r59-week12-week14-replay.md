# R59 — Week 12 and Week 14 scoring replay
Executed locally on 2026-11-30 using the sanitized R13 runtime ZIP, SHA-256
01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247.

## Week 12
Verified archived NCAAFB_WEEK12_COHERENT_SHADOW_V3_PREGAME.csv against its freeze manifest SHA-256 d6313cff7d1fa3663ebaa07e32864f9165b7fbe09c2a9c5bb33bf11d17dd607c.
Executed FrozenShadow.predict using archived paired prices, lines and slope differences for 61 unique events. All three probabilities match exactly; maximum away/home EV differences 3.885780586188048e-16 and 3.3306690738754696e-16 respectively. All 61 recorded freeze timestamps precede their recorded kickoffs; this is internal consistency, not independent authentication. Positive-side classifications match all 61 records. No refit, no retrospective freeze, no production authority. Champion/Challenger and other markets not replayed for Week 12.

## Week 14
Executed score_all.score for each board date using saved board.csv and features.csv, followed by daily_rows, cash_attribution.attach with no registry, and spplus.attach with no forecast input. Compared by date, tip, matchup, period, market, side and model version against saved all.csv.
90/90 unique keys, 36 columns each, 3 positive EV model rows, 90 research-only records. All missing positions and tiers/segments match. Numeric max absolute differences: line and odds 0; p_win 1.1102230246251565e-16; p_push 0; EV 2.220446049250313e-16; Full Kelly 2.463307335887066e-16. Only differing text field: feature_source (90 records), where the saved ledger contains an expanded championship research disclaimer. Preserve that disclaimer in downstream presentation.
This is saved-feature scoring parity, not end-to-end feature reconstruction, historical capture authentication or championship calibration certification.

No model changes or promotion. Local archive inputs are not added to the public repository. These are executed local replay results, not new GitHub CI golden fixtures.
