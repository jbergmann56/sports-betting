# NHL market sensitivity and December 29 start checks

December 29, 2026. Began 4:35:41 p.m. Central. Resumed at the 8:11 p.m. check. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) head 934e1c462d4e5603d48874554a930ee84cd9f466, main a49a4a255f3df1a775e8b55cc466081980d8decd. Both refs rechecked on resumption.

**The method used to remove bookmaker margin did not change which forecast had lower average loss in any 2024–25 comparison.** Moneyline favored the models on average. Puck line and totals favored the market. All 27 intervals included zero. Keep Day-0, existing releases, authorizations, operational application and sizing unchanged. No P&L estimate.

## Historical sample and controls

Revisited [Gambling training sources](2026-12-29-nhl-original-training-sources.md) and reran the [parent comparison](2026-12-29-nhl-anchor-market-results.md). Applied the [prespecified sensitivity](2026-12-29-nhl-anchor-margin-protocol.md), SHA-256 bac0b125a2039b81cb134406326dd0b2cd75e9b63e915a1fb36c61e4015ba7d2. Verified 14 ledgers and the original package cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96. All five chronological fits and 18 archived summaries reproduced within 5.1e−11. Kept the original structural anchor, prior-season intercept and rolling update with a 100-game prior and seven-day exclusion. Fits use earlier seasons only. The 2022–23 season initializes the comparison. Both subsequent seasons were already inspected.

Regenerated all four parent outputs and seven [original source reports](2026-12-29-nhl-price-origin-results.md). Matched selected captures against the 852-row provenance ledger 0b751b5a6031c56886ed063b97435b0f1196de11a1f2a1de1dd5434968b0d0de, including identities, original response, both quote IDs, terms and time. Kept 326 contracts on 174 games, 35 dates and 28 captures. One observation per physical game within each market. No cross-market pooling or substitution. Pregame price and input checks passed. Forecast issuance remains unverified.

## Findings

The table shows minimum and maximum mean model log loss minus reference log loss across all three forecasts and all three methods. Negative values favor the forecast. The final column gives the largest change in a market probability relative to proportional normalization.

| 2024–25 outcome | Games | Linked groups | Difference range | Max shift, percentage points |
|---|---:|---:|---:|---:|
| Home win | 90 | 8 | −0.00469 to −0.00162 | 2.214 |
| Home −1.5 | 54 | 8 | +0.00204 to +0.01272 | 1.255 |
| Over 6.5 | 27 | 6 | +0.01208 to +0.01457 | 0.212 |

On moneyline the market put 54.26% to 54.52% on the home side on average. Home teams won 48.89%. The unchanged anchor beat each market reference even when any single linked group was excluded. Its proportional difference was −0.00468 with a 95% interval of −0.02476 to +0.01539. The two adjusted models changed direction under some group exclusions. In 2023–24 (73 ML, 41 PL, 41 OU), only one sign reversed. For the anchor on home −1.5, the difference was +0.00283 proportional, +0.00060 additive and −0.00059 power. Treat this season as descriptive.

Preserved calendar weeks linked by shared responses. Applied the G/(G−1) variance correction and two-sided t inference with G−1 degrees of freedom. Only six to eight groups per test limit precision. The smallest raw p was 0.3864. All 27 Holm-adjusted values were 1. The comparisons share games and prices. No result establishes equivalence or warrants promotion. Bisection residuals were at most 4.45e−16. Independently verified power roots, scores, omitted groups, intervals and raw probabilities. Reproduced all nine original proportional tests before expanding the correction.

| Evidence | Rows | SHA-256 |
|---|---:|---|
| [Inputs and references](../reproduction/nhl-2026-12-04/anchor_margin_pairs.csv) | 326 | eb1b97c7a075d85f348e9815994ae296a219694ab4a06aefa74bd5be2a1defef |
| [Probability shifts, bias, Brier and log loss](../reproduction/nhl-2026-12-04/anchor_margin_summary.csv) | 18 | d4973128eecd53e9641940fbbb5c0847ee550223b752f63ede161a2138c9d277 |
| [Paired comparisons](../reproduction/nhl-2026-12-04/anchor_margin_comparisons.csv) | 54 | 3090a2f302c04a31ca3523cb35a095f9ddcc4beefc554c8ffced020f440ed3f0 |

## Registry and live checks

The original market_coverage_registry.py correctly stopped at a changed inventory. The SQLite file changed from 9b7eb0f1a65c14479994e6fed813147a44bfc28c90f111a1b0a6daf3c234237e in the afternoon to 7b1a6b7ffaf12d2a8dc36347b05cbc762e52aafb417af41a72462215fee7ad96 in the evening. Both checks found the same 2,080 registered market/model objects through 22:30:35.420761 UTC. [Read-only dated audit](../reproduction/nhl-2026-12-04/registry_dec29_2230.py) reverified every chunked object against size and digest. Recovered the previous 2,043-object inventory 8d4caf851bb55c078ab42839cb850a87411ce655f2396ab462a49eafbc50ece5 and 3,901 payloads, with only the known generator hit. All 37 additions were NBA registrations. No hits in 66 additional payloads. Combined inventory 91e3f64a8b0f748fb1244d361018ca5845504216caabe6417df9276759820ef8. The signature screen cannot exclude differently named or encoded material. No original frozen v0.1 routing rules or verified historical issuance cohort. Replay and discovery remain blocked.

[Detailed prospective checks](2026-12-29-nhl-prospective-watch.md) cover the 4:35 and 8:11 p.m. checks. No checks documented between them. All nine games underway have [official start reports](../reproduction/nhl-2026-12-04/dec29_starts_0211.csv), ledger SHA-256 d9bd4b463f4ba22de76ae3b7f8dfc9f409622dbdc0a2c4910d89a70acd80219e. All pairs had independent pregame evidence. Outcomes remain sealed. Next check Philadelphia at Seattle and Toronto at Anaheim, then the five December 30 games. Next research task is the [single-club influence check](2026-12-29-nhl-anchor-club-protocol.md).

## Reproduction

From docs/research/reproduction/nhl-2026-12-04 with private evidence mounted, run the following. The nine margin checks and three start checks passed before saving the respective reports.

```powershell
python anchor_market.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs"
python price_origin.py
python market_coverage.py
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python -m unittest test_anchor_margin test_dec29_clock test_market_coverage -q
python anchor_margin.py --save
python dec29_clock.py "$HOME/Documents/ChatGPT/Gambling/outputs"
```

Seven market coverage checks passed. Root unittest discovery in tests for *pre2023*.py and test_nhl_run_pins.py passed 4 and 11 checks respectively.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 858 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 8:16 p.m. Central.
