# NHL V3 training sensitivity protocol, version 1

Fixed December 29, 2026 at 06:00 UTC before running variant fits. Research base fcc2125cccb2a837e2d6f5f51b08d255abf2bb15. The [input audit](2026-12-29-nhl-v3-history-inputs.md) and [historical validation](2026-12-29-nhl-v3-ml-validation.md) were already known. This is exploratory. The historical validation season has been inspected.

Does changing the treatment of the documented training inputs affect later home-win probabilities or improve paired log loss relative to the archived fit and the market? Use the verified [V3 paths](2026-12-29-nhl-v3-full-replay.md) for BaseStructural, OffsetLinear, GradientResidual and MarketStructuralGBM. These four consume structural inputs. No specification search, model reselection, tiering, strategy returns, issuance or authorization.

Use the 2019–20 structural warmup, 2020–21 through 2022–23 training, and all 1,398 previously identified V3 paired moneylines in the 2023–24 validation season. One home-side observation per physical game. Do not grade or train on 2024–25 or the native prospective window. Use the historical paired market anchor in its own edition only. In each version, recompute each earlier season's structural predictions using only preceding seasons. Then fit the paired overlay on earlier eligible games. Check unchanged paths against the saved 2023–24 forecasts at 1e−8 before variant scoring.

| Research ID | Sole intervention in earlier training seasons |
|---|---|
| HIST | Restore the archived specification. |
| S1 | Exclude Winnipeg at Toronto, game 2020020682, whose source week references Net $. |
| S2 | Use elapsed regular-season weeks only for 2020–21. |
| S3 | Use elapsed regular-season weeks throughout training. |
| S4 | Exclude the 225 early 2021–22 games comparing teams from separate 2020–21 schedule groups. Keep Seattle and within-group games. |

Exclusions apply to structural and paired fitting. Retain physical games in rolling history. Week changes affect all week-driven features together. Leave all validation inputs, source prices and inclusion fixed. Recompute model-derived predictors at full precision. S4 measures exclusion sensitivity and changes sample size. It cannot isolate a causal schedule effect.

Use natural log loss. Positive changes mean worse. Test the four HIST paths against MarketAnchor, then each of the 16 alternatives against both its own HIST and MarketAnchor. Use the same 36-test Holm correction at two-sided 5%. Estimate game-weighted paired differences, pointwise 95% intervals and two-sided t tests using ISO calendar week clusters and the finite-cluster adjustment. Repeat uncertainty calculations with adjacent two-week blocks anchored to the first validation Monday as a robustness diagnostic. Descriptive measures are Brier score, mean calibration error in percentage points, average and largest absolute forecast movement, and the count crossing the 50% threshold. Retain the full comparison table regardless of significance. No historical result changes the model release or the v0.1 gate.
