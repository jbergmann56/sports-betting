# Week 8 had lower average ranked error in 63 December games

**Keep Day-0 as champion.** The [predeclared comparison](2026-12-29-nhl-week8-editions-protocol.md) spans just two previously examined calendar weeks. Week 8 lost its moneyline advantage in the second week. Its puck-line advantage in that week disappeared on the refreshed sheet. On totals, Day-0 had lower log loss in both pooled editions.

December 29, 2026. Research base 80902bfedf4acc34e467da6a53d2a19be76ad22c, main a49a4a255f3df1a775e8b55cc466081980d8decd. Read-only SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. [Original training review](2026-12-29-nhl-original-training-sources.md) distinguishes the archived Legacy SegmentChampion (research) from Day-0 ML, PL and OU V1 dated October 25. No shadow models. No independent binary replay, live issuance or price eligibility established.

## One paired score per game and market

Lower is better. Differences are Week 8 minus Day-0. Use home ML, home PL and Over. The ranked error averages squared win and loss indicator errors. It equals binary Brier without pushes. Full Brier sums all three squared errors. Natural log loss uses the probability of the observed class. The two week columns also give the two possible leave-one-week-out estimates. December 3–5 contributed 28 games, December 14–18 contributed 35.

| Edition | Market | Day-0 ranked | Week 8 ranked | Difference | First week | Second week | Full Brier difference | Log loss difference |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Original study | ML | .229314 | .227106 | −.002209 | −.011025 | +.004844 | −.004417 | −.005340 |
| Original study | PL | .244541 | .241932 | −.002609 | −.005407 | −.000370 | −.005218 | −.005543 |
| Original study | OU | .248559 | .246566 | −.001994 | −.001920 | −.002052 | −.000547 | +.010976 |
| V11 refresh | ML | .229562 | .226851 | −.002711 | −.011025 | +.003940 | −.005422 | −.006430 |
| V11 refresh | PL | .244867 | .243279 | −.001588 | −.005407 | +.001467 | −.003177 | −.003490 |
| V11 refresh | OU | .248556 | .246519 | −.002038 | −.001920 | −.002131 | −.002301 | +.004575 |

[Each game and observed class](../reproduction/nhl-2026-12-04/week8_editions_games.csv) · [Daily, weekly and pooled scores](../reproduction/nhl-2026-12-04/week8_editions_metrics.csv). Both editions cover the same 63 IDs. Chicago at Ottawa on December 18 was absent from the remaining slate and is UNSCORED across all three markets. No other exclusion. Do not treat the two editions as independent.

## What changed on December 16

The [five delivered manifests and eight V11 receipt paths](../reproduction/nhl-2026-12-04/week8_editions_sources.csv) account for 43 and 35 games, with 15 overlapping. All manifest inputs matched. Receipt and audit checks, ordinal SQLite chunks, ordered teams, official IDs, native file identities, prior team histories and exclusive cutoffs passed. December 14 had duplicate outputs. V11 marks one edition on each of December 16 and 17 superseded. The five-date historical study used the earlier December 16 file. Retain it for the primary reproduction. For sensitivity, replace both models together with the V11 selection. The delivered display file exists in the original folders. It is absent under the V11 native scoring path, where the comparison uses the two archived native files.

- December 15 was identical across all 66 sides. On December 16 the event identifiers matched, 22 of 24 side prices and 22 forecast vectors per model changed. All four games had changed feature records. The Rangers and Islanders each gained a December 15 result in the refresh. A shared cutoff label alone cannot establish equal history.
- Rangers at Flyers moved from 5.5 to 6. Six goals changed the Over grade from win to push. Total pushes rose from two to three. In an **additional descriptive check** on the other 62 totals, ranked differences were −.001676 and −.001660. Full Brier differences reversed to +.000143 and +.000175. Log differences remained positive at +.011872 and +.011812. No causal attribution to prices or history is possible.
- [Side-level audit](../reproduction/nhl-2026-12-04/week8_editions_overlap.csv) preserves the recorded win, loss and push strings in that order, source event labels, prices, lines, changed fields and row hashes. Blank ML lines are intentional. All Week 8 quote modification times were missing. Saved price fields identify matching terms only. No timed bookmaker cohort, EV or cash result follows.

## Verification and next step

From the [reproduction folder](../reproduction/nhl-2026-12-04/week8_editions.py) ran `python week8_december_paired_ml.py "$HOME/Documents/ChatGPT/Gambling/outputs"` then `python week8_editions.py --save` twice. Four output hashes repeated. Reproduced 36 rounded [moneyline](2026-12-19-nhl-week8-paired-ml.md) and [PL/OU](2026-12-19-nhl-week8-pl-ou.md) window statistics and all 105 [V11 away-side and Over](2026-12-26-nhl-week8-three-market-loss.md) pairs within 1e-12 before pooling. Six [focused checks](../reproduction/nhl-2026-12-04/test_week8_editions.py) passed via `python -m unittest test_week8_editions -q`. From root `python -m unittest discover -s tests -p "*pre2023*.py" -q` passed four and `python -m unittest discover -s tests -p "test_nhl_run_pins.py" -q` passed eleven.

Ran `python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite`. The 2,043-object [screen](2026-12-29-nhl-market-coverage.md) reproduced unchanged. v0.1 remains blocked pending original release, interval, missing-input and dispatch rules. No discovery, new tier, sizing, authorization or application change. Two historical weeks cannot support reliable clustered inference. [Pregame check](2026-12-29-nhl-prospective-watch.md) confirmed 11 of 11 pairs today under NHL_V11_BETSHEET_AUTHORITY_20261128. Leave all 16 sealed through the watch. Next [compare the three totals forecasts on the same historical games](2026-12-29-nhl-december-three-model-protocol.md).

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 570 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 12:29 p.m. Central.
