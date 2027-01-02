# Neither PL V1 challenger consistently improved on Anchor or the market

December 29, 2026 from 3:11:50 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 2cc6a7b289a0e7aff2b552797f1413ee6bde6ae0. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Keep Day-0 as champion.** The two historical puck-line challengers changed rank between seasons. Both narrowly beat the market on the 54 matched games in 2024–25. Either lead could reverse by removing a single calendar week. When limited to the 46 games priced within 24 hours, the market had the lowest log loss. The restricted sample changes which games are included. It cannot establish a timing effect.

## What changed since the source audit

The [previous run](2026-12-29-nhl-pl-v1-results.md) established which forecasts and lines were comparable. This run executed the [prespecified comparison](2026-12-29-nhl-pl-v1-validation-protocol.md), SHA-256 422ee5731d1a1f72cead471024f0b1f5fd86adae02a4d431a1c3d71952776d49. We revisited [Gambling's dataset cleanup and model progress threads and the archived NHL Model](2026-12-29-nhl-original-training-sources.md). The exact title NHL Data Clean remains unconfirmed.

The 2022–23 specification season is excluded. The original research used 2023–24 for forward validation and inspected 2024–25 as its test season. Both are historical here. Used only prior-season fits and calibration, verified the pregame feature histories, compared the physical game ID, date, ordered sides, phase, UTC start and official scores with the retained master and both club records. Home winning by two or more is a cover. No new fit or forecast. No verified original issuance time. All prospective outcomes remain sealed.

The [frozen forecast trace](../reproduction/nhl-2026-12-04/pl_v1_trace.py) rechecked the original PL V1 release, V9 copy and all 1,398 test records. V1 scores SHA-256 4c26563dbaa1c8a802913c16c18e523218ef3c0045766c024d216d627da36748. Walk-forward probabilities d79c2470637b94667948698c4dabd824ee230636d16ea4121b34d651aadcf902. [Signed-line ledger](../reproduction/nhl-2026-12-04/pl_v1_captures.csv) 191f6bc25c824234596b06901faa9dd814a3e053fd89f6d349ef92d25de74eff. Each selected Bovada full-game home −1.5 and away +1.5 pair had to pass the original input and pregame screens with matching event, market, outcome and price IDs. Normalized the two implied probabilities to sum to one. No alternate quotes or reconstructed V2/V3 selections. The full comparison does not use prices.

## Forecast accuracy

Mean natural-log loss, lower is better. [Full metrics](../reproduction/nhl-2026-12-04/pl_v1_validation_metrics.csv) include calibration error and Brier scores.

| Season and sample | Covers / games | Anchor | OffsetLinear | GradientResidual | Bovada, margin removed |
|---|---:|---:|---:|---:|---:|
| 2023–24 full | 464 / 1,400 | .620200 | .621674 | .618044 | — |
| Matched | 20 / 41 | .714778 | .730993 | .718368 | .711951 |
| Within 24 hours | 20 / 40 | .723105 | .739360 | .727624 | .720260 |
| 2024–25 full | 500 / 1,398 | .643590 | .642772 | .647391 | — |
| Matched | 18 / 54 | .698729 | .685772 | .683335 | .686005 |
| Within 24 hours | 16 / 46 | .723092 | .709558 | .704771 | .703529 |

Across the 1,398 games, home teams covered 35.77%. Anchor averaged 36.29%, OffsetLinear 32.88% and GradientResidual 32.49%. Their Brier scores were .225981, .225581 and .227580. In the matched 54, home teams covered 33.33%. The same models averaged 42.40%, 38.44% and 37.84% against the market's 40.00%. All four overestimated covers. The 41 earlier matched games had the opposite calibration direction. Coverage was only 41/1,400 and 54/1,398. Do not generalize the market comparison to the full schedule.

## How uncertain are the differences?

[Four primary 2024–25 comparisons](../reproduction/nhl-2026-12-04/pl_v1_validation_tests.csv). One paired difference per physical game. Negative favors the challenger. Monday-week cluster variance uses G/(G−1), with two-sided individual 95% t intervals on G−1 degrees of freedom. Holm controls the four-test family at 5%. The earlier season and 24-hour screen are descriptive only.

| Challenger vs baseline | Mean difference | 95% interval | Raw p | Holm p | Weeks whose removal leaves challenger behind |
|---|---:|---:|---:|---:|---:|
| OffsetLinear vs Anchor | −.000818 | −.005829 to +.004192 | .7424 | 1.000 | 2/37 |
| GradientResidual vs Anchor | +.003800 | −.003142 to +.010743 | .2743 | 1.000 | 37/37 |
| OffsetLinear vs market | −.000233 | −.032971 to +.032506 | .9871 | 1.000 | 4/8 |
| GradientResidual vs market | −.002670 | −.044595 to +.039255 | .8845 | 1.000 | 2/8 |

Only [eight weeks](../reproduction/nhl-2026-12-04/pl_v1_validation_weeks.csv) in the test market sample, below the 12-week caution threshold. The largest supplied 13 games. [Twelve responses](../reproduction/nhl-2026-12-04/pl_v1_validation_responses.csv) supplied up to ten games each and none crossed weeks. The intervals allow meaningful gains and losses. No promotion, new tier, cash inference, sizing or application change.

## Evidence outstanding

The [3:12 p.m. watch](2026-12-29-nhl-prospective-watch.md) still has 11/11 December 29 pairs before the 6 p.m. Central starts and 16 across two dates. SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. No new registry from the two local changes, targeted Drive lookup or 2,043 objects and 3,901 payloads in the registry audit. The earlier generator remains distinct from the [October 7 proposal](2026-12-29-nhl-october-registry-delivery.md). Original rule bytes, endpoints, missing-value treatment, precedence and verified pre-price forecast issuance remain unconfirmed. Leave v0.1 replay and dependent discovery blocked. Next [separate sample changes from changes in the price of the same contract](2026-12-29-nhl-pl-v1-timing-protocol.md).

## Reproduction

From [the reproduction directory](../reproduction/nhl-2026-12-04/pl_v1_validation.py) with original evidence in place, run the [source commands](2026-12-29-nhl-pl-v1-results.md) and the following.

```powershell
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python -m unittest test_market_coverage -q
python -m unittest test_base_training test_champion_binary_audit test_early_quotes -q
python pl_v1_trace.py --save
python -m unittest test_pl_v1_validation test_pl_v1_trace test_structural_calibration -q
python pl_v1_validation.py --save
```

The focused tests passed 7, 25 and 21 checks respectively. Four pre-2023 and eleven run-pin tests passed. Initial comparison stopped because one start timestamp was parsed as text in one ledger and an integer in the other. Verified exact integer equality for all 95 games and compared those fields as integers. No eligibility or value change. A separate NumPy recalculation of losses, Brier scores, paired differences, standard errors and week omissions agreed within 2.23 × 10⁻¹⁶. All four CSVs reproduced byte for byte.

| Output | Rows | SHA-256 |
|---|---:|---|
| Metrics | 22 | cfc5f3057904798a0d2b79a3d90533eab0ec6aedfa1c3541d8d2dee49b270371 |
| Tests | 4 | 2f39a545375312d7e170107e9d3ad8c09f859a5f377d0a99c77ae1ab9b53e8dc |
| Weeks | 90 | a8fc968adaf9cdb739e93dbf7a391eed06e8c51466921ef2f7ddc71b7f76c5cf |
| Responses | 23 | 890eb33b4967b8ceb39a54e78a3fcfd5c60dc5236fbbe000bce425790535b6ad |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 743 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 3:19 p.m. Central.
