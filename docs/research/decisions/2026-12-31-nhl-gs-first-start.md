# Grand Salami home wins with game-specific prices limited to the first start

**Only 12.9% of the historical Brier improvement over a fixed home-win rate survived.** Removing game-specific inputs for 2,553 later games raised Brier error from 0.225964 to 0.240816 over 507 decisive dates. The fixed rate scored 0.243013. On log loss, 12.1% of the improvement survived. Full grouping beat first-start grouping in every season and every weekly omission. In 2023–24 even the fixed rate beat first-start grouping.

This test removes all price information for later games, including information that might have been available early. It cannot separate price movement from matchup information or prove look-ahead. Even the earliest games lack verified simultaneous price receipts. A deployment comparison needs a timestamped pre-slate snapshot for every game.

## Historical comparison

Followed the [plan recorded before this run](2026-12-31-nhl-gs-scheduled-starts.md#next-sensitivity-check), SHA-256 62d15a0c4990b9871c04ec0a49c875b76675af31c12f606839cb2a66d4d6d007. NHL-GS-FIRST-START-2Y-v1 retains the NHL-GS-MARGIN-2Y-v1 price group for all 1,187 games sharing the earliest scheduled instant on their date. Each later game contributes the same pooled margin distribution from its two training seasons. The sum of independent integer margins yields the home-win probability conditional on a non-tie. The fixed benchmark uses the share of home wins on decisive training dates. The pooled benchmark ignores every price group.

Each date has equal weight. Differences below subtract the named reference from the first-start score. Negative favors first-start grouping. The fraction retained is the fixed score minus the first-start score divided by the fixed score minus the fully grouped score, calculated on unrounded values.

| Season | Dates | Later games / total | First-start Brier | vs full | vs pooled | vs fixed |
|---|---:|---:|---:|---:|---:|---:|
| 2022–23 | 164 | 811 / 1,220 | 0.244607 | +0.015706 | −0.002388 | −0.003803 |
| 2023–24 | 174 | 872 / 1,268 | 0.246567 | +0.020403 | +0.001549 | +0.001962 |
| 2024–25 | 169 | 870 / 1,252 | 0.231216 | +0.008309 | −0.001691 | −0.004919 |
| All | 507 | 2,553 / 3,740 | 0.240816 | +0.014852 | −0.000805 | −0.002196 |

| Season | First-start log loss | vs full | vs pooled | vs fixed |
|---|---:|---:|---:|---:|
| 2022–23 | 0.682573 | +0.034160 | −0.004571 | −0.007459 |
| 2023–24 | 0.686619 | +0.043780 | +0.003343 | +0.004298 |
| 2024–25 | 0.655051 | +0.016178 | −0.003584 | −0.010232 |
| All | 0.674788 | +0.031468 | −0.001526 | −0.004348 |

## Chronology and checks

Consulted [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md) for the master, original roles and recovery limits. Replayed the stored [two-season fits](../reproduction/nhl-2026-12-04/gs_window_fits.csv) with the pinned V13 archive, direct V3 master and earlier derived moneylines. Kept the historical SportsbookReview multi-book prices, opening fallbacks, six Seattle derivations and the recorded disagreement for 2022020949. These data cannot verify aggregate Bovada odds, V14 production authority or returns.

[Training windows and exclusion ledger](2026-12-31-nhl-gs-prior-rate.md#chronology-and-exclusions) use the two preceding regular seasons ending May 1, 2022, April 14, 2023 and April 18, 2024 respectively. The first window includes shortened 2020–21. Evaluation uses 2022–23 and 2023–24 development and the previously inspected 2024–25 holdout. From 3,936 regular-season games, three incomplete dates removed 25 games on December 17, 2022, January 18 and March 29, 2024. Of 536 complete dates, 29 tied. No postseason or native prospective outcomes entered.

The full and pooled predictions reproduced exactly on 507 dates. All 28 dates without later games matched full grouping exactly. A second floating-point convolution matched integer win and tie probabilities within 1e−12. All three reference scores reconciled on both metrics for each season and each omission. The 84 checks remove one Monday-based week at a time within season, retaining the training distributions. First-start Brier minus full ranged from +0.00575 to +0.02249 and log loss from +0.01089 to +0.04824. First-start beat fixed on Brier in 28, 1 and 28 of the 28 omissions per season respectively. Weekly samples overlap and these ranges carry no confidence level. This prespecified sensitivity analysis involved no model selection, significance tests or search across thresholds. No promotion, sizing or operational change.

## Reproduction

See the [run report](2026-12-29-nhl-prospective-watch.md#december-31-first-start-sensitivity) for commands and source receipts. SHA-256 uses LF for repository text.

- [Calculation](../reproduction/nhl-2026-12-04/gs_first_start.py) c5871b699d69000291e129b9532d62d176ffb5d11969b566ee2b955068ac7938
- [Fixtures](../reproduction/nhl-2026-12-04/test_gs_first_start.py) 34808e168cb3908d2bad81ee8ea2bbb4611b3abd815b90259c8f50e234197533
- [Season scores](../reproduction/nhl-2026-12-04/gs_first_start.csv) fe12069c57b3b4cc683fa1cea0a5dd7f90683888af1af057b55fa41740425dc9
- [Daily probabilities](../reproduction/nhl-2026-12-04/gs_first_start_days.csv) c36664dc659d9511f1b44d56f58752e9ef28e96dd01b7b4e2e49a53f1ecc434b
- [Weekly sensitivity](../reproduction/nhl-2026-12-04/gs_first_start_weeks.csv) deb470ab392a9c53dae9113dd594c11cafa6ea1297a9e695ab57967da8e515e0

## Next comparison

To separate the effect of ordering from the number of games, first complete the complementary NHL-GS-LATER-ONLY-2Y-v1 calculation. Pool all games sharing the earliest start and group all later games. Keep the same 507 dates, stored distributions, three benchmarks, tie conditioning and 84 omissions. Verify exact agreement with pooling on 28 dates. Report Brier and log loss by season and split the full improvement over pooling by averaging each group's incremental improvement when added first and second. Check the two contributions sum to the total. Report entries per group and contribution per game as descriptive context only. No inference on the value of price timing without timestamped quotes.
