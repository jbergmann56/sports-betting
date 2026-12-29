# Eight games account for the 2024–25 puck-line result

December 29, 2026, from 3:20 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head aba21e48154a7ea7893bdcf11a3edec801302512. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**The apparent challenger advantage depends on which games were included.** Removing eight games priced more than a day ahead changed both comparisons from slightly favorable to slightly unfavorable. Six of those games came from the week of October 7, 2024. On ten games with verified repeated prices, both challengers led the market at both captures. That subset spans only two weeks. No reliable timing effect or reason to replace Day-0.

## Fixed games and prices

Followed the [descriptive protocol](2026-12-29-nhl-pl-v1-timing-protocol.md), SHA-256 90070cf5df8b8f0c729efc0294c20b23ac87dfdb606b9d7631079096ecc93271. Reread the [Gambling training sources and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Reproduced all four hashes from [PL V1 validation](2026-12-29-nhl-pl-v1-validation-results.md) before expanding the comparison. The archived walk-forward predictions have SHA-256 d79c2470637b94667948698c4dabd824ee230636d16ea4121b34d651aadcf902. The selected and earlier PL ledger has SHA-256 191f6bc25c824234596b06901faa9dd814a3e053fd89f6d349ef92d25de74eff.

Excluded the 2022–23 specification season. The 2023–24 forward-validation and previously inspected 2024–25 test seasons remain separate. Prior-season fits, pregame inputs, final-score checks and full-game home −1.5 target are unchanged. The two-sided Bovada implied probabilities were normalized to remove margin. Each selected game contributes once. For each subset, multiply the mean challenger log loss minus market log loss by that subset's share of the season's matched games. The contributions sum to the published difference. Negative favors the challenger.

| Season and time before start | Covers | Weeks | Responses | OffsetLinear contribution | GradientResidual contribution |
|---|---:|---:|---:|---:|---:|
| 2023–24 within 24 hours | 20/40 | 7 | 10 | +.018634 | +.007185 |
| More than 24 hours | 0/1 | 1 | 1 | +.000408 | −.000768 |
| All 41 | 20/41 | 8 | 11 | +.019042 | +.006417 |
| 2024–25 within 24 hours | 16/46 | 6 | 9 | +.005136 | +.001058 |
| More than 24 hours | 2/8 | 3 | 4 | −.005368 | −.003728 |
| All 54 | 18/54 | 8 | 12 | −.000233 | −.002670 |

[Calibration, phase and log loss by group](../reproduction/nhl-2026-12-04/pl_v1_timing_composition.csv). Contributions shown rounded. Some weeks and receipts contain both groups. All 46 recent-price games in 2024–25 were regular season. Six regular-season games and both playoff games were in the older-price group. Those eight averaged 36.42% market probability against 25% actual covers. Their market loss was .585239 versus .549003 for OffsetLinear and .560075 for GradientResidual. The 46 averaged 40.63% versus 34.78% actual. Their respective losses were .703529, .709558 and .704771. No price changed on a retained game in this calculation.

## What changed on identical contracts?

[Receipt audit](../reproduction/nhl-2026-12-04/pl_v1_timing_ledger.csv) and [exclusions](../reproduction/nhl-2026-12-04/pl_v1_timing_counts.csv). Reviewed 95 selected and 27 other receipts from the [source inventory](../reproduction/nhl-2026-12-04/summer_coupons_sources.csv), checking saved responses, archive times, source URLs, retrieval records, event, ordered teams, signed line, outcome and both price IDs. Required pregame status under both start clocks and the previous feature checks. All 11 paired games also retained the same market ID. Earliest means earliest qualifying archived observation. The true opening price is unknown.

- **2023–24.** Of 41 games, 38 had no other observation and two failed the earlier input check. In the one pair, both captures fell within 24 hours. Market probability moved from 40.88% to 38.60% and loss fell from .525609 to .487703. One game cannot estimate a general effect.
- **2024–25.** Of 54 games, 44 had no other observation. Of 24 alternatives, ten had changed event IDs and four were later than another eligible capture. Ten paired games remained. Both captures were within 24 hours for two games, only the selected capture for two and neither for six. Four probabilities increased, two decreased and four were unchanged. Mean absolute movement was 0.57 percentage points.

[Fixed-game comparison](../reproduction/nhl-2026-12-04/pl_v1_timing_paired.csv). The 2024–25 market averaged 39.09% at the earlier capture and 39.12% at the selected capture. Two home teams covered. Market loss fell from .606376 to .603638. Anchor stayed at .575026, OffsetLinear .543407 and GradientResidual .562933. Eight games were in the week of October 7 and two in the week of April 14. Six of seven responses contained multiple games. No receipt linked those two weeks. With only two week clusters and this follow-up prompted by prior results, no new tests, intervals or model selection are warranted. The [original four tests](2026-12-29-nhl-pl-v1-validation-results.md) had Holm-adjusted p-values of 1.00.

## Recovery and watch

The [training audit](2026-12-29-nhl-gap-training-support.md) traced 1,086 original missing cells to the 2,353 development games. It found zero complete 2020–21 totals pairs for the historical price track. No original gaps were filled. Next [verify price coverage in the schema selection season](2026-12-29-nhl-schema-market-protocol.md).

[At 3:20:35 p.m. Central](2026-12-29-nhl-prospective-watch.md), all 11 games remained pregame. All 11 pairs and the earlier five stay sealed. First starts at 6 p.m. Central. SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. Six changes in Gambling since the last run were watch files. No new download. Drive title search returned the known November 23 workbook. The registry inventory still shows only the earlier generator among 2,043 objects and 3,901 payloads. Missing October 7 frozen definitions, endpoints, absence handling, dispatch order and verified historical forecast times keep v0.1 replay and dependent discovery blocked. No promotion, tier, stake, cash inference, production or app change.

## Reproduction and checks

From [the research directory](../reproduction/nhl-2026-12-04/pl_v1_timing.py), with the original source files available, run

```powershell
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite
python market_coverage.py
python -m unittest test_pl_v1_timing test_pl_v1_validation test_pl_v1_trace test_market_coverage -q
python pl_v1_timing.py --save
python gap_edition.py "$HOME/Documents/ChatGPT/Gambling/outputs" "$HOME/Downloads"
python champion_registry_lineage.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs/NHL_RESEARCH_20261205_RECOVERED/NHL_MODEL_CURRENT_AUTHORITATIVE.zip"
python -m unittest test_gap_training_support test_gap_edition test_champion_registry_lineage -q
python gap_training_support.py --save
```

Focused suites passed 33 and 16 tests. Four pre-2023 and eleven run-pin checks passed. No analytical failures. An independent read of the original scores, decimal price conversion and direct log loss calculation agreed with all 32 reported losses within 5 × 10⁻¹¹. Two runs reproduced the same four hashes.

| Output | Rows | SHA-256 |
|---|---:|---|
| Composition | 16 | 9c207f28353e2b4f356ab7e6b71b90b41eb579ab530be29dc01f3bbcd9fe9792 |
| Counts | 2 | 01360e59ef9e97686f590868c52011515156e0704bfc8e5838dac7444e9533c8 |
| Ledger | 122 | 9bc84d42e462a9185ac2b4e0f12d2c84c2d4e87a7e9847688df959662ea651af |
| Paired | 16 | f0fb7d472daaaf73ea4215c36806717d741a45f5edaa0229824062e9261f2362 |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 758 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 3:29 p.m. Central.
