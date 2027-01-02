# Overnight close for December 21–22, 2026

This closes the night beginning December 21 under the original PLAN.md. The final reconciliation covers the eight earlier checkpoints and this 6 AM close. No plan changes were required.

## Closing verification

The closing function passed **109 cross-artifact checks**, deterministic replay and three negative evidence-drift tests. All eight earlier checkpoint heads have both GitHub checks completed successfully, **16 of 16** in total. No missing, failed or unverified earlier slot was identified from repository evidence. Closing-head CI is checked after publication and reported separately.

The pre-close comparison from `9c42b1fd8d08206e6c1211094c18617db7c6ad48` to `c8f80c74dcf077f8ff728ae8e178fcd2c583c46e` contains 32 commits and 32 changed files, all under permitted research paths. The final comparison includes the closing records. Canonical reporting instructions remain unchanged at blob `730b27d89aff1a7b4d5c8f6143f56fd3c1e13f40`.

The function is `scripts/research/nba_night_20261221_reconcile.py`, SHA-256 `890017d14ecf6dfd19fea1e3e2dab3cc07b4073b787d9984afe218a008d90216`. Its output is `RECONCILIATION_0600.json`, SHA-256 `f897802e3b5500852953b0cd8bba2f4406f90b33eb91c8db60e2c4ed129e4b71`. The output preserves exact artifact, plan and checkpoint fingerprints, CI heads and check results. The decision is recorded in `docs/research/decisions/2026-12-22-nba-dec14-retrospective-research-only.md`.

To reproduce, call `validate(inputs)` with the eight original JSON strings named in the function's PINS map, eight checkpoint texts, original plan text, canonical policy blob and eight CI evidence records. Read these from the immutable pre-close head. Serialize the result with sorted keys, indentation of two and a final newline. No private database or account input is required for closing reconciliation.

## Sources, population and chronology

The December 14 population was fixed before outcomes. It contains **11 unique games**, 22 model-game pairs, 33 forecast rows per model, 66 structural forecast values and 616 distinct feature values. There were no outcome exclusions or naming exceptions.

Original inputs came from run `20261214T130253Z/slates/2026-12-14`, Drive folder `1E2YcfFVuXstr0TtVoJdiezZRfmxT7T6f`. Exact file IDs and fingerprints remain in `DEC14_SOURCE_2200.json`, SHA-256 `70b85f6b0c9e09a14acbd08a956bcd1f65eff03a7b5c11f7b1cf2dced2ad7d95`.

History contains 10,594 games from October 16, 2018 through December 13, 2026. Selected teams had 23–26 prior current-season games. The December 14 quote snapshot was at 13:02:37 UTC, received at 13:02:51.162801 UTC. R4 forecasts were recorded at 13:02:58.077092 UTC and R3 at 13:03:02.249628 UTC, before all selected starts. All 66 selected quotes linked to the accepted raw response. The stale response and six out-of-slate quote rows were excluded. The recorded run finish equals its start, which remains a clock-authentication limitation.

The protected releases are **NBA_R3_20261029**, **NBA_R4_V27_20261030** and **NBA_V3_FULL_MARKET_20261122**. V3 was not evaluated. Original R3 historical corrections were applied in memory during independent reconstruction. Omitting them caused eleven Elo-feature differences; restoring original semantics resolved every difference.

All eleven finals reconcile with the retained ESPN response, 261,318 bytes, SHA-256 `5c5ba953bcf67df83c39ccd58d854844c045a874b6b39325a946963b794e65f5`, originally retrieved December 15 at 13:00:02.989573 UTC. The private model snapshot has SHA-256 `0e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f`. Account files were not opened.

## Paired retrospective findings

The primary measure was equal-weight margin MAE. Secondary measures were RMSE, bias, totals errors and structural moneyline Brier/log loss. Bias is prediction minus actual. No fitting or probability clipping was used.

