# What the saved model learned before each NHL season

December 29, 2026, from 1:42:43 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base e6422eaa26fad8360abd09f6b6b1b05e59f9d9ce. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Protocol](2026-12-29-nhl-base-training-protocol.md) SHA-256 16afea18e2f8d99f44892e0b61737c00389f603bfa3192712c1407ef6c8cb83b.

**The stored year identifies the forecast season.** The November 19 Week 8 research script used the 2025 base, trained through June 24, 2024. Its 6,353 observations included 467 playoff games. The historical 2024–25 season has already been inspected. Reproducing this fit does not show an improvement over Day-0.

## Annual reconstruction

| Ending year and original segment role | Train R + P | Last training game | Prior forecast rows for calibration | Forecast games | Largest difference in winner coefficients or intercept |
|---|---:|---|---:|---:|---:|
| 2021 seed | 1,082 + 118 | Sep 28, 2020 | 0 | 952 | 1.11e−16 |
| 2022 discovery history | 1,950 + 202 | Jul 7, 2021 | 952 | 1,401 | 1.39e−17 |
| 2023 schema selection | 3,262 + 291 | Jun 26, 2022 | 2,353 | 1,400 | 8.67e−17 |
| 2024 validation and shadow nomination | 4,574 + 379 | Jun 13, 2023 | 3,753 | 1,400 | 1.04e−16 |
| 2025 inspected test | 5,886 + 467 | Jun 24, 2024 | 5,153 | 1,398 | 1.39e−16 |

[Annual ledger](../reproduction/nhl-2026-12-04/base_training_folds.csv) · [Margin and total fitting checks](../reproduction/nhl-2026-12-04/base_training_residuals.csv). The 2024 role is track specific. The [manifest](2026-12-29-nhl-champion-binary.md) records zero independent 2024 market validation games.

Revisited the [Gambling training conversations](2026-12-29-nhl-original-training-sources.md). Used the October 6 cleaned game file before later market repairs. Confirmed all 7,751 IDs, New York dates, teams, game types and scores against completed regular and playoff records in the archived schedule. Excluded other years, game types and unfinished games. No missing score in scope. Rebuilt 1,200 warmup rows from daily pregame snapshots with five zero-prior games of weight per team. Used the cleaned fields for the next 6,551 rows, checking that team history ended before each game date. See the separate [schedule and feature audit](2026-12-29-nhl-v3-history-inputs.md) for reconstruction of those fields.

All 170,326 transformed values matched to within 5.01e−10. Early regular weeks 1–7 use the previous season's strength and regular-season scoring rates with slope zero. Other games use pregame strength and recent form from up to ten games. Recorded week takes precedence over elapsed week. Changing that convention would switch 339, 10 and 21 games respectively in the first three years, consistent with the [earlier input audit](2026-12-29-nhl-week-inputs.md). The worksheet timing caveat remains. Utah inherits Arizona. Missing prior strength uses zero and missing prior rates use three goals, with missing history flagged in all warmup games and 82 Seattle games in 2021–22. Missing rest uses three days, bounded to one through five. Missing back-to-back status and missing slopes use zero. No odds filter, season weighting or row removal for missing prior history.

- **Winner.** Checked the six ordered inputs, training counts, means, population variances and scales directly in the [saved binary](2026-12-29-nhl-champion-binary.md) using inert records only. The largest scaling difference was 1.11e−16. Including the forecast season in the scaler changed at least one mean by 0.036 or more in every fold. Refit the logistic coefficients with C = 0.1 and no class weights. The seed has identical raw and adjusted values. For later years, fit C = 10 on prior archived raw log odds clipped in probability space to [0.001, 0.999]. Compare to the affine relationship inferred from that year's archived raw and adjusted logits. Maximum difference in intercept or slope was below 1e−10. The binary lacks separate calibration objects, so this is a numerical check.
- **Margins and totals.** Verified the ordered nine and six inputs. Independently solved each standardized ridge system with penalty 10. The seed uses in-sample warmup residuals. Later fits use only earlier forecast residuals to compute the mean correction and sample standard deviation. All ten parameter pairs agreed within 6e−16. Raw and corrected goal forecasts agreed within 5.01e−10, including the 0.1 floor for totals. The evidence for the two regressions is their archived output and residual parameters. Neither fitted ridge object is stored.
- **November 19.** This check covers the archived research replay only. Its source audit reports the identical model SHA-256, 1,398 checks on 2025 rows, and a maximum raw winner difference under 5e−11. Both training modules match byte for byte. The replay loads the 2025 winner and retained track models, reconstructs both ridge fits using seasons before 2025 and recalibrates using 2021–24. Current-season information changes the input features. The Week 8 package carries the digest rather than an embedded copy of the model. This does not prove contemporaneous issuance, quote identity or binary use in later [Week 8 editions](2026-12-29-nhl-week8-editions-results.md).

## Boundaries and next test

No new probabilities, predictive comparison, hypothesis test, tier, model release, sizing or cash result. All production behavior and authorizations remain unchanged. [Prospective capture](2026-12-29-nhl-prospective-watch.md) remains sealed. Searches of Drive, 2,043 SQLite objects and two local candidates since 19:32 UTC found no new original dispatch or timed historical quote cohort. SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. Keep v0.1 and dependent discovery blocked pending the October 7 definitions, priority and missing-data rules and independent pregame evidence. [Next isolate playoff training rows](2026-12-29-nhl-postseason-training-protocol.md).

## Reproduction

[Audit and SHA-256 checks](../reproduction/nhl-2026-12-04/base_training.py) · [Tests](../reproduction/nhl-2026-12-04/test_base_training.py). Run from the reproduction directory with Python 3.11.9, NumPy 1.26.3, pandas 2.2.0 and scikit-learn 1.8.0.

```powershell
python -m unittest test_base_training test_champion_binary_audit -q
python base_training.py "$HOME/Downloads/NHL_MODEL_CURRENT_AUTHORITATIVE.zip" "C:/Github/Sports-Betting/data/nhl_inline/v11/NHL_BETSHEET_AUTHORITY_V11.zip" --save
```

Sixteen focused tests passed. Two runs matched the LF hashes 955b973225aab7d01d2d27ed6b2fc711e54f706ac320e14d6036c4e040ccc757 and 593e0fbb6a97e67a803b0f91aaa76adcec1484aceaccce412099e0e79623a441 for annual and residual ledgers. Input archives SHA-256 4e0861ff5003608f8373d7b1ae8f3c26dbea2ef587dfb3f0814733dca4735255 and 9a07e822a91341d8a4f48825e48bba278ca67a7af401f8a69953f88c35ef879a. Model SHA-256 88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0. The code pins the two drivers, feature module, schedule, master, base ledger, nested Week 8 archive and its source audit.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 668 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 1:52 p.m. Central.
