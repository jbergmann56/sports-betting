# NBA Plan B checkpoint • December 27, 2026, midnight Central

Night 20261226. Original [PLAN.md](PLAN.md) unchanged across midnight. Resume c09b4ccb431ce515ef40192c5940c3927e167a45 with both prior CI checks passed. Opening and 11 PM checkpoints verified. [Draft PR #60](https://github.com/jbergmann56/sports-betting/pull/60).

## N26-03 objective and selection

Hypothesis is that every fixed November 6 candidate can be resolved to an official provider identity with a valid final-source receipt. [Protocol](IDENTITY_PROTOCOL_0000.md), 26ffbc626bda5d093cd376819e8ba8f79bbde716, preceded candidate outcome access. All nine Date/Away/Home keys are fixed from the archived quote board without model-error selection. No forecast error or return calculation is permitted in this iteration.

Source quote archive SHA-256 09a2c9837121da564771beea093705cbe406bf790ebf6cea07708f44699813ef. Require exact away/home strings, November 6 local date in America/Chicago, unique candidate and official game IDs, one competition and one away/home provider pair. No alias remapping. All nine candidates remain in the denominator.

## Retained snapshot and new official source

Private December 15 snapshot SHA-256 0e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f, read mode=ro/query_only and unchanged afterward. It contains zero NBA November 6 rows in official_game_results, espn_result_observations and official_result_rows, and zero corresponding espn_result_captures and official_result_captures.

A fresh retrospective request to https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261106&limit=1000 succeeded through direct HTTPS. HTTP 200, body 216,315 bytes, SHA-256 a4e5d91aeb6f82606a57d6003c2a20887b15c447861892c982cfda4110ea6232. Request began December 27 at 06:00:14.448755 UTC. The private receipt records request start and local body-write metadata separately, without claiming an original November 6 capture time.

The initial web-open route reported the URL inaccessible. Direct HTTPS was the permitted successful fallback. No external-search snippet or unavailable webpage was used as outcome evidence.

Exact response bytes and transport receipt are retained privately as Library version 0, libfile_e740c0592acc819192a2642a051501fb and libfile_5523459cfd648191a7baa865cfc63b05. Local Library identities verified. Neither raw response nor raw receipt was placed in public Git. Public manifest contains hashes, source metadata and safe identity/coverage fields only.

## Numerical coverage

| Candidate matchup | Official ESPN game ID | Source status |
|---|---|---|
| Washington at Atlanta | 401909287 | Valid official final |
| Boston at Charlotte | 401909288 | Valid official final |
| Philadelphia at Cleveland | 401909289 | Valid official final |
| Utah at Dallas | 401909290 | Valid official final |
| Oklahoma City at Memphis | 401909291 | Valid official final |
| Toronto at Milwaukee | 401909292 | Valid official final |
| Minnesota at New Orleans | 401909293 | Valid official final |
| Portland at Los Angeles Lakers | 401909294 | Valid official final |
| San Antonio at Sacramento | 401909295 | Valid official final |

Nine official events exactly match all nine fixed identities. Each has distinct away/home provider IDs, STATUS_FINAL, completed=true and finite nonnegative integer unequal final scores. No scores or model errors are published by this gate.

Coverage is 9/9 valid finals, zero missing, zero ambiguous, zero nonfinal and zero invalid-score cases. All dates match November 6 Central. No exclusions or aliases. Provider IDs are preserved in IDENTITY_SOURCE_0000.json.

## Interpretation, chronology and limits

The original retained receipt gap remains zero covered dates for November 6 in the inspected snapshot. New retrospective official-final coverage advances from 0/9 to 9/9 candidates. This supports a separately preregistered retrospective error comparison. It does not establish original feature/input availability, source capture at prediction time, final-fit/selection chronology or untouched OOS eligibility.

Protected model identities remain NBA_R3_20261029, NBA_R4_V27_20261030 and NBA_V3_FULL_MARKET_20261122. Archived labels are NBA_AUTHORITATIVE_R3_20261029 and NBA_PREVIOUS_PRODUCTION_R4_20261030. Prior processed-history checks remain 7–9 prior games per team, 504 independent features reproduced and 54 structural forecast values reproduced.

November 6 recorded quote captures span 21:57:05.950647–22:04:41.160960 UTC. R4/R3 freezes are 22:11:50.257752/22:11:53.081143 UTC. Forecast quote-source fields retain USER_BOVADA_UNTIMESTAMPED. Original feature and quote cutoffs remain uncertified.

New outcome-evaluated games remain zero because this run validated final sources without computing model errors. Prior evaluated games remain 56. Total reproduced forecast values remain 390 and independently checked features remain 3,640. Certified untouched OOS remains zero.

Earlier December 14 n=11 R3/R4 margin MAE remains 10.7453/10.8561 and Brier 0.19660/0.22421. No new MAE, RMSE, calibration, Brier/log loss, uncertainty intervals, return, portfolio/Kelly, prospective or actual cash-P&L metrics are estimated. Availability of official finals alone does not imply model quality.

## Tests, changes and reproduction

Function scripts/research/nba_nov06_identity_gate.py, commit 4e0384714116e10a02b53ff52d900416468bd8e3, SHA-256 b8d466453be08dcb333a1bfea2e42501f288abd15ea5b661cef084489574c302.
Aggregate IDENTITY_SOURCE_0000.json, commit 3769aa9cd33a5ae6f0fc2fe25870e18304dbf7c7, SHA-256 2bc207c26ac260fef593899bfe33407239e63626b1c6548cc6ed4a9f5bc763a4.

Call validate(database_path, November6_archive_path, retained_body_path, retained_receipt_path), serialize sorted keys, indent 2 and trailing newline. Exact fingerprints, byte lengths, transport metadata, local dates, provider identity uniqueness and final-score validity are checked. Replay is deterministic and the database is unchanged. One positive fixture and six negative cases pass, covering missing, duplicate, alias, nonfinal, invalid-score and wrong-local-date events.

Private saves succeeded, identity metadata verified, safe public readbacks matched exactly. Final research-path diff and CI checked after publication. No database mutation or operational action.

## Full plan status and exact next task

N26-01 frozen replay complete for scope. N26-02 independent processed-reference feature audit complete for scope. N26-03 official identity and newly retrieved final-source gate complete for all nine games; retrospective comparison remains pending. N26-04 conditional evidence recovery, N26-05 close pending December 27 at 6 AM. The original plan remains unchanged.

Next task is to preregister the nine-game paired retrospective structural error comparison, using the immutable final body and archived R3/R4 forecasts. Include all nine identities with no post-error exclusions. Define margin/total MAE, RMSE and bias plus structural moneyline Brier/log loss and comparison baseline before computation. Keep this cohort separate from earlier 17/28/11-game cohorts, identify the newly retrieved final provenance and retain all non-OOS caveats. No ROI/Kelly/cash metric without separate authentic price/execution evidence.

Formal Plan B remains MOD-01 in progress, FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Zero of 39 formal tasks complete, one in progress, one partial and 37 pending. Original input/provider receipts, final-fit/selection provenance, historical clock authentication, zero-day/transition validation, 33 bridge exact-key gaps and original receipts for 47 bridge inputs remain unresolved. The new official receipt does not silently rewrite those older bridge totals.

No immediate user input is required for the preregistered retrospective comparison. No promotion, merge, Plan A scoring, frozen release, role, tier, sizing, runtime or database change. Only docs/research and scripts/research changes. Raw/private/account data remain outside public Git. Detailed reporting stays canonical in docs/engineering-policy.md.
