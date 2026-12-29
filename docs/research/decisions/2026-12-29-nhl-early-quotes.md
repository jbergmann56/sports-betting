# Historical NHL quote timing and forecast evidence

December 29, 2026 · Started 11:25:58 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 5a3dca1808177755b8eb2d705b95a0dd0b39392a · main a49a4a255f3df1a775e8b55cc466081980d8decd

**Two games had a totals line and both prices matching the archived forecast track within 24 hours of scheduled start, with the required historical results available under the documented screen. Neither has a verifiable forecast issue time.** The Rangers at Pittsburgh match is from the original selection. Colorado at Vegas uses a different retained edition. Both are October 9, 2024. Only the first is in the selected 24-hour comparison. No model or tier change.

## How much market history survives a shorter lead time?

Followed the [committed protocol](2026-12-29-nhl-early-quote-protocol.md), SHA-256 1efd9b41f7c325430ce26e1ad6a46ec7b5e58a962e811a0ba3e2b9a3c055904d. Reopened the [264 earlier records](2026-12-29-nhl-edition-24h-workbook.md) and [eight summer additions](2026-12-29-nhl-slate-composition.md) from the retained responses. All 272 snapshots were before the individual NHL schedule, bookmaker start and reported start minute. The shortest margins were 38, 458 and 518 seconds respectively, Toronto at Calgary on March 2, 2023. Rechecked [305 NHL reports](../reproduction/nhl-2026-12-04/slate_starts_reports.csv) across all 47 dates, including games without quotes. Of 34 captures after the first scheduled start, two games also have earlier editions that preceded it. The reported first minute changed no classification.

| Maximum lead | Selected games | Games clearing input checks | Exact price games, selected / any edition | Dates with every selected game inside limit | Dates with one complete response | Complete dates clearing input checks |
|---|---:|---:|---:|---:|---:|---:|
| 6 hours | 117 | 117 | 1 / 1 | 8 | 9 | 9 |
| 12 hours | 126 | 126 | 1 / 1 | 10 | 12 | 12 |
| 24 hours | 178 | 159 | 1 / 2 | 20 | 22 | 19 |
| 48 hours | 211 | 172 | 3 / 8 | 27 | 27 | 21 |
| 168 hours | 218 | 175 | 4 / 12 | 30 | 30 | 23 |
| Unlimited | 218 | 175 | 4 / 12 | 30 | 30 | 23 |

[Results by season](../reproduction/nhl-2026-12-04/early_quotes_summary.csv) · [Dates and response hashes](../reproduction/nhl-2026-12-04/early_quotes_dates.csv) · [Board cutoffs](../reproduction/nhl-2026-12-04/early_quotes_boards.csv) · [Three start clocks](../reproduction/nhl-2026-12-04/early_quotes_leads.csv)

Each row counts physical games or dates once. Rows are cumulative. Individual lead is measured to each game's scheduled start, retaining the original earlier date cutoff for complete slates. A single-response slate requires all games in one capture and measures lead to the first scheduled game. That difference explains why 22 complete dates fit 24 hours, while only 20 have every selected individual start within 24 hours. The single-response check includes 135 games across 22 dates. Requiring all inputs reduces it to 123 games on 19 dates. No limit was selected for performance.

At 24 hours the individual counts are 19/21, 78/93 and 81/104 respectively in 2022–23, 2023–24 and 2024–25. The input screen retains 12, 71 and 76. At all lead times combined, 219 of 272 observations pass, covering 175 physical games. The two timing tests check both teams' last games and earlier regular-season league games starting at or after capture minus 24 hours when current-season strength applies. Earlier starts outside that league screen are outside this claim. Historical availability of inputs cannot date the forecast or establish continued price availability.

## What do the August additions establish?

The [Gambling cleanup upload](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94) was byte-identical to upload/NHL_DB_Gamble91.xlsx in the audit bundle, SHA-256 4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159. The [source audit](2026-12-29-nhl-original-training-sources.md) distinguishes the workbook from later repairs. Checked the raw XML, formula anchor, values, normalized mapping and forecast package. All four games are in the previously inspected 2024–25 holdout.

| Game | August 3 and 21 totals | Original worksheet | Result |
|---|---|---|---|
| New Jersey at Buffalo | 6.5, −110 / −110 | No mapped row | No price track |
| St. Louis at Seattle | 6, −105 / −115 | 2597, 5.5 at −115 / −105 | Line differs |
| Boston at Florida | 5.5, −117 / −103 | 2598, 5.5 at −125 / +105 | Both prices differ |
| Chicago at Utah | 6, −122 / +102 | 2599, 6 at −122 / +102 | Exact totals price match |

The [three rows](../reproduction/nhl-2026-12-04/early_quotes_cells.csv) have blank R/S and AL/AM cells. Q2597:Q2618 uses a shared formula based on column R. Its cached +1.5 with blank R is not an independent observed line. O/P are ambiguous and match none of the August pairs in either direction. No ML or PL price track was recovered. The Chicago price track is distinct from the fixed 6.5 structural total. [All 24 paired markets and edition changes](../reproduction/nhl-2026-12-04/early_quotes_markets.csv) preserve separate IDs and clocks. No additional distinct exact-price game resulted.

