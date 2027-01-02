# Which earlier Day-0 fit can be identified for 2024–25?

Base 5165f46fcf5bddb853d35ad4929fff91fd7969bf. The preceding study found overlap with the later production rollout's training games. The same archive also has a separately identifiable retrospective season-forward research fold. Its stored generator groups by market, side and segment and constructs the 2025 test fold from season ending 2025, using controls with season ending strictly before 2025 for training. It uses the archived no-vig price as an input. This is a historical reconstruction and the archive does not establish that these parameters or forecasts were published before the evaluation games.

Verified all 22 groups' counts of earlier resolved training sides and 2025 test sides. The 2,766 archived prediction rows match the 2025 control identities one-to-one by game ID, market, side and segment. Each row has the calibration offset of its 2025 fold group at the stored precision. This audit did not refit coefficients, compare test outcomes, or validate historical prices.

| Market | All 2025-fold side rows | Verified 2024–25 Bovada games sharing an ID with a fold forecast |
|---|---:|---:|
| Moneyline | 2,624 | 87 of 92 |
| Puck line | 24 | 0 of 92 |
| Totals | 118 | 22 of 92 |

Of the 92 selected games, 87 appear in at least one market and zero have all three markets in the fold. Shared game identity does not establish a shared sportsbook response, total line, capture time, or pregame scoring. In particular the fold probabilities depend on the archive's input prices. Attaching those probabilities directly to a different verified Bovada snapshot would invalidate market-relative calibration. There is no basis here for replaying the original v0.1 rule family or assigning research tiers.

Run the [fold verifier](../reproduction/nhl-2026-12-04/november_rollout_2025_fold.py) with the private November 17 benchmark ZIP. It verifies the outer and rollout ZIP digests, emits the three input member hashes and joins to the checked-in v4 selection. The rolling fits have SHA-256 686b8193172b6a5a5cb8a69535d01b1ac48900ce8102013aa043567908eba608 and the prediction ledger has SHA-256 3b4500585e5eed85e6468efe72d37d681d323577fd373f5221d8c374f8ec4741. Controls SHA-256 and the distinct later production fit are documented in the [release audit](2026-12-19-nhl-november-rollout-training-overlap.md). No outcome-based selection, uncertainty interval or promotion applies. All 28 NHL research tests passed. Previously reported wider-suite exceptions remain open.
