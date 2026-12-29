# NHL moneyline and puck-line training editions and probability replay

December 28, 2026, 11:01–11:08 p.m. Central. PR #80 base 444520d91fd332358e0afae5222b7bd3fe47d1e2 and main a49a4a255f3df1a775e8b55cc466081980d8decd.

## Original forecasts

The four archived SegmentChampion paths reproduced **9,046 forecasts** for 4,198 distinct games in 2022–23 through 2024–25. Values below compare reconstructed probabilities to stored probabilities. They measure implementation agreement. They do not measure predictive accuracy.

| Historical path | 2022–23 selection | 2023–24 validation | 2024–25 historical test | Maximum absolute error |
|---|---:|---:|---:|---:|
| Home moneyline, structural | 1,400 | 1,400 | 1,398 | 1.011 × 10⁻¹⁰ |
| Home −1.5, structural | 1,400 | 1,400 | 1,398 | 9.950 × 10⁻¹¹ |
| Home moneyline, quoted price | 301 | 0 | 37 | 4.926 × 10⁻¹¹ |
| Home puck line, quoted price | 300 | 0 | 12 | 4.999 × 10⁻¹¹ |

The original price tracks have no 2023–24 validation rows. The original 2022–23 selection used that season's outcomes. The later master cannot retrospectively supply an original forecast. Among the 218 games with verified Bovada boards, the two available moneyline and two puck-line price rows all miss at least one quoted price or the line. [Board comparison](2026-12-29-nhl-all-price-track-reconciliation.md)

## What changed in the later master

The [Gambling project training sources](2026-12-29-nhl-original-training-sources.md) identify the V3 master and its SportsbookReview reconstruction. Both editions cover 6,551 unique game IDs from January 13, 2021 through June 17, 2025. Dates, ordered teams, season and analysis week agree. Compare numeric terms only after matching the game and market. Each pair below meets its edition’s archived eligibility flags.

| Market | Original | V3 | Added | Original rows with new source | Original rows with new line or price |
|---|---:|---:|---:|---:|---:|
| ML | 2,681 | 6,545 | 3,864 | 340 | 317 |
| PL | 2,653 | 2,661 | 8 | 0 | 0 |

No original eligible pair was lost. On 23 ML rows the same prices appear under a different source. All eight PL additions came from closing records with unspecified bookmaker. The paired side provenance labels agree within each V3 ML and PL row, including rows where field auditing was outside scope. Equal labels alone cannot demonstrate quote timing. The [separate totals issue](2026-12-29-nhl-price-totals-replay.md) affects a different market.

## Reproducing the six-book selection rule

The V3 observation ledger has 28,604 distinct observation IDs. All 4,197 selected direct ML pairs matched on event ID, ordered teams, date, sportsbook, URL, page hash and both prices. Of those, 4,176 selected the latest retained pair and 21 fell back to opening prices. The observations are from final game pages. The ledger’s pregame-consistency filter measures price proximity and cannot establish a capture time. No raw bookmaker delivery was inferred. The separate seven additional ML rows came from the unspecified-book closing archive.

The date and teams for Islanders at Jets on February 26, 2023 agree, but the selected BetRivers entry MO-SBRWEB-269484-BET_RIVERS_CO-MONEYLINE lists 20:00 UTC. The schedule lists 20:30 UTC and the official start was 20:39 UTC. Flag this single scheduled-time disagreement for any time-based comparison. [NHL Game Summary 0949](https://www.nhl.com/scores/htmlreports/20222023/GS020949.HTM)

The original selector considers paired American prices of absolute magnitude at least 100 with implied probabilities summing to 0.98–1.25. Latest pairs must fall within 0.08 of the cross-book median opening home probability after proportional normalization. Fewer than two survivors triggers the opening fallback. It chooses the candidate closest to the median, with ties resolved in order DraftKings, FanDuel, BetMGM, Caesars, bet365, BetRivers. The original floating-point calculation reproduced every book and edition choice.

Holding the retained books fixed and computing only the median and distances with exact fractions changes the tie-break result for **818 of 4,197** selections. The counts are 287 in 2022–23, 265 in 2023–24 and 266 in 2024–25. Every original selection is still an exact nearest candidate. In game 2022020460 the two central prices imply 40.0908% (BetMGM) and 38.4033% (Caesars) for the home side after removing margin. Their distances are mathematically identical. Floating-point comparison chose Caesars. Applying the priority order to the exact tie would choose BetMGM. The 1.6875 percentage point gap is the largest observed difference. This sensitivity check preserves the frozen book choices. Any future revision of the tie rule requires its own version.

## Verification and limits

The [base replay](2026-12-06-nhl-feature-parity-and-weighting.md) was rerun with python base_fold_replay.py NHL_MODEL_CURRENT_AUTHORITATIVE.zip. Five folds gave zero failures across 65,510 base comparisons at 1e-8 tolerance. The two model scripts, raw schedule, clean master and base ledger are byte-identical across that release and the [pinned segment package](../results/2026-12-22-nhl-segment-archive-identity.json). Base ledger SHA-256 efbe22cf54d97d5c88ae32f216ab5df22988371716290c650eb4f64d9b22289b. V3 book ledger SHA-256 a09cb6ab0922afb225cb2112595bba50672807638cf215f1699482fed8243278.

Run python ml_pl_editions_replay.py NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip with local paths from the reproduction directory. [Calculation](../reproduction/nhl-2026-12-04/ml_pl_editions_replay.py) · [Season ledger](../reproduction/nhl-2026-12-04/ml_pl_editions_replay.csv) · [Regression checks](../reproduction/nhl-2026-12-04/test_ml_pl_editions_replay.py). Two runs agreed on LF-normalized SHA-256 d76553cdaa3530bd4af45cf07118e7e43a403fbf9a8c357ff34c065bde241801.

The calculation uses the verified base ledger and the original price population. Fit each hierarchical residual adjustment only on earlier seasons, with prior weight 100 and minimum cell size 50. Replay structural ML by phase, rating direction and strength gap, and structural PL by phase and forecast gap. Price anchors normalize the two implied prices. Price ML uses phase, price role and home odds band. Price PL uses phase, handicap role and forecast gap with reversed away handicap. Check each saved fit cutoff, anchor, line, cell count and adjusted forecast. The final test season contributes no residuals. The 2024–25 historical validation labels and native prospective outcomes remain sealed for performance testing.

Python unittest discovery passed 12 tests in docs/research/reproduction/nhl-2026-12-04 (test_*.py), 34 in scripts/research (test_nhl*.py) and two in tests.test_nhl_base_fold_replay. The synthetic checks cover tie-breaking, opening fallback and home-side orientation. No return, holdout performance, statistical significance or promotion was assessed. Clustering and multiplicity apply to subsequent outcome comparisons. The missing original v0.1 dispatch, complete dated rules and pre-quote forecast receipts still block frozen replay and discovery. Next check original ML/PL contract dates against the recovered training workbooks for additional independently timed delivery evidence.
