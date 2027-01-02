# Did archive coverage change the Day-0 moneyline comparison?

December 29, 2026 · Started at 11:54:18 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at eb37f7df1514b99aea15dc64f435b3b7dab1b834 · main a49a4a255f3df1a775e8b55cc466081980d8decd

**The narrow sample favored Day-0, while the full historical sample slightly favored the market. The difference between covered and other games was too uncertain to establish a coverage effect.** It reversed direction in the season ending 2025. Keep Day-0 and current authorizations unchanged. The original price archive alone is a poor basis for choosing a model.

## Primary comparison

Followed the [fixed protocol](2026-12-29-nhl-day0-coverage-protocol.md), LF SHA-256 5f1eedfeb1e18fb31862729ca4a83b554ecf5351832cc55d2f3a551b7afa7a2b. Covered means that the game ID appears among the 218 historical games with a retained Bovada board. Both forecasts in every comparison are from the historical October Day-0 research folds and their corresponding V13 market reference. **No Bovada price was substituted.** This checks sample composition. It cannot estimate an available betting return or date an issued forecast.

| Regular-season ML, 2023–24 and 2024–25 | Games | Dates | Weeks / linked blocks | Day-0 log loss | No-vig market loss | Day-0 minus market |
|---|---:|---:|---:|---:|---:|---:|
| With archived quote | 184 | 30 | 15 / 13 | .647829 | .649230 | −.001401 |
| Other games | 2,438 | 338 | 56 / 54 | .658583 | .658092 | +.000490 |
| [Full sample](2026-12-29-nhl-day0-forward-results.md) | 2,622 | 360 | 56 / 54 | .657828 | .657470 | +.000358 |

Eight dates have games in both groups. The covered games represent 7.02% of the comparison. Their weighted contribution to pooled excess loss was −.000098 versus +.000456 for the remaining games. Lower natural log loss is better.

The predeclared difference in excess loss (covered minus other) was **−.001892**, clustered SE .001894, 95% interval **−.005690 to +.001907**, two-sided p = .3223. One primary comparison at 5%. No further tests or multiplicity adjustment. A separate ordinary least squares fit with a coverage indicator and clustered errors reproduced both the estimate and standard error. The 13 covered blocks barely exceed the 12-block minimum. The interval allows differences in either direction.

[Primary estimates](../reproduction/nhl-2026-12-04/day0_coverage_primary.csv) · [Groups and calibration](../reproduction/nhl-2026-12-04/day0_coverage_groups.csv) · [Weekly sensitivity](../reproduction/nhl-2026-12-04/day0_coverage_weeks.csv) · [Game IDs, dates, sources and contributions](../reproduction/nhl-2026-12-04/day0_coverage_games.csv)

## Why the pooled result needs caution

| Season ending and original role | Covered / other games | Covered excess loss | Other excess loss | Gap |
|---|---:|---:|---:|---:|
| 2023, schema selection only | 20 / 1,291 | −.006181 | −.000763 | −.005418 |
| 2024, development | 85 / 1,225 | −.004815 | +.001041 | −.005856 |
| 2025, previously inspected test | 99 / 1,213 | +.001529 | −.000066 | +.001595 |

The 2023 row is descriptive and excluded from all pooled numbers. Each forecast uses prior-season training only. For the 184 covered games, home teams won 54.35%. Day-0 averaged 0.36 percentage points high, the market 0.61 high. For the other games, home teams won 55.21%. Day-0 averaged 2.18 points low, the market 1.91 low. The small covered average masks opposing Day-0 errors of −6.15 points in 2024 and +5.96 in 2025.

- Comparing games within the 15 shared weeks (184 covered, 486 other) and weighting week differences by covered count gave −.004947. This descriptive comparison changes the population.
- Removing each of 56 weeks in turn left gaps from −.003235 to −.001227. Excluding October 7–13, 2024 gave −.001977. This is sensitivity to calendar composition, not a new holdout.
- The variance calculation combines both groups' centered contributions within Monday weeks, merging weeks linked by a retained response. March 4 and 11, 2024 form one block, as do September 30 and October 7, 2024. All 41 receipt identities were considered for these links. Each physical game enters once. Applied 54/53 finite-sample scaling and a Student reference with 53 degrees of freedom. No adjustment can restore games missing from the original forecasts.
- The two evaluation seasons have 12 PL games, none covered. Of 72 totals games, 22 were covered with one push. All 21 decisive covered totals fall in one week. The other 50 had four pushes. Conditional Over excess loss was −.009689 versus −.001034 respectively. No inference or tier decisions from those markets.

