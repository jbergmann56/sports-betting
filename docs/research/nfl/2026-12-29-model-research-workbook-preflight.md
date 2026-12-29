# NFL Plan B | recovered model-research workbook preflight | December 28–29, 2026 11 PM follow-up

This is a research-only checkpoint for B01 and B13. It inspects a recovered workbook from the original Gambling/NFL Model evidence and does not change a frozen production model, tier, probability, sizing rule or registry.

## Objective and hypothesis

Objective: determine whether the recovered model-research workbook contains an admissible original 2024 selection/line ledger or authenticated Champion-versus-Nested-slope forecast pairs.

Hypothesis: the workbook may preserve training, validation and quote provenance that can narrow the B01/B13 gap, but it will only support a paired comparison if the same game, market, side, line, price and pregame cutoff have both model outputs with an authenticated timestamp.

## Sources accessed

- Recovered workbook **NFL_MODEL_RESEARCH_AND_ALL_BETS_20261122.xlsx**, originating from the original NFL Model research artifacts.
- The earlier Plan B restart, overlap and SRS chronology reports on this branch.
- Original Gambling evidence associated with the NFL Model and NFL Data Clean conversations remains the governing source set. Exact full chat transcripts and exact titles are still unavailable through the current files surface. File origins and recovered excerpts are available and are distinguished from verified transcripts.

Private Library identifiers and links are omitted from this public Git record.

## Exact recovered coverage and gates

The workbook's Inputs and Quotes tabs state:

- Week 8+ only, 974 outer-test games covering 2018–2025.
- Saved November 22 morning CT research replay.
- Exact quote receipt time unavailable.
- Research replay only. No production promotion.
- The quote source is a saved November 22 morning Bovada board, with no verified point-in-time historical quote series.
- The frozen Champion is NFL-v1.1-REV2-CAL-2026-10-24. The original slope policy is NFL-W8-FULL-SLOPE-2026-10-26.
- Current research gate table evaluates 72 contracts. NFL_CALIBRATION_V2 has 6 joint-anchor conflict contracts; MARKET_ADJUSTED_V1 and SLOPE_INCREMENT_V2 have zero such conflicts. All candidate rows have zero prospective games and production authorization false.
- Required prospective gate remains timestamped forecasts and quotes before kickoff, at least 400 unique prospective games over at least two seasons, same-contract paired loss confidence interval upper bound below zero, positive-policy ROI confidence interval lower bound above zero, calibration and exposure validation.

The fit provenance tab reports 1,273 games in the frozen research fits, fit through 2024 with 2025 selected as the validation season. The recorded selected prior-season losses are:

| Fit family | Loss | Validation season | Fit end |
|---|---:|---:|---:|
| Calibration | 0.7191009411 | 2025 | 2024 |
| Market-adjusted | 0.6757929221 | 2025 | 2024 |
| Market-only | 0.6753544604 | 2025 | 2024 |
| Slope | 0.6756798043 | 2025 | 2024 |

These are recovered workbook fit diagnostics, not a new independent replay and not actual cash performance.

## Admissibility result

The workbook contains model fits, a 974-game outer-test description and current 72-contract scoring, but it does not provide authenticated point-in-time quote receipt timestamps. The Quotes tab is dominated by current November 22 contracts and explicitly marks many rows as unscored or line-changed. I found no newly admissible original 2024 Champion-versus-Nested-slope pair with the complete matched key required by B01: game, market, side, line, price and pregame cutoff.

Therefore:

- B01 Champion replay versus Nested slope: unchanged, no authenticated paired sample added.
- B13 walk-forward / disjoint prospective validation: unchanged, zero verified post-freeze prospective outcomes.
- B06/B07/B09 attribution: unchanged, authenticated 974-game vectors and settlement cells remain missing.
- Historical fit provenance improved, but it cannot substitute for an original run or prospective validation.

## Tests and decision impact

The workbook was inspected by tab and field, with explicit checks for coverage, quote timing, model identity, fit/validation boundaries and promotion gates. No outcomes were fitted or used to create a new forecast pair. The result supports preserving the existing frozen Champion and slope research artifacts while keeping all promotion and staking gates blocked.

Next task at the midnight slot: perform a disjoint source check for any separate corrected 2025 SRS, revision or audit file that contains authenticated pregame clocks or same-contract paired probabilities. If none is present, carry this exact blocker forward and advance only a non-duplicative Plan B item.

## Current Plan B status

B01 Champion vs Nested slope — open; no admissible paired sample.
B02 matched-contract calibration — open; no original probability pairs.
B03 policy overlap — completed historical October check; no authenticated common clocks.
B04 exclusions and line sensitivity — completed manual 2024 reconstruction and exclusions.
B05 seasonal calibration — pending admissible pairs.
B06 attribution vectors — blocked by authenticated 974-game vectors.
B07 settlement cells — blocked by authenticated settlement cells.
B08 SRS chronology — supported by recovered audit and direct Week 1–7 consistency check.
B09 feature attribution — blocked by authenticated vectors.
B10 frozen-rule provenance — recovered; exact transcript access gap remains.
B11 feature availability — current file inventory and chronology checked; source times remain unverified.
B12 quote/probability cutoff — blocked by missing receipt timestamps.
B13 walk-forward / prospective validation — zero verified post-freeze outcomes.
B14 production decision — blocked; no production change authorized.

