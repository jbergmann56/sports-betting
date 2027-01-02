# How the 1,086 original gaps affected model training

December 29, 2026 · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at aba21e48154a7ea7893bdcf11a3edec801302512 · [Run report and test record](2026-12-29-nhl-pl-v1-timing-results.md)

**Preserve eligibility separately for each market.** Excluding all 1,009 games with any missing field would discard 999 moneyline, 997 puck-line and three totals observations that qualified for the original price training. None of those price records establishes a timestamped Bovada pair. All 1,086 original cells remain missing. No new fills.

## What was in the original training record?

Revisited the [Gambling cleanup and model progress conversations and the archived NHL Model](2026-12-29-nhl-original-training-sources.md). Rebuilt the [original field ledger](2026-12-29-nhl-gap-editions.md), including the independent final-score controls, and the [October 6 six-track registry inventory](2026-12-29-nhl-champion-registry-lineage.md). This is a metadata audit of the two seasons used before the 2023 schema selection. It uses no 2025 holdout performance or prospective outcomes. It does not run v0.1.

| Season | Market | Outcome games | Incomplete market | Complete totals pushes | Price training | From games missing a different market |
|---|---|---:|---:|---:|---:|---:|
| 2020–21 | ML | 952 | 4 | — | 948 | 948 |
| 2020–21 | PL | 952 | 4 | — | 948 | 948 |
| 2020–21 | OU | 952 | 952 | 0 | 0 | 0 |
| 2021–22 | ML | 1,401 | 6 | — | 1,395 | 51 |
| 2021–22 | PL | 1,401 | 8 | — | 1,393 | 49 |
| 2021–22 | OU | 1,401 | 54 | 64 | 1,283 | 3 |

In 2020–21, 942 incomplete totals came from an unspecified-book archive, six from the workbook and four had no source. The archived structural totals target used a fixed 6.5. This allowed those games into the outcome track despite absent market fields. Every eligible two-sided totals price for the two development seasons came from 2021–22 workbook records with unknown capture time. The source labels on the other markets are either unknown-time workbook or unspecified-book closing data. The original price eligibility flag cannot establish what was available before a particular start.

The [24 source and eligibility groups](../reproduction/nhl-2026-12-04/gap_training_support.csv) show 57 later values. They populate every missing field in seven ML, eight PL and one OU game-market combinations. Of those 16, six ML, seven PL and one OU occur in later Day-0 controls. The distinction matters for [Seattle at Vegas](2026-12-29-nhl-gap-editions.md). The original November 9, 2021 record had an Over and no valid Under. The later mixed-source pair never entered the October 6 price cohort. No revised source has been spliced into the earlier chronology.

## Verification

The [audit](../reproduction/nhl-2026-12-04/gap_training_support.py) compares every blank in all eight raw fields against the exact missing-field set. It checks ordered teams, date, physical game ID, year, prior fit cutoff, source, snapshot label, numeric validity, eligibility flags and push treatment. Phase totals aggregated by year must agree with the existing registry chronology for each track. Later values and control membership are counted separately. The authenticated column counts proof in the original training rows only. A separately located historical quote cannot supply a missing timestamp to those rows.

- Original gap ledger SHA-256 a45fa4a9122634d4e2f923b816ee40b80a79f7b5871f0d1eab5c1f319a12c3ac.
- October 6 training base efbe22cf54d97d5c88ae32f216ab5df22988371716290c650eb4f64d9b22289b. Source script daff0ce38266d27d0567b1f452c1cda53743c6739acc18e4bf21470206e28657.
- Registry summary 70c07afade329e3f4f94cda9bbcb2ad62b3ab71fe20d2ffe51a88ebb1f37ab83.
- Training support ledger d8178e3208e4808af952b2aa1306a44ce2d4a56d004986f52fd896093c08caee. Reproduced twice.

These counts describe historical source coverage. Confidence intervals and multiple-testing corrections do not apply to this reconciliation. Next [trace 2022–23 price support through schema selection](2026-12-29-nhl-schema-market-protocol.md).
