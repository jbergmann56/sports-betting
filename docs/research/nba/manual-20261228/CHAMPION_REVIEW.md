# NBA champion and challenger review • December 28, 2026 Central

Manual continuation of night 20261228 following the 10 PM opening. No additional scheduled slot. [Protocols](CHAMPION_PROTOCOL.md) for the historical analysis, [new capture selection](CAPTURE_PROTOCOL.md) and [V3 comparison](BROAD_PROTOCOL.md). [Aggregate results](CHAMPION_RESULTS.json), [PR 60](https://github.com/jbergmann56/sports-betting/pull/60).

## Decision and question

Does R3's lower historical margin error persist on distinct paired forecasts? Directionally yes, with weak precision. In 89 newly graded games, R3 reduced margin MAE by 0.057 points against baseline R4. The paired day interval includes both improvement and deterioration. Preserve R4, R3 and V3 as frozen, no promotion, new selection rules, refit, sizing or Plan A changes.

## N28-03 • Eligibility

[Admission checks](../../../../scripts/research/nba_admission_checks.py) at cfba78375d734a58b5df078ff93309a094cf66d0. The controls function passed one positive case, 23 structural rejections and four price-only rejections. It tests disjoint membership, source/config/release identity, training and selection order, available features, stale results, time zones, paired freezes and separate quote requirements. Synthetic evidence only. The real archive lacks original signed-off fit and selection records and has conflicting completion times. The synthetic checks do not supply these facts.

## N28-04 • New post-freeze evidence

Read only the gambling model database in the December 28 16:06 UTC Drive backup, db_backup_20261228T160646Z. Both [manifest hashes](CAPTURE_PROTOCOL.md) matched and SQLite quick_check passed. Use md_model_runs and md_run_inputs with md_source_file_chunks and md_source_files for forecast registration, fetch_attempts for receipt metadata, official_game_results for finals. No account data used. [Verification script](../../../../scripts/research/nba_december_pairs.py) at fc06abe01d58b7ac89f4d2267367028471a708f1. Call evaluate with the private snapshot and original CONFIG from [training evidence](TRAINING_EVIDENCE.md). The code reproduces the predeclared selection, not a live scoring pipeline.

* All 36 NBA LIVE runs since December 15 UTC yielded 228 paired captures. Take the first input cutoff per date/away/home, breaking ties by run ID before results. Remove 135 repeats, retain 93 games December 15–28. Verified 234 distinct pinned files. Releases NBA_AUTHORITATIVE_R3_20261029, NBA_PREVIOUS_PRODUCTION_R4_20261030 and NBA_V3_FULL_MARKET_20261122.
* All 93 had prior-date history within seven days, a unique scheduled tip and nonlive physical capture, and both frozen forecasts before tip. All 558 structural values reconciled from archived features and V27 parameters within 1e-8. Both forecast files registered after the freezes and before scheduled tip on 93/93. Receipt metadata preceded the freezes on 93/93. This supports a retrospective paired comparison. It cannot independently establish the availability of every feature.
* All 93 manifest completion times predate the last forecast freeze. All have an uncertified R3 status, an unvalidated wrapper and at least one untimestamped quote label. No complete set of selected source bodies was pinned in modeldata. Do not replace the completion field with registration time without independent validation. No certified untouched games.
* 89 unique exact finals through December 27 on 12 dates. Four December 28 games lack a unique final in this snapshot. No substitute results. Previous 65 retrospective games through December 14 remain separate, now 154 graded across nonoverlapping cohorts. Do not pool with historical replays or credit the four pending games.

|Metric|R3|R4|R3 minus R4|
|---|---:|---:|---:|
|Home-win Brier|0.233087|0.233746|−0.000659|
|Home-win log loss|0.655734|0.656434|−0.000700|
|Margin MAE|11.36755|11.42438|−0.05683|
|Total MAE|13.45257|13.45257|0|
|Home win mean|57.20%|56.61%|Observed 48.31%|
|Ten-bin expected calibration error|10.74 pp|8.69 pp|+2.05 pp|

Two Monday weeks yield unreliable cluster intervals. Resampling the 12 game dates together within pairs (3,000 draws, seed 2911) gave descriptive 95% intervals [−0.535, +0.487] for margin MAE and [−0.01374, +0.01531] for Brier. The 26 unequal back-to-back games favored R3 (12.023 vs 12.538). The other 63 favored R4 (11.097 vs 10.965). Exploratory splits, no rule selection. No live profitability implication.

## MOD-02 through MOD-06 • Market evidence

1,096/1,096 graded-game rows matched event, price ID, market, side, line, odds and as-of in nonlive captures with pre-tip score clocks. Includes 1,068 broad rows across two releases and both sides plus 28 original tier rows. Overlapping contracts are not independent trials. V3 broad conditional P(win given decisive) uses one fixed side per game and base model. Implied probabilities normalized over both sides form the comparison. Push excluded from binary loss and counted once per model.

|Side|Decisive|Push|R3 broad Brier|R4 broad Brier|Normalized quote|
|---|---:|---:|---:|---:|---:|
|Home spread|88|1|0.249466|0.249067|0.249322|
|Home ML|89|0|0.229028|0.229028|0.229028|
|Over|89|0|0.249797|0.249797|0.249406|

Original Spread B grades were R3 3–2 and R4 7–7. Original moneyline B+ grades were R3 2–2 and R4 2–3. No original totals tier rows. Price matches alone do not prove executable availability and selection independence. No certified profitability, simulated ROI, actual cash P&L or optimal threshold estimate. Preserve tiers.

## MOD-01, MOD-07 and MOD-08 • Mechanisms, calibration and stability

The [previous paired replay](SAME_DAY_R3_R4.md) fixes source hashes, exclusions, dates, prior-day cutoffs and frozen releases. Same 1,319 and 1,313 historical games, four opening games excluded by freshness. [Driver analysis](../../../../scripts/research/nba_champion_drivers.py) at 90abfc0cf5479d37e9550f0f14e7e9a8595542bb crosses two histories and six feature differences. Average marginal contributions to loss across all orders via 128 subsets per game. Both endpoints reproduce all 12 season/metric/model values within 1e-10. Per-game contribution sums pass the same tolerance. These hybrids are diagnostic only. The [grouped attribution](MARGIN_ATTRIBUTION.md) and [sign audit](V27_SCHEDULE_SIGNS.md) cover the same records. The sign audit finds 82 source-score changes and confirms R3 agrees with the recovered V27 fatigue direction. Individual attribution allocates interactions differently from grouped attribution.

|Contribution to margin MAE, points|2024/25|2025/26|
|---|---:|---:|
|History|−0.000016|+0.000002|
|Back-to-back|−0.19092|−0.06846|
|Three in four|−0.00396|−0.01474|
|Four in six|−0.01583|−0.03247|
|Rest|−0.00066|−0.00067|
|Cumulative margin|−0.00508|+0.00434|
|Exponentially weighted margin|−0.03329|−0.04082|
|Net|−0.24976|−0.15282|

Back-to-back is the largest single contribution. Monday-week bootstrap 95% intervals [−0.278, −0.102] and [−0.146, +0.003] respectively, 3,000 paired draws with seed 2911. In 2024/25 and 2025/26 the R3 minus R4 MAE difference was −0.307 (287) and −0.339 (289) with both teams below 20 games, −0.223 (1,010) and −0.103 (1,006) with both at 20 or more, −0.736 (22) and +0.057 (18) in mixed games. Small mixed samples preclude conclusions. No switch was optimized.

Ten-point home-win probability bands give weighted absolute calibration gaps of 2.59% vs 1.58% in 2024/25 and 2.70% vs 3.26% in 2025/26 (R3 vs R4). No consistent calibration winner. The 89-game December sample is much smaller and has different coverage. Full bins, stage-specific intervals and Brier attribution are in the aggregate file. No multiple-testing adjustment, prospective claim or probability refit.

## Status and exact next task

Python 3.12.16 with NumPy 2.3.5. Import with scripts/research on the module path. Call controls(), evaluate(snapshot, config), and analyze(paths, reference), where paths are the six inputs ordered in SAME_DAY_R3_R4.md and reference is TIMING_RESULTS.json. All three checks reran and both aggregate objects matched exactly. Preserve the new manual checkpoint separately from scheduled checks.

N28-01 and synthetic N28-03 complete. N28-02 input links resolved, original fit/selection timing open. N28-04 continues. Next inspect the earliest December 15 selected pair's original artifact timestamps, raw provider body and scoring clock semantics, comparing the forecast freeze, manifest, archive and model-data file registration before considering any rule change. Record an outcome-blind decision for a new cohort before inspecting more results. If unavailable, test independent time witnesses and missing-body rejection on fixtures. Keep four December 28 games pending in this extract. N28-05 close remains at 6 AM Central December 29.

MOD-01 paired backtesting in progress. MOD-02 through 05 have price or segment diagnostics, profitability blocked. MOD-06 pending, no threshold selection. MOD-07 and 08 partial, market regimes and independent validation remain. MOD-09 pending, no promotion. FEAT-01 partial, EXT-01–10, FEAT-02–11 and SIZE-01–09 pending. Scope and original reporting instructions unchanged.
