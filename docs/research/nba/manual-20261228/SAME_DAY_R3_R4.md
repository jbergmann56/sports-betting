# NBA Plan B • Same-day totals and paired historical replay

Manual follow-up on December 28, 2026 after 10 PM Central, night 20261228. MOD-01, N28-02 and N28-04. This entry preserves the [opening plan](../night-20261228/PLAN.md) and adds a requested manual diagnostic after the [training review](TRAINING_EVIDENCE.md). It consumes no scheduled slot. [PR 60](https://github.com/jbergmann56/sports-betting/pull/60).

## Decision

R3 had lower margin error in both seasons under a strict prior-date cutoff. The 2025/26 moneyline comparison was inconclusive and the totals differences were small. The reconstructed V27 same-day league average had a small direct effect on 2024/25 totals. Actual availability of earlier same-day outcomes is unknown. Neither paired season qualifies as untouched. Preserve the R4 baseline, R3 challenger, V3 and Plan A without changes.

## Pre-analysis scope and sources

December 28 2026 CT, manual extension N28-02 / N28-04 and MOD-01 after 10be941. Test same-date sensitivity on all 1,321 reserved 2024/25 V27 reconstructed predictions using final pre-holdout CONFIG, changing only league_avg_total to a prior-date season mean, default 220, require parity first. No inference of earlier fold coefficients. Compare pinned R3 and R4 structural functions on 2024/25 and 2025/26 separately with each release's history, using only prior-date results and excluding stale gaps >7 days, mismatched identities or disputed outcomes. Score home win Brier/log loss, margin and total MAE, RMSE. Estimate paired R3 minus R4 uncertainty via Monday-week cluster resampling within season, seed 2911, 3000 draws. Check same-date order and exclusions, validate against direct history prefixes. Analysis only, no refit, market, account, new operational logic or certification. Trace the October 24 freeze's chronology and replay hashes against candidates by digest first, then inspect identity, coverage, clocks only. No change to scheduled slots.

[Verifier](../../../../scripts/research/nba_same_day_paired_audit.py) at cb667def7d5997f9fa70788313bf45fcb83dcc6a and [full results](TIMING_RESULTS.json). Python 3.12.16, NumPy 2.3.5. Call analyze with six private pathlib.Path inputs in the following order. Each SHA-256 is verified directly or against the pinned manifest. No operational files changed.

|Input|SHA-256|
|---|---|
|NBA_V27_2026_10_24_PREGAME_FREEZE_MANIFEST.json|32271aaddc6378c017c56ac04de76e8fa4d6829b870c839df00f8041f9835acc|
|NBA_V27_1_RECONCILED_CHRONOLOGY_10252.csv|0ef20ced8cf7891186020dd7066d7c5166c23d946b68f0ffc32effde7f5a945f|
|NBA_V27_1_OCT24_DUAL_MODEL_SCORING_REPLAY.csv|831d8c96f5d1dde41efe5ac99a9c67c8a4a03942cded65af6eaf0817f25eb975|
|NBA_V27_FORENSIC_RECOVERY_2026_10_29.zip|8db0597a7d5dc7c670d2a5317bf31f4dd0e64aefb4791d292011384938d180ee|
|NBA_AUTHORITATIVE_R3_20261029.zip|4c1463c7a38b93c40af031bfa4ae6f1b8221b3c5b4adba8f32d5e6280b50dbb2|
|NBA_PREVIOUS_PRODUCTION_R4_20261030.zip|41ba946be54fc4b6203df0f799b891ebd3a6164014bf070a713e187ce00193d6|

Both October 24 references matched. All 10,252 unique chronology keys, dates, seasons and teams from October 16, 2018 through October 23, 2026 match each release history through that cutoff. This check does not establish score parity in earlier development seasons. The replay has eight games, 24 rows per method (frozen V27 rebuilt features and a separate expanding fit), no original fold or independent execution clocks. The freeze reports untimestamped quotes. No price, policy or return analysis.

## V27 direct effect

For all 1,321 reserved games from October 22, 2024 to June 22, 2025, first reproduced each recovered total within 1e-10 using the shared final V27 coefficients. Changed only league_avg_total to the prior-date season average with 220 for the empty season. All 1,107 later same-day rows changed. Mean absolute shift over all games was 0.002049 points, 95th percentile 0.006319 and maximum 0.129411. No shift exceeded one point. MAE rose from 15.081853 to 15.082041 (+0.000188) and RMSE from 18.816705 to 18.817003 (+0.000298). This isolates one feature conditional on fitted weights. It cannot measure training contamination or the effect of different early fold coefficients. The 5,259 exposed development rows remain separate. No refit.

## Frozen R3 and R4 structural comparison

Use each release's own data/history.csv, shared V27 config and pinned definitions, history update loop and predict function from scoring_core.py. Apply nba.py prior-date and seven-day freshness restrictions. Group games by date, generate every structural forecast before consuming any result from that day, then update state for later dates. No quote wrapper or market score. Ignore games after June 13, 2026. Each release has the same target identities. Score only matched results. Zero target outcome conflicts.

|Season|Source games|Stale excluded|Paired|Coverage|Calendar weeks|
|---|---:|---:|---:|---|---:|
|2024/25|1321|2 on Oct 22|1319|2024-10-23 to 2025-06-22|35|
|2025/26|1315|2 on Oct 21|1313|2025-10-22 to 2026-06-13|34|

Lower is better. Home-win Brier and natural log loss, margin and total errors in points. Within each season resample Monday-based calendar weeks with replacement, retain both releases together, weight each game equally, and take 2.5th and 97.5th percentiles. Descriptive intervals do not account for prior model selection or establish live value.

|Season|Metric|R3|R4|R3 minus R4|Low 95%|High 95%|
|---|---|---:|---:|---:|---:|---:|
|2024/2025|brier|0.210093|0.213814|-0.003721|-0.006355|-0.001154|
|2024/2025|log_loss|0.606544|0.615383|-0.008839|-0.014709|-0.002978|
|2024/2025|margin_mae|11.066108|11.315867|-0.249760|-0.366493|-0.135593|
|2024/2025|total_mae|15.082004|15.080871|0.001134|0.000000|0.003768|
|2024/2025|margin_rmse|14.178413|14.438664|-0.260251|-0.379919|-0.139891|
|2024/2025|total_rmse|18.821962|18.821841|0.000122|0.000000|0.000406|
|2025/2026|brier|0.205598|0.206703|-0.001105|-0.003701|0.001510|
|2025/2026|log_loss|0.598521|0.601587|-0.003066|-0.008785|0.002585|
|2025/2026|margin_mae|11.409894|11.562710|-0.152816|-0.257844|-0.052304|
|2025/2026|total_mae|15.407267|15.402215|0.005052|0.000000|0.016665|
|2025/2026|margin_rmse|14.583744|14.762282|-0.178538|-0.312743|-0.046137|
|2025/2026|total_rmse|19.330893|19.325735|0.005158|0.000000|0.017004|

All 2,632 forecast triples per release were invariant to reversing within-date prediction and history order. All ten December 25 games across the two seasons per release matched separate full prior-history rebuilds exactly. Three negative checks rejected swapped chronology/replay, a release mismatch and tampered bytes. The R3 advantage in margin MAE is directionally consistent with [checkpoint 1](../OOS_GATE_20261207.md), where the difference was -0.184647 over 7,597 historical games. The 2024/25 windows overlap. Keep these season-specific replays separate from the previous 65 retrospective capture games (9/17/28/11), 390 reproduced forecasts and 3,640 checked features. Zero newly certified paired out-of-sample games. No prospective, calibration, tier, EV, Kelly, ROI or cash P&L inference.

## Handoff to the next scheduled run

Keep N28-01 complete. N28-02 source links resolved, original fit/selection and completion clocks open. N28-04 historical timing sensitivity and paired comparison complete, real admission pending. At the next slot use N28-03 to test the remaining chronology and membership conditions on positive and deliberately failing synthetic records, including missing or overlapping IDs, source mismatch, late selection, same-day availability and stale inputs. Separate structural from price-dependent eligibility. Give no real validation credit. Then N28-04 should apply supported checks to the earliest untested post-freeze pair with independent provenance, or, if blocked, isolate R3/R4 margin differences by history versus feature implementation on common inputs. Do not repeat the October 24 search or these season estimates. N28-05 closes at 6 AM Central December 29.

Formal status remains 0/39 complete, MOD-01 in progress, FEAT-01 partial, EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Other open items include November 6 original provider evidence, zero-day/20/25 transitions, 33 bridge keys and 47 original receipts. Keep both side-pane headings, prior manual entries and all tasks. Refresh and verify the Page on every run including blocked and unchanged slots.
