# NFL Phase C — Pregame Rest Features, Probability Calibration, and Challenger Audit

**Snapshot:** 2026-11-22. **Status:** research only. **Authoritative champion:** preserved unchanged. **Saved Sunday board:** 12 games × 6 contracts = 72; frozen quote from November 22 morning (not live odds). **External nfelo:** optional only; not a training requirement.

## Executive decision

The 2023–2025 chronological evaluation tested one genuinely available pregame feature family—**home/away rest and short-rest flags**—added separately to the existing champion and slope challenger. On 495 unique Week 8+ games, rest **did not improve Brier score or log loss** for margin or total contract outcomes. The observed small differences and block-bootstrap intervals fail to establish incremental predictive value. **Do not promote either Phase C rest-augmented branch.** Continue scoring all markets in research and retain the previous V2 and Phase B outputs intact.

## Paired historical results

Every test season was forecast using a fit trained exclusively on earlier seasons: 2023 from 2018–2022, 2024 from 2018–2023, 2025 from 2018–2024. Six candidates per target (market, market+bias, champion, slope, champion+rest, slope+rest). Ridge=50 in standardized feature units, not tuned on these test seasons. Historical lines may reflect **closing** prices and their exact as-of capture timestamps are unavailable. The 2025 set was inspected during earlier engineering, so is **not** a pristine final test.

| Outcome | Variant | MAE (points) | 3-way Brier | 3-way log loss |
|---|---|---:|---:|---:|
| margin | `market_only` | 9.4778 | 0.522961 | 0.76822 |
| margin | `market_bias_only` | 9.4762 | 0.522762 | 0.76802 |
| margin | `champion_residual` | 9.4917 | 0.523509 | 0.76870 |
| margin | `slope_residual` | 9.5073 | 0.524500 | 0.76970 |
| margin | `champion_plus_rest` | 9.5015 | 0.524049 | 0.76931 |
| margin | `slope_plus_rest` | 9.5159 | 0.525070 | 0.77034 |
| total | `market_only` | 10.1869 | 0.509674 | 0.72370 |
| total | `market_bias_only` | 10.1641 | 0.507379 | 0.72139 |
| total | `champion_residual` | 10.1616 | 0.507316 | 0.72133 |
| total | `slope_residual` | 10.1660 | 0.507632 | 0.72165 |
| total | `champion_plus_rest` | 10.1537 | 0.507393 | 0.72139 |
| total | `slope_plus_rest` | 10.1577 | 0.507722 | 0.72172 |

The Brier score above is the **three-class** sum of squared errors for win/push/loss, so its numerical scale differs from a binary decisive-game Brier score. All candidates are scored against the **same quoted historical contract** for fair comparisons. Positive Brier improvement is better; every incremental rest-feature Brier interval crosses zero.

| Added rest features (vs same internal model without rest) | Brier gain | 95% game-week block interval | Interpretation |
|---|---:|---:|---|
| margin, champion_plus_rest | -0.000540 | [-0.002146, +0.001029] | No demonstrated gain |
| margin, slope_plus_rest | -0.000571 | [-0.002338, +0.000967] | No demonstrated gain |
| total, champion_plus_rest | -0.000077 | [-0.004418, +0.003789] | No demonstrated gain |
| total, slope_plus_rest | -0.000090 | [-0.004496, +0.004546] | No demonstrated gain |

### Push and tie checks

* **Spread market contracts:** 13 actual pushes in 495 games; baseline predicted 10.81. Key-number detail and half-point zero-push validation are supplied in the key-number CSV.
* **Total market contracts:** 3 actual pushes in 495 games; baseline predicted 4.08.
* **NFL ties:** No actual ties were observed in the 495-game test cohort; the empirical margin distribution estimated approximately 0.21% average tie probability. This sample does not independently validate tie settlement or tail probabilities.
* **Moneyline:** The **Phase B/V2 live-sheet repricer explicitly forces moneyline decisive win probability to the no-vig sportsbook odds** via `anchor_margin_to_market_moneyline`. Consequently, champion and challenger moneyline prediction differences cannot be inferred from that export. This Phase C test separately measures non-anchored, empirical-margin home-win forecasts: market-only model Brier 0.203959; contemporaneous archived sportsbook no-vig moneyline Brier 0.203107 on 495 games. These sportsbook odds may be closing lines, not independently timestamp-verified pregame prices.

### Saved Week 11 contract coverage

* Phase C champion+rest: 72/72 contracts scored. Research positive EV: 16/72 (not production-authorized).
* Phase C slope+rest: 72/72 contracts scored. Research positive EV: 17/72 (not production-authorized).
* All original tiers including Pass/Lean retained. Changed handicap or price treated as its own valuation. Moneyline prices remain **market-anchored** and do not constitute independent model edge. Adjusted Kelly unavailable; Full Kelly is mathematical diagnostic only.

## Source and leakage audit

The saved NFL game table contains `home_rest` and `away_rest`, complete for historical Week 8+ rows and identifiable before kickoff. Those variables were the only newly tested feature family. The same game table has historical starting QB IDs and actual weather observations, but those are **observed after or at kickoff**, so substituting them for a pregame QB-availability or forecast-weather source would leak outcomes and invalidate a betting evaluation. Actual historical opponent-adjusted EPA is **not contained in the release package**.

The added `feature_asof_gate.py` and schema file require event ID, team, named feature, measured value, provider, observation timestamp, source event end, event kickoff, source document identity, and number of prior games. They reject future-dated and postkickoff observations. They are only provenance controls; missing EPA or QB status is never fabricated.

The public nflverse `load_pbp()` and weekly team/player-stat datasets can supply historical EPA inputs; acquiring them is a separate ingestion step requiring verification of dataset versions, timestamps, and strictly prior-game aggregation. Source: https://nflreadr.nflverse.com/reference/load_pbp.html and https://nflreadr.nflverse.com/articles/nflverse_data_schedule.html

## Next engineering decisions

1. **Do not promote the rest-augmented champion or challenger.** Its small paired test differences are compatible with chance and do not improve calibration.
2. **Implement properly timestamped pregame QB and opponent-adjusted EPA feeds.** Each record must pass the as-of gate, team mapping, history count, and missing-data policy before training.
3. **Fix moneyline identifiability.** Preserve market-anchored moneyline probabilities as a benchmark, but create an unanchored independently calibrated candidate evaluated against realized winners and a no-vig market comparator; never use the same market line to create and validate an alleged independent betting edge.
4. **Run feature ablations and contract calibration** with nested chronological training on 2018–2025 and frozen prospective 2026 games, avoiding postgame weather/QB leakage.
5. **Preserve scoring coverage** across all 72 saved contracts regardless of tier and regardless of nfelo. Maintain price/handicap identifiers, side coherence, original tiers, research status and uncertainty, with no production stake authorization.

No current live lines were fetched for this phase. NFL kickoff times already passed for some Week 11 games by this session; these saved Sunday quotes are for frozen retrospective model comparisons, not actionable live betting offers.
