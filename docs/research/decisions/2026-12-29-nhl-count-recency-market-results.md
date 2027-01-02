# NHL totals at archived Bovada prices and Grand Salami capture audit

December 29, 2026, from 3:29 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 327d516e373434a343bcb419dc003a2023c3d04e, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Seasonal adjustments brought average Over probabilities closer to the realized rate but worsened game-by-game log loss.** Retain all existing probability authorities. No evidence here supports promotion or a betting tier.

## Which games were comparable?

Consulted the [Gambling cleanup and model progress conversations and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Followed the [fixed market protocol and pinned sources](2026-12-29-nhl-count-recency-market-protocol.md) and [NHL-COUNT-TIE research v1 definitions](2026-12-29-nhl-count-recency-protocol.md). Reproduced 2,798 forecasts and 1,368 multiplier records against [historical prior-only fits, original development roles and NHL club finals](2026-12-29-nhl-count-recency-results.md). Rechecked the [Bovada quotes](2026-12-29-nhl-edition-market-provenance.md), line, prices, identifiers, response hashes and result availability at each archive capture. Historical capture and later archive retrieval times are distinct. No substitute editions.

Of 218 selected boards, 21 in season ending 2023 were history only. Of 197 across the two evaluation seasons, 34 failed the timing requirements. The remaining 163 games span 27 response hashes, 30 dates and 19 Monday-start weeks from November 28, 2023 through June 4, 2025. Season ending 2024 supplied 73 development games and 2025 supplied 90 already inspected holdout games. This is exploratory. The historical reconstructions do not demonstrate pregame issuance.

## Market calibration and uncertainty

77 Overs in 156 decisions (49.36%). Use conditional probabilities excluding pushes for binary Brier and log loss. Three-way log loss includes all 163 games. Lower losses are better. Two prices alone do not identify market push probability.

| Method | Mean Over | Brier | Binary log loss | Three-way log loss |
|---|---:|---:|---:|---:|
| Bovada, proportional margin removal | 50.12% | .251054 | .695264 | unavailable |
| EXP expanding tie parent | 50.35% | .250774 | .694731 | .805850 |
| PRIOR previous season | 49.77% | .252799 | .698777 | .809713 |
| POOL prior and current | 49.55% | .252630 | .698432 | .809389 |
| DECAY60 60-day weighting | 49.11% | .252128 | .697428 | .808451 |

DECAY60 binary loss exceeded market by .002163 (95% interval −.012833 to +.017160) and EXP by .002697 (−.002056 to +.007449). It slightly improved on EXP in 69 decisions in season ending 2024 (.698720 vs .699818) and fell behind in 87 in 2025 (.696403 vs .690697). Both splits have fewer than 12 weeks. All adjustments beat EXP narrowly on half-lines and trailed market there. They lost to both on whole lines. Six pushes occurred at six in 68 games, one at seven in five games. EXP expected 7.50 and 0.96 respectively. All methods assigned zero push probability on half-lines.

For the 40 games with market probability at least 52%, actual Over frequency was 10.24 percentage points below market. DECAY60 reduced the forecast by only 1.26 points on average. Its calibration slope was −.039 versus +.332 for EXP. The two lower bands had realized frequencies above market. Small group sizes and previously inspected outcomes limit interpretation.

Paired game losses use one row per physical game, intact weeks, G/(G−1) adjustment and t intervals with 18 degrees of freedom. Omitting any single week left all parent comparisons unfavorable. Each market comparison could reverse. Four nominal losses against EXP for PRIOR and POOL failed Holm correction across nine tests (minimum adjusted p=.209). No reliable improvement.

[Predictions](../reproduction/nhl-2026-12-04/count_recency_market_predictions.csv) · [Metrics and splits](../reproduction/nhl-2026-12-04/count_recency_market_metrics.csv) · [Market bands](../reproduction/nhl-2026-12-04/count_recency_market_bins.csv) · [Pushes](../reproduction/nhl-2026-12-04/count_recency_market_pushes.csv) · [All paired tests](../reproduction/nhl-2026-12-04/count_recency_market_tests.csv)

## Grand Salami evidence

Verified [54 original market sides](../reproduction/nhl-2026-12-04/gs_recency_sides.csv) across nine archived Bovada events before the earliest league start. Matched [all 86 member games](../reproduction/nhl-2026-12-04/gs_recency_members.csv) to the same response, all three game markets and the result timing audit. Eight regular-season dates cover 84 games and April 25, 2024 covers two playoff games. May 17, 2022 is outside these seasons.

On December 27, 2024, Colorado at Utah (2024020564) shares the 21:59:46 UTC capture with the direct Grand Salami. The selected single-game edition is from 22:20:26 UTC. Line and terms match, but use each in its own study. The single-game edition remains unchanged. This verifies coverage only. Native forecast issuance and settlement remain unverified. The [next protocol](2026-12-29-nhl-gs-count-protocol.md) evaluates three full distributions against official scores without pricing those boards.

## Verification and constraints

From [the reproduction directory](../reproduction/nhl-2026-12-04/count_recency_market.py), ran `python count_recency_market.py C:/Users/jberg/Documents/ChatGPT/Gambling/outputs` and [the Grand Salami audit](../reproduction/nhl-2026-12-04/gs_recency_clock.py) via `python gs_recency_clock.py C:/Users/jberg/Documents/ChatGPT/Gambling/outputs`. The first market run halted before output because integer eligibility flags were compared to text. Normalized validated binary values and tested rejection of unknown, inconsistent and duplicate records. The same 163 qualified. Repeat runs reproduced all output hashes. Predictions SHA-256 afc3baf44463d1278f387b71d2d4c9e805dff297dae571695fbb89c6a6fbffd9. Grand Salami sides 3b92ef908aa847496357aa6891866437e6420611051605ac26570ae2028e5147 and members 5d142367dfee9d730724835ca627a7b630f3abc7e0f09f2023c4e6a638ba5d12. Ran `python -m unittest test_count_recency_market -v` and `python -m unittest test_gs_recency_clock -v`, three tests each.

The [3:29 a.m. check](2026-12-29-nhl-prospective-watch.md) found 0/11 native pairs today and five overall. Prospective outcomes remain sealed. The original v0.1 registry including boundary, missing-value and dispatch rules and pre-quote forecast evidence remain unavailable. Frozen replay and dependent segment discovery stay blocked. No EV, sizing, actual P&L, application or authorization changes.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 198 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. All final checks passed after correcting the eligibility flag type. Verification completed at 3:38 a.m. Central.
