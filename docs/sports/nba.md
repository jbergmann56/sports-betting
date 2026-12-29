# NBA — model and bet-sheet authority

Follow the permanent [betsheet and modeling session boundaries](../engineering-policy.md#betsheet-and-modeling-sessions) for every sport. Route model development to the separate modeling session.

The [shared eight-column betsheet](../betsheets/all-sports-inline.md) takes precedence over all earlier in-chat layouts below. Preserve full exports and sport-specific scoring and evidence rules.

**Archived source:** `legacy_models/nba_r4/`  
**Working scope:** NBA V27/R4 production candidate, earlier R3 research challenger  
**Current certification:** frozen-replay adapter `gambling/models/nba/r4_legacy.py` reproduces the archived Nov 12 R4 output exactly (golden `NBA_R4_20261112`). It covers that archived board; live use needs the items below.

## Frozen R4 adapter (2026-11-25)

| Release | Registry | On the sheet |
|---|---|---|
| `NBA_R4_V27_20261030` (scorer label `NBA_PREVIOUS_PRODUCTION_R4_20261030`) | CHAMPION, wager-authorized in all three markets | Scored by the unchanged `legacy_models/nba_r4/nba.py score`, which verifies its own `RELEASE_HASHES.json` |
| `NBA_R3_20261029` | CHALLENGER, not wager-authorized; artifacts recovered 2026-11-28 (effective artifact status `COMPLETE`, migration 0010) | Nov 12 archived replay: `BLOCKED`. Daily pipeline since 2026-11-28: scored by the pinned frozen R3 release (below) |

- **Sides each rule evaluates:**
  - Spread: the margin-gap side; B if it is the underdog and the gap is ≥ 5.
  - Moneyline: the larger-residual side; B+ if market p < 0.30 and the residual is 3–6 pp; Lean at 6–8 pp.
  - Total: Under only; B if the predicted total is ≤ market − 10.
  - The other side is `NOT_EVALUATED_BY_MODEL`.
- **Probability basis:** Spread B (0.5459) and OU B (0.5852) are Beta posterior means on wins/losses, i.e. P(win | decisive). Half-point lines are unconditional; integer lines (Toronto +9.0 on Nov 12) are `CONDITIONAL_SCORED` with push UNKNOWN. ML B+ is logistic(logit(no-vig) + 0.359), on a two-way moneyline.
- **Actions:** B or B+ with `QUALIFIED_POSITIVE_EV` → QUALIFIED; with `NO_POSITIVE_EV` → PASS; Lean → LEAN; Pass → PASS.
- **Adjusted Kelly:** the scorer's joint posterior-predictive expected-log portfolio stake (`portfolio_kelly.py` + `DEPENDENCE_MODEL.json`), passed through unchanged. It is labelled `LEGACY_NOT_PORTFOLIO_CERTIFIED`, because the dependence model is "SHADOW_ADJUSTED_KELLY; not validated joint calibration". When the scorer reports it unavailable (any Total in the active set), it is null with that reason.
- **Quotes:** `quotes_json_from_capture` rebuilds the scorer's 12-field JSON from the Nov 12 capture `quotes.csv` (batch `20261112T134056Z_68f7ec`, stored once in the NHL fixture) using the archived builder's rules. It matches the archived input byte-for-byte, so every row carries the capture's Bovada price id and timestamp. The scorer's own label `USER_BOVADA_UNTIMESTAMPED` is kept in diagnostics.
- **Nov 12 sheet:** 48 rows (4 games × 6 sides × R4/R3). Two rows are PRODUCTION_QUALIFIED: Washington +10.5 and Toronto +9.0 (Spread B, EV +0.042, Full Kelly 0.0464, portfolio Adjusted Kelly 0.0463 each). Ten are PASS; R3 is BLOCKED on all 24 of its rows. Regression sheet: `tests/fixtures/betsheets/NBA_R4_20261112_betsheet.csv` (SHA-256 `495ed026…`).

**Results feed (2026-11-25):** `python -m gambling results fetch --sport NBA --date D` records ESPN finals. Then `python -m gambling results nba-history --base <history.csv> --through <slate−1> --out <new.csv>` writes the base history plus the new finals to a new file, which the unchanged scorer can read with `--history`.
- **Unknown names:** the feed stops on team names the base never used, unless `--allow-new-names` is passed.
- **Checked against the database:** the database's 15 NBA finals for Nov 8–9 match the manual history.
- **Reconciliation (2026-11-25):** see `docs/reconciliation/2026-11-25-recorded-history.md`. The Nov 9–11 runs had the Nov 8 Pelicans @ Clippers final under "LA Clippers"; the frozen history renamed it, so the archived Nov 12 forecast was scored on a different history than those runs.
- **Data-quality finding (not changed):** the frozen history uses both "Los Angeles Clippers" (2018 through 2026-11-08) and "LA Clippers" (2026-10-28 onward, 6 rows), so the V27 features treat them as two teams. Any change belongs to ChatGPT research and a new release; this frozen release is not altered.

**Daily pipeline (2026-11-27, `UNVALIDATED_GENERALIZED_WRAPPER`):** `python -m gambling daily NBA --date D [--capture <quotes.csv or run folder>]` (`gambling/pipeline/nba.py`).
- **Quotes:** newest capture with NBA quotes unless `--capture` is given. Only games starting on D (Central) are on the sheet; the scorer gets complete six-side pregame boards (archived builder rules).
- **History:** the frozen base (through 2026-11-11, hash-checked) + recorded ESPN finals through D−1, written to a new file in the run folder. Stops on team names the base never used (unless `--allow-new-names`) and on history more than 7 days before D. Fetch the finals first: `python -m gambling results fetch --sport NBA --date 2026-11-12 --through <D−1>`.
- **Scoring and sheet:** the unchanged frozen scorer; authority from the release registry in `gambling.sqlite` (read-only). Without the database the sheet cannot show production statuses.
- **Output:** a new folder `data/daily/NBA/<D>/<run_id>/` with `inputs/` (scorer quote JSON, history), `forecasts.csv`, `betsheet.csv`, `betsheet.xlsx` and `manifest.json` (hashes of every input/output, quote times, code commit, releases, status counts). Nothing is written to `gambling.sqlite`.
- **Validation:** through the pipeline, the Nov 12 capture reproduces the frozen regression sheet byte for byte with the archived forecasts, and identically except the scorer's own `score_as_of_utc` when the frozen scorer is re-executed (`tests/test_pipeline_nba.py`).
- **Database (migration 0009):** after the files are written, the run is recorded in `gambling.sqlite`: `pipeline_runs` (manifest, hashes) and `pipeline_sheet_rows` (every sheet row: key columns + full row JSON). Append-only; hashes re-checked before writing; recording twice is a no-op. Views `latest_pipeline_runs` / `latest_pipeline_sheets` show the newest run per sport and date. `--no-record` skips it; `python -m gambling daily-record <run folder>` records an earlier run. These rows are not written into the legacy `model_scores` table.
- **Not yet:** a dual-run period against independent output and validation of features beyond Nov 11. (R3 and V3: see the consolidated sheet below.)

**Consolidated daily NBA sheet (2026-11-28, `feature/nba-r3-consolidated`, PR #24):** `python -m gambling daily NBA --date D` now scores, by default:

| Component | Release (registry) | Role / authority | How |
|---|---|---|---|
| R4 | `NBA_R4_V27_20261030` (label `NBA_PREVIOUS_PRODUCTION_R4_20261030`) | CHAMPION, wager-authorized (unchanged) | frozen `legacy_models/nba_r4`, manifest pinned `72aba790…` |
| R3 | `NBA_R3_20261029` (label `NBA_AUTHORITATIVE_R3_20261029`) | CHALLENGER, **not** wager-authorized (unchanged) | frozen `legacy_models/nba_r3`, manifest pinned `0b7a7519…`; scored when it verifies, else every R3 row is `BLOCKED` with `R3_UNAVAILABLE: …` |
| V3 full market | `NBA_V3_FULL_MARKET_20261122` (migration 0010) | SHADOW, never production | frozen `legacy_models/nba_v3_full_market` (code/config hash-checked) |

- **One launcher, one set of artifacts:** `gambling/models/nba/fullmarket.py` `run_frozen` verifies the pinned manifest and every listed file, then runs the unchanged `nba.py score`; R4 (`r4_legacy.run_frozen_scorer`), R3 (`r3_legacy.run_frozen_scorer`) and the workbook all use it.
- **Probability bases.** `ev` is unconditional and push-aware. Half-point lines and moneylines have P(push) = 0. Integer lines use the frozen V3 line push table: P(win) = (1 − P(push)) × P(win | decisive), `push_probability_status=MODEL`, source in diagnostics. The model's P(win | decisive) stays in `p_win_given_decisive`, and the frozen scorer's conditional EV stays in `legacy_ev`. Full Kelly is unchanged by the push (it cancels).
- **Outputs:** `forecasts.csv` (R4), `forecasts_r3.csv`, `betsheet.csv/.xlsx` (canonical contract, R4+R3), `fullmarket.csv` (R4/R3 × original-tier and broad V3 bases, with `EV (per 1u risked)` push-aware, `EV | Decisive (conditional)`, frozen scorer EV, release IDs, registry role), manifest `r3_evidence`, `full_market`, `ev_convention`.
- **Workbook:** `python -m gambling.pipeline.nba_fullmarket --run <run folder> --out <dir> --scoring-db data/gambling.sqlite` uses the run's own `forecasts_r3.csv` (hash-checked against the run manifest; older runs re-run the pinned R3), the same `build_rows`, and the registry for production status. Without `--scoring-db` no row is production (`QUALIFIED_REGISTRY_NOT_SUPPLIED`).
- **Historical P&L:** V27 segment hypothetical P&L is shown for R4 only; R3 shows `UNAVAILABLE` (not assigned R4 performance).
- **R3 shadow totals.** When the shared tier rule fires on an R3 total demoted to Shadow, keep the native tier and reason. Native probability, EV and Kelly stay blank. Publish only the broad V3 research basis for that side. The daily agreement checks still reject inconsistent native scores. See the [December 20 replay and rollout plan](../reconciliation/2026-12-20-nba-r3-shadow-total.md).
- **Flags:** `--no-r3` (R3 placeholders as in the archived Nov 12 replay), `--no-full-market` (original R4-only probability basis), `--r3-release-dir <dir>` (other copy; must match the pin, failure stops the run). The archived Nov 12 regression sheet is reproduced with both `--no-*` flags.
- **Golden fixture** `tests/fixtures/nba_consolidated_20261128` uses the verified native capture `20261128T154022Z_b11a20` and the Nov 27 history. It has 60 sheet rows, and 3 of them are PRODUCTION_QUALIFIED (all R4): Brooklyn +6.5 −115 (EV 2.06%), Milwaukee +12 −110 (push-aware EV 4.06%, conditional 4.21%) and Philadelphia +13 −115 (2.02% / 2.06%). R3 Philadelphia +13 is QUALIFIED_NOT_WAGER_AUTHORIZED. `fullmarket.csv` has 64 rows. Tests: `tests/test_nba_consolidated_golden.py`, `tests/test_nba_r3_integration.py`, `tests/test_migration_0010_nba_r3.py`.
- **Portable offline package (2026-11-29; retired 2026-12-08, N6):** kept for the record; the operational manual route is now `python -m gambling daily NBA --board <file> --as-of <UTC> [--date D] [--no-record]` on `main`.
  The original package: `python -m gambling.pipeline.nba_export --out <dir> --scoring-db data/gambling.sqlite --through <D-1> --wheels <dir>` writes `NBA_SCORING_RUNTIME.zip` and its `.sha256`. Contents:
  - the frozen R4/R3/V3 release folders, byte-identical, including the historical masters and correction files;
  - the `gambling` source, with no data;
  - the current history, built by the pipeline's own functions;
  - the NBA regression tests and their fixtures;
  - pinned wheels: Python 3.11, Windows x64;
  - `PACKAGE_MANIFEST.json`, with every file's SHA-256 and size, the source commit, release IDs and pins, and the history coverage.
  - **Never included:** databases, captures, account files and credentials. The exporter refuses to write a package containing them.

  Inside the package:
  - `python nba_runtime.py verify` checks every file and the release pins.
  - `python nba_runtime.py score --quotes lines.json --as-of <UTC>` scores a hand-entered board and writes the standard full-market workbook. It also accepts a capture `quotes.csv` with `--date`.
  - `python nba_runtime.py test` runs the bundled NBA tests.

  The runtime (`gambling/pipeline/nba_runtime.py`) adds no model code: it uses `fullmarket.run_frozen`, the frozen V3 layer, and `nba_fullmarket.build_rows`/`write_workbook`, with authority from the bundled registry migrations. On the Nov 28 capture its rows equal the daily golden `fullmarket.csv` within 1e-9, and on the handoff JSON it reproduces ChatGPT's EV/Full Kelly figures (`tests/test_nba_runtime.py`). Bad input is rejected: odds with |odds| < 100, missing or non-half-point lines, timestamps without an offset, quotes read at or after tip, mixed dates and duplicate games.
- **Registry (migration 0010, append-only):** R3's 10 artifact hashes are registered, and its effective artifact status is `COMPLETE` (in `model_release_artifact_status`). The original `model_releases` row keeps `ARTIFACTS_MISSING`. No status row changed for R4 or R3. V3 is registered as SHADOW.

**Before live use:**
- An automated completed-results feed. (Done: ESPN collector, above; first live fetch pending on the user PC.) The scorer rejects history more than 7 days stale, and the Nov 6–11 finals were transcribed manually (PR #4 decision 5).
- R3: artifacts recovered and registered (2026-11-28, migration 0010). Still open: the research decision to keep R3 as a challenger or retire it.
- The Oct 29 pipeline remains unresolved (research Q1).
- The user database has R4/R3 batches for Nov 6–11 but not Nov 12; reconciling them is a follow-up.

## Required model audit

Retain release artifact hashes; verify V27 live feature-engine parity, champion/challenger tiers, ML/spread/totals, outside baseline provenance and full/adjusted Kelly.

Preserve market-specific champion/challenger/research distinctions, immutable release IDs and original-at-quote authorization. Record source cutoff, scoring/quote UTC times, production gates, holdout evidence, calibrated P(win/push/loss), EV, Full Kelly and Adjusted Kelly. A missing model artifact must be labelled blocked, not silently reimplemented as an unapproved authority.

## Bet-sheet acceptance criteria

Use `docs/betsheets/shared-contract.md`. Show all event/market/side rows (positive/zero/negative, Pass, Lean, blocked/unscorable), chronological order, original tier, model release, actual quoted price, EV, Kelly variants and reason when a figure is unavailable. Where an outside baseline or sport-specific diagnostic is used, document the real source, refresh time, and comparison calculation.

## Before production promotion

- [ ] Name and hash frozen model release and inputs.
- [ ] Reproduce historical scoring with golden fixtures including negative EV and missing-data rows.
- [ ] Compare new outputs to original historical model output without rewriting recorded observations.
- [ ] Document version, tier/eligibility changes, new-versus-existing bet logic, and tests.
- [ ] Update `ROADMAP.md`, `docs/model-authority.md`, and this file in the same PR.

## NBA authority and separate Plan B (November 29, 2026)

All NBA model work is connected through [the authority index](../research/nba/README.md).
[Plan B](../research/nba/PLAN_B.md) is non-blocking research/calibration.
The index pins newer R3/V3 development commits separately from this integration baseline.
The 8,909-game replay is scoped historical compatibility, not full original-V27/live certification.
No production model authority changes.

The manual runtime blocks Clippers matchups when both historical aliases are present and continues scoring the other games. It preserves the affected quotes on Current Lines and records the blocked games in the run manifest.

For manual runtime scoring, pass `--accounts-db` for reconciled historical USD amounts and `--scoring-db` for strict release and tier attribution. Both databases are read-only and separate. The earliest board quote time caps eligible settlements. Open exposure requires separate current ticket coverage.

Strict cash attribution accepts the accounts cleanser's `PREBET_EXACT_CONTRACT_AND_PRICE` link grade and compares linked quote times at their shared millisecond precision. It still requires a recorded original frozen wager tier matching the linked, pre-bet, production-authorized score. In the current reconciled account run, both NBA exact pre-bet wagers have no original tier, so their −$110 combined cash remains market-level evidence and no release/tier or per-bet model cash value is reported.

For an older manual board, open NBA risk is calculated at the quote time from raw ticket placement and settlement timestamps, within a complete account-export coverage window. The December 1 09:32 CT board had zero open NBA tickets and $0 risk by this test. The two tickets totaling $6 risk in the latest export were placed at 15:42 CT that afternoon, after the morning board. Later boards remain `UNKNOWN_COVERAGE` until a newer account export covers their quote times.

When account coverage reaches the board quote time, the status sheet reports open NBA ticket count and risk from the raw ticket ledger. Earlier account coverage leaves exposure `UNKNOWN_COVERAGE`.

(Historical, before the N6 retirement of the portable runtime; today use `daily NBA --board`.) Run the repository manual scorer with `--history <modeldata export.csv> --results-db <initialized history.sqlite>` for the default ESPN operational refresh. An explicit alternative is `--history <modeldata export.csv> --basketball-reference`, which fetches every needed NBA monthly schedule from the history's last day through the day before the slate. Both paths validate final scores and matchups against the history's last covered day and write only to a new run-local history CSV. The BRef path preserves each raw monthly HTML body under `inputs/` and records source URL, retrieval time, byte count and SHA-256 in `run_manifest.json`; derived rows use BRef box-score IDs and source-hash labels. It does not insert BRef IDs into ESPN-keyed SQLite tables, update the user's modeldata database, or overwrite source history. Team spellings are kept in the raw capture; when appending Clippers rows, the most recently observed frozen-history spelling is used for the derived key and the alias correction is recorded. The old split remains reported and is not repaired by this adapter. The provider flags are mutually exclusive. Use `--offline` for a snapshot replay. The portable package defaults to offline.

For the next history cutoff, an isolated ESPN result-store copy captured all eight December 1 finals with no conflicts. The derived history has 10,535 rows through December 1 (SHA-256 `8c94901a…`), and a published modeldata append reproduces that file byte-for-byte. This is available only after the December 1 games; the original 9:32 a.m. December 1 board keeps its earlier history pin. The split Clippers identity is still reported, and the affected matchup stays blocked under the frozen release.

The following isolated ESPN run captured all 11 December 2 finals with no conflicts. Its derived history has 10,546 rows through December 2 (SHA-256 `7291f54d8862f74d124c66bc7284838f7582ad2062ccdda1b9f86e7bc57c55ef`); published modeldata version 5 reproduces it byte-for-byte. The December 3 morning cutoff still selects the preceding version. These results do not retroactively alter earlier pregame sheets or remove the split Clippers block.

## Runtime migration (2026-12-07)

Plan: `docs/migration/NBA_RUNTIME_MIGRATION_PLAN_2026-12-07.md`. One operational runtime (`python -m gambling daily NBA`) absorbing the pasted-board, cash P&L and external-column features of `gambling.pipeline.nba_runtime`. N1 parity (`tests/test_nba_n1_parity.py`): the runtime and the daily sheet agree exactly on every evaluated row and on contract coverage; the pasted and captured forms of the same board differ only in provenance. Divergences D1–D4 (not-evaluated sides labelled Pass, Adjusted Kelly vocabulary, broad V3 probability placement, pasted-board start time): D1–D3 are resolved in the `betsheet_run_v1` row contract (`gambling/betsheets/contract.py`, N2; the runtime's own output still shows the legacy labels until N4), D4 in N3. `gambling.betsheets.nba.build_frozen_sheet` is a golden-test fixture only. No release, tier or authority changed.

**Short positive-EV sheet (2026-12-08):** each run also writes `master_betsheet_pos_ev.csv/.xlsx`; columns and rules in `docs/betsheets/shared-contract.md`, tests in `tests/test_nba_master_view.py`.

## Reproduction record (2026-12-09)

Every `daily NBA` run writes `features_r4.csv` and `features_r3.csv`. Each holds every game's model inputs (the frozen core's `makefeature` at the slate date, 28 per game) and structural predictions. They come from `gambling.models.nba.fullmarket.feature_snapshot`, the same pin-verified core and history guards as the scorer, and are checked against the scorer's forecasts. `python -m gambling reproduce RUN_DIR` re-scores a run from its stored inputs. This is read-only: no coefficient, tier, threshold or release changed.

Run archive (2026-12-09): each run also writes `inputs/context/` (accounts, look-back, registry roles, previous signals) and the seal `run_archive.json`; see `docs/operations/morning-routine.md`.

One sheet per run (2026-12-09): `gambling/pipeline/nba_run.py` scores every date on the board with `run_nba_daily` into `runs/<run date>/<run id>/slates/<date>` and writes one combined sheet. Research signals are shown once under V3. Adjusted Kelly has a basis column (release value, or an uncalibrated 1/4-Kelly shadow). Presentation only; no release, tier or threshold changed.

Attribution (2026-12-09): Actual Cash P&L now comes from tickets linked to sealed sheet rows (`accounts link`), and the look-back adds broad V3 research segments (market × EV bucket at the ticket's own price, champion forecast only). No frozen probability, EV, tier or release changed. See `docs/betsheets/attribution-spec.md`.

Look-back (2026-12-09, ChatGPT review): research buckets are `EV_NEGATIVE`, `EV_0_2`, `EV_2_5`, `EV_5_10`, `EV_10_PLUS`, `EV_UNAVAILABLE`; each look-back group carries observed W/L/P, the sums of predicted P(win) and P(push) and expected P&L at the ticket prices. Reporting only.

## Data gate: run pins (2026-12-10)

Each sealed per-slate run folder (`run_archive.json` INTACT) is pinned in the model-data store by `gambling/modeldata/nba_runs.py`: one LIVE run `NBA_LIVE_<run id>_<slate>` in `md_model_runs` against the releases it used (R4 champion, R3 challenger, V3 when `fullmarket.csv` exists), and every file in `md_run_inputs` (history, scorer quotes, board, features and sheet context as `INPUT`; forecasts and sheets as `EXPECTED_OUTPUT`; manifest and seal as `MANIFEST`). `daily NBA` and `morning NBA` pin each slate after recording it; a pin failure is reported and does not stop the run. Idempotent; a modified or unsealed folder is refused; conflicting bytes for a pinned path are an error.
`python -m gambling.modeldata.nba_runs --db <copy> pin data/daily/NBA` pins existing runs; `... prove [run_id ...]` rebuilds each run from the store alone and reproduces it with the frozen scorers (forecasts and model inputs must match what the run recorded), appending the result to `md_run_results`. Pre-seal runs must go through `archive backfill` first. The Nov 12 and Nov 28 goldens are proved from pins only after their run folders are pinned this way. No release role, tier, probability or sizing changes.

## December 18 NBA delivery

See [partial-market evidence rules](../betsheets/nba-authoritative-fields.md) and
[inline layout](../betsheets/nba-inline-layout.md). The morning batch generates a
[seven-day verification report](../operations/morning-routine.md). The registered
R4 champion, R3 challenger, V3 research layer and release permissions are unchanged.

### Scheduled certification

The [morning dashboard](../operations/morning-routine.md) retains manual test outcomes separately.
Only eligible daily attempts count toward seven clean days. The change leaves release roles, historical rows and cash untouched.

## Clippers candidate and intraday snapshots (December 18, 2026)

The [identity study](../reconciliation/2026-12-18-nba-clippers-intraday.md) normalizes
the two spellings only in a new derived CSV. Game keys are intentionally preserved
for the frozen release correction joins. Replay is research only, with no EV, sizing,
authorization, ledger or release change. The production split-identity guard remains in place.
Run the separate [intraday workflow](../operations/morning-routine.md) at noon and 5 PM CT.

### Closing-line observations

The [feed status audit](../operations/nba-clv.md#feed-status-audit) flags disputed live states independently of quote grading. Use the separate sensitivity counts for coverage without disputed games. A timestamp discrepancy does not establish actual tip time or authorize a substitute price.

The [closing-line tracker](../operations/nba-clv.md) retains original public-feed rows and compares later verified same-line prices separately from line moves. It has its own schedule, evidence and coverage report. No live scoring or release changes.

Use the [eight-column NBA chat view](../betsheets/nba-inline-layout.md) for pasted and captured boards.
Intraday comparisons use only upcoming events at the scoring cutoff. An excluded event can appear
as off board in the comparison without any new forecast. See the [refresh audit](../operations/morning-routine.md#nba-intraday-refresh-2026-12-18).

### Closing-line observations

The [feed audit and recovery rules](../operations/nba-clv.md#feed-status-audit) track conflicting feed states separately from price changes. After a missed timer, use the latest intact report to identify outstanding tips across adjacent Central dates. Only upcoming games inside the ten-minute window trigger new observations. Leave unsupported closing prices blank.

## P0 cash attribution · December 21, 2026

[Linker /5](../reconciliation/2026-12-21-nba-p0-verification.md) verifies pregame receipt integrity and both placement deadlines before crediting a release. A documented official start bound can resolve conflicting schedules for historical accounting only. Production R4, R3, V3 and scheduled research remain unchanged.

## NBA cash windows · December 21, 2026

Morning, intraday and pasted-board runs use the same [reconciled cash windows](../reconciliation/2026-12-21-nba-cash-windows.md) on account-enabled sheets. Use the combined run’s `nba_inline.html` and V1 files. Check the import, link run, cutoff and coverage reason before interpreting a missing amount. R4, R3, V3 and RC1 keep their existing authority.

## NBA closing reports · December 21, 2026

[Closing report recovery](../operations/nba-clv.md#recovery-after-a-missed-tip) uses sealed report times across adjacent Central dates. Never backfill missed observations with a late quote.

### Coverage follow-up

Use [tracked YTD](../betsheets/tracked-cash.md) for 2026. Preserve the eight visible columns and show the effective start. The [prospective final sample](../operations/nba-clv.md#prospective-final-sample) uses the existing timer, independent of certification and research.
## Linker /6 and unrecorded-slate sweep · December 22, 2026

Two defects kept the automated sheet's Actual Cash, 4W and YTD columns nearly empty. Both are fixed; no score, tier, EV, release role or authorization changed.

1. **R4 never credited.** Within one run, R4 and R3 rows carry score times a few seconds apart. The linker kept only rows at the single latest timestamp, so R3 (scored last) took every ticket. Linker /6 picks the latest pre-bet *run* and credits every release that signalled in it (`tests/test_sheet_links.py::test_every_release_in_the_latest_run_is_credited`, which fails on /5). The version bump makes sheets refuse /5 link runs (`RELINK_REQUIRED`) until `accounts link` runs again.
2. **Sealed slates without a record.** The linker reads recorded runs only. On 12/14 the 7 AM run sealed the 12/14 slate, then the R4 scorer raised `RuntimeError` on an unpriced 12/18 slate; only `PipelineError` was caught, so nothing was recorded. Seven later sealed slates were also never recorded. A per-date scorer exception is now a `SCORER_FAILED` date problem, and every NBA run ends with a sweep that records any sealed (INTACT) slate the database lacks (`tests/test_nba_run.py::SlateFailureIsolation`, `::UnrecordedSlateSweep`).

Effect on NBA tickets placed 12/8–12/22 (Bovada import 8, measured on database copies): signal links 6 → 14, R4 credited for the first time. Bets placed after the line moved stay unattributed.

## YTD tracked start on `main` · December 22, 2026

The 2026 tracked-YTD start (September 19, or September 20 where opening-day evidence is absent; see [tracked cash](../betsheets/tracked-cash.md)) had been deployed on the scheduler from local commit `af996cc` but was never on `main`, so `main` started YTD on January 1 and every YTD cell read `INCOMPLETE_COVERAGE`. This change ports only the cash-window part of `af996cc` (cash_windows, the NCAABB modules that share the start, the short sheet, tests, docs); its CLV changes stay with the D1 reconciliation. Verified on copies of the live databases with linker /6 (import 8): NBA YTD is `VERIFIED_TRACKED` from 2026-09-20, e.g. R4 Moneyline B+ YTD 4 bets / +$21.00.

## Dunks & Threes EV from a games-page capture · December 22, 2026

The D&T EV column (`Dunks & Threes EV` / `nba_dunks_threes_ev`, the inline External EV) is now filled from the D&T games page inside the existing `daily NBA` run. It is a comparison only: `gambling/pipeline/nba_dunks.py` writes the two D&T fields and nothing else (no probability, tier, authorization or Kelly change; `tests/test_nba_dunks.py::Apply::test_dt_never_changes_model_fields`, and a real run diff shows no other field changes).

Source access, verified 2026-12-22 on `https://dunksandthrees.com/games?date=2026-12-23`, signed out:
- every upcoming game's Win cell and predicted-margin cell is a lock icon linking to `/subscribe` ("Premium feature"); the page shows a public forecast update stamp (`Upd 7:11p`) but no value;
- completed games show Win %, predicted and actual scores, but only after tip; those values are never used;
- the server answers scripted HTTP clients with 403 (cloud and PC VM, after the proxy allowed the host); a browser loads the page;
- no spread or total column exists; D&T predicted margin and score have no validated cover-probability conversion here.

Missing without a subscription: the pregame home win probability, predicted score and predicted margin for upcoming games (Basic plan, $24.95/year per the 12/6 audit, also includes the REST API).

How it works:
- `--dunks-page FILE --dunks-captured-at UTC [--dunks-url URL]`: a games page saved from a browser before the board's quote time. `--fetch-dunks`: a best-effort fetch at run time (today it records HTTP 403 as the reason). The page bytes go to `inputs/dunks_threes_page.html`; URL, capture time, HTTP status, SHA-256, games parsed and counts by reason go to the slate manifest under `external_baselines.dunks_threes_page`.
- Games are matched to Bovada events by the NBA team ids in D&T's `/teams/<id>` links and the board's team names; the D&T game id is kept in the status.
- Moneyline: p = displayed Win % on that team's line (other side 1 − p); EV = b·p − (1 − p) at the row's exact Bovada odds. Spreads and totals: `UNAVAILABLE: no validated D&T margin/score -> cover probability conversion`.
- Chronology: the page must be captured before the row's Bovada quote and before tip, and the game must still be upcoming on the page. Otherwise the reason is `UNAVAILABLE_CHRONOLOGY` or `UNAVAILABLE_NOT_PREGAME`; a locked cell is `UNAVAILABLE_SUBSCRIBER_ONLY`. A pasted board without a verified tip relies on the page's own not-started state and says so.
- `betsheets.contract.merge_nba_runtime` now keeps these specific reasons; previously any runtime text beginning `UNAVAILABLE` was blanked and replaced by the generic `NOT_SUPPLIED`. Runs without D&T input are unchanged.

Verification (real 12/22 5 PM board, 36 rows, real D&T page captured 2026-12-23T01:45:32Z): 3 games parsed, 0 rows with D&T EV. 4 moneylines `UNAVAILABLE_SUBSCRIBER_ONLY`, 8 `UNAVAILABLE_NOT_PREGAME`, 24 spread/total no conversion. `--fetch-dunks`: HTTP 403, 36 rows with that reason. A synthetic unlocked page (invented 60%, labelled as a test page) filled the four DAL @ GSW moneyline rows (+0.38 at +130, −0.333 at −150) in the betsheet and the inline External EV column.

## Morning relink · December 23, 2026

`morning NBA` now runs `_refresh_links` after the look-back report: it records sealed slates the database lacks (the 12/22 sweep), then runs `accounts link` when the latest link run is stale or new slates were recorded. Before this, the first sheet after a linker change or a Tuesday import showed `RELINK_REQUIRED` in every cash column until `accounts link` was run by hand. Link runs are append-only and use the latest passed import; with no link run yet or `--no-record`, nothing is written. Verified on scratch copies of the 12/22 databases: link run 4 (`/5`, `RELINK_REQUIRED`) became link run 5 (current), and a second call made no new run. Tests: `tests.test_cli_morning` (20 OK, including `RefreshLinks`).

### Relink after slates recorded late · December 24, 2026

The 12/23 5 PM run (old code) recorded the eight missing slates at 23:00 UTC, three hours after link run 7, so link run 7 missed their tickets: R4 Spread B 5 / −$5.36 instead of 7 / −$3.36, R3 ML B+ 2 / +$36.00 instead of 3 / +$26.00, R3 Spread B 3 / +$0.34 instead of 5 / +$2.34. `_refresh_links` relinked only when it recorded slates itself or the linker was stale. It now also relinks when an NBA slate was recorded after the latest link run and its run time is inside the latest import's coverage (`_nba_runs_recorded_after_link`); slates run after the export's end do not trigger it. Rehearsal on copies of the live 12/24 00:30 CT databases with this code: 8 late slates, new link run, every cohort equal to the verified 12/22 figures; a second call made no run. Tests: `tests.test_cli_morning` (`RecordedAfterLink`, `test_slates_recorded_after_the_link_run_relink`).

## One research row per contract · December 25, 2026

The 12/25 7:00 AM sheet showed LAL −1 twice as V3 research: the line had moved from −4, so the R3 row was `CHANGED` and the R4 row `NEW`, and the merge key included Signal Status. The V3 values also differed slightly by release (+2.22% on R3, +2.18% on R4). `nba_master._merge_research` now merges by contract alone (event, market, side, line, price). It shows the champion R4 row's values when present, lists every release's frozen tier, and takes the most informative status (CHANGED, then EXISTING, then NEW). On the real 12/25 run: one row, "V3 broad Spread (frozen tier: R3 Pass, R4 Pass)", +2.18%, CHANGED. Test: `tests.test_nba_master_view::test_research_signal_once_when_status_and_ev_differ`.

## D2 seven-day sign-off · December 25, 2026

Berg signed off the NBA scheduled betsheet as operational: seven consecutive clean daily runs, 12/19–12/25 (capture OK, archive `INTACT`, replay `REPRODUCED`). Record: [decision](../research/decisions/2026-12-25-nba-d2-seven-day-signoff.md). Model roles and permissions are unchanged.

## Postseason out of scope · December 25, 2026

Same approach as NFL (Berg, 12/25): R4 stays champion; play-in and playoff dates are outside the frozen releases' scope. `run_nba_board` refuses any date after the regular season's last day in `scripts/betsheet_schedule.json` (`POSTSEASON_OUT_OF_SCOPE`), so a hand-run board cannot score playoffs either. Record: [decision](../research/decisions/2026-12-25-nba-postseason-scope.md).


## Shared delivery · December 26, 2026

Follow [shared delivery](../betsheets/nba-shared.md) for Claude Code and Codex. Forecast Card is the pregame moneyline comparison. Dunks & Threes remains separate for retrospective work. Neither changes authorization or sizing.

## ESPN BPI EV, a free pregame comparison · December 26, 2026

Berg asked on 2026-12-25 for a free pregame source similar to Dunks & Threes, whose pregame values need a subscription. ESPN's BPI Matchup Predictor is public, so it is now captured and compared. It is a comparison only: `gambling/pipeline/nba_espn_bpi.py` writes `ESPN BPI EV` / `ESPN BPI Status` (v1 `nba_espn_bpi_ev` / `nba_espn_bpi_status`) and nothing else. No probability, tier, authorization or Kelly value changes (`tests/test_nba_espn_bpi.py::Apply::test_bpi_never_changes_model_fields`).

Source, verified 2026-12-26 for the eight games of the 12/26 slate, all `pre`, read at 05:47:49Z:
- `https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=YYYYMMDD` lists event id, tip, state and the home/away teams.
- `.../nba/summary?event=<id>` has `predictor.homeTeam.gameProjection` and `awayTeam.gameProjection`. These are win percentages with one decimal that sum to 100, e.g. POR @ WSH 68.7 / 31.3. No sign-in. ESPN removes the predictor once a game starts.

How it runs:
- The capture runs before the Bovada fetch. `morning NBA` runs the `espn_bpi` step just before `fetch`, and the intraday refresh calls `capture_bpi` just before `fetch_board`. Both capture today and tomorrow (Central). Each response keeps its original bytes, URL, HTTP status, SHA-256 and its own retrieval time in `<data>/captures/espn_bpi/<utc>/capture.json`. A failed or refused fetch is recorded and never stops the sheet.
- `daily NBA` uses the newest capture that covers the slate and finished before the run started (`--espn-bpi DIR` picks one, `--no-espn-bpi` leaves it out). Every file is re-hashed on load. The files are copied into the run's `inputs/espn_bpi/` and sealed with the run. The slate manifest gets `external_baselines.espn_bpi`: folder, `capture.json` hash, times, games parsed, errors, and counts by reason.
- Per row: moneyline only (`NO_CONVERSION` for spread and total). The game must match once by team name, abbreviation or nickname (Bovada "Los Angeles Clippers" = ESPN "LA Clippers"). Both the summary and the predictor must carry the scoreboard's home and away ids. The state must be `pre`, and the game's summary must have been retrieved before tip (`UNAVAILABLE_NOT_PREGAME`), before our Bovada board request (`UNAVAILABLE_CHRONOLOGY`), and no more than 2 hours before it (`UNAVAILABLE_STALE`). EV = b·p − (1 − p) at the exact Bovada price.
- Chronology reference (fixed 2026-12-26 after the first live run): the board request time is the capture's `manifest.json` `started_utc`, recorded in the slate manifest as `external_baselines.espn_bpi.chronology_reference`. It is not "Quote As-Of UTC", because that is Bovada's CDN snapshot time (server Date minus Age), which can come seconds or minutes before our request. On the 12/26 7:00 AM run the snapshot was 13:04:17, BPI was pulled 13:04:17.9–18.7 and the board was requested 13:04:21.3. Against the snapshot all 28 moneylines were refused, although both inputs were in hand before any price was seen. A board with no request time, such as a pasted board, still uses the quote as-of time. The 4:30 PM intraday run scores a filtered copy of the quotes in its report folder, so it passes the capture's own request time (`run_nba_daily(..., espn_bpi_board_started=)`) and the captures root; before 2026-12-28 it did not look for BPI at all. The SUPPLIED status names all three times.
- With no capture, the row reads `UNAVAILABLE: no ESPN BPI capture taken before this run`, and no manifest entry is written. An unreadable or changed capture becomes a row reason and never blocks the slate.
- Columns: `fullmarket.csv` and the workbook add `ESPN BPI EV` / `ESPN BPI Status` after the 66 archived columns, only in runs that look for a capture (the archived golden runs are unchanged). `betsheet_v1.csv` always has `nba_espn_bpi_ev` / `nba_espn_bpi_status`.
- The master board shows it in each row's details line. The `D&T EV` / External EV column and the shared eight-column inline table are unchanged.

Why BPI: the D&T retrospective (`claude/2026-12-25-nba-dnt-retrospective-and-free-baselines.md` in the project) found D&T's near-tip values beat both the market and R4 on 107 games. That finding is an upper bound, because D&T publishes those values close to tip. BPI is the free pregame alternative, and it is captured before the board. Its own track record is built from these sealed captures. Evaluating it stays with ChatGPT.

## Intraday relink · December 28, 2026

The 4:30 PM intraday run (`nba_intraday.refresh`) now runs the same links step as `morning NBA` before scoring. Before, a Tuesday import made after 7:00 AM left the 4:30 PM sheet's cash columns at `RELINK_REQUIRED` until the next morning. Test: `tests.test_nba_intraday::test_refresh_relinks_before_scoring`.

## Cash-history freshness gate (2026-12-28)

Cash columns now pass the shared freshness and reconciliation check (`gambling/accounts/freshness.py`). A stale accounts database or one that disagrees with the latest weekly export shows `STALE_DATABASE` or `RECONCILIATION_MISMATCH` instead of values, and scoring is unchanged. Each run writes a receipt to `data/reports/cash_receipts/NBA/`. See `docs/betsheets/tracked-cash.md`.
