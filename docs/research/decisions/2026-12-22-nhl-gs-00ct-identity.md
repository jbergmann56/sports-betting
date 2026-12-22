# Grand Salami | Midnight addendum, December 22, 2026

`nhl-gs|2026-12-21|PR94|00-CT` · A1/A2 · P1 and P2 · one midnight receipt with supplementary evidence. Count once. The [night plan](../plans/2026-12-21-nhl-gs-night.md) and [standing reporting instructions](../plans/2026-12-03-nhl-grand-salami.md) remain in effect.

Verified #94 at b209beb8a3c340314dee861149e058a9515cea4e by report key and SHA-256. Its two checks passed. Read-only #99 at 6350d9f3638901e92e68f5efd7e2a0960911371b has the same Dec 21 handoff. Read-only #80 advanced three commits from 07c5327337fd6db48ddf3ce7ac60b7be87d88463 to b62f1378bb936416ccd6fee69ea777233dffd93d. The new November 14 V13 margin replay is relevant. The later registry scan at 04b47e629f6987b779d5a6120abb6cbd6692367c supplies no qualifying aggregate quote or issued V15 ledger. No new dates, external forecasts or outcomes scored. No repeat of the historical archive search.

## P1 | What can the November 14 replay identify?

Hypothesis: a published aggregate can confirm numerical consistency while leaving the original per-game inputs unidentified. Use #80's committed unrounded result as the input. The original training and fixture files were not independently rerun here. Its 2,621 regular-season games from seasons ending 2023 and 2024 generated five clipped away-margin histograms, each shrunk toward the pooled histogram with weight 100 in the denominator. The 14-game reconstruction was displayed on November 14 at 17:06:58.591 UTC before the scheduled 18:00 UTC start. The November 17 benchmark supplied later replay inputs. Original quote and exact feature capture times remain unverified.

Rechecked all eight published percentages at 0.01 percentage point and mean home margin +3.226113 at two decimals. For home minus away margin M, difference adjacent home cover probabilities at 0, 1.5, 2.5 and 3.5. Check complementary away sides at +2.5 and +3.5. The six bins below are nonnegative and sum to one within 1e-12.

| M | <0 | 0 | 1 | 2 | 3 | ≥4 |
|---|---:|---:|---:|---:|---:|---:|
| Reconstructed probability (%) | 34.9629 | 3.9182 | 4.0328 | 4.1069 | 4.1379 | 48.8414 |

Three winner states sum to one and two spread sides are complements. The eight percentages therefore impose only five independent probability constraints. The replay uses the same distribution within each bin and convolution is commutative. Holding bin counts (2,4,5,3,0) fixed leaves 14!/(2!4!5!3!) = 2,522,520 assignments of labeled games producing the same aggregate. Independently checked by choosing 2 of 14, 4 of 12 and 5 of 8. This is a mathematical count before enforcing any game-specific evidence. It does not count plausible historical quotes. Keep the replay as a numerical check only. It cannot identify the original October 25 contract or V15 release.

## P2 | Can a coherent but wrong pair pass?

Use the December 21 scheduled first start 19:00 UTC exclusive. Match the schedule hash and five IDs 2026020585–2026020589 to #94. The real source has history through Dec 20, 0/12 original times and incomplete same-book, direct authentication and settlement evidence. Exclusion unchanged. No actual prices used.

Synthetic design: one direct and five constituent pairs, all timestamps 18:59 UTC, feature cutoff 16:00 UTC, identical book, explicit official-time and refund rule. Fix independent reference tuples for event ID, total market ID, line and response identity. Use one synthetic response per pair. A different response here means a mismatch to the designated snapshot. The registered protocol permits separate authenticated captures with their own provenance within 300 seconds.

For each pair change one field on Over, Under or both sides together. Add 0.5 to the line or replace the identifier. Leave the reference and parent record unchanged. Compare the unmodified research validator with added side equality and with matching each side to its independently fixed tuple.

| Designed mismatch | Cases | Base accepted | Base + side equality accepted | Base + reference match accepted |
|---|---:|---:|---:|---:|
| One side | 48 | 48 | 0 | 0 |
| Both sides together | 24 | 24 | 24 | 0 |