| Metric, 11 games | R3 | R4 | R3 minus R4 |
|---|---:|---:|---:|
| Margin MAE | 10.745265535 | 10.856089238 | −0.110823703 |
| Margin RMSE | 13.748373590 | 13.871781465 | −0.123407875 |
| Margin bias | −5.723024679 | −5.400989162 | −0.322035517 |
| Total MAE | 14.779929744 | 14.779929744 | 0 |
| Total RMSE | 19.248681713 | 19.248681713 | 0 |
| Total bias | −7.904803202 | −7.904803202 | 0 |
| Moneyline Brier | 0.196603472 | 0.224207528 | −0.027604057 |
| Moneyline log loss | 0.577353494 | 0.634897834 | −0.057544340 |

The zero-margin control produced 12.545454545 MAE and 16.056717654 RMSE. The 50% home-win control produced 0.25 Brier and 0.693147181 log loss.

R4 had lower individual absolute margin error in seven games, R3 in four. R3's aggregate margin advantage reversed under three of eleven single-game deletions for MAE and two for RMSE. Its lower Brier and log loss survived all eleven deletions. Each diagnostic subset contains ten games and adds no independent evaluation identities.

Earlier November and December cohorts remain separate and unpooled. November's 17 games favored R4 on RMSE and moneyline losses. December 8–13's 28 games had mixed moneyline rankings. This limits any general superiority claim.

## Opening plan reconciled against verified work

| Item | Verified work | Remaining condition |
|---|---|---|
| N21-01 | 10 PM source audit linked all 66 quotes and fixed the 11-game population | Independent clock and original fit provenance |
| N21-02 | 11 PM reproduced 66 forecasts; midnight reconstructed all 616 features exactly | Broader certification remains separate |
| N21-03 | 1 AM verified finals; 2 AM calculated paired errors; 3 AM completed deletion sensitivity | No OOS or promotion authorization inferred |
| N21-04 | 4 AM bridge audit and 5 AM early-season archive inventory completed | Evidence gaps remain |
| N21-05 | Closing reconciliation passed 109 checks | Carry forward independent source discovery |

The bridge still has 14 exact key/score metadata matches and 33 missing exact keys among 47 historical input rows. All fourteen matches lack provider team IDs and cite canonical settlement JSON filenames. Original provider-receipt verification remains **0 of 47** in the inspected snapshot. A Clippers naming variant remains unadmitted. Limited archive and Drive filename searches found no matching original receipt artifacts.

The early-season archive has five primary runs, 443 prediction rows and 36 game captures, reducing to 17 unique November 22–23 games after nineteen repeats. The native mirror adds no unique games. Both teams had 14–18 prior games. There are **zero real zero-day or first-ten-game candidates**, and no 20/25-game boundary coverage in this source. Training rows and synthetic fixtures were not counted as saved forecasts.

## Counting, limitations and decision

Count verified work once. This night added **11 retrospectively evaluated identities, 66 reproduced forecast values and 616 distinct reproduced features**. It did not newly discover those eleven candidates. Across the three disjoint cohorts, totals are 56 retrospective games, 336 forecast values and 3,136 features. Bridge inputs, repeated market rows, mirrored captures, overlapping histories and deletion subsets are excluded from those game totals.

Certified untouched out-of-sample evidence remains **zero games**. Original final-fit/selection provenance, historical clock/input availability, bridge receipts and real early-season coverage remain unresolved. Small selected samples and date variation limit inference. Raw structural Brier/log loss do not certify calibrated wagering probabilities. Confidence intervals, significance, fitted calibration, prospective validation, returns, portfolio/Kelly metrics and actual cash P&L were not estimated.

Local copy/recovery issues encountered earlier were resolved before successful validation. In particular, source fingerprint checks rejected altered local line endings or extra newlines. No original source evidence was changed.

The decision remains **research only**. There is no promotion, merge or change to frozen releases, Plan A scoring, roles, tiers, sizing or authorization. Raw/private/account data remain outside public Git.

## Carry-forward status

Formal Plan B remains **MOD-01 in progress; FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending**. No formal task was completed solely by these bounded substeps.

The next priority is to inspect model-only saved run/input metadata for earlier forecast dates, then recover exact point-in-time histories, releases and receipts where present. Bridge follow-up requires independent original result receipts. Present-day retrieval must not be used to manufacture historical availability. No user action is currently required because independent source discovery remains possible.
