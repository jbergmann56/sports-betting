# NFL Plan A Part 2 — data population checkpoint (2026-12-06)

Branch: `sport/nfl-checkpoint-20261128`

Starting commit: `58d3e6b` (Part 4 display outputs)
Scope: combined NFL plan tasks 2.1–2.9. Frozen model authority is unchanged.

## Results and data coverage

The authoritative quote/model history is recovered from the frozen rolling archive and the existing local SQLite history. The separate NFL history input in the verified NFL authority package contains 7,239 schedule/result rows spanning 1999–2026. The SQLite NFL results table itself still contains only 14 finals, dated Nov. 8–9, 2026; no SQLite rows were changed.

The newest completed NFL game as of this checkpoint is Kansas City 17, Los Angeles Rams 10 on Dec. 3 (Week 13). Official NFL weekly pages confirm Week 10, 11 and 12 scores; the official Chiefs schedule confirms the Dec. 3 final. A 44-game local overlay was built for Weeks 10–13:

| Week | Final rows | Source |
|---|---:|---|
| 10 | 14 | Recovered history, cross-checked to the official NFL Week 10 page |
| 11 | 13 | Recovered history, cross-checked to the official NFL Week 11 page |
| 12 | 16 | Official NFL Week 12 page |
| 13 | 1 | Official Chiefs schedule page, Dec. 3 final |

The overlay is at `outputs/nfl-plan-a-part2-2026-12-06/official_results_overlay.csv`. It leaves result-observation timestamps blank and labels point-in-time availability unverified. Web search supplied official-page extracts, not raw HTTP responses. Therefore this snapshot is research evidence and was not imported into SQLite. A separate corrected working history is `history_week13_refresh.csv`; neither source archive nor SQLite was modified.

## Current pregame features

The archived frozen NFL feature function generated a Week 13 pregame snapshot through completed Week 12 for all 32 teams. All eight expected team fields are finite. Mutating all Week 13 scores leaves the generated snapshot unchanged (target-week leakage check: PASS). Output: `week13_pregame_features_research.json`.

This remains research-only. Exact result-availability times and independently verified early-season kickoff chronology are missing. The full 14-game Week 13 schedule is present in the recovered history input, but the feature build does not certify the betsheet or scoring run.

## Historical performance and cash

The recovered segment archive (`498536495d1f86e5771862bfa8ff60ee2096f8127463d2bfa90a9e63d45a439f`) was re-aggregated. Its 77 Challenger rules reconcile against 24,248 candidate rows, and six market-policy summaries reconcile against 4,938 policy rows. Coverage is 823 unique late-season games in 2021–2025, Weeks 8+, nflverse historical prices, flat-stake paper units. Output `historical_challenger_segment_performance.csv` contains bet counts, P/L and P/L per bet. Champion exact rule-level results are unavailable; its evidence is market-policy-level only. These are not real cash returns.

The existing reconciled Bovada export remains a separate cash source: 19 NFL settled tickets with exact placement-reference matches, wallet net $76.86 ($49.02 BonusFunds and $27.84 LockedFunds). No ticket-to-model links were established, so model cash P/L and cash P/L per bet remain unavailable. Account rows and workbook remain local-only.

## Task status

| ID | Task | Status | Evidence / remaining gap |
|---|---|---|---|
| 2.1 | Recover authoritative historical NFL dataset | Complete | Frozen quote/model archive, SQLite and verified NFL historical input recovered. |
| 2.2 | Identify latest available historical results | Complete | Week 13 Chiefs–Rams final on Dec. 3 confirmed by NFL source. |
| 2.3 | Refresh missing 2026 season results | Partial | 44-game research overlay created; SQLite refresh waits for retained raw result responses and a provenance-safe import path. |
| 2.4 | Validate game chronology and schedule | Partial | Weeks 10–13 game identities/results reconciled; early-season kickoff and full point-in-time result availability are not verified. |
| 2.5 | Generate current pregame model features | Partial | 32-team Week 13 feature file generated and leakage check passed; research-only because source chronology is incomplete. |
| 2.6 | Recover historical model and segment performance | Partial | 77 exact Challenger segment records and six policy summaries validated; Champion exact-rule coverage unavailable. |
| 2.7 | Recover historical actual cash P&L | Complete | 19 settled NFL tickets have exact placement-reference matches and reconciled wallet net of $76.86; model attribution remains unlinked and blank. |
| 2.8 | Populate historical bet counts and P&L per bet | Partial | Challenger paper counts/P&L per bet populated; not cash; Champion exact-rule and current-board attribution unavailable. |
| 2.9 | Validate data completeness and provenance | Partial | Input hashes and row coverage checked; raw result responses and historical observation timestamps are absent. |

Part 2: **3/9 complete (33.3%)**, 6 partial, 0 pending, 0 newly blocked. Tasks marked partial are not counted as complete.

## Verification executed

- Recovered authority source payload check: **83 files passed**.
- Recovered package regression suite: **44 tests passed**.
- Recovered output verifier: **failed** because the package does not include a referenced replay output (`replay11/all_contracts.csv`). This missing output is not replaced by a recorded hash claim.
- Configured repository-wide suite: **296 passed, 29 skipped**, 0 failures. The skips require external archived inputs/replay directories. The run used the hash-verified recovered NFL exporter and a workspace-local temporary directory.
- `python -m gambling audit`: integrity `ok`, zero foreign-key errors; 1,156 events, 6,936 quotes and 10,173 model scores across the database.
- `python -m gambling replay --date 2026-11-11`: exited 0; this is the frozen Nov. 11 five-sport replay, not current NFL scoring.
- Refreshed feature output: 32 teams, eight finite fields each; target-week mutation invariance **passed**.
- Segment aggregator: 77/77 rule counts, outcomes and P/L reconcile; six market-policy summaries reconcile.
- No frozen evidence, production probabilities, model authorization, adjusted Kelly or real cash attribution changed.

## Local-only outputs

All generated data and account-level materials are under `outputs/nfl-plan-a-part2-2026-12-06/` and are ignored by Git. The report and hashes are in `report.json`. No private account rows or generated scorecard files are committed.

## Full combined plan progress

Verified complete tasks: **20/48 (41.7%)**. Phase totals: initialization 8/10; historical/current data 3/9; scoring/population 0/12; display/delivery 9/9; operational acceptance 0/8. Current data blockers do not change model authority.
