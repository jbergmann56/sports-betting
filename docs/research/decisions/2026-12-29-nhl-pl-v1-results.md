# The PL V1 Anchor matches the original structural forecasts

December 29, 2026 from 3:02:18 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 1ac49c8cea2b3b516bf7dbc4b020f7d1f57cb374. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**All 1,398 stored Anchor probabilities agree exactly with the earlier walk-forward export.** The original October 7 release models a home win by two or more goals. Among 104 games with a retained 2024–25 Bovada response, 65 selected home lines were −1.5 and 54 passed the input timing screen. No forecast has a verified issue timestamp. This reproduces the historical model record. Predictive superiority and live availability remain unproven.

## What was frozen?

Followed the [protocol](2026-12-29-nhl-pl-v1-protocol.md), SHA-256 d4aff2f2c1ddbbb60de5a65e8bda35071a0bdf8c3a6cf1ec2b9714cb7e508575. Revisited the [Gambling cleanup and training conversations and archived NHL Model](2026-12-29-nhl-original-training-sources.md). The original NHL_PL_MODEL_AUTHORITY_V1_PACKAGE.zip, its V9 nested copy and the extracted V9 package member match SHA-256 004723f17b196fa125aee6b2357b61f69aee453882e8a626800ff4e1afb12366. The V1 scores match 4c26563dbaa1c8a802913c16c18e523218ef3c0045766c024d216d627da36748. The settings export agrees with the specification after newline normalization. The release consists of the scores, specification and two documents. It contains no standalone fitted scorer. Neither the archive time nor the effective date proves issuance.

The V1 specification and V9 record name Anchor as historical champion. SegmentChampion was the legacy challenger, OffsetLinear and GradientResidual diagnostic challengers and RateBenchmark a reference. This file is distinct from the [V2/V3 comparison](2026-12-29-nhl-pl-selection-results.md), Week 8 challenger and later Day-0 release. SQLite still assigns scoring to Day-0 and challenger status to PL V1. No change to probability or wagering authorization.

## Chronology and arithmetic

Verified the original segment package and the current-authority archive carry identical structural prediction bytes, SHA-256 d79c2470637b94667948698c4dabd824ee230636d16ea4121b34d651aadcf902. Checked the 4,198 PL outcome keys. Every V1 row agrees on official ID, date and ordered teams with the 2024–25 schedule. Verified every club's previous appearance or opening-game blank on all 2,796 team rows. No outcomes were graded.

- Repeated the [annual training audit](2026-12-29-nhl-base-training-results.md). The 2025 fold used 6,353 earlier games through June 24, 2024 including 467 playoff games. Calibration used 5,153 earlier walk-forward rows. The prediction year began October 4, 2024. The 2023 schema-selection season and 2024 forward gate precede the already inspected 2025 test.
- Of the 1,398 forecasts, 314 used previous-season strength in weeks 1–7. The later 998 regular-season and 86 playoff rows used current pregame strength. The file contains 59 recorded week labels, 1,253 elapsed week labels and 86 official playoff labels. A recorded week alone says nothing about market availability.
- The signed margin model shifts the raw estimate by −0.041830906 goals. The residual standard deviation is 2.539519451. The historical routine integrates normal mass in one-goal bins from −30 to +30 excluding zero. It then rescales positive and negative masses to the calibrated home and away win probabilities. The stored Anchor must equal the calibrated home-win probability times the share of positive margin mass at two or more.
- My first arithmetic check omitted the rescaling. All rows failed. After applying the archived rule, the maximum absolute error was 8.985 × 10⁻¹¹. Using the uncalibrated home-win probability instead fails all rows at 10⁻⁹ tolerance, with maximum difference 0.626 percentage points. Omitting rescaling entirely gives a maximum difference of 7.266 points. These are diagnostic checks, with no replacement forecasts.

