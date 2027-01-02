# NHL seasonal recalibration of original game probabilities

December 29, 2026, from 4:33 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 37f7dd3293d385af9482ee170e08db4ea83b0e26. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Keep the current champions.** Neither seasonal adjustment showed a reliable gain after accounting for nine comparisons. In 2024–25 the rolling update brought the mean Over forecast close to the observed rate, but the prior-season adjustment alone had better individual log loss. The original puck line forecast outperformed both adjustments that season. This is retrospective research on previously inspected seasons.

## Scope and chronology

The [original baseline analysis](2026-12-29-nhl-structural-anchor-results.md) separated historical game forecasts from later structural adjustments. This run tested two new intercepts directly on the unadjusted Anchor_probability. Followed the [predeclared plan](2026-12-29-nhl-anchor-season-protocol.md) SHA-256 8e6edec120f571a158fcf58537a10d45a3aeeaca45f8a03faabbd4cc4a48351d. Revisited the [Gambling cleanup and progress conversations and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Reverified the original segment package cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96, annual fits, earlier dates, official club outcomes and [2,798-game ledger](../reproduction/nhl-2026-12-04/structural_anchor_games.csv) SHA-256 62cb4891bef695b15355da6ba5cd6d1eb697d682a79d5e5b1a041ae5f066e237. Excluded price tracks and all schema-adjusted probabilities. No quote filter.

Used 1,400 games from 2022–23 only to initialize 2023–24. Forward validation used all 1,400 games from October 10, 2023 to June 24, 2024 (232 dates, 38 weeks). The historical test used all 1,398 games from October 4, 2024 to June 17, 2025 (224 dates, 37 weeks). Every game contributed home win, home −1.5 and Over 6.5 outcomes, with playoffs retained. No prospective holdout scores were accessed.

- **NHL-ANCHOR-PRIOR-v1** adds a fixed intercept to original log odds so the prior season's average adjusted probability equals the observed frequency. Original slope held at one.
- **NHL-ANCHOR-UPDATE-v1** weights the previous season as 100 games and adds each current-season game at unit weight starting seven calendar days after its league date. Refit once per date per outcome, solving for zero weighted residual sum. Reset at the next season. The lag and weight were research choices fixed before this run.
- All 1,368 date and market fits satisfied the independent balance checks. The first 39 games in 2023–24 and 19 in 2024–25 had identical forecasts under both methods. The last updates used 1,397 current results through June 15, 2024 and 1,395 through June 9, 2025. Changing later outcomes in a timing test left earlier fits unchanged.

## Results

Natural binary log loss, lower is better. Bias is the mean forecast minus observed rate in percentage points. Each bias cell follows the same original / prior / update order.

| Season | Market | Original | Prior | Update | Bias in points |
|---|---|---:|---:|---:|---|
| 2023–24 | ML | 0.66630 | 0.66827 | 0.66703 | −1.25 / −3.29 / −0.73 |
| 2023–24 | PL | 0.62020 | 0.62096 | 0.61953 | +2.66 / −3.12 / −1.54 |
| 2023–24 | OU | 0.68978 | 0.68951 | 0.68876 | +3.17 / +2.95 / +2.42 |
| 2024–25 | ML | 0.66938 | 0.66796 | 0.66778 | −3.30 / −2.04 / −2.30 |
| 2024–25 | PL | 0.64359 | 0.64463 | 0.64456 | +0.52 / −2.18 / −1.90 |
| 2024–25 | OU | 0.68806 | 0.68560 | 0.68695 | +3.50 / +0.35 / +0.08 |

The 2024–25 Over frequency was 42.85% against means of 46.35%, 43.19% and 42.92%. The update's fitted calibration slope was −0.514 versus −0.303 originally. Agreement in average frequency gives no assurance that the model ranks games well. Both totals adjustments improved raw log loss in both seasons. The update versus original changed sign when one test week was omitted.

### Paired differences in the historical test

First minus second, negative favors first. Use one difference per physical game per market, game weighting, Monday weeks preserving whole dates, G/(G−1) variance and individual 95% t intervals with 36 degrees of freedom. Holm controls the family of nine two-sided tests. The forward year was descriptive only.

| Market | Comparison | Difference | 95% interval | Holm p |
|---|---|---:|---:|---:|
| ML | Prior − original | −0.001421 | [−0.002589, −0.000253] | 0.1667 |
| ML | Update − original | −0.001602 | [−0.003235, +0.000031] | 0.4340 |
| ML | Update − prior | −0.000181 | [−0.001250, +0.000887] | 1.0000 |
| PL | Prior − original | +0.001036 | [−0.002085, +0.004157] | 1.0000 |
| PL | Update − original | +0.000967 | [−0.002108, +0.004042] | 1.0000 |
| PL | Update − prior | −0.000069 | [−0.001356, +0.001217] | 1.0000 |
| OU | Prior − original | −0.002459 | [−0.006818, +0.001901] | 1.0000 |
| OU | Update − original | −0.001117 | [−0.006237, +0.004004] | 1.0000 |
| OU | Update − prior | +0.001342 | [−0.000605, +0.003289] | 1.0000 |

Only the nominal prior-season ML interval excludes zero. Raw p=0.0185 increased to 0.1667 after correction. Its direction also reversed from forward validation. No independent evidence for promotion.

## Reproduction and next decision

Run [the analysis](../reproduction/nhl-2026-12-04/anchor_season.py) from docs/research/reproduction/nhl-2026-12-04 using `python anchor_season.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip"`. Two runs returned identical hashes. [Five independent tests](../reproduction/nhl-2026-12-04/test_anchor_season.py) passed via `python -m unittest test_anchor_season -v`, covering sample identity, odds arithmetic, fitted equations, calendar cuts, future outcomes, diagnostic coefficients, weekly variance and multiple testing.

| Evidence | SHA-256 |
|---|---|
| [Initialization](../reproduction/nhl-2026-12-04/anchor_season_seed.csv) | fed87195f24ad16517cb0d0450eea9da50adc25ba4febad23d59a47496e0fcfa |
| [Dated intercepts](../reproduction/nhl-2026-12-04/anchor_season_dates.csv) | 8f23937fc6b3db114696392c988da085e6401b16eabe3443e89186efc0cc243e |
| [Forecasts](../reproduction/nhl-2026-12-04/anchor_season_games.csv) | d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d |
| [Calibration and scores](../reproduction/nhl-2026-12-04/anchor_season_summary.csv) | 5186c9f571e8fce06d7c2af989df0c8abba4a6ff6575ef55135753869c9a89c1 |
| [Tests and week omissions](../reproduction/nhl-2026-12-04/anchor_season_tests.csv) | f30540e537c3dada441d751db296b2e432df68befdd6c0ebdbc407bb6d7d93f1 |

The [separate receipt and clock audit](2026-12-29-nhl-edition-blocks.md) found 24 linked groups across 27 observed weeks and 326 eligible historical comparisons. See that audit for the field-name correction and rejected-ID test fix. Next [compare all three forecasts with original Bovada prices](2026-12-29-nhl-anchor-market-protocol.md). No historical pre-quote issuance was established. The dated v0.1 registry, exact boundaries, missing-input rules and dispatch order are still unavailable. No replay or dependent discovery. No changes to existing scoring, authorization, sizing, cash records, tiers or daily delivery.

[4:33 a.m. pregame check](2026-12-29-nhl-prospective-watch.md) found no new verified Day-0 OU V1 and V15 Conditional Count V6 pairs. Five remain sealed. First December 29 starts at 6 p.m. Central.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 243 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Verification completed at 4:42 a.m. Central after the documented inventory and test corrections. The final suite also verifies all 14 ledger hashes and row counts in the [seasonal manifest](../results/2026-12-29-nhl-package-v3-seasonal-pins.json).
