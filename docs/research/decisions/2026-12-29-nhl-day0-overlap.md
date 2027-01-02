# Day-0 training exposure and the October 28 seasonal sample

December 29, 2026, from 5:01:43 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) started at 4121fa8ce3bc343b16226234d2d537bd7b099daa, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**The October 26 rollout trained on 204 of the 218 games in the verified Bovada archive.** The 14 absent IDs include 13 playoff games outside the rollout's regular-season population and Chicago at Buffalo on January 18, 2024 (2023020691), which lacks a paired training moneyline. None qualifies as an independent prospective test of a release created in 2026.

## Which records coincide?

Extended the [earlier 203-game check](2026-12-19-nhl-november-rollout-training-overlap.md) to 218 selected games, 46 additional game observations and both sides of all three markets. Rechecked [39 responses](2026-12-29-nhl-edition-blocks.md), timestamps, game and market identifiers and both price IDs before comparison. Matched game ID, date, ordered teams, season and original label against V13. Matched 9,236 season-end 2023–25 test sides in the expanded retrospective folds to corresponding rollout controls on those keys, side, stored source, price and group. The two uses of a row have different chronologies. The rolling study trained on earlier seasons only. The later rollout trained through season end 2025.

| Selected season | Games | In rollout, any market | ML controls / same terms | PL controls / same terms | OU controls / same terms |
|---|---:|---:|---:|---:|---:|
| 2022–23 | 21 | 20 | 20 / 2 | 2 / 0 | 2 / 0 |
| 2023–24 | 93 | 85 | 85 / 4 | 0 / 0 | 0 / 0 |
| 2024–25 | 104 | 99 | 99 / 4 | 0 / 0 | 22 / 10 |
| Total | 218 | 204 | 204 / 10 | 2 / 0 | 24 / 10 |

Same terms requires the same line on both sides and equal American price values on both ordered sides. For this identity check EVEN equals +100. Compare the original V13 recorded handicap or total, never its model-imputed replacement. Among 654 selected markets, 424 have no control, four differ by line, 174 differ on both prices at the same line, 32 match one price and 20 match both. The ten moneyline matches carry a SportsbookReview multi-book source. The ten totals matches carry a workbook source. Only two games had training controls for all three markets. Neither matched the full board.

Among 138 earlier market observations, 24 numerically match both sides and line, all workbook totals on 20 games. All ten matching selected totals also matched at an earlier time. This demonstrates why a numeric match cannot date the original observation. **Zero verified common receipts.** The training controls lack bookmaker response identity and verified capture time. No price was substituted, selected again or used for scoring. No historic fold probability was attached to a Bovada market. Keep [historical comparisons](2026-12-29-nhl-day0-forward-results.md) distinct from prospective validation.

## Seasonal fit reconstruction

Consulted [the Gambling cleanup and model progress chats plus archived NHL Model](2026-12-29-nhl-original-training-sources.md) and followed the [Gambling Model overview](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4) through October 28. Message fb4b49ce describes a 25-entry Phase 2 archive. Message acd437c5 repeats the same Library file ID and separately links the October 27–28 freeze. Message 1629d5e3 describes the post hoc 2025 inspection. The two packages serve different purposes. The dated freeze is available and its saved parameters were checked here. The original research archive remains unverified. The browser failed to initialize twice before opening the Library. The chat reader returned references only.

The 2,621 candidate games from the [prior V15 reconstruction](2026-12-29-nhl-v15-count-training.md) exactly equal the rollout's 1,311 and 1,310 moneyline game IDs for season ends 2023 and 2024. Of these, 105 also appear in the 218-game archive. The saved PL_C3_PREGAME_CONTEXT home and away fits have identical scaling parameters, with the same goal-mean scaling as the T2 and T6 totals fits. Three more covariate means and population standard deviations match to within 1e-10.

