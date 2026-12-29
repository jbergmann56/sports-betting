# N28-04 — Prospective source refresh and observation-horizon checkpoint

Manual continuation December 29, 2026, after midnight Central, night **20261228**. Recorded source/coverage as-of **2026-12-29T00:18:53-06:00**. Same nightly plan and frozen releases. No additional scheduled slot is claimed.

## Objective, hypothesis and baseline

Continue MOD-01 by checking whether a newer connected export supplies target-window records for the frozen R3 versus R4 comparison. R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 remains baseline; R3 NBA_AUTHORITATIVE_R3_20261029 remains challenger. V3 NBA_V3_FULL_MARKET_20261122 stays separate. Original scorer/config pins are unchanged in [SELECTION_REVIEW.md](SELECTION_REVIEW.md). No new model scoring was performed.

The fallback hypothesis, recorded before analysis in [the refresh protocol](PROSPECTIVE_SOURCE_REFRESH_PROTOCOL.md), is that coverage can separate future dates and dates beyond a snapshot from missing observable records without creating game denominators, admissions or failure claims. Eligibility still requires independent source authentication, pregame feature/quote timing and immutable admission before outcomes. A calendar check cannot substitute for any of them.

## Exact source and scope

Connected source root is Gambling/db_backups. Scoped provider search returned **16 backup folders**, no continuation cursor. Parent-folder metadata and the latest folder contents agree that the latest returned export remains **db_backup_20261228T160646Z**. BACKUP_MANIFEST.json declares snapshot creation **2026-12-28T16:06:46.528290+00:00**, or December 28 at 10:06:46 AM Central.

The original gambling model-data snapshot identity remains:
- Snapshot SHA-256 `cc5c0384e97f20b293f0605986ec1574f509c1830a4845d107215337165a2056`.
- Compressed source SHA-256 `e116ca07db0cf654c9f01aae53395a608403fdf9d76e374d831eca061badc66f`, **70,823,064 bytes**.
- Its previously verified model-manifest inventory remains **57 NBA LIVE manifests**, with **0 December 29–January 25 target records**. This iteration does not rerun that reviewed inventory or claim new validation from it.

Additional model-only metadata checks:
- NBA daily/runs contains **23 date folders**, latest **December 28**.
- The general capture folder fetch hit the provider's 100-child limit. A separate scoped query for capture folders created or modified after the snapshot returned **0 candidates**, no cursor. Do not describe the unfiltered capture listing as complete.
- Mutable current NBA exports have modification metadata around December 28 16:07 UTC. Their bodies were not read, pinned or admitted. Metadata alone does not prove their contents identical to the snapshot, and this run makes no universal assertion about all possible connected files.
- Account files and unrelated material were excluded from content reads and analysis. No target outcomes were queried.

No newer eligible prospective source was identified in these inspected immutable/timestamped locations. This is an exact source boundary, not proof that an operational capture failed or that future games have no forecasts.

## Inclusion, chronology and coverage method

The predeclared window remains **28 Central slate dates, December 29, 2026–January 25, 2027 inclusive**. No end-date extension or model count target. Use only manifest metadata with run ID, canonical slate date, timezone-aware input cutoff and a 64-character manifest hash. Do not read forecasts, outcomes or account values for this calendar audit. Reject unknown fields, naive clocks, cutoffs after snapshot and conflicting run metadata; deduplicate exact repeated run records.

For every date report two independent labels:
1. Calendar position relative to the explicit report clock: past, current or future.
2. Supplied source coverage: manifest present but unaudited, beyond snapshot date, snapshot-day unseen or past-snapshot-day unseen.

A future slate can legitimately have an already-captured pregame manifest; it remains unaudited. Conversely, a current-date absence in an older snapshot is not a failed capture. Snapshot creation is a metadata horizon, not a certified upper bound on every game's pregame source availability.

## Numerical findings

The snapshot was **14.2018 hours old** at the frozen report clock.

