# Day-0 score recovery and season-forward totals comparison

December 29, 2026 from 5:35:22 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 211f3288767af192b782809fd2f5eaf5b2084cb7. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Pregame watch](2026-12-29-nhl-prospective-watch.md).

**Keep the frozen champion.** Both November 11 files were reproduced exactly, including the 72-row score CSV missing from the source index. All six November 7–11 score exports match. The replay shows why the Day-0 integer push rule deserves further testing. In the historical comparison the preferred model changed by season, scoring target and week omitted. All seven Holm-adjusted p-values were 1.00.

## What changed in the November record

Reopened the [Gambling sources](2026-12-29-nhl-original-training-sources.md) including Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the archived NHL Model. Preserve the [V13 observed controls](2026-12-29-nhl-day0-price-lineage.md) from the original development path. Later moneyline repairs may change puck-line group assignments. Use the original Day-0 V1 releases for ML, PL and OU with the frozen Rev1 pair normalization. This router is distinct from the missing v0.1 segment dispatch.

1. **November 6.** Matched the archive's complete board to SQLite and its three score-source rows to all six stored entries. [Verified 78 main-market sides](../reproduction/nhl-2026-12-04/november_day0_nov6.csv) on 13 games after excluding the Grand Salami. The original feed is present. The extractor used file modification time for the 21:57:04.862622 UTC timestamp. Event page URLs are available but the exact feed request and direct receipt time are unverified. The build script literally carries the three morning V15 numbers, odds and rounded Day-0 EVs from the [earlier chat comparison](2026-12-29-nhl-november-linkage.md). No morning feature snapshot or original V15 scoring call in that path. Do not infer Day-0 probabilities from the rounded values or enter those records into the prospective test.
2. **November 7–11.** Replayed the [tracked scorer](../../../legacy_models/nhl_day0/day0_production.py) and 20,470 control sides from January 13, 2021 through April 17, 2025. Reproduced the 22 fitted groups and archived formatting. [All six score hashes](../reproduction/nhl-2026-12-04/november_day0_exports.csv) match 552 rows across 46 boards on 34 games. Five board files regenerated exactly. For the retry use the actual board with its two extra live rows, excluded before scoring. The retry scorer and score file match byte for byte. Unchanged Python 3.12.13 scoring and a Python 3.11.9 accurate-sum cross-check agree. The initial sequential 3.11 sum missed all six file digests because 90 of 276 Day-0 probabilities differed by at most 2.23e-16. No parameter changes.
3. **November 11.** Matched six events, 36 quotes and all 72 scores to the Gambling canonical fixture. Reconstruct the board from the typed SQLite fields, use original ordering and explicit signs, and compare the regenerated CSV to the recorded SHA-256. The 51,225-byte score file matches its own independent recorded hash. Parsing through pandas 2.2.0 reproduces all original typed source rows including precision changes. The two files are stored as RECONSTRUCTED copies under Gambling/outputs/NHL_NOV11_RECONSTRUCTED_20261229. The original index remains unchanged. These matches establish content, without independently dating model issuance.
4. **Model identities.** Of the 552 regular records, 276 are Day-0, 92 labeled ML V3 equal the proportional no-vig market on every side and 184 PL V1 or V15 entries are explicitly unscored. The ML label supplies no independent challenger comparison. [Mean absolute differences from no-vig](../reproduction/nhl-2026-12-04/november_day0_differences.csv) conditional on a decision were 1.65 percentage points ML, 0.40 PL and 1.23 OU. Average sides and captures within each game first. These differences measure forecast movement only.

## What the push rate measures

Reconciled both total sides against original V13 prices, grouping, dates, ordered teams, results and pushes on 1,635 physical training games. [Exact line support](../reproduction/nhl-2026-12-04/november_day0_pushes.csv) explains the difference from the [earlier historical generator](2026-12-29-nhl-day0-forward-results.md). The November scorer correctly suppresses half-goal pushes. On integer lines it still divides pushes by the entire band's count.

| Line | Pushes on that exact line in training | Day-0 denominator | Frozen probability | November games |
|---|---:|---:|---:|---:|
| 5 | 1/4 | 507 | 0.20% | 0 |
| 6 | 71/651 | 651 | 10.91% | 13 |
| 7 | 10/27 | 477 | 2.10% | 2 |

At seven, 450 half-goal observations contribute to the denominator and can never push. All 27 seven-goal observations come from workbook rows on 25 dates in 2022. Their 37.04% sample rate is too concentrated to use as a replacement. Original book and capture times on these rows are unverified. No correction applied.

## Season-forward test

Fixed the [protocol](2026-12-29-nhl-integer-totals-protocol.md) after the audit, before the new paired comparison. NHL-DAY0-OU-PRIOR-SEASONS-v1 uses only prior seasons' observed training rows, the original K=200 rule, two-sided normalization and integer push rule. [Training files and cutoffs](../reproduction/nhl-2026-12-04/integer_totals_fits.csv) contain 1,262, 1,563 and 1,576 unique games for season ends 2023, 2024 and 2025 respectively. No training overlap with the evaluated season. The full 2025 fit is excluded from this comparison.

