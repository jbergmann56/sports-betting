# Why playoff performance changed for NHL Over 6.5

December 30, 2026 · 12:42:03 a.m. Central start. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) head 6923833935406f2e6e1f6202100979a9f675803d at start. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Progress](nhl-plan-a-current-progress.md).

**The playoff scoring pattern reversed.** In 2023–24 the share of games with at least seven goals was 7.02 percentage points lower in the playoffs than in the regular season. In 2024–25 it was 8.86 points higher. The prior-season Poisson model forecast a decline both times. Its regular-season average in 2024–25 was within 0.16 percentage points of the actual rate, while it underestimated playoff Overs by 11.36 points.

## Inputs and comparison

Followed the [phase plan](2026-12-30-nhl-count-phase-protocol.md) 8f77b67f6c7a37ff736cb484888cea3eda8213e540fa853f2b94f4404166761f. Revisited [Gambling cleanup, model progress and the archived NHL Model](2026-12-29-nhl-original-training-sources.md). Reproduced five chronological fits and 18 original summaries within 5.1e−11 from package cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96. Reproduced all four [prior-frequency tables](2026-12-30-nhl-count-frequency-results.md) and verified [game forecasts](../reproduction/nhl-2026-12-04/count_ranking_games.csv) aa8b79e9ea7564255456546312d33bae0bc1fb72d149a8c543e7135661f01baf. [Official club receipts](../reproduction/nhl-2026-12-04/gs_v13_receipts.json) db8a42eca28e8302457b2dcd2aa72cb4427f78160dd719ce116d5d0c42b9929e. Both clubs agreed on each of 4,198 games including OT and shootout. No exclusions.

The 2022–23 initialization used 640/1,312 Overs through April 14 and 36/88 through June 13 for regular season and playoffs respectively. The 2023–24 forward validation sample supplied the next benchmarks through April 18 and June 24, 2024. The original 2024–25 final test has been examined before. Both seasons are historical diagnostics. NHL-COUNT-STRUCT and NHL-COUNT-TIE v1 use expanding history beginning 2021–22 (EXP) or the prior season (ONE), stopping fits at the preceding season. The historical Anchor_probability serves as a reference. No new training, live prices or inferred issuance.

## Prior-season Poisson results

The benchmark uses only last season’s games of the same type. A negative difference favors the model. Regular season and playoffs may share a Monday week.

| Season and phase | Overs | Weeks | Observed | Model | Benchmark | Brier difference | Log loss difference |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2023–24 regular | 599/1,312 | 28 | 45.66% | 44.86% | 48.78% | −0.001638 | −0.003305 |
| 2023–24 playoffs | 34/88 | 11 | 38.64% | 43.30% | 40.91% | −0.000234 | −0.000460 |
| 2024–25 regular | 555/1,312 | 28 | 42.30% | 42.45% | 45.66% | −0.001544 | −0.003137 |
| 2024–25 playoffs | 44/86 | 10 | 51.16% | 39.81% | 38.64% | −0.002028 | −0.004225 |

The playoff benchmark was itself weak in 2024–25. Its Brier score was 0.265556, compared with 0.263528 for STRUCT ONE and 0.253403 for the prior full-season rate. The regular and playoff contributions to STRUCT ONE’s season difference against the phase benchmark were −0.001449 and −0.000125. The weaker benchmark explains why all four models now beat it on average even though only three beat the prior full-season rate in the previous run.

| Forecast | 2023–24 Brier difference | 2024–25 Brier difference | 2024–25 log loss difference |
|---|---:|---:|---:|
| Anchor | −0.000041 | +0.001004 | +0.001983 |
| STRUCT EXP | −0.001049 | −0.001532 | −0.003131 |
| STRUCT ONE | −0.001550 | −0.001574 | −0.003204 |
| TIE EXP | −0.000961 | −0.000706 | −0.001465 |
| TIE ONE | −0.001206 | −0.001280 | −0.002615 |

## How the original Brier comparison separates

For the previous all-game benchmark, split each model’s Brier difference into change in squared season bias plus two terms, one between phases and one within phases. Each term is forecast variance minus twice forecast-outcome covariance with equal weight per game. Actual phase means are used only to explain realized errors.

For STRUCT ONE, the three terms were −0.000923, −0.000115 and −0.000798 in 2023–24. In 2024–25 they were −0.000529, +0.000311 and −0.000348. The wrong direction of the predicted playoff shift offset most of the within-phase benefit. The earlier finding that season bias explained 93.5% of the net improvement therefore masks offsetting effects.

Omitted each of 38 and 37 Monday weeks, keeping both benchmarks fixed. All 375 model omissions retained both phases and reproduced the decomposition within 1e−13. In 2024–25 the between-phase term remained adverse (+0.000198 to +0.000349), the within-phase term favorable (−0.000490 to −0.000185). The 2023–24 playoff Brier comparison with the phase benchmark reversed in three omissions. Only 88 and 86 playoff games were available. These are sensitivity ranges. No new hypothesis tests, multiplicity family, fresh validation or model promotion.

## Evidence and decision

| File | Rows | SHA-256 |
|---|---:|---|
| [Phase scores](../reproduction/nhl-2026-12-04/count_phase_scores.csv) | 20 | e633f000b5f305e30056014ec5383e4c865a4792982db4a3ff84722341d26273 |
| [Components](../reproduction/nhl-2026-12-04/count_phase_components.csv) | 385 | 25947b6a929af9b2b09f3f0682f2c95ea61e29ef265d2cb520629bedd23033f1 |
| [Sensitivity](../reproduction/nhl-2026-12-04/count_phase_ranges.csv) | 160 | 56bdcaf19337044270c570ce1624705cfa67977431fbdb0441cc1554e54f1ffc |

[Forecast receipts and enrollment](2026-12-29-nhl-prospective-watch.md) now include five December 30 pairs. All 21 remain sealed. The live SQLite file changed to 74b160ab38ba97b1ab8c9246f1f122c13a01e053437c0b8fd0069d6c0602eefb. Reverified the 2,080 prior market/model objects. Ordered the same sensitivity classes by registered_utc and sha256 through 2026-12-30T06:28:17.358156+00:00, verified byte lengths and chunk hashes and applied market_coverage_registry.scan to the 20 new nba-data-gate objects (49 payloads, three ZIPs, zero hits). Combined 2,100-object inventory a105953be398ef5982772db7c66125a2cfdf60d44f294884c347d2a905d2ec4b. Original v0.1 dispatch rules and historical issuance remain unavailable. Replay and discovery stay blocked. Day-0, sizing, application and authorizations unchanged. No P&L analysis. Next [assess selection in archived Bovada 6.5 games](2026-12-30-nhl-count-market-protocol.md).

From docs/research/reproduction/nhl-2026-12-04 with private inputs, these passed. The export and phase tests ran before their respective archives were written.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python price_origin.py
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python anchor_market.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs"
python anchor_ranking.py --save
python count_distribution.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python count_tie.py
python count_ranking.py --save
python count_frequency.py --save
python -m unittest test_dec30_export -q
python dec30_export.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python -m unittest test_count_phase -q
python count_phase.py --save
```

A second calculation projected each forecast vector onto an intercept and playoff indicator. The difference between projected and season-mean Brier error recovered the between-phase term. Forecast versus projected error recovered the within-phase term. All ten decompositions agreed within 1e-12. Verified every new evidence hash.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py" -q` passed 932 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 12:49 a.m. Central.
