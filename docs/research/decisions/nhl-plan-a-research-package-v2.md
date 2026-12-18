# NHL Plan A research package v2

This index covers research evidence through commit 840e8db. The original package remains archived. The decision is to retain the registered NHL probability authorities. The next market-validation milestone is an unchanged replay of the original frozen v0.1 segment definitions against verified pregame Bovada quotes.

| Research question | Verified result | Limit or next evidence |
|---|---|---|
| Can the later outcome models be reproduced? | Full-precision GradientResidual replay matched 12,594/12,594 archived ML, PL and OU outcome probabilities. | These forecasts belong to the later archive. |
| Can the three historical seasons be matched to future quotes? | All 4,198 unique games match the archived schedule by ID, teams and UTC start. All 1,010 complete market pairs across 360 games match their original workbook cells. | Every workbook pair has unknown capture time. The 2023–24 ledger has zero complete pairs. |
| Does prior-season totals bias support a calibration change? | All four paired Brier intervals include zero after resampling both training and evaluation weeks. | Prospective testing remains open. |
| How did Day-0 compare with PuckCast? | Brier 0.200216 versus 0.215610 on 28 matched games across December 3–5, 2026. | One calendar week. Exact Day-0 pregame completion is unverified. MomentumNHL comparison remains open. |
| Is Grand Salami or Adjusted Kelly ready for a release decision? | Separate studies document scoring dependence, the V13 sizing objective and historical binary Full Kelly. | Aggregate market validation, approved joint solver identity, calibrated uncertainty and portfolio validation remain open. |

## Evidence

- [Replay, calibration, schedule and workbook verification](2026-12-13-nhl-gradient-fullprecision-parity.md)
- [Game recovery index](../reproduction/nhl-2026-12-04/historical_market_recovery_index.csv) and [original worksheet row map](../reproduction/nhl-2026-12-04/historical_market_workbook_row_map.csv)
- [SQLite snapshot coverage and registry identity](2026-12-14-nhl-private-sqlite-source-exclusion.md)
- [Corrected external baseline comparison](nhl-dec05-puckcast-paired-ml.md)
- [Grand Salami dependence](2026-12-07-nhl-grand-salami-slate-dependence.md) and [Adjusted Kelly recovery](2026-12-06-nhl-adjusted-kelly-method-recovery.md)
- [Original chronology and segment validation design](2026-11-28-nhl-history-and-segment-readiness.md)

## Conditions for historical segment validation

Verify the original v0.1 rule payload and its freeze identity. For each eligible market side, preserve the full bookmaker response, source URL, individual retrieval time, bookmaker event ID, side quote ID and pregame cutoff. Reconcile overlapping 2022–23 quotes against the workbook. Score the frozen registry first on 2023–24. Lock the Champion-independent candidate family and calibration before using 2024–25 prices. Record previous exposure to outcomes. Group comparisons by physical game and calendar block, control multiplicity across the candidate family, and assign A/B+/B/Lean/Pass research tiers only where the evidence permits. Historical profitability and cash attribution have separate evidence requirements.

### Public archive lookup