[Field comparison](../reproduction/nhl-2026-12-04/pl_v1_fields.csv) and [game checks](../reproduction/nhl-2026-12-04/pl_v1_checks.csv). Anchor and RateBenchmark match exactly. Five of the other 4,194 probability fields differed across four games, two each in SegmentChampion and GradientResidual and one in OffsetLinear. The largest gap was 5 × 10⁻¹¹, within export rounding. The three numeric feature differences also remained within that bound. The lookup cells, fallback levels, evidence counts, phases and week sources match. This checks stored outputs and the Anchor calculation. It does not independently refit every challenger.

## Where did the market match?

[Reverified 272 observations](../reproduction/nhl-2026-12-04/pl_v1_captures.csv) on 218 games from 41 original responses. Checked both sides and identifiers, capture before the book and official start, the original selection cutoff, and the [existing team and league input screen](2026-12-29-nhl-early-quotes.md). The league check covers earlier regular-season starts from 24 hours before capture when current-season strength applies. It cannot establish that the workbook was available then.

| Cumulative filter | Selected games | Any edition, games | Any edition, captures | Weeks, any edition |
|---|---:|---:|---:|---:|
| Historical archive | 218 | 218 | 272 | 27 |
| In V1 file | 104 | 104 | 154 | 9 |
| Home −1.5 | 65 | 67 | 98 | 8 |
| Inputs clear | 54 | 56 | 81 | 8 |
| Inputs clear and within 24 hours | 46 | 47 | 51 | 6 |
| Verified pre-quote issuance | 0 | 0 | 0 | 0 |

[Coverage](../reproduction/nhl-2026-12-04/pl_v1_coverage.csv) extends the [earlier 92-game overlap](2026-12-20-nhl-historical-pl-ou-contract-overlap.md) by 12 games. The selected lines now include 39 home +1.5 games, which require a different outcome. Of the remaining 65, 11 lack verified input timing. Ten of the 12 selected responses that pass both checks contain multiple games, up to ten in a response. One Monday week contains 13 of the 54 games. The sample cannot be treated as 54 independent dates.

For Colorado at Vegas and Dallas at Nashville, October 9, 2024 at 13:40:22 UTC showed home −1.5. The selected 18:11:16 UTC capture showed +1.5 for both. Only Colorado at Vegas had the earlier qualifying line inside 24 hours. Preserve each edition and the original selection. No price, issue time or forecast transfers across editions.

## Decision and verification

No grading, inference, tiers, financial results, Kelly changes or application edits. No new registry from Drive, the 2,043-object SQLite check or five local delta files. Three local router mentions came from our preceding audit inventories. SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. Keep v0.1 and dependent discovery blocked until the October 7 composite definitions, endpoints, missing-value rules, priority and independent forecast timing evidence are verified. Keep [16 prospective pairs](2026-12-29-nhl-prospective-watch.md) sealed. Next [compare the two historical V1 challengers](2026-12-29-nhl-pl-v1-validation-protocol.md) on fixed cohorts.

[Audit](../reproduction/nhl-2026-12-04/pl_v1_trace.py) and [fixtures](../reproduction/nhl-2026-12-04/test_pl_v1_trace.py). From the reproduction directory with the pinned private files in Gambling/outputs, Downloads and the original data tree, run

```powershell
python base_training.py "$HOME/Downloads/NHL_MODEL_CURRENT_AUTHORITATIVE.zip" "C:/Github/Sports-Betting/data/nhl_inline/v11/NHL_BETSHEET_AUTHORITY_V11.zip" --save
python early_quotes.py
python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite
python market_coverage.py
python -m unittest test_base_training test_champion_binary_audit test_early_quotes -q
python -m unittest test_pl_v1_trace test_pl_selection_bounds test_market_coverage -q
python pl_v1_trace.py --save
```

Both focused suites passed, 25 and 26 tests respectively. Two executions reproduced all four output hashes, including checks b89ffc23f4a4c85c190dd7473e3bf6c8bb43c232d4ca573aa7b6bc5edc180f8f and coverage 626d9b60129337f487b5caba5a975a681b8dbc1c2f3a0f6883d4233bca4cb055. Four pre-2023 and 11 run-pin checks passed.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 734 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 3:11 p.m. Central.