Checkpoint date: December 28, 2026 11 PM follow-up (Central). Next action: midnight scheduled slot.


## Additional source check: original 2025 CSV chronology

A separate Library read of **NFL_2025_FULL_SEASON_SRS_COMPLETE.csv** from the original NFL Model source set provided a direct chronology check:

- The file contains 275 parsed lines and a full 2025 game-level header.
- Week 1 and Week 7 rows label SRS as **2024 prior-season SRS** for the pregame model fields.
- Week 8 rows label SRS as **2025 pregame SRS; games through previous week only**.
- The file exposes primitive scores, away line, SRS fields and derived Spread fields together. Its source memo explicitly says the file's derived Spread grading fields must not be used because the corrected-orientation repair is separate.

This direct CSV read is consistent with the recovered rules and the cleanup workbook's Week 1–7 stability check. It is a source-level chronology observation, not a new private-CSV regrade. The uncorrected file's derived Spread fields remain excluded from performance evidence, and no paired Champion-versus-slope forecast or authenticated quote clock was recovered.


## 11 PM manual source-ledger search

I searched Library for the exact 2024 selection/line-ledger and spread-audit names referenced by the recovered NFL Model excerpts, and searched the repository for the 23–16–1 and price-clean artifact names. The searches returned the contemporaneous pasted memo and the uncorrected 2025 CSV, but no separate exact 2024 ledger file. The memo's artifact references therefore remain recovered excerpts/file-origin evidence, not verified full-file contents.

This is the precise remaining gap for B01/B12: no source rows with an authenticated pregame quote clock and original Champion-versus-slope probabilities were admitted. The midnight scheduled slot will continue from this checkpoint without repeating the completed overlap or SRS checks.


## Quantified chronology check

Parsing the 272 game rows in the original 2025 CSV, using only the stored `SRS Source` label:

| Source label | Rows |
|---|---:|
| 2024 prior-season SRS | 108 |
| 2025 pregame SRS; games through previous week only | 164 |
| Total | 272 |

Every Week 1–7 row uses the prior-season label: 108 rows total. Every Week 8–18 row uses the current-season-through-previous-week label: 164 rows total. This supports the chronology rule at the source-label level. It does not validate the underlying SRS computation, quote timing, or the excluded derived Spread fields.


## Primitive SRS handoff consistency

Using the CSV's primitive `Away Prior SRS`, `Home Prior SRS`, `Away Model SRS` and `Home Model SRS` columns:

| Scope | Rows | Away model equals prior | Home model equals prior | Missing primitive SRS values |
|---|---:|---:|---:|---:|
| Weeks 1–7 | 108 | 108/108 | 108/108 | 0 |
| Weeks 8–18 | 164 | 0/164 | 0/164 | 0 |

The source file therefore shows a clean prior-season handoff through Week 7 and a changed current-season model rating from Week 8 onward. This is a direct internal consistency check of the stored fields. It does not establish that the changed ratings were computed without future information, and it does not admit the file's derived Spread grading fields.


## Recovered master CSV inventory for 2024

A complete chunked read of the original NFL Model master CSV was possible for its 2,808 data rows. The 2024 slice contains:

| Field | Count |
|---|---:|
| Quote/game observations | 470 |
| Unique game keys | 235 |
| Repeated game keys | 233 |
| Repeated observations beyond first | 235 |
| Rows with populated Date | 144 |
| Rows with populated Time | 144 |
| Rows with nonblank Away Line | 470 |
| Rows marked recorded `My Bet=1` and `Bet Type=SPREAD` | 203 |

All 2024 rows identify the record source as the original dataset. The file contains repeated observations and incomplete timestamp coverage, so it is useful for provenance and line-population inventory but does not establish an authenticated original selection ledger or quote cutoff. Its recorded rows were not admitted as a new performance sample and were not used to replace the corrected-orientation audit.


## 2024 week-level cutoff coverage

The recovered 2024 slice covers Weeks 1–16. Its timestamp and outcome coverage is uneven:

- Weeks 1–11: 328 observations, 164 unique games, zero populated Date/Time fields.
- Weeks 12–14: 83 observations, 41 unique games, all 83 rows have Date/Time and recorded scores.
- Weeks 15–16: 59 observations, 31 unique games, all 59 rows have Date/Time but zero recorded scores.

This week-level pattern further separates source inventory from admissible validation. It leaves no cutoff-complete, outcome-complete 2024 ledger for an authenticated Champion-versus-slope comparison.


## Original-versus-rebuilt field provenance

The 2024 master rows carry explicit provenance labels:

- 470/470 rows: Record Source = Original dataset.
- 470/470 rows: SRS Source = Original SRS field.
- 436 rows: 2 observations for game.
- 3 rows: 3 observations for game.
- 26 rows: score-derived fields rebuilt; 2 observations for game.
- 3 rows: score-derived fields rebuilt; 3 observations for game.
- 2 rows: no repair flag.

Thus the source distinguishes original SRS fields from score-derived repairs, but it still lacks complete quote timing and outcome coverage for an authenticated paired comparison.