| Candidate transformation | Mean | SD | Stored moments agree |
|---|---:|---:|---|
| Twice recorded fair home probability minus one | 0.071464 | 0.247577 | Yes |
| Home minus away back-to-back indicator, then fill missing difference with zero | −0.106066 | 0.432605 | Yes |
| Fill each indicator before subtraction | −0.107211 | 0.434524 | No |
| Home minus away net goals per game over five games, missing difference zero | −0.057414 | 1.931066 | Yes |
| Same over ten games | −0.032950 | 1.549869 | No |
| Day-0 structural total forecast | 6.274993 | 0.497018 | No |

Stored raw goal mean and SD are 6.342152 and 0.133585. The Day-0 structural total therefore fails as a replacement, as did the [final V15 fitted vector](2026-12-29-nhl-v15-count-training.md). The archived market covariate was checked only as an existing training column. No prices were inferred or validated by this comparison. Moment matching is exploratory and cannot identify a unique feature vector. Preserve 2025 as inspected. No outcome analysis, inference, clustering interval, multiplicity test or promotion applies to these identity checks.

## Evidence and reproduction

The October 26 NHL_DAY0_THREE_MARKET_K200_PRIOR_THROUGH_2025 parameter file is byte-identical inside the [November benchmark rollout](2026-12-19-nhl-november-rollout-training-overlap.md) and [October 28 freeze](2026-12-29-nhl-oct28-seasonal.md). Confirmed 22 group counts on 20,470 sides. This file differs from the missing [October 7 v0.1 composite registry](2026-12-29-nhl-champion-registry-lineage.md). Its existence does not authorize the blocked replay. Original definitions, endpoints, missing-value behavior, dispatch order and verifiable pre-quote issuance are still required. No dependent discovery, tiers, live scoring, P&L, sizing or daily application changes.

| Input or result | SHA-256 |
|---|---|
| Day-0 saved parameters | 32461fb1adf0e3dfa8ede4e2109522f6b00465bd7f2c94b8bc2a181c28e42437 |
| Expanded controls | 4b6119a04f2b4129b4fda4e3511d5c5b3dc9b083ed5368cf2d52c42a28be8b15 |
| Fold rows | 3b4500585e5eed85e6468efe72d37d681d323577fd373f5221d8c374f8ec4741 |
| FITTED_PARAMETERS_RESEARCH.json | 8be20b9c854cf8875435135127431c04189823a3f9569f8b5ce71629cf95f0ba |
| Archived Bovada observations | c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb |
| [Membership by receipt](../reproduction/nhl-2026-12-04/day0_overlap_observations.csv) | 3822c4e60f4602dd1289abdc615ffc6e4460a67a8f2d6dbd5a5c312613f51a90 |
| [Per-season summary](../reproduction/nhl-2026-12-04/day0_overlap_summary.csv) | 84a2f8e87068e2bb02d6c09864ca054f8faae97f8becab4d50c6bfef551b444f |
| [Feature checks](../reproduction/nhl-2026-12-04/day0_overlap_context.csv) | a9a9f1edee3491e69c69e386c5d38a68d9902e6fef6ba7596f60ced7f0689a25 |

From docs/research/reproduction/nhl-2026-12-04 run the following. Two complete runs gave identical file hashes. Five focused tests passed.

```powershell
python day0_overlap.py "$HOME/Documents/ChatGPT/Gambling/outputs" "$HOME/Downloads"
python -m unittest test_day0_overlap -q
```

[December 29 check](2026-12-29-nhl-prospective-watch.md) at 5:02:04 a.m. Central found no new verified Day-0 OU V1 and V15 Conditional Count V6 pairs. The five enrolled pairs remain sealed. First starts at 6 p.m. Central. Next check Phase 2 archive access and trace the recorded seasonal inputs to dated game rows. Keep all future game checks active.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 263 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. No analysis or test failures. Library access failed as described above. Verification completed at 5:10 a.m. Central.