## Evidence and boundaries

Revisited the [Gambling cleanup, continuation and archived NHL Model sources](2026-12-29-nhl-original-training-sources.md). Verified the October 7 ML direct master separately from the later V13 raw fields. All 2,622 reference pairs come from the SportsbookReview dated multi-book source. Their six selected bookmakers are retained in the ledger. The [earlier overlap audit](2026-12-29-nhl-day0-overlap.md) explains the 14 missing ML comparisons among 218 retained IDs, including 13 playoff games and one game missing an ML pair. Twenty more were in 2023.

The [reproduction](../reproduction/nhl-2026-12-04/day0_coverage.py) first verified 20,470 control sides, 66 rolling fits, 9,236 stored forecasts and all four original output tables. Historical predictions SHA-256 3b4500585e5eed85e6468efe72d37d681d323577fd373f5221d8c374f8ec4741. Original metrics faaf440e3c2428ba34b3a9a386a47e819af1c9ac5fe20d5dec39db647fa952c7. The [coverage ledger](2026-12-29-nhl-market-coverage.md) and [board identities](2026-12-29-nhl-early-quotes.md) are fixed by digest. Results are retrospective. No new holdout was opened. No production, stake, cash, betsheet or authorization changes.

[Pregame watch](2026-12-29-nhl-prospective-watch.md) at 11:54:46 a.m. Central reproduced all 11 pairs for December 29 and 44 source entries for NHL_V11_BETSHEET_AUTHORITY_20261128. Day-0 OU V1 and V15 Conditional Count V6 remain sealed. The first scheduled starts are 6 p.m. Central. Continue through January 17. Next [measure how the existing moneyline normalization affects the archived comparison](2026-12-29-nhl-day0-pair-protocol.md).

## Registry search and verification

Rechecked the [same 2,043 registered objects](../reproduction/nhl-2026-12-04/market_coverage_registry.csv) against database SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. Reproduced the earlier signature report. For an additional exploratory check of the [October descriptions](2026-12-22-nhl-original-chat-rule-evidence.md), lowercase each of the 3,901 decompressed payloads, remove NUL bytes, then search these byte patterns with default Python regex options.

```text
"pl":rb'early[ _-]{0,2}(?:week[ _-]{0,2})?(?:puck[ _-]?line|pl)\b',
 "over":rb'late[ _-]{0,2}(?:week[ _-]{0,2})?over\b',
 "composite":rb'(?:puck[ _-]?line|pl|over)[ _-]{0,2}(?:composite|consensus)\b',
 "bands":rb'(?:0?\.49|49%).{0,25}(?:0?\.56|56%)',
 "dispatcher":rb'(?:nhl|segment|router|registry).{0,40}\bv0[_.-]1\b|\bv0[_.-]1\b.{0,40}(?:nhl|segment|router|registry)'
```

No named pattern matched. The loose numeric test matched 62 payloads. Requiring the exact decimals or percentages with digit boundaries using `(?<![0-9])(?:0?\.490*|49%)(?![0-9]).{0,25}(?<![0-9])(?:0?\.560*|56%)(?![0-9])` gave zero. This cannot exclude different encodings or terms. Full original v0.1 feature and interval definitions, missing-value behavior and dispatch order remain unavailable. Keep frozen replay and dependent discovery blocked.

From the reproduction directory with the matching local sources, ran `python day0_coverage.py` twice. The four outputs matched by SHA-256. `python -m unittest test_day0_coverage -q` passed seven tests, including the independent covariance calculation. Also ran `python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite`. From the repository root, `python -m unittest discover -s tests -p "*pre2023*.py" -q` passed four and `python -m unittest discover -s tests -p "test_nhl_run_pins.py" -q` passed eleven.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 543 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 12:00 p.m. Central.