Wayback CDX returned HTTP 200 and an empty JSON list for the URL prefix www.bovada.lv/services/sports/event/v2/events/A/description/hockey/nhl with from=2022, to=2025, filter=statuscode:200, output=json and limit=5. This excludes hits returned by that particular endpoint-prefix query only. The analogous Common Crawl CC-MAIN-2024-10 index request returned HTTP 502, leaving its coverage unresolved. The [Owls Insight catalog](https://owlsinsight.com/historical-data/datasets) lists its raw Bovada series beginning in October 2026. These checks recovered zero eligible historical market sides.

### Historical Bovada coupon responses recovered

The alternate path services/sports/event/coupon/events/A/description/hockey/nhl* yielded 28 CDX records from October 2022 through June 2025. The [capture manifest](../reproduction/nhl-2026-12-04/wayback_coupon_capture_manifest.json) records original URLs, individual archive UTC times and content digests. Seventeen records have locally preserved payloads verified against their CDX SHA-1 digests, with SHA-256 recorded for the preserved bytes. Retrieve archived originals via https://web.archive.org/web/{capture_utc}id_/{original_url}. Decode gzip after verifying the byte digest. Eleven records still require successful retrieval and verification.

The [candidate market sides](../reproduction/nhl-2026-12-04/wayback_coupon_candidate_sides.csv) contain 156 open outcomes over 26 bookmaker event IDs, 52 each for moneyline, puck line and total. Filters require a non-live event with a later bookmaker start, exclude the Away Goals aggregate, and select open Game Lines main-period markets and open outcomes with price IDs. These are partial historical captures. Validate against league game IDs and scheduled starts, resolve pair completeness and signed lines, and verify capture-specific replay identity before accepting rows for a historical validation cohort. No outcomes entered this recovery pass. Original v0.1 remains outstanding.

[League event reconciliation](../reproduction/nhl-2026-12-04/wayback_coupon_league_game_matches.csv) found one unique scheduled game per bookmaker event using ordered team abbreviations and a one-hour tolerance around the bookmaker start. Of 26 matches, 25 belong to 2023–24 and one to 2024–25. Archive captures preceded league starts by 1,674 to 88,074 seconds. Book starts minus league starts were +8 minutes for 23 games, +10 minutes for one, zero for one and -22 minutes for one. Each event had two distinct outcome and price IDs per market, A/H sides on ML and PL, opposing 1.5-goal handicaps on PL, and O/U sides with equal positive total lines. These checks cover 78 pairs. The recovered sample remains partial and original registry identity is unresolved.

A retry of the eleven unresolved records recovered ten full bodies with matching CDX digests and exact timestamped replay URLs. The January 16, 2025 record returned HTTP 503. The cumulative retrieval count is now 27 of 28. The [retry manifest](../reproduction/nhl-2026-12-04/wayback_coupon_retry_manifest.json) retains each request time, URL, status and verification result. Applying the same bookmaker-side filters yields [570 additional candidate side observations](../reproduction/nhl-2026-12-04/wayback_coupon_retry_sides.csv), 190 in each market across 93 distinct bookmaker event IDs within this batch. Different captures can include the same game. League ID, direction, pair completeness and pregame league timing still require verification for this batch.

The [combined match audit](../reproduction/nhl-2026-12-04/wayback_coupon_combined_match_audit.csv) retains each capture URL, capture time and bookmaker event ID as a separate observation. Of 121 event observations, 120 uniquely match the ordered teams within one hour of league start and precede that start. The 120 observations cover 117 distinct physical games (72 in 2023–24 and 45 in 2024–25). All 121 observations have both sides of each of the three markets, distinct side and price IDs, opposite 1.5 handicaps and equal positive totals. Exclude the six sides for Chicago at Buffalo, bookmaker ID 12834526, captured January 16, 2024, pending schedule reconciliation. This leaves 720 matched pregame side observations. Capture selection and duplicate-game handling must be frozen before performance evaluation.

### Frozen selection for the recovered archive sample

[Pregame boards v1](../reproduction/nhl-2026-12-04/wayback_pregame_boards_v1.csv) freezes a research sampling rule on the matched observations at commit 25a0532, before evaluating performance on these prices. For each league game choose the latest observed matched pregame capture, breaking a timestamp tie by ascending original URL then bookmaker event ID. Use all six sides from that one response. This is an archive sampling convention. Any original v0.1 timing contract recovered later takes precedence for its replay.

Three games had repeated captures. The resulting 117 boards contain 351 two-sided markets (702 sides), each with a common response hash per game. Capture lead ranges from 664 to 98,915 seconds before scheduled league start. The latest archived observation may be hours before puck drop. SHA-256 of the LF CSV is d57fdd006430a74282a62d6a385b8aa437b1dfb0273950ca4e504345c6fe4e74. Future recovered captures belong in a separately versioned cohort.

### Feature availability at the archived quote time

For all 117 frozen boards, sort the full schedule by UTC start within team and season, then compare the immediately preceding game's scheduled start with the capture UTC. The [234 team observations](../reproduction/nhl-2026-12-04/wayback_v1_previous_game_timing.csv) expose one definite conflict for a feature using the preceding final. The quote for Montreal in game 2023020693 preceded the scheduled start of its previous game 2023020690 by 1,715 seconds. A forecast using that previous final requires an earlier feature snapshot or exclusion for this comparison. The underlying quote remains usable for other eligible analyses. On three additional games, four team observations were captured just 2,011 to 5,611 seconds after the previous scheduled start. For all 233 positive intervals, actual final availability still requires timestamped evidence. Four hours was used only to highlight close cases. It confers no eligibility. This audit inspected no game outcomes.
