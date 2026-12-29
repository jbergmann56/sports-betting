# NHL seasonal forecasts versus the original Bovada markets

December 29, 2026, from 4:42:44 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head ad9c207e050fc3045fb1c01fccabf3f61b26aa9d. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**No forecast demonstrated a reliable advantage over the market.** All three beat the market on moneyline log loss in the inspected 2024–25 sample but lost to it the season before. Totals reversed in the opposite direction. Puck line trailed market in both seasons. Preserve Day-0 and all current authorizations. These are historical forecasts for fixed outcomes. They have no verified pre-quote delivery times.

## Selection and method

Revisited the [original Gambling cleanup and progress conversations plus archived NHL Model](2026-12-29-nhl-original-training-sources.md). Applied the [fixed protocol](2026-12-29-nhl-anchor-market-protocol.md), SHA-256 0c8913ff24017f02caba84383dde7c71766fdcbd60c9bd74d1968b81b17a0968. Rechecked the [14 source ledgers](../results/2026-12-29-nhl-package-v3-seasonal-pins.json) SHA-256 007652daebab0542f30ae068d62e3006127ae153d0d9de1e52488a2e25058a97 and original model package cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96.

Reproduced [five annual fits](2026-12-29-nhl-structural-anchor-results.md), the unadjusted Anchor_probability and both [seasonal adjustments](2026-12-29-nhl-anchor-season-results.md) across 2,798 games. NHL-ANCHOR-PRIOR-v1 adjusts the intercept using the immediately preceding season. NHL-ANCHOR-UPDATE-v1 weights that season as 100 games, adding current results at unit weight only after seven calendar days. Kept the original forecasts fixed. Season ending 2023 provided initialization only. Both subsequent seasons had already been inspected. Neither is a new prospective holdout.

Reverified the 39 original responses, 792 paired markets and 218 originally selected games. Required the exact contract, both prices at one capture, full receipt and quote IDs, official date, ordered teams, both clubs' finals, original pregame deadline, team and league input checks where applicable, and [additional calibration input timing](2026-12-29-nhl-edition-blocks.md). No alternative price, synthetic line, price-track estimate or push. Normalize both quoted implied probabilities by their sum. Only the original 326 qualifying contracts entered the comparison, on 174 games over 35 dates and 28 captures.

## Scores against market

Natural binary log loss, lower is better. Each market uses the same games across its four columns. Comparing different markets as if they used the same population would be misleading.

| Season and outcome | Games | Original | Prior | Update | Bovada |
|---|---:|---:|---:|---:|---:|
| 2023–24 home win | 73 | 0.66079 | 0.66119 | 0.66227 | 0.64215 |
| 2023–24 home −1.5 | 41 | 0.71478 | 0.74490 | 0.73971 | 0.71195 |
| 2023–24 Over 6.5 | 41 | 0.68823 | 0.68746 | 0.69197 | 0.69590 |
| 2024–25 home win | 90 | 0.66386 | 0.66683 | 0.66692 | 0.66854 |
| 2024–25 home −1.5 | 54 | 0.69873 | 0.68929 | 0.69491 | 0.68600 |
| 2024–25 Over 6.5 | 27 | 0.70607 | 0.70389 | 0.70635 | 0.69181 |

The prior-only Over mean was 44.56%, close to 12/27 observed (44.44%). Market averaged 48.80% and still had lower log loss and Brier error (0.24933 versus 0.25529). The small sample contains only the 40% to below 60% market band. The original and prior-only calibration slopes were both −8.55, an unstable estimate from little variation. Do not infer that an accurate average can separate games.

In the 29 home-win forecasts with market at or above 60%, the update averaged 63.91% versus market 66.16% and actual 58.62%. In puck line, below 40% market, 15/31 hit versus 3/23 in the middle band. Keep all such band results descriptive. No new cutoffs or model recommendations follow.

## Historical test uncertainty

