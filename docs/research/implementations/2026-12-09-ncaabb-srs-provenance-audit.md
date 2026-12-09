# NCAABB November 10 SRS provenance audit

**Plan A:** A7, with A6/A9 implications. **Evidence class:** descriptive archive audit, not independent feature reconstruction.

## Objective and hypothesis

Test whether the three November 10, 2026 saved pregame boards provide independent evidence of a current-season SRS calculation or distinct rating refreshes across capture times. Hypothesis: `*_srs_pregame` differs from prior SRS or changes between captures when current-season results enter the snapshot.

## Source, population and method

Read-only source: `data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip`, SHA-256 `a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1`. Named members: `NCAABB_20261110_132610Z_UPDATE_CANONICAL_IMPORT.json`, `NCAABB_20261110_142104Z_UPDATE_CANONICAL_IMPORT.json`, and `canonical_batches/NCAABB_20261110_181149Z_UPDATE_CANONICAL_IMPORT.json`. Each contains 56 event rows for November 10; these are repeat capture cohorts, not 168 independent games. Parse each `events.raw_board_json`, join by `espn_game_id`, compare rating values and metadata exactly, and check recorded quote time against scheduled tip. Include all 56 event rows per cohort; exclude outcomes, saved model scores and cash data from the SRS comparison.

| Capture UTC | Event rows | Away/home pregame SRS present | Away/home prior SRS present | Quote before recorded tip | Rating as-of | Max result date |
|---|---:|---:|---:|---:|---|---|
| 13:26:10 | 56 | 56/56 each | 56/56 each | 56/56 | 2026-10-31 | 2026-04-07 |
| 14:21:04 | 56 | 56/56 each | 56/56 each | 56/56 | 2026-10-31 | 2026-04-07 |
| 18:11:49 | 56 | 56/56 each | 56/56 each | 56/56 | 2026-10-31 | 2026-04-07 |

All boards label the rating method `Original ridge graph v1 extended to 2026; weight=5` and snapshot season `2026`. In each cohort, away pregame SRS equals away prior SRS for 56/56 games; home pregame SRS equals home prior SRS for 56/56. Between consecutive captures, all 56 ESPN IDs join; away/home pregame SRS, away/home prior SRS, away/home games-before, rating as-of, and max-result date have 0 differences in each 56-game comparison. The first cohort's away pregame SRS ranges from -20.05493676151552 to 29.616485214677844; home ranges from -11.48758204945996 to 28.744638565826687.

## Interpretation and limitations

The recorded April 7 maximum result date and exact equality to prior SRS support describing these fields as frozen prior-season values for this cohort. This is an inference from archive metadata and equality, not an independent reproduction of the ridge graph or its input results. The `2026` snapshot-season label alone does not establish that 2026-27 results entered a current-season rating. At recorded season week 2, the V4 rule uses prior ratings below week 8; the original week value was inferred, so that transition is not independently certified. A quote preceding tip does not independently verify the rating build time or the bookmaker capture chain. The original rating source rows, full ridge parameters, dated input snapshot and result cutoffs are still needed for A7 certification. The two 28-day slope fields remain absent. November 15 pregame inputs remain unavailable.

No independent V4/V5 model comparison, calibration, forecast error, ROI, EV, Kelly, out-of-sample result, prospective result or actual cash P&L is supported by this audit. The earlier named-cohort replay parity remains separate. No historical row, frozen model, tier, authorization or account data changed.

## Validation and next step

The targeted archived-observation tests passed 3/3 and the SHA-256 matched the pinned fixture. Recover and hash the original ridge input/master and dated 2026-27 results, then reconstruct current-season SRS at explicit pregame cutoffs and compare by event/team. Until then A7 is partial and A9 cannot be generalized.