All eight teams were playing their first game of that regular season. Current rolling scoring rates, win percentages and days since last game are blank. Reproduced the [prior rates](../reproduction/nhl-2026-12-04/early_quotes_rates.csv) from 82 games per team and the 32 strength ratings from 1,312 games, using Arizona for Utah. All 15 saved track rows use the 2024 ending season as their fit and calibration cutoff. Checked [19 final-appearance reports for all 32 clubs](../reproduction/nhl-2026-12-04/early_quotes_ends.csv). The [latest reported end minute](https://www.nhl.com/scores/htmlreports/20232024/GS021312.HTM) elapsed by April 19 at 04:59 UTC, before both August captures. These local receipts in Gambling/outputs/NHL_PREVIOUS_YEAR_CLOSURE_20261229 were retrieved in December 2026. They document game completion only. The two earlier October league games were not inputs to prior-season ratings.

## Dependencies and decision

[ID audit](../reproduction/nhl-2026-12-04/early_quotes_identity.csv) verifies 218 games, 222 events, 666 market IDs, 1,332 outcome IDs and 1,480 price IDs across 1,632 sides. Four games have replacement event IDs. Of 41 responses, 37 cover multiple games and seven cross Monday weeks. Connecting shared games, responses and UTC capture dates leaves [24 groups across 27 weeks](../reproduction/nhl-2026-12-04/early_quotes_blocks.csv), six in selection, ten in forward validation, eight in the inspected test. Repeated observations cannot support independent tests. No new outcome comparison, confidence interval, multiple-testing procedure, ranking or sizing was performed.

No newer NHL evidence in the registered model or public market categories after the pinned 479-file screen. The [October v0.1 source](2026-12-22-nhl-original-chat-rule-evidence.md) still lacks a complete release, interval and missing-value rules and original dispatch order. Forecast issuance remains unverified. Leave unchanged replay and dependent discovery blocked. Keep Day-0 as champion, preserve the current releases, pre-bet authority and daily app. [Pregame check](2026-12-29-nhl-prospective-watch.md) preserved all 11 December 29 Day-0/V15 pairs without opening outcomes.

## Did the wider search close any original gaps?

**No additional fields qualified.** The [two index responses](../reproduction/nhl-2026-12-04/prior_coupons_indices.csv) contain 42 and 69 successful records under the Bovada sports event prefix from July 2020 through June 2022. The existing URL filter retained 5 and 13 candidates. This is a bounded archive search. The other 93 records were screened by URL only. Reverified the four previously used responses and recovered 14 more. The [response inventory](../reproduction/nhl-2026-12-04/prior_coupons_sources.csv) records original and replay URLs, capture and retrieval clocks and digests. Retained original bytes locally, including compressed responses. Verified both clubs' schedules for 2,353 games.

Of [33 NHL entries](../reproduction/nhl-2026-12-04/prior_coupons_events.csv), 20 reproduced the existing 120 pregame sides with their original identifiers. One was live, two were futures and one was an aggregate. Nine showed incompatible start times. On February 28, 2022 at 03:02:20, 03:49:11 and 04:37:15 UTC, three boards each showed 18:00 UTC for Toronto at Washington, Vancouver at New Jersey and Boston at Los Angeles. Both clubs' schedules put the games 6.5, 6.5 and 9.5 hours later. All [54 affected sides](../reproduction/nhl-2026-12-04/prior_coupons_excluded_sides.csv) are excluded. Event 9733380 later showed 03:35 UTC, five minutes after Boston's scheduled start. The March 1 capture at 02:41:22 UTC qualified independently. Its shared event ID cannot validate the earlier start times.

Only Seattle at Vegas (2021020191) overlapped the [1,086 missing fields on 1,009 games](../reproduction/nhl-2026-12-04/pre2023_original_field_disposition.csv). The archived Bovada Under 5.5 at −120 remains a separate observation from the publisher's −110 and the empty workbook cell. No substitution or change to the historical master.

## Reproduction and next step

From [the reproduction directory](../reproduction/nhl-2026-12-04/early_quotes.py), run `python early_quotes.py`, `python early_quotes_linkage.py` and `python prior_coupons.py` with assertions enabled and the original Gambling/outputs receipts. Index and new response folders are NHL_PRIOR_SEASONS_INDEX_20261229T1734Z and NHL_PRIOR_SEASONS_BODIES_20261229T1734Z. The 14 published tables reproduced on repeat execution. Tests also verify boundary times, live exclusions, identity ambiguity and the distinct later edition. Next [reconcile market-level eligibility](2026-12-29-nhl-market-coverage-protocol.md) while preserving every excluded observation. Continue separate pregame monitoring.

From repository root, `python -m unittest discover -s tests -p "*pre2023*.py" -q` passed four tests and `python -m unittest discover -s tests -p "test_nhl_run_pins.py" -q` passed eleven.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 529 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 11:44 a.m. Central.