Replayed the [count models and screen](2026-12-29-nhl-count-tie-market-results.md) including all 218 selected boards, 1,308 sides, original responses, league and team cutoffs and prior-season fits. Keep the 43 timing exclusions and all 175 eligible games. EXP is the expanding structural count refit. TIE_EXP preserves its mean and adjusts for a goal after tied regulation scores. They are historical research variants. No native V15 monitoring outcomes used. Earlier seasons and the previously inspected 2025 holdout remain retrospective. The 12 season-end 2023 games are descriptive. The primary sample has 73 games in 2023–24 and 90 in 2024–25 on 30 dates.

| Primary period | Over log loss, 156 decisions | Over Brier | Over bias, points | Three outcomes, 163 games | Push log loss, 73 integer lines |
|---|---:|---:|---:|---:|---:|
| No-vig market | 0.69526 | 0.25105 | +0.76 | unavailable | unavailable |
| Day-0 refit | 0.69357 | 0.25021 | +2.40 | 0.81284 | 0.33283 |
| EXP | 0.69602 | 0.25138 | +0.78 | 0.81545 | 0.33342 |
| TIE_EXP | 0.69473 | 0.25077 | +0.99 | 0.80585 | 0.31473 |

- Day-0 minus market conditional log loss was −0.00170, 95% interval −0.00909 to +0.00569. Day-0 trailed in 2023–24 by 0.00738, then led in 2024–25 by 0.00890. Pooled calibration slope 0.726. In the 40 decisions priced at 52% Over or higher, Day-0 averaged 2.13 points above market and realized Overs were 10.24 points below. Exploratory only.
- At six, Day-0 expected 7.22 pushes on 68 games against six observed. At seven, Day-0 expected 0.11 on five games against one observed. TIE_EXP expected 0.96 at seven. These five games span only three calendar weeks. On all integers Day-0 minus TIE_EXP push log loss was +0.01810, interval −0.04779 to +0.08398. Two-way prices alone do not identify push probability.
- Weight each physical game once. Monday-week clusters keep dates intact. There were 19 blocks overall and 16 for integer lines. Use G/(G−1) variance adjustment, two-sided t intervals and Holm across seven tests. All seven differences could reverse when removing one week. No validated performance gain or basis for promotion.

[Game probabilities](../reproduction/nhl-2026-12-04/integer_totals_predictions.csv) · [Calibration and seasons](../reproduction/nhl-2026-12-04/integer_totals_metrics.csv) · [Market bands](../reproduction/nhl-2026-12-04/integer_totals_bins.csv) · [Push counts](../reproduction/nhl-2026-12-04/integer_totals_pushes.csv) · [Paired tests](../reproduction/nhl-2026-12-04/integer_totals_tests.csv)

## Reproduction and next decision

From docs/research/reproduction/nhl-2026-12-04 run `python3.12 november_day0.py` for the tracked release check, `python november_day0.py accurate` for the summation check, `python november_day0_sources.py DATA OUTPUTS DOWNLOADS` and `python integer_totals.py OUTPUTS DOWNLOADS`. DATA is the project data folder, OUTPUTS is Gambling/outputs, DOWNLOADS holds the private ZIP and V13 input files. The first search for the November 11 database archive used the wrong directory. Located it under data/archives. Its manifest does not provide the missing original CSV. The scoring and comparison outputs reproduced twice. Six focused tests passed via `python -m unittest test_integer_totals -v`, including independent fold, probability and cluster calculations.

| Artifact | SHA-256 |
|---|---|
| November 6 ZIP | 09a2c9837121da564771beea093705cbe406bf790ebf6cea07708f44699813ef |
| November 6 response | 3925038e883fd64880b18d025ea85a8c0584adf3999f87590fc1e8f9a311a6b8 |
| November 11 Gambling fixture | 6e649ab2c3cf1affd3d771cfccfc9be1ce3133a644c4154b9a3b6a14f4d21940 |
| November 11 board | a34acf3df2faf659500940ac46819143b5526effd5f67ade64113e5e1af6f10f |
| November 11 scores | 8f089e621158460a37e78e80a9e23c0b3942de0530cc89eacb1d9b9e767fce84 |
| Frozen scorer, LF | ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579 |
| Full controls | 4b6119a04f2b4129b4fda4e3511d5c5b3dc9b083ed5368cf2d52c42a28be8b15 |
| Protocol, LF | 159847d530eefff28dd521e9ba42d9f8e02b37ec9123f4c53a474e3ac54a24bb |
| Paired predictions, LF | b338a4ed46af240218b232349fd7cdfa5295d8acb6542abc520804baa2c25565 |
| Paired tests, LF | 26958a001e558895da8c5932b908403860be53ba1be59f9636080842868989bc |

Next verify the same release and timing boundaries for the later November snapshots. Seek additional independent integer-line observations before testing an alternative push rule. Keep Day-0, all original authorizations, the sealed watch and daily application untouched. Missing original v0.1 dispatch and forecast receipts still block replay and dependent discovery. No tiers, EV research, sizing or cash conclusions from this comparison.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 280 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. The registry suite passed 10 tests via `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q`. The first Python 3.11 digest discrepancies were resolved with native 3.12 scoring, as described above. No test failures. Verification completed at 5:48 a.m. Central.
