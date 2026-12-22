# Postseason evidence and independent daily reviews · 20 December 2026

**Decision**. Continue observation. No deployment, promotion, probability adjustment or allocation. A portal report alone cannot establish that a player will miss a bowl. The context evidence was captured after the forecasts and is excluded from predictive inputs. A current roster difference cannot be assigned a point value or treated as proof of a pricing error.

## Validation status

One existing 8 a.m. America/Chicago heartbeat now runs the two graders from their own pinned checkouts. The 7 a.m. Windows refresh remains unchanged. Reviewed the existing snapshots on December 20 at 21:10 UTC. Neither job can use a replay, different price or unverified final. Their endpoints and stop conditions are independent.

- Phase 7 uses dd6a9b423d7f824dbeef861bf25457bd3dd7574e. Independent reconstruction matched 204 sides in both original Phase 6 and calibrated Phase 7. Four eligible ESPN snapshots, the latest at 13:50:34 UTC. Zero newly settled, zero cumulative, 34 pending, zero discrepancies. Require 34 distinct finals, 204 graded sides and 34 pairs per market.
- The [active-week challenger](2026-12-20-ncaafb-postseason-challenger.md) uses 2760d8762897afcd1b4c1a14a3cbdf052f8e3bc2. Its 31 first-appearance forecasts were sealed at 17:56:59 UTC, after the latest morning snapshot. Zero settled and 31 awaiting the first later observation. Require 31 verified scores and matching identities. All 31 match Phase 7 by kickoff, ESPN ID and both team IDs. Four repeat appearances are excluded from the 35-game December 20 board.
- The cohorts overlap. Never pool them. Use each study's own no-vig price benchmark. Phase 7 prices were observed on December 19 CT, the challenger prices on December 20 CT. The common feature cutoff is December 15 22:18:26 UTC.
- No forward Brier score, calibration, log loss, sampling uncertainty, push performance or hypothetical return can be measured yet. The challenger estimates wins and margins. It has no betting return, staking or spread probability. Preserve the older postseason authority as unavailable. No original releases, historical records, cash attribution or models were changed.

## Source review

The [Covers bowl tracker](https://www.covers.com/ncaaf/bowl-game-opt-out-tracker) was observed at 21:08:53 UTC. The independent checks finished at 21:10:59 UTC. Eight source bodies with individual timestamps, URLs and hashes are retained privately. The context report was generated at 21:12:52 UTC. Exact team plus opponent matching yielded all 62 teams in the 31-game comparison, excluding the repeat playoff games. Counts below are teams with at least one listing. Categories overlap. A team without a listing has unknown status.

| Report type | Teams |
|---|---:|
| Transfer portal | 47 |
| Quarterback in portal | 16 |
| Quarterback flagged for any reason | 28 |
| Listed opt-out | 13 |
| Head coach change | 5 |
| Assistant change | 28 |
| Injury | 58 |
| Suspension | 2 |

Interpret staff listings in context. [Western Michigan](https://wmubroncos.com/sports/football/roster/coaches/walt-bell/5106) identified Walt Bell as interim. [Baylor](https://baylorbears.com/news/2026/12/6/football-bears-to-face-missouri-in-kinders-texas-bowl-on-new-years-eve) already had Joe Klanderman leading games during the season. [New Mexico](https://golobos.com/news/2026/12/11/louisiana-techs-sonny-cumbie-named-unms-35th-lobo-football-head-coach) announced a successor, which alone does not establish who calls the bowl game. An injured offensive center was separated from offensive coordinator changes using the reported status.

The mean absolute challenger versus no-vig away win probability difference is 8.36 percentage points. Twelve games differ by at least ten points. The largest differences warrant evidence review, without retrospective adjustments.

1. UTSA +27.81 points. [UTSA](https://goutsa.com/news/2026/12/06/utsa-to-face-air-force-in-lockheed-martin-armed-forces-bowl) designated defensive coordinator Jess Loepp as interim coach for the Air Force game.
2. Memphis −23.22. [Louisiana Tech](https://latechsports.com/news/2026/12/11/louisiana-tech-football-coaching-update) designated Dan Sharp as interim coach. The [Commercial Appeal report](https://sports.yahoo.com/college-football/articles/memphis-football-first-responders-bowl-171946690.html) includes inconsistent participation language for Marcus Stokes. Treat his availability as unresolved in this snapshot.
3. Appalachian State −20.86. A [Myrtle Beach Bowl preview](https://sports.yahoo.com/college-football/articles/potential-shootout-myrtle-beach-bowl-180022975.html) reported Middle Tennessee's starting quarterback absent. Secondary report only. The original publisher's direct page returned HTTP 403. The syndicated copy was captured.

## Retrospective calibration

One observation per game on eight completed December games with matched pregame quotes. No current roster evidence enters the calculation. The win bias is the average predicted away win probability less the observed away win rate. Lower Brier and log loss are better.

| Estimate | Brier | Log loss | Win bias |
|---|---:|---:|---:|
| Market excluding vig | .158667 | .485101 | −6.25 pp |
| Active-week | .165687 | .504255 | −9.57 pp |
| R1 | .167325 | .509188 | −8.96 pp |
| Strength only | .167396 | .509289 | −9.01 pp |

The market had the smallest errors in this sample. Eight prior games cannot support reliable subgroup calibration, effect sizes for absences or selection of a blend. No significance or causal claim, multiplicity adjustment, fitting or forward result. The next comparison should use the sealed models, same-game paired scores, team identities and season-aware uncertainty. Independently collect role, date and confirmed participation before using availability as a feature for a future release.

## Reproducibility

Research base 2760d8762897afcd1b4c1a14a3cbdf052f8e3bc2, main 31c118cd8bf118b9dcd3e22b8c08fa0cc08081b8. No public upload. The private NCAAFB daily root contains:

- `phase7_20261219/review_20261220T211008571468Z/review.json` and `postseason_w8_review_20261220T211008571468Z/review.json`.
- `postseason_context_20261220/sources` with aggregate SHA-256 ca8dd3ebddb4ea6404129527f9d53299deb46cacd5c2b5c2e26ee9de0101d6c5 using sorted individual hex digests.
- `postseason_context_20261220/review` with team_context.csv, market_gaps.csv and report.json. Report SHA-256 c478b2d98ee58435b32b770fff0b53416c80bf5932d9cd3ac03692cd1711d2a8.
- Verified Phase 7 lock c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b and challenger receipt 9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17.

The existing check and review commands in the [Phase 7 decision](2026-12-19-ncaafb-phase7.md) and the challenger decision both passed. A temporary synthetic test completed 34/204 and 31/31 independently, repeated the same finals without double counting, then quarantined one contradictory final in both. Temporary data were discarded. Scheduler readback confirmed the original thread, 8 a.m. Central time, active status and both immutable inputs.

With NCAAFB_DATA set to the private data root, run `python -B -m scripts.research.ncaafb_postseason_context NEW_OUTPUT_DIRECTORY` in the local Python 3.12 environment with Beautiful Soup 4.12.3. `python -B -m unittest scripts.research.test_ncaafb_postseason_context` passed five checks. In the project model environment `python -B -m unittest scripts.research.test_ncaafb_postseason scripts.research.test_ncaafb_p7 scripts.research.test_ncaafb_p6` passed 24 tests. No runtime paths changed. Repository-wide tests were not repeated.
