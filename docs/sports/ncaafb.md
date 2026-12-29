# NCAAFB — model and bet-sheet authority

Follow the permanent [betsheet and modeling session boundaries](../engineering-policy.md#betsheet-and-modeling-sessions) for every sport. Route model development to the separate modeling session.

The [shared eight-column betsheet](../betsheets/all-sports-inline.md) takes precedence over all earlier in-chat layouts below. Preserve full exports and sport-specific scoring and evidence rules.

**Archived source:** `legacy_models/ncaafb/authority.json; legacy_models/ncaafb/score_both.py`  
**Working scope:** NCAAFB point-in-time SRS and market-specific authority  
**Current certification:** frozen-replay adapter `gambling/models/ncaafb/w8plus_legacy.py` reproduces the archived Nov 2 (Week 10) output exactly (golden `NCAAFB_20261102`). It covers that archived board only; new weeks need the live inputs listed below.

## Frozen Week 8+ adapter (2026-11-25)

| Market | Release | Registry role / wagering | Side the rule evaluates |
|---|---|---|---|
| Spread | `NCAAFB_SPREAD_PP_V2_20261028` | CHAMPION / authorized (provisional, Health "Watch") | Higher-slope team; eligible if underdog and \|Z\| ≥ 1.243 |
| Spread | `NCAAFB_SPREAD_CONTINUOUS_V1_20261023` | CHALLENGER / not authorized | Same |
| Moneyline | `NCAAFB_ML_W8PLUS_RULE` (shared by both configurations; asserted identical) | CHAMPION / authorized | Underdog in the +250..400, total 45..55 regime |
| Total | `NCAAFB_OU_RESEARCH` (shared; asserted identical) | RESEARCH / zero allocation | Under when PFPA − total ≤ −5 |

- **What runs:** the unchanged `build_features.py` and `score_both.py` (hash-pinned), on the archived inputs (hash-checked against the fixture manifest).
- **Quotes:** built from the archived raw Bovada coupon response, with outcome price IDs as `quote_id`. Every price the scorer read from `quoted_lines.csv` must equal the raw outcome.
- **Sides the rule never looks at:** `NOT_EVALUATED_BY_MODEL`. Where the line is mirrored, the shared sheet shows a labelled `DERIVED_COMPLEMENT`, never eligible.
- **Probability basis:** P(win | decisive), per the authority's conditional-decisive settlements. Half-point spreads and the moneyline are unconditional with P(push)=0. Integer spreads and totals (11.0, 3.0, 17.0, 72.0, 55.0 on Nov 2) are `CONDITIONAL_SCORED` with push UNKNOWN (PR #4 decision 4). EV and Full Kelly use the conditional formulas, which equal the scorer's `max(0,(p(1+b)−1)/b)`.
- **Tiers to action classes, as recorded:** B+/B provisional and A existing → QUALIFIED; Lean → LEAN; Pass and B descriptive → PASS. The status comes from the registry at quote time. Only the PP-V2 champion and the ML rule can be PRODUCTION_QUALIFIED; continuous V1 is QUALIFIED_NOT_WAGER_AUTHORIZED.
- **Unscored rows:** the UAB SRS-gate row is UNSCORED ("current published UAB SRS not recovered; stale 4-3 source not substituted"). The scorer's hypothetical probability stays in the diagnostics, never in `p_win`.
- **Adjusted Kelly:**
  - Spread and ML: null, "Joint sizing not run; current exposure not reconciled". The authority's joint expected-log optimizer was not run for this board, and no stand-in is computed.
  - OU: 0 (zero normal allocation), passed through as recorded.

**Nov 2 sheet:** 496 rows (62 games × 8 side-release pairs).
- Six rows are PRODUCTION_QUALIFIED: Texas State +6.5 (B+ provisional) and the five A existing moneyline underdogs (Akron, Arkansas, Marshall, Northern Illinois, UTEP).
- Six continuous-V1 spreads are QUALIFIED_NOT_WAGER_AUTHORIZED.
- Two OU Unders are LEAN.
- One row (UAB gate) is UNSCORED.

Regression sheet: `tests/fixtures/betsheets/NCAAFB_20261102_betsheet.csv` (SHA-256 `d03ae32d…`).

PRODUCTION_QUALIFIED records the original pre-bet authorization as registered. It is not a recommendation to bet, and this app places no wagers.

**Parser refactor (2026-11-25, NCAABB PR):** the Bovada coupon parsing moved to the shared `gambling/core/bovada.py`. `quotes_from_bovada` keeps its signature, and the NCAAFB regression sheet is byte-identical.

**Reference:** the user database holds NCAAFB `model_scores` for Nov 6–10 but none for Nov 2, so the fixture's archived output is the reference. Reconciling the Nov 9/10 `PROJECT_RULES` / `ALL_QUOTES` batches against this adapter is a follow-up.

## Required model audit

Reconstruct and freeze release versions, check past-season SRS, ML underdog segmentation, spread restrictions, OU blockers and missing week-one inputs.

Preserve market-specific champion/challenger/research distinctions, immutable release IDs and original-at-quote authorization. Record source cutoff, scoring/quote UTC times, production gates, holdout evidence, calibrated P(win/push/loss), EV, Full Kelly and Adjusted Kelly. A missing model artifact must be labelled blocked, not silently reimplemented as an unapproved authority.

## Bet-sheet acceptance criteria

Use `docs/betsheets/shared-contract.md`. Show all event/market/side rows (positive/zero/negative, Pass, Lean, blocked/unscorable), chronological order, original tier, model release, actual quoted price, EV, Kelly variants and reason when a figure is unavailable. Where an outside baseline or sport-specific diagnostic is used, document the real source, refresh time, and comparison calculation.

The daily output provides `all_records_display.html` for the complete interactive ledger, with an All records / Positive EV control. `chat_display.html` continues to present the positive-EV summary. Both are derived from `all.csv`; the view does not change scoring authority.

The NCAAFB interactive ledger also surfaces available Champion, Challenger,
Shadow V3, Shared ML, and Shared PFPA EV side by side, with conditional EV
clearly separated from unconditional EV. Empty values remain unavailable with
their source status reason; no comparison value is inferred.

## Before production promotion

- [ ] Name and hash frozen model release and inputs.
- [ ] Reproduce historical scoring with golden fixtures including negative EV and missing-data rows.
- [ ] Compare new outputs to original historical model output without rewriting recorded observations.
- [ ] Document version, tier/eligibility changes, new-versus-existing bet logic, and tests.
- [ ] Update `ROADMAP.md`, `docs/model-authority.md`, and this file in the same PR.

## Plan A daily research presentation

The R13 daily projection uses the frozen ledger contract plus available quote provenance to show model EV side by side. Negative comparisons are retained and conditional EV has a separate label. The complete Excel view includes all ledger records and a numeric baseline EV when supplied. Model scores, segments, tiers, Kelly eligibility, and cash attribution still come from the ledger. Week 90 postseason Champion scoring requires the original executable and calibration documented in the postseason recovery record.

The frozen R13 runtime can emit Full Kelly on an integer-line conditional EV row while its push probability is unknown. This is a conditional single-bet diagnostic under refunded pushes; the operational projection labels that basis without altering the archived number. Adjusted Kelly remains subject to the frozen release's own allocation authority.

The daily HTML uses the shared compact table presentation: default positive-EV chat view, separate all-record view, EV-first sorting, compact model/market/tier filters, and a null dash with provenance reasons. This only changes presentation of the frozen ledger.

The separate SP+ moneyline research EV field uses the normalized published side probability and that row's American price. It is displayed as retrospective and unverified, includes negative estimates, and does not populate certified baseline EV or alter any R13 value.

The interactive complete ledger displays the structural Segment field beside Model, Tier, and Status. A segment absent from the model's scored row remains unavailable; its status or explicit reason is available in the cell tooltip. Tier is never used as a segment substitute.

When EV or Full Kelly is null without a supplied reason, the display adapter preserves the null and uses the row's existing `status_reason` or `status`; when neither exists it records `NOT_SUPPLIED_BY_RELEASE`. When Adjusted Kelly is null without a supplied reason, it records `NOT_SUPPLIED_BY_RELEASE`. Release-provided values and reasons pass through unchanged.




The complete Excel/CSV/JSON export preserves display and source fields. To
remain importable by case-insensitive CSV readers, source tier, ev, segment,
and market fields use model_tier, model_ev, model_segment, and model_market;
none are dropped or substituted for their display counterparts.

## December 2026 postseason research refresh

Run `python -m gambling ncaafb-refresh` from the repository with the model
environment active. For offline verification, add `--replay RUN_DIR` pointing
to a completed refresh. Both modes write a new directory under
`data/daily/NCAAFB/<Central date>/`. A completed run has `run_receipt.json`.
Keep the original capture directories alongside the runs. The command reads
the local reconciled account ledger if present. It writes no database rows.

This command applies the user's postseason research exception only to the
December 15 cohort and confirmed late playoff games. It requires the verified local R13 archive at
`.local_archive/NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip` and the original
`data/captures/20261215T222321Z_e9d24c/board.json`. The 48 target pairings
stay fixed to preserve the spread standardization population. Every target
has blank outcomes in the feature input. The adapter retains actual phase
and maps season type to regular solely for the legacy computation at nominal week 16.
ESPN weeks 13–15 supply 69, 10 and 1 finals after the frozen first 12 weeks.
Those results were retrieved after the December 15 22:18:26 UTC feature cutoff.
The projection is retrospective and has no postseason calibration or wagering authority.

The current ESPN bowl schedule controls eligibility. Only exact team pairs on
the same Central date, scheduled and pregame on both clocks, may receive EV.
Live games and finals are excluded. Conditional playoff quotes stay unscored
until the schedule confirms the participants. The only additions are the two
semifinals and the championship (ESPN 401874300, 401874301, 401874322).
A separate copy of the regular-season compatibility file adds those confirmed
pairings as unplayed targets. Only their extra features are used. Original
targets keep their original denominator. Only fresh Bovada quotes are used, with source
receipts and quote IDs retained. Replay checks the original source hashes and
compares normalized quotes, model inputs, features and frozen output.

Use `cohort.csv` for missing listings, `postseason.json` for results,
`coverage.csv` for per-game diagnostics and `all.csv` for model-level evidence.
The workbook, interactive HTML and JSON are projections of that ledger.
Unconditional positive EV is a research filter. The release's withheld
moneyline probabilities and zero totals allocation remain unchanged.

### Daily automation and analysis

The [deployment note](../research/implementations/2026-12-18-ncaafb-refresh.md)
covers installation and verification. The 2026 season job is limited to
January 27, 2027 inclusive, allowing time to record the final outcome.
A fresh empty board can still produce a results-only report. A rejected
capture is blocked and cannot publish a priced sheet. Previous successful
runs and original evidence stay in their own directories.

The public [SP+ workbook](https://docs.google.com/spreadsheets/d/1vwoVl-Dxy0es87Z9I1RTvFzr72Lb1fAkREfbLxbK-eg/edit)
is archived separately with its own observation time and hash. The FBS
postseason tab uses Eastern time. Both teams and kickoff must match exactly
after alias and time-zone normalization. Published moneyline comparisons have
no certified pre-quote publication time. January rows carrying a conflicting
source year are left unmatched. No price is inferred from the projected margin.

For the [outcome-only research evaluation](../research/decisions/2026-12-18-ncaafb-bowls.md),
use the separate scripts in `scripts/research`. They do not refit any deployed
model. R13 spread, moneyline and total decision rules are unchanged.

## Daily Phase 6 and Phase 7 comparison

The 7:30 a.m. Central task runs `python -m gambling ncaafb-refresh --include-phases`.
Fresh `ncaafb-refresh` runs now default to this same combined output.
Open `betsheet.html`, `standardized_betsheet.xlsx` or `analysis_report.md` in
the dated run directory. The morning report and JSON log lead with positive
signals, distinct market sides and games, the Phase 6/7 overlap and a
breakdown by model and market. The R13-only reference is in `original_r13/`.
Older runs retain the previous layout with combined files in `daily_betsheet/`.

Use `--original-only` to explicitly request a standalone R13 reference.
Offline replay stays original only. An empty pregame slate produces a
results-only report and sealed scoreboard for the 8 a.m. review. If combined
publication fails, the command reports failure and leaves the sealed R13
evidence intact. Require `primary_receipt.json` for a complete primary export.

The new view reads the run's verified market, schedule and feature snapshots.
The two pinned private inputs under `data/daily/NCAAFB` are
`phase6_20261219_verified/model.json` and
`phase7_20261219/commitment/calibration.json` (2026 parameters).
The morning job never rewrites these files or reads the forward predictions
to generate today's prices. It seals R13 first. If a comparison fails, inspect
the scheduled log and the intact parent report. Never substitute yesterday's rows.

To install from a committed checkout, run
`powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/install_ncaafb_refresh.ps1 -Repository C:\Github\Sports-Betting`.
The installer checks the private R13 archive and both research inputs before
changing the existing task. The prior task definition is saved privately in
the new installation as `previous-task.xml`. Restore that definition from
Task Scheduler to roll back. Leave the independent Phase 7 validator on its
locked revision and original 34 games. Daily changes do not expand that cohort.

Run the morning integration tests with the model dependencies installed
and `NCAAFB_DATA` set to the private data root for the locked-board replay.
The basic command and results-only tests also run without model libraries.

### Frozen postseason challenger in the 7:30 a.m. view

The same `--include-phases` command also reads the [December 20 study](../research/decisions/2026-12-20-ncaafb-postseason-challenger.md)
from `postseason_w8_active_20261220_v1`. The installer verifies the receipt,
parameters, 31 forecasts and four exclusions before switching the morning task.
The exact release is `NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220`. The study stays read-only.
The combined output prices its two full-game moneyline sides using the
verified away win probability, its home complement, zero push and the
shared American-odds pricing function. Only quotes timestamped at or after
the study seal and received by pregame selection qualify. Retain the exact
release and quote IDs. Exclude live, unverified, inconsistent and unsupported
offers. This comparison does not fit, calibrate, settle or authorize anything.

Choose **Postseason challenger** in the Model filter for the research-only
moneylines. The full workbook compares EV for the same quote across releases.
Full Kelly is diagnostic and adjusted Kelly is zero. No spread or total
probability distribution exists in this release. Projected margin remains
context. Any such model would require a separate research decision.

Match confirmed pregame listings by Bovada event, ESPN game, ordered team IDs,
matchup and exact kickoff. Only selections at or after the study seal can
display predictions. Keep explicit blocks for schedule changes, ambiguous
identities, new events and repeat postseason appearances. A missing or
invalid study at refresh time blocks the challenger while the existing
R13 and Phase 6/7 reports remain available.

Open **Postseason challenger** above the HTML filters or in the daily
workbook. Positive away margin means the away team is projected to win by
that many points. Neither the 34-game Phase 7 validation nor the 31-game
postseason validation consumes this presentation. Both retain their original
8 a.m. Central monitoring, grading inputs and locked revisions.

### One run for both assistants

Claude and Codex use the same installed morning job and the same sealed board.
For a request to show the existing sheet, resolve `NCAAFB_current.json` under
`data/daily/NCAAFB`. Its `run_dir` points to `daily_betsheet`. Open the parent
run's `analysis_report.md` and verify `primary_receipt.json` and the archive
before displaying that run's eight-column board. Use the same capture and
quote IDs for any comparison. Check the manifest for locked or stale copies.
A missing board, unavailable model or incomplete publication must stay explicit.

For a fresh board use the installed runner described in the
[parity record](../reconciliation/2026-12-26-ncaafb-betsheet-parity.md).
It preserves the results refresh, capture evidence, R13 worker, Phase 6,
Phase 7, W8, account coverage, comparison tabs and line-history ingest.
The master sheet, workbook, shared HTML and consensus projections all use
the same combined ledger. Keep diagnostic allocation distinct from the
master's unavailable portfolio sizing. No separate chat scorer is needed.

### Three-model moneyline consensus

Every combined 7:30 a.m. Central board opens on **Positive EV**. Choose
**View → Three-model moneyline consensus** or open the link above the
filters. The same selections appear in the **Moneyline consensus** workbook
tab, `three_model_moneylines.html` and `three_model_moneylines.csv`.
The morning report links both files and counts distinct selections and
model rows. Each selection has three rows, one per release. Counts overlap
the full positive view. Never sum the two views or combine their Kelly values.

Require positive, unconditional EV for the identical offered pregame full-game
moneyline from Phase 6, Phase 7 and the frozen W8 postseason release. Compare
the event, team, side, kickoff, price, market, outcome, quote and source
attempt with its timestamps. Reject missing, blocked, duplicate, conditional
and conflicting signals. A suspended game or repeat appearance cannot qualify.
An empty intersection still produces the view and column headers. A results-only
run has no board. Agreement is a filter and has no allocation of its own.
The frozen inputs, R13-only path and both 8 a.m. validations are unchanged.

On the version 17 runtime, use the effective-time rule in the
[December 25 decision](../research/decisions/2026-12-25-ncaafb-postseason-champion-override.md).
The consensus tab and inline view use the same rule as the master. Display
the W8 champion with unavailable Adjusted Kelly from the decision forward.
Keep the original research fields and comparison column names for replay.
The matching gate always uses the sealed release identifiers.

## Moneyline rule, internal-SRS gate (2026-12-22)

`python -m gambling.betsheets.ncaafb.ml_rule --board BOARD --schedule SCHEDULE --output OUT.json` scores the original W8+ moneyline rule with the favorite's SRS taken from the engine (`internal_srs.py`), per Berg's 2026-12-22 decision. Research only; not part of `ncaafb-refresh`. Cutoff 10 is not recalibrated on this scale. See the [decision record](../research/decisions/2026-12-22-ncaafb-internal-srs-moneyline-gate.md).
## User-paste pre-bet links (linker /8, 2026-12-23)

The 2026-12-15 pasted bowl board is read under the separate `user_paste_prebet` basis (attribution spec). Rows match on Bovada team names only, because the paste states no time zone. The board has no scored rows, so a link can only be `PASTE_MISSING_PROBABILITY`. No ticket on the 2026-12-22 import qualifies. These links never change the daily sheet's cash cells.


The 4W and YTD columns of the shared eight-column view now read verified original pre-bet links (see the NCAAFB section of `docs/betsheets/attribution-spec.md`). Figures are research-cohort history by release, market and segment, and every row of a cohort shows the same figure. A dash means unavailable, with the reason in the row's detail and in `cash_window_status`. Run `accounts import` then `accounts link` before the daily refresh, or the cells stay empty.

The YTD cash cell also accepts `VERIFIED_TRACKED` (complete from the first reconciled export date); the coverage text names the start.

### Workbook cash datapoints (2026-12-22)

The daily workbook now includes typed 4W/YTD cash columns and the `Account cash` and `Cash link coverage` sheets
(`cash_view.report_tables`). Figures come only from the linked original pre-bet tickets of the private accounts database; when it
is missing or has no link run the sheets state the status instead. No change to model scoring or tiers.

### Model Comparison and SP+ Benchmark sheets (2026-12-22)

`ncaafb/model_comparison.py` builds both sheets from sealed ledger rows; no rescoring, no change to tiers or permissions.

SRS roles (2026-12-22): internal SRS is the moneyline gate input; published SRS is a comparison check only.

### Standard short sheet (2026-12-22)

`ncaafb/master_sheet.py` builds `master_betsheet_pos_ev` from sealed ledger rows and the read-only accounts database; no scoring change.

### Scheduled run order (2026-12-24)

Finals fetch, then capture and score, then `ingest --all`; see `docs/operations/morning-routine.md`. The seal and `reproduce` are below.

Run seal: `ncaafb-refresh` calls `run_archive.seal` on the finished run folder (2026-12-24).

### Run reproduction (2026-12-25)

`python -m gambling reproduce <data/daily/NCAAFB/<date>/<run id>> [--r13-archive <zip>]` re-runs the frozen R13 worker on a stored run and writes nothing to it (`gambling/pipeline/ncaafb_archive.py`):

1. `run_archive.verify`: INTACT, UNSEALED (runs before 12/24) or MODIFIED. MODIFIED fails.
2. The run's inputs and outputs (`model_input.csv`, `board_input.json`, `playoff_input.csv`, `features.csv`, `playoff_features.csv`, `frozen_output.json`, `all.csv`) must match the SHA-256 in `run_receipt.json`. Any mismatch stops before rescoring.
3. The R13 archive must be the one the run used (`archive_sha256`), and `bowl_worker.py` must match the recorded hash (LF or Windows CRLF form).
4. The worker runs in a temporary folder with the run's own feature cutoff and observation time (`bowls.run_frozen(..., freeze=...)`; the default is unchanged).
5. `features.csv`, `frozen_output.json` rows and the model values on `all.csv` (P(win), P(push), conditional values, EV, Full and Adjusted Kelly, keyed by tip, matchup, market, side and model) are compared with `run_archive.compare_rows`: IDENTICAL or WITHIN_1E-9 passes. A results-only run reports NOT_SCORED.

Evidence (cloud, Python 3.13.18, pandas 3.1.1, numpy 2.5.5, on copies of the PC runs made on Windows): `20261223T130003Z_ea7ae6cb` (300 rows) and `20261224T133003Z_7b39a7cf` (260 rows) REPRODUCED; inputs HASHES_MATCH, model archive and worker IDENTICAL, features, frozen rows and sheet values WITHIN_1E-9 (last-digit differences only, for example P(win) 0.45260497696575586 vs 0.452604976965756), feature receipt IDENTICAL. Research only; no score, tier, release, authorization or sizing change.

NCAAFB refresh records `refresh_error.txt` in the run folder when primary publication fails (2026-12-25).

### Postseason champion by user override (2026-12-25)

From 2026-12-26 05:19 UTC the postseason W8 model (`NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220`) is the 2026 postseason moneyline champion, and the regular-season spread model and ML rule are challengers (Berg, 2026-12-25 23:19 CT; migration 0017; decision `docs/research/decisions/2026-12-25-ncaafb-postseason-champion-override.md`).
- **Master sheet:** positive-EV champion rows read "Production-qualified (user override 2026-12-25)" with Adjusted Kelly unavailable. Regular-season rows read "Challenger (user override 2026-12-25)".
- **Daily board:** the role is Champion or Challenger, with one detail line per row.
- **Unchanged:** rows scored before the override, the sealed study receipt (`production: NO`) and the ledger values.
- **Coverage:** only the 31 sealed first-appearance bowl games are priced.
- **Evidence against:** the December 20 evaluation kept the model in research; it is summarized in the decision record.

NCAAFB master_betsheet_pos_ev lists signals positive in the previous run and not positive now as Signal Status REMOVED, values from the change record, other columns dashed (2026-12-26).

## Cash-history freshness gate (2026-12-28)

Cash columns now pass the shared freshness and reconciliation check (`gambling/accounts/freshness.py`). A stale accounts database or one that disagrees with the latest weekly export shows `STALE_DATABASE` or `RECONCILIATION_MISMATCH` instead of values, and scoring is unchanged. Each run writes a receipt to `data/reports/cash_receipts/NCAAFB/`. See `docs/betsheets/tracked-cash.md`.