One paired loss difference per physical game within each market, equally weighted. Negative favors the candidate. Kept game dates intact within Monday weeks and linked the weeks sharing archive responses or UTC acquisition dates across the full source inventory. Used G/(G−1) variance correction, two-sided t intervals with G−1 degrees of freedom and Holm correction across nine comparisons. Forward validation was descriptive. All estimates are fragile with fewer than 12 groups. Each primary interval includes zero and every adjusted p-value is 1.000. That does not demonstrate equality.

| Market | Forecast | Groups | Difference | Individual 95% interval |
|---|---|---:|---:|---:|
| ML | Original | 8 | −0.00468 | [−0.02476, +0.01539] |
| ML | Prior | 8 | −0.00172 | [−0.02249, +0.01906] |
| ML | Update | 8 | −0.00162 | [−0.01949, +0.01624] |
| PL | Original | 8 | +0.01272 | [−0.02684, +0.05229] |
| PL | Prior | 8 | +0.00329 | [−0.03847, +0.04504] |
| PL | Update | 8 | +0.00890 | [−0.03404, +0.05184] |
| OU | Original | 6 | +0.01426 | [−0.02484, +0.05336] |
| OU | Prior | 6 | +0.01208 | [−0.05014, +0.07430] |
| OU | Update | 6 | +0.01454 | [−0.05516, +0.08424] |

Leaving out one linked group at a time changed the sign for both adjusted moneylines and all puck-line comparisons. The original moneyline kept a negative difference and every totals version kept a positive difference. Weekly sensitivity alone left all intervals spanning zero. For the totals update, the interval using seven calendar weeks was [−0.04397, +0.07305], compared with [−0.05516, +0.08424] after linking shared captures.

## Reproduction and decisions

From docs/research/reproduction/nhl-2026-12-04 run [the study](../reproduction/nhl-2026-12-04/anchor_market.py) with private sources. Both runs returned identical hashes. [Five independent tests](../reproduction/nhl-2026-12-04/test_anchor_market.py) passed including both clubs' scores, exact price IDs, decimal odds, forecast adjustments, bands, calibration equations, grouped and weekly uncertainty, Holm adjustment and rejection of mismatched evidence.

```powershell
python anchor_market.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs"
python -m unittest test_anchor_market -v
```

| Evidence | SHA-256 |
|---|---|
| [Paired probabilities and receipt keys](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) | 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419 |
| [Calibration and scoring](../reproduction/nhl-2026-12-04/anchor_market_summary.csv) | 0171c6d02940e52b9850235f5dbe2137d0a0e2851df7237b4985feb16f270f78 |
| [Market bands](../reproduction/nhl-2026-12-04/anchor_market_bands.csv) | 716a18b322980239b73bdeb196ca8b447e19a51425338da13614aa87496be565 |
| [Tests and omission ranges](../reproduction/nhl-2026-12-04/anchor_market_tests.csv) | 705dc346675a16c34700bb15ae482b6afa948550c0576244efacd487ed282555 |

[Registry identity audit](2026-12-29-nhl-champion-registry-lineage.md) verified the 156-row historical registry and its recorded fallback choices. The original dated v0.1 rule set, endpoint handling, missing-input behavior, dispatch order and pre-quote forecast receipts are still absent. No v0.1 replay, dependent discovery, tiering, sizing, hypothetical or actual P&L, production scoring or daily application changes. Next [measure sensitivity to different captures of the same contract](2026-12-29-nhl-capture-sensitivity-protocol.md).

[December 29 watch](2026-12-29-nhl-prospective-watch.md) at 4:42:59 a.m. Central found no new Day-0 OU V1 and V15 Conditional Count V6 pairs. Five verified pairs stay sealed. First December 29 games scheduled at 6 p.m. Central.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 252 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. The registry suite passed 10 more tests via `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q`. An ambiguous repeated heading stopped the first dashboard edit and the incomplete file list failed the scope check. Targeted the dated entry and reran the checks successfully. No model analysis or test failures. Verification completed at 4:53 a.m. Central.