The reference match is a controlled test using known truth. The base synthetic validator checks parent fields and side presence but does not inspect these supplemental fields. No production defect or incidence rate can be inferred. All methods passed the intact control and rejected five separate controls for book mismatch, capture at start, 301-second span, missing rule and missing member. Two deterministic runs agreed. These 72 cases have a different design from the midnight timing test and are not pooled with it.

## Decision and next task

For research admissions, verify each side against original source evidence specific to the event, market, line and snapshot. Preserve each release and forecast identity separately. No rule or application change. P0 needs authenticated receipt and readback. P1 needs October 25 original coverage, time and void terms or the exact V15-INDEPENDENT-POISSON issue ledger. P2 remains zero primary slates since the Dec 5 enrollment boundary. P3/P4 remain descriptive. P5 cannot advance. Integer-split versus market-sum Poisson Brier, log loss, calibration, intervals and returns remain unavailable. No operational or synchronization claim.

Next check new authenticated paired quotes and issuance evidence first. If absent, use newly available bin evidence to test whether any different five-bin count vectors also fit the published aggregate. Require the frozen bin distributions before attempting that enumeration. Do not repeat the same permutation argument.

## Pinned input SHA-256

- [2026-12-22-nhl-gs-00ct.md](https://github.com/jbergmann56/sports-betting/blob/b209beb8a3c340314dee861149e058a9515cea4e/docs/research/decisions/2026-12-22-nhl-gs-00ct.md) `cf529810e342dbb623028c96fe55737749d44fd68f82c8ac5165591f7f25b8e1`
- [2026-12-22-nhl-nov14-margin-replay.md](https://github.com/jbergmann56/sports-betting/blob/b62f1378bb936416ccd6fee69ea777233dffd93d/docs/research/decisions/2026-12-22-nhl-nov14-margin-replay.md) `73b557d1c65666ca149b05c4d883305c53b38aecf319c7fe1e2eb6a57db52332`
- [2026-12-04-nhl-grand-salami-paired-cohort.md](https://github.com/jbergmann56/sports-betting/blob/b209beb8a3c340314dee861149e058a9515cea4e/docs/research/plans/2026-12-04-nhl-grand-salami-paired-cohort.md) `9ec24c219d985c06536f4f8924664b4c9e3d43abc064efd576745274bf729812`
- [2026-12-22-nhl-nov14-margin-replay.json](https://github.com/jbergmann56/sports-betting/blob/b62f1378bb936416ccd6fee69ea777233dffd93d/docs/research/results/2026-12-22-nhl-nov14-margin-replay.json) `f24c1aa097e5a581ac1df4a5e8cc6b83e2c996b1a1f0e6d5aa497fbd720af399`
- [dec21_native_totals_schedule.csv](https://github.com/jbergmann56/sports-betting/blob/b62f1378bb936416ccd6fee69ea777233dffd93d/docs/research/reproduction/nhl-2026-12-04/dec21_native_totals_schedule.csv) `7e1ecff2f75fa9bf352850d1911ad80cc9d8c7e348b8f50b4c027a53a27e380e`
- [2026-12-21-nhl-plan-a-consolidated.md](https://github.com/jbergmann56/sports-betting/blob/6350d9f3638901e92e68f5efd7e2a0960911371b/docs/research/decisions/2026-12-21-nhl-plan-a-consolidated.md) `8312bd6dafa43bcba6a0e1d5d354b14f0f23ad52f3ee5c45afcdfd238b9f0450`
- [2026-12-21-nhl-gs-slate-audit.json](https://github.com/jbergmann56/sports-betting/blob/b209beb8a3c340314dee861149e058a9515cea4e/docs/research/results/2026-12-21-nhl-gs-slate-audit.json) `f6c78ea85d44ad2623bbea1cba78e75b3a4d9b8a8abe17fb023a9c5c964c7021`
- [nhl_gs_protocol_manifest_gate_20261221.py](https://github.com/jbergmann56/sports-betting/blob/b209beb8a3c340314dee861149e058a9515cea4e/scripts/research/nhl_gs_protocol_manifest_gate_20261221.py) `d618ba3c5ccdb271f5c86af219e453a9d98a3b14918488bfeab0675d84955f30`
