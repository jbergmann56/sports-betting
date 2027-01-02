# Historical structural totals comparison v1

December 29, 2026, 2:47 a.m. Central. PR #80 base 44a7bd4. Fixed before fitting or grading the following two structural specifications. Previous analyses have inspected these historical games and results. This is an exploratory season-forward comparison. The [V15 Count V6 reconstruction](2026-12-29-nhl-v15-count-training.md) cannot serve as a held-out benchmark on the same training rows.

## Population and timing

Use the V13 historical master and the [original selected pregame Bovada boards](2026-12-29-nhl-selected-game-boards.md). Require the original archive checks, two main-market totals sides, same line, verified response identity, event and selection IDs, receipt before the original applicable cutoff, official ID, date and ordered teams. Preserve the distinction between complete-date and partial-date games. Keep one selected edition per game. Do not add the alternatives or fill missing prices. Use all eligible games from the 218 selected games across season ends 2023, 2024 and 2025. Report eligibility flow by season and original population.

For both teams verify the latest previous game in the season against the master and official schedule. Require all contributing past games to have finished before the selected receipt, using the [team-clock standard](2026-12-29-nhl-totals-receipt-replay.md). Flag openers and check the strength source season. Exclude unresolved identities, non-final results, unavailable required clocks and stale or future features with reasons. Keep features tied to dates and distinguish an information cutoff from authenticated historical model issuance. No admission to the frozen replay or the native holdout.

## Research specifications

- **NHL-COUNT-STRUCT-EXP-v1** uses all completed season ends from 2022 strictly before the evaluation season.
- **NHL-COUNT-STRUCT-ONE-v1** uses just the preceding season. For the 2023 targets both methods must agree. Treat 2023 as a descriptive check.

Use one row per physical game including playoffs. Target official total goals. Apply the first ten structural fields of the [Count fit](../reproduction/nhl-2026-12-04/count_v6_training.py) with no market features. Use per-training-fold median imputation, population scaling, Poisson regression with log link, unpenalized intercept and alpha 10. No tuning, clipping, model search or current-season coefficient updates. Current-season form features must use only prior games. Keep the forecast vector independent of evaluation scores. Preserve fold membership, input hashes, centers, scaling and parameters to allow exact replay. This is a new historical research comparison with no authority over probabilities, EV or sizing.

## Evaluation

Use archived main totals lines only to convert fitted goal distributions to Over, Under and Push by Poisson tails. Require valid complementary probabilities and exact zero push on half lines. For decisive games compare Over conditional on no push with the proportional no-vig Over probability at the original matched Bovada price pair. Include actual pushes separately for push calibration. Report binary Brier and natural log loss, mean probability minus observed frequency and calibration intercept and slope where estimable. Report the mean model-minus-market probability and realized-minus-market frequency in fixed market probability intervals below 0.48, 0.48 through below 0.52, and at least 0.52. These are calibration diagnostics only.

Primary tests pool the common decisive 2024 and 2025 games. Compare paired log losses of expanding versus market, one-season versus market and one-season versus expanding. Negative favors the first named comparator. Preserve one observation per game. Cluster by Monday-start calendar week, keeping dates intact. Use game-weighted means, G/(G−1) adjustment, two-sided t intervals with G−1 degrees of freedom and Holm at 5% over the three comparisons. Assign non-estimable tests p=1 for adjustment only. Report leave-one-week-out ranges. Flag fewer than twelve blocks as fragile. Show per-season, complete-date-only and partial-date-only results descriptively. Do not pool overlapping alternative comparisons as new evidence.

Keep v0.1 and dependent segment discovery blocked. No inference about placed bets, profit, release promotion or unobserved boards. No December–January native holdout outcomes.