| Coverage quantity | Previous checkpoint | This refresh |
|---|---:|---:|
| Latest timestamped backup | Dec28T160646Z | Dec28T160646Z |
| Verified LIVE manifests in that snapshot | 57 | 57, carried forward |
| Target-window records in that snapshot | 0 | 0, carried forward |
| Newly derived target records | 0 | 0 |
| Certified untouched R3/R4 pairs | 0 | 0 |
| Target outcomes read this iteration | 0 | 0 |

| Calendar/coverage classification | Target dates |
|---|---:|
| Current Central date, December 29 | 1 |
| Future Central dates, December 30–January 25 | 27 |
| Dates beyond the snapshot's Central date | 28 |
| Dates with supplied target manifests | 0 |

These are dates, not game sample sizes. Expected NBA game counts, game-level capture completeness, feature and quote cutoffs, admitted pairs and new performance metrics are **unavailable** for this source refresh. New MAE, RMSE, Brier, log loss, calibration and return estimates were not computed. Actual cash P&L remains unavailable.

The previous [population review](NESTED_POPULATION_REVIEW.md) is unchanged: 8,439 ledger rows reconciled, development coverage 39.80%, reserved coverage 26.95%, candidate nested N1,523/N1,502, original executed folds still unverified. Preserve 2,632 historical pairs and 154 graded retrospective captures as separate earlier evidence, plus four pending Dec28 finals. No old cohort is relabeled prospective.

## Tests and reproducibility

[Read-only coverage module](../../../../scripts/research/nba_prospective_coverage.py) and [independent calendar tests](../../../../scripts/research/test_nba_prospective_coverage.py) passed **25 check groups**, exercising all **28 target dates**, including Central midnight, year rollover, equivalent UTC/offset clocks, early manifests for future slate dates, exact duplicate handling, changed-source conflicts, invalid metadata and chronology, unknown outcome/account fields and input immutability. A repeat from both GitHub-saved sources reproduced the full saved test and coverage objects exactly.

Run by importing the two saved modules and invoking `test_nba_prospective_coverage.run_tests()`; call `coverage([], snapshot_created_utc, report_asof)` with the recorded clocks for this empty-target source boundary. No command entry point or capture automation was introduced. [Aggregate evidence](PROSPECTIVE_SOURCE_COVERAGE_RESULTS.json) contains the complete 28-date table and safe metadata counts.

Synthetic tests carry **zero** real admissions, new model-validation games or prospective performance credit. The earlier 47-group admission suite is separate and was not rerun here. This run tests source-coverage reporting only. No original training records or historical availability were authenticated by these controls.

## Decision, full status and next task

**Do not admit or grade prospective games from this source refresh.** No new eligible target records were derived. New evidence consists of current source-boundary verification and tested distinction between calendar absence and capture failure.

N28-01 scoped discovery and N28-03 synthetic eligibility controls remain complete. N28-02 actual fit/selection execution remains open. N28-04 now has the source refresh and 25-group calendar audit completed as substeps, with actual future admissions, original nested execution and pregame timing still open. N28-05 remains the December29 6 AM close; midnight is still the latest scheduled checkpoint and this is a separate manual entry.

MOD-01 in progress. MOD-02–05, MOD-07–08 and FEAT-01 partial. MOD-06/MOD-09, EXT-01–10, FEAT-02–11 and SIZE-01–09 pending. The full 39-task tracker is unchanged: 0 complete,1 in progress,7 partial,31 pending.

Exact next independent task: preregister and test a research-only paired-outcome evaluation function that consumes immutable admission decisions and unique official finals, rejecting unlocked/changed source selections, ambiguous identities and pending/conflicting outcomes. Use synthetic records only before real admissions; validate the already fixed MAE/error/calibration and week/date uncertainty methods without changing thresholds or releases. Do not query target finals yet. At each scheduled slot check scoped metadata for a genuinely new source before source admission work, without rereading reviewed cohorts. Source and historical-training blockers remain until new authenticated records or original execution evidence become available. No user action is required for the next independent test.

Keep frozen R3/R4/V3 and PlanA, with no refit, promotion, registry, runtime, capture, tier or sizing changes. Update and verify the same Page and active overnight handoff, preserving the previous-night summary, separate manual entries and all39 tasks.
