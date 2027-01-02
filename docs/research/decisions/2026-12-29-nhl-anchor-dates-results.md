# Where the NHL forecast error comes from across and within dates

December 29, 2026. Started 10:41:06 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) head 4228412bc0cf0bbb54dce62bb1ee49f0589e5267 and main a49a4a255f3df1a775e8b55cc466081980d8decd. [Plan and overnight log](nhl-plan-a-current-progress.md).

**Correcting the season average accounts for 97.7% of the prior-season adjustment’s 2024–25 totals improvement.** All three forecasts incurred more squared error from differences among games on the same date that season. Moneyline and puck-line forecast differences reduced error in both seasons. Keep Day-0 and all existing authorizations unchanged.

## Historical inputs and scope

Revisited the [Gambling cleanup and progress chats and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Followed the [fixed protocol](2026-12-29-nhl-anchor-dates-protocol.md), SHA-256 5736d4fa4fa894db7e17b80cb6a61d77642a93b3c1dca54cb581275de6630268. Reverified the original package cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96 and [14 source ledgers](../results/2026-12-29-nhl-package-v3-seasonal-pins.json). Five chronological fits and 18 original summaries reproduced within 5.1e−11. Reproduced the [seasonal games](../reproduction/nhl-2026-12-04/anchor_season_games.csv) d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d and [18 previous scores and 675 weekly exclusions](2026-12-29-nhl-anchor-brier-results.md).

Used Anchor_probability, NHL-ANCHOR-PRIOR-v1 (preceding season intercept) and NHL-ANCHOR-UPDATE-v1 (prior weight 100 plus results at least seven days old). The 2022–23 season initialized recalibration. Included all 1,400 games from October 10, 2023 to June 24, 2024 and all 1,398 from October 4, 2024 to June 17, 2025, including playoffs. Both historical cohorts had been inspected. One observation per physical game per market. No selection by line, bookmaker or outcome. No historical delivery inference.

## Same-date results

The Brier score is the mean squared difference between predicted probabilities and binary outcomes. Split it into outcome variance, squared mean bias, variation within dates and variation between dates. For the last two terms, subtract twice the forecast-outcome covariance from forecast variance at that level. Weight dates by game count. A negative within-date term means that distinguishing games reduced error compared with assigning each game the average of that date’s forecasts. This is an accounting comparison using fixed predictions. No outcome entered any forecast.

| Season and event | Anchor within dates | Anchor between dates | Within-date range omitting one week |
|---|---:|---:|---:|
| 2023–24 home win | −0.009133 | −0.002864 | −0.010018 to −0.008226 |
| 2023–24 home −1.5 | −0.005647 | −0.001351 | −0.006467 to −0.004744 |
| 2023–24 Over 6.5 | −0.000617 | +0.000227 | −0.000909 to −0.000253 |
| 2024–25 home win | −0.007159 | −0.001279 | −0.008610 to −0.005891 |
| 2024–25 home −1.5 | −0.003924 | +0.000140 | −0.005319 to −0.002771 |
| 2024–25 Over 6.5 | +0.000854 | +0.000492 | +0.000505 to +0.001111 |

The within-date contribution retained its sign across every weekly exclusion for all 18 season, event and model combinations. For the 2024–25 anchor totals forecast, the within-date forecast standard deviation was 2.44 percentage points. Its covariance with outcomes was −0.000129, ranging from −0.000262 to +0.000040 after exclusions. **The data do not establish a consistently reversed ranking.** The positive squared-error contribution persisted even when the covariance changed sign.

There were 32 single-game dates in 2023–24 and 33 in 2024–25. They contribute zero to within-date variation. Restricting the analysis to 1,368 games on 200 dates and 1,365 games on 191 dates respectively changed the anchor totals terms to −0.000631 and +0.000874. Removing single-game dates rescales those terms and cannot change their sign. It can affect between-date conclusions. For example, the 2024–25 puck-line between-date term changed from +0.000140 to −0.000293.

## 2024–25 Over 6.5 adjustments relative to the anchor

| Adjustment | Squared bias change | Within-date change | Between-date change | Brier change |
|---|---:|---:|---:|---:|
| Prior season | −0.0012135 | −0.0000150 | −0.0000136 | −0.0012421 |
| Rolling | −0.0012250 | −0.0000221 | +0.0006539 | −0.0005933 |

The rolling adjustment reduced average bias a little more, but its between-date error increased. The increase ranged from +0.000363 to +0.000804 across the 37 weekly deletions. These are descriptive ranges, with overlapping teams and dates. No new tests, independent validation, market claims or promotion. The [earlier nine log-loss tests](2026-12-29-nhl-anchor-season-results.md) used calendar-week clustering and Holm correction. None passed at 5%. Next [measure same-date rank ordering directly](2026-12-29-nhl-anchor-ranking-protocol.md).

## Evidence and verification

| Report | Rows | SHA-256 |
|---|---:|---|
| [Date moments](../reproduction/nhl-2026-12-04/anchor_dates_calendar.csv) | 4,104 | 77d08d48ef727432c5aecb1fd42ff22939cf121bdbb8614e56abe9dbef9eff5a |
| [Full and multi-game dates](../reproduction/nhl-2026-12-04/anchor_dates_summary.csv) | 36 | 17cd9566d855bac412e640821422426161a8f490252b5019413ec00ad19f7297 |
| [Week exclusions](../reproduction/nhl-2026-12-04/anchor_dates_omissions.csv) | 675 | 9aad6fcc7ab7766e151610105ad14216a34af6b9be194d53dd7377eb4edd5b53 |
| [Differences from anchor](../reproduction/nhl-2026-12-04/anchor_dates_differences.csv) | 474 | 69eba1c551e82e2418d75b93e21a7d85c6586e771b5aa6569f1f66263e73c69d |
| [Ranges and reversals](../reproduction/nhl-2026-12-04/anchor_dates_ranges.csv) | 30 | 0b3de816e2bf815d9ea6a0215bd2be47400892de5ba7f38460a60cea7c77a049 |

[Forecast watch](2026-12-29-nhl-prospective-watch.md). All 16 prospective pairs remain sealed. December 30 remains 0/5, first scheduled start 3 p.m. Central. SQLite SHA-256 c96818a1e8adf578798e9ac5c47c15cb18b7c9eef971fd8c939bcab7a8a8539f. The 2,080-object inventory 91e3f64a8b0f748fb1244d361018ca5845504216caabe6417df9276759820ef8 again yielded only the known generator. Missing original routing rules and verified historical issuance still block v0.1 and dependent discovery. No application, probabilities, sizing or P&L change.

From docs/research/reproduction/nhl-2026-12-04 with private inputs, the following commands passed. Eight focused tests passed before saving. Pairwise differences independently verified within-date variances and covariances. Reconstructed direct scores to maximum error 8.33e−17, with all moment partitions agreeing within 1e−12.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python price_origin.py
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python anchor_market.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs"
python anchor_brier.py --save
python -m unittest test_anchor_dates -q
python anchor_dates.py --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 897 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 10:45 p.m. Central.
