# NCAAFB moneyline gate: internal SRS (2026-12-22)

**Decision (Berg, 2026-12-22):** the original W8+ moneyline rule (`NCAAFB_ML_W8PLUS_RULE`) takes the favorite's SRS from the engine's own point-in-time rating, not from a published (Sports-Reference) value. The cutoff stays at 10. Gate version `INTERNAL_SRS_GATE_20261222`. R13 and every frozen archive are unchanged; R13 still withholds moneyline probabilities.

**Why it is defensible.** The internal rating is point-in-time by construction (completed games before the cutoff). The published value's observation time is not certified at the quote instant (S04, Nov 24 audits). ChatGPT's SRS review closes reconciliation with Sports-Reference and keeps external SRS as a non-blocking diagnostic.

**What is not established.**
- The cutoff of 10 was set on the published scale. The engine runs higher than published: it is about 4 points off on average (ChatGPT: 0.913 correlation, RMSE 3.86 after a fitted conversion). Nov 2 and Week 11 archived rows: 16 of 17 kept their tier under both values; Arkansas +325 at Auburn flipped (published 9.04, engine 13.10). Weeks 12-13 were not available to compare; outcomes were not evaluated.
- The cutoff is therefore not recalibrated on the engine scale. Games near the line are fragile: on 2026-12-22 Arizona State +275 at Washington is "B descriptive" at an engine SRS of 10.44.
- The rule was fit on regular-season games; its use on bowls is a research extension.

**Implementation.**
- `gambling/betsheets/ncaafb/internal_srs.py`: least squares on completed FBS regular-season games (home field 2.5, 0 at neutral sites, sum-to-zero), the same arithmetic as the frozen `cfb_features.compute`. Parity: it reproduces the frozen slope features of the 2026-12-22 run to under 1e-9 (private run directory, `NCAAFB_RUN_DIR`).
- `gambling/betsheets/ncaafb/ml_rule.py`: `python -m gambling.betsheets.ncaafb.ml_rule --board board_input.json --schedule model_input.csv --output OUT.json`. A favorite with no engine rating (FCS) is `UNSCORED_SRS_GATE`; nothing is substituted. A published receipt may be supplied as a diagnostic only. Adjusted Kelly is unavailable. `production: NO`.
- Not wired into the 7 AM `ncaafb-refresh` combined sheet: that pipeline pins implementation hashes, row counts and locked validation cohorts, so adding a release needs its own change and review.

**Supersedes** the published-SRS version in PR #71 and the chronology/command-group work in PR #70, which conflict with the current `ncaafb-refresh` architecture. Those PRs are closed unmerged.

**First use (2026-12-22 7:00 AM CT board, 33 games):** 3 eligible. Toledo +320 at Georgia Southern: engine SRS 6.29, A existing, EV +3.2%. Arizona State +275 at Washington: 10.44, B descriptive, EV -4.3%, Full Kelly 0. UTSA +290 at Air Force: -2.04, A existing, EV +3.2%.
