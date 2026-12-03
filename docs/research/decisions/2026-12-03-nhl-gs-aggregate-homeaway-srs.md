# NHL Plan A — Aggregate home-versus-away goals: chronological model research

**Date:** 2026-12-03. **Research-only**, no new production or betting authority.

## Recovered source / exact join

- Game-level input: `NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv`; SHA-256 `ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12`.
- Daily-slate authority: `NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv`; SHA-256 `bbb0a6944bae7c4993079d842c3d28732ff9e9e5ccec6ccfc68c1d67f99eae4e`.
- All **850 regular-season daily slates** join one-to-many to **6,112 regular-season game rows** on `(season_end, date)`. There are zero mismatches in game count, summed total goals, summed reconstructed Day-0 market totals, or average market-confidence weights (floating tolerance 1e-8).
- These are local user Library sources, **not added to Git**. The game master also contains additional regular dates outside the original V14 GS daily cohort; retain the **850-day V14 cohort** for paired comparison.

## Research method

For each test season 2022–2025, fit only preceding seasons' game margins `home_goals-away_goals`. Compare:

1. **Pooled:** historical per-game home margin intercept and residual variance.
2. **Previous season:** same empirical per-game intercept/variance fitted to previous year only.
3. **Structural SRS:** ridge-shrunk home-margin intercept and coefficient on frozen pregame `model_srs_home_minus_away` (denominator regularization +200), and fitted game-margin residual variance.

For every daily slate, sum fitted game-specific expected home margins; variance is the historical per-game margin residual variance times the number of games. Convert the daily aggregate margin to an **integer-lattice** normal distribution with three legal outcomes: Home fewer goals, exact tie, Home more goals. Report three-class Brier/log loss and conditional non-tie Brier, the latter aligned with the user's tie-refund convention. There are no actual matched historical Grand Salami home/away price pairs here, so **no wagering EV, ROI, or Kelly**.

## Results

| Season | Slates | Ties | Pooled 3-way Brier | Prior-year 3-way Brier | Structural SRS 3-way Brier | SRS log loss |
|---|---:|---:|---:|---:|---:|---:|
| 2022 | 189 | 9 | 0.534807 | 0.534807 | **0.519692** | 0.832054 |
| 2023 | 178 | 13 | 0.561464 | 0.560728 | **0.537448** | 0.872521 |
| 2024 | 183 | 7 | 0.526507 | 0.526034 | **0.494940** | 0.786097 |
| 2025 | 178 | 9 | 0.514598 | 0.514336 | **0.500680** | 0.809496 |

Weighted over all 728 slates: pooled 3-way Brier **0.534297**, prior-year **0.533934**, structural SRS **0.513163**. Paired difference pooled minus structural **+0.021135**. Conditional non-tie Brier weighted by slate count: pooled **0.242109**, prior-year **0.241885**, structural SRS **0.230564**.

The stratified calendar-week block bootstrap of paired three-way Brier improvement (2,500 replicates, seed 20261203, 113 blocks) has a nominal 95% interval **[+0.009687,+0.033688]** and 99.92% positive replicates. This interval does not adjust for previous model research or candidate search and should not be treated as a pristine promotion test.

## Reproduction

```bash
python docs/research/reproduction/nhl-gs-2026-12-03/aggregate_home_away.py \
  --games /path/to/NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv \
  --gs-days /path/to/NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv
python -m unittest discover -s tests -p 'test_nhl_gs_home_away_research.py' -v
```

The script verifies exact V14 day membership plus game-count, total-goals, summed Day-0 line and confidence-weight joins. No future game outcomes contribute to preceding-season fits. It reports deterministic uncertainty diagnostics.

## Decision / limitations

**Research challenger worth further testing; no production promotion.** It outperforms an empirical historical home-margin baseline on aggregate outcomes in four chronological years. Yet the scope is an **outcome proxy**, not independently quoted Grand Salami Moneyline or puck-line spread markets; actual settlement conventions (regulation/OT/shootout, tied slate treatment) must be confirmed per book. Feature/snapshot provenance may also constrain quote-time eligibility. The normal margin lattice is not a fully coherent joint home-goals/away-goals count model. Matched GS aggregate market captures and a joint-lattice distribution are still required before any tiers, market EV or Kelly can be certified.

The existing V13/V14 original authorities and all individual-game champion/challenger releases remain unchanged. Daily NHL betsheet work continues independently.
