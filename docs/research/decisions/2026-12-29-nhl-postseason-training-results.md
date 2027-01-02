# Playoff training helped sides slightly and hurt totals in the historical comparison

December 29, 2026 from 1:52:43 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base c3be3084ee83203ea9869acea2a331f23acc06f2. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Fixed design](2026-12-29-nhl-postseason-training-protocol.md) bff7e5ab8e2351110b80215baa85ed077b72307895d4789218f2033b8f994452.

**Keep Day-0 unchanged.** Removing playoff games lowered the average error for Over 6.5 in both years. Only the 2024–25 totals result survived both choices of calendar block after adjustment. The effect was small. That season the revised model still assigned 46.35% to an event that occurred in 42.30% of games. Its 4.05 percentage point overestimate merits further investigation.

## What changed

NHL-RESEARCH-REGULAR-TRAIN-20261229-V1 compares two versions of the October 6 structural base before any segment adjustment. The original includes all regular and playoff games. The diagnostic excludes playoffs from all training, scaling, earlier forecast calibration, residual averages and dispersion estimates. Same warmup rules, feature history, week conventions and predictors. No changes to the original files. See [training audit](2026-12-29-nhl-base-training-results.md) for the November 19 connection. These results do not compare the issued Day-0, V15 or Week 8 forecasts.

Rechecked [the Gambling conversations](2026-12-29-nhl-original-training-sources.md). Respect the original role of the data. The 2023–24 validation year informed later nominations and the 2024–25 historical test was previously inspected. Reproduced all 39 fields across 6,551 games using the archived source before comparing. Worst absolute difference 5.00e−10. Independently rebuilt all three probability series across all five forecast years. The maximum difference from the source replay was 1.34e−15 or less and below 5e−11 against the archived probabilities.

[Annual folds](../reproduction/nhl-2026-12-04/postseason_training_folds.csv). Every fit ended before the first target date. With playoffs removed, the 2019–20 warmup went from 1,200 to 1,082 games. The 2023–24 fit used 4,574 instead of 4,953 games and 3,492 instead of 3,753 for calibration. The 2024–25 fit used 5,886 instead of 6,353 games and 4,804 instead of 5,153 for calibration. Training stopped April 18, 2024 in the alternative and June 24 in the original. Excluded all earlier seasons and 88 and 86 playoff games respectively from the performance comparison. Retained 1,312 regular games each season, with one result per physical game in each of the three markets. No price, EV, quote availability or team filters.

## Paired differences

Differences are regular-only minus all-games training. Negative values favor removing playoff games. Brier and natural log loss both measure forecast error. Intervals are individual 95% bootstrap intervals. The two adjusted p columns show family-wise comparisons for one- and two-week blocks.

| Season | Event | Original Brier | Change | Weekly interval | Log loss change | Weekly p | Two-week p |
|---|---|---:|---:|---|---:|---:|---:|
| 2023–24 | Home win | .236832 | +.000251 | +.000056 to +.000445 | +.000591 | .0462 | .0910 |
| 2023–24 | Home −1.5 | .217398 | +.000168 | −.000031 to +.000372 | +.000379 | .2977 | .2845 |
| 2023–24 | Over 6.5 | .249233 | −.000245 | −.000552 to +.000066 | −.000493 | .2977 | .1968 |
| 2024–25 | Home win | .237576 | +.000033 | −.000028 to +.000095 | +.000069 | .2977 | .3287 |
| 2024–25 | Home −1.5 | .224012 | +.000062 | +.000014 to +.000108 | +.000145 | .0460 | .0567 |
| 2024–25 | Over 6.5 | .246587 | −.000410 | −.000695 to −.000117 | −.000823 | .0327 | .0018 |

[Predicted and observed rates, bias and movement](../reproduction/nhl-2026-12-04/postseason_training_metrics.csv) · [Intervals and adjustment](../reproduction/nhl-2026-12-04/postseason_training_tests.csv). Totals moved most, averaging 0.54 and 0.38 points in absolute probability, with maxima 2.01 and 1.62 points. Overestimation fell from 3.08 to 2.66 points in 2023–24 and from 4.31 to 4.05 in 2024–25. Both side markets had slightly worse scores in the regular-only fit despite smaller average puck-line bias.

Resampled occupied Monday weeks as units within season, with all markets for each game drawn together. Used 20,000 paired draws per comparison, seed 20261229. Each draw divides total paired error by sampled game count. Centered the summed differences by block size for two-sided null tests. Applied Holm across the six primary Brier comparisons and separately across six sensitivity results. Both seasons had 28 occupied weeks. Two-week blocks anchored to the first Monday produced 14 and 15 occupied blocks. These tests condition on the fitted models and do not adjust for other previously explored research designs. They cannot certify a betting edge or a promotion.

## Evidence and decision

[Pregame evidence](2026-12-29-nhl-prospective-watch.md) remains sealed. The [October 7 chat](2026-12-22-nhl-original-chat-rule-evidence.md) proposes a later v0.2 revision. It still lacks enforceable v0.1 range endpoints, precedence and missing-value rules. A Drive title check returned the already examined November 23 workbook and 19 folder names, all present in the [companion inventory](../reproduction/nhl-2026-12-04/whole_board_folders.csv). Name equality alone cannot establish byte identity. Neither of two local files in the bounded delta scan since 19:42:43 UTC yielded a target. Leave v0.1 and dependent discovery blocked. No new authority, market tier, sizing, app change or cash result. [Next compare matched Bovada contracts](2026-12-29-nhl-postseason-market-protocol.md).

## Reproduction

[Analysis](../reproduction/nhl-2026-12-04/postseason_training.py) · [Tests](../reproduction/nhl-2026-12-04/test_postseason_training.py). From the reproduction directory, with the private package SHA-256 cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96 and the [previous pinned history](2026-12-29-nhl-base-training-results.md), run

```powershell
python -m unittest test_postseason_training test_base_training test_structural_anchor -q
python postseason_training.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" --save
```

The first dry run failed before fitting when a text-decoded protocol checksum differed. Verified the original normalized bytes against Git and corrected the expected digest. No design changes. All 20 focused tests passed. Two saved runs and the successful dry run reproduced identical hashes. Folds 01463da5c584550a73b8c058dcf00fd828fea0caa72377b54a07ff67abc399d9. Metrics b40769bda99de1ee4163c19952508c106a06d4b3a24532652613603a7821a6d0. Tests e5df2cd67f407c47c32fe133ff62bdaad05f0eeabbb1a797ae08f93afb24a545.

Rechecked the [market audit](2026-12-29-nhl-market-coverage.md) using `python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite` and `python market_coverage.py`. The SQLite snapshot SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20 again yielded 2,043 objects and 3,901 inspected payloads. All five ledgers reproduced, including the game ledger f4b0cf68bd78b04eb68a5cd3cf6182dd9aef4487470958b241ec200afba3fc96. Across 12,594 game and market rows there remain zero verified combinations of original issuance and matching historical prices. No inferred issue time. Seven tests passed via `python -m unittest test_market_coverage -q`. From root, unittest discovery under tests passed four `*pre2023*.py` and eleven `test_nhl_run_pins.py` checks.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 675 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 1:59 p.m. Central.
