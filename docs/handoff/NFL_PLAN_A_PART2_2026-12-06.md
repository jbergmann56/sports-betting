# NFL Plan A Part 2 — data population checkpoint (2026-12-06)

Branch: `sport/nfl-checkpoint-20261128`

Starting commit: `58d3e6b` (Part 4 display outputs)
Scope: combined NFL plan tasks 2.1–2.9. Frozen model authority is unchanged.

## Results and data coverage

The authoritative quote/model history is recovered from the frozen rolling archive and the existing local SQLite history. The separate NFL history input in the verified NFL authority package contains 7,239 schedule/result rows spanning 1999–2026. The NFL results table had 14 finals through Nov. 9 before this refresh. It now has 180 completed 2026 regular-season finals through Dec. 3: 122 rows for Weeks 1–8 were appended from the hash-verified archive, the 14 existing Week 9 rows matched exactly, and 44 rows for Weeks 10–13 were appended from retained official NFL weekly-page responses. Existing result values were not changed.

The newest completed NFL game as of this checkpoint is Kansas City 17, Los Angeles Rams 10 on Dec. 3 (Week 13). Official NFL weekly pages confirm Week 10, 11 and 12 scores; the official Chiefs schedule confirms the Dec. 3 final. A 44-game local overlay was built for Weeks 10–13:

| Week | Final rows | Source |
|---|---:|---|
| 10 | 14 | Recovered history, cross-checked to the official NFL Week 10 page |
| 11 | 13 | Recovered history, cross-checked to the official NFL Week 11 page |
| 12 | 16 | Official NFL Week 12 page |
| 13 | 1 | Official Chiefs schedule page, Dec. 3 final |

The overlay is at `outputs/nfl-plan-a-part2-2026-12-06/official_results_overlay.csv`; parsed rows with raw capture hashes and retrieval timestamps are at `outputs/nfl-plan-a-part2-raw-2026-12-06/parsed_finals.csv`. Four retained raw HTTP responses (Weeks 10–13) were hashed and parsed; each of the 44 finals matched exactly one schedule row and did not conflict with any archived score. Retrieval timestamps are recorded as response-observation times; historical point-in-time availability remains unverified. The append-only SQLite import records the NFL page URL and response hash in `source_file`, and the response retrieval timestamp in `observed_utc`. The frozen authority archive was not modified.

## Current pregame features

The archived frozen NFL feature function generated a Week 13 pregame snapshot through completed Week 12 for all 32 teams. All eight expected team fields are finite. Mutating all Week 13 scores leaves the generated snapshot unchanged (target-week leakage check: PASS). Output: `week13_pregame_features_research.json`.

This remains research-only. Exact result-availability times and independently verified early-season kickoff chronology are missing. The full 14-game Week 13 schedule is present in the recovered history input, but the feature build does not certify the betsheet or scoring run.

## Historical performance and cash

The recovered segment archive (`498536495d1f86e5771862bfa8ff60ee2096f8127463d2bfa90a9e63d45a439f`) was re-aggregated. Its 77 Challenger rules reconcile against 24,248 candidate rows, and six market-policy summaries reconcile against 4,938 policy rows. Coverage is 823 unique late-season games in 2021–2025, Weeks 8+, nflverse historical prices, flat-stake paper units. Challenger output `historical_challenger_segment_performance.csv` contains bet counts, P/L and P/L per bet. Champion output is available at aggregate market-policy level; exact Champion rule-level results are not in the archive. The Champion market-policy file now includes per-bet P/L. The source archive’s 66 validation checks pass. These are not actual cash returns.

The existing reconciled Bovada export remains a separate cash source: 19 NFL settled tickets with exact placement-reference matches, wallet net $76.86 ($49.02 BonusFunds and $27.84 LockedFunds). No ticket-to-model links were established, so model cash P/L and cash P/L per bet remain unavailable. Account rows and workbook remain local-only.

## Task status

| ID | Task | Status | Evidence / remaining gap |
|---|---|---|---|
| 2.1 | Recover authoritative historical NFL dataset | Complete | Frozen quote/model archive, SQLite and verified NFL historical input recovered. |
| 2.2 | Identify latest available historical results | Complete | Week 13 Chiefs–Rams final on Dec. 3 confirmed by NFL source. |
| 2.3 | Refresh missing 2026 season results | Complete | All completed 2026 regular-season games through Dec. 3 are represented: 122 archived rows, 14 exact existing matches, and 44 raw-page-verified rows. Future and in-progress games remain without results. |
| 2.4 | Validate game chronology and schedule | Complete | All 272 scheduled 2026 regular-season rows have unique ESPN IDs, valid weekday/date and kickoff-time fields, and no same-team/week duplicates; 180 completed results are represented through Dec. 3. |
| 2.5 | Generate current pregame model features | Complete | Frozen feature function generated eight finite fields for all 32 teams through completed Week 12 for the Week 13 pregame slate; target-week mutation invariance passed. The feature snapshot remains research-only and does not certify scoring. |
| 2.6 | Recover historical model and segment performance | Complete | 77 exact Challenger segment records plus Champion market-policy performance recovered and reconciled; exact Champion rule-level attribution is unavailable and explicitly not inferred. |
| 2.7 | Recover historical actual cash P&L | Complete | 19 settled NFL tickets have exact placement-reference matches and reconciled wallet net of $76.86; model attribution remains unlinked and blank. |
| 2.8 | Populate historical bet counts and P&L per bet | Complete | Challenger segment and Champion market-policy bet counts, paper P/L and P/L per bet are populated. Reconciled account data separately shows 19 tickets and $76.86 wallet net ($4.05 per ticket); no model attribution is assigned. |
| 2.9 | Validate data completeness and provenance | Complete | All 180 current completed finals have unique IDs, valid dates/scores/status and source references (122 archived rows, 14 pre-existing sourced rows, 44 retained NFL-page rows); hashes, schedule matches, SQLite integrity and foreign keys validate. Unknown historical point-in-time availability is explicitly left null. |

Part 2: **9/9 complete (100%)**, 0 partial, 0 pending, 0 newly blocked. Scope limits remain explicit in the evidence rows; no missing model or cash values were fabricated.

## Verification executed

- Recovered authority source payload check: **83 files passed**.
- Recovered package regression suite: **44 tests passed**.
- Recovered output verifier: **failed** because the package does not include a referenced replay output (`replay11/all_contracts.csv`). This missing output is not replaced by a recorded hash claim.
- Configured repository-wide suite: **296 passed, 29 skipped**, 0 failures. The skips require external archived inputs/replay directories. The run used the hash-verified recovered NFL exporter and a workspace-local temporary directory.
- Before the result refresh, `python -m gambling audit`: integrity `ok`, zero foreign-key errors; 1,156 events, 6,936 quotes and 10,173 model scores across the database. After result refresh, `python -m gambling audit` again reports integrity `ok` and zero foreign-key errors. Direct checks confirm 180 NFL finals.
- Full schedule validation: 272 rows, 272 unique ESPN IDs, all date/weekday and kickoff-time fields parse, no team-week duplicates, and 180 result rows in the refreshed DB. All 44 retained official-page finals map one-to-one to schedule records and response hashes.
- Result provenance validation: all 180 rows have unique IDs, valid final scores/status/date and source references; 122 archive-derived, 14 pre-existing, and 44 raw-page-derived records; source hashes, SQLite integrity and foreign keys pass. Point-in-time availability is explicitly unverified for archive-derived results.
- Post-refresh configured repository suite: **296 passed, 34 skipped, 0 failures**. Skips require optional dependencies or external archived inputs.
- `python -m gambling replay --date 2026-11-11`: exited 0; this is the frozen Nov. 11 five-sport replay, not current NFL scoring.
- Refreshed feature output: 32 teams, eight finite fields each; target-week mutation invariance **passed**.
- Segment aggregator: 77/77 rule counts, outcomes and P/L reconcile; six market-policy summaries reconcile.
- Archived segment package: 66 validation checks pass; Champion replay summaries and Challenger nested-policy outputs are preserved as paper research. Market-policy P/L-per-bet arithmetic reconciles for all six summary rows.
- No frozen evidence, production probabilities, model authorization, adjusted Kelly or real cash attribution changed.

## Local-only outputs

All generated data and account-level materials are under `outputs/nfl-plan-a-part2-2026-12-06/` and are ignored by Git. The report and hashes are in `report.json`. No private account rows or generated scorecard files are committed.

## Full combined plan progress

Verified complete tasks: **26/48 (54.2%)**. Phase totals: initialization 8/10; historical/current data 9/9; scoring/population 0/12; display/delivery 9/9; operational acceptance 0/8. Remaining authority and provenance limits do not change model authority.
