# Original V2 totals champion, push field and challenger validation

December 29, 2026 from 6:56:41 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head e061026722c4cce398923d46bac927933e5aab58. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Pregame watch](2026-12-29-nhl-prospective-watch.md) · [Original training sources](2026-12-29-nhl-original-training-sources.md)

**The historical champion and the file's push column come from different calculations.** The October 7, 2026 totals authority V2 used the preceding season's league distribution. Its value challengers changed rank against the market between seasons. No change to current Day-0 authority, V15 status, sizing, original approvals or daily application.

## Which observations were available?

Reopened the Gambling cleanup and progress threads and the archived NHL Model thread. The V2 specification names the 6,551-game clean rebuilt master. Its contents match across the segment and audit packages. Matched all 2,798 relevant physical games to the archived NHL schedule on ID, season, phase, ordered teams and both final scores. League dates can precede UTC dates by one day. Excluded other years from the previous-season calculation.

- **Training.** October 10, 2023 through June 24, 2024. [Original distribution](../reproduction/nhl-2026-12-04/original_v2_distribution.csv) has 599 Overs at 6.5 in 1,312 regular games and 34 in 88 playoff games. Regular season alone gives 45.66%. All games give 633/1,400 or 45.21%, matching all 1,398 original 2024–25 champion probabilities. The [last NHL game report](https://www.nhl.com/scores/htmlreports/20232024/GS030417.HTM) records the final minute at 02:53 UTC on June 25. Include a full minute allowance. The first selected capture was October 2 at 16:23:29 UTC. The original historical test began October 4.
- **Eligibility.** Of [104 selected totals on 19 dates](../reproduction/nhl-2026-12-04/original_v2_contracts.csv), 31 matched the archived 6.5 target across 14 dates. Of those, 22 had no recorded V2 price, five differed in price, one differed in line and three agreed on line and both prices. The other 73 posted lines were 45 sixes and 28 at 5.5. Do not interpret the fixed 6.5 column as their original forecast.
- **One common receipt.** Pittsburgh at Detroit and Toronto at New Jersey on October 10 and Tampa Bay at Carolina on October 11 matched the same October 9, 2024 18:11:16 UTC Bovada response. The first two failed the [earlier team timing requirement](2026-12-29-nhl-structural-totals-replay.md). The V2 league prior needs no current team history. All three had complete prior-season inputs. The archived release came later and all three lack contemporaneous forecast receipts. All three entered [Day-0 training](2026-12-29-nhl-day0-totals-attribution.md). Zero new eligible pairs. No reassignment of workbook clocks or of the earlier model's eligibility.
- **Field identity.** [All 1,398 V2 records](../reproduction/nhl-2026-12-04/original_v2_fields.csv) match the earlier walk-forward file on GradientResidual and push values. The 59 priced records use OU_price and the other 1,339 use OU_outcome diagnostics. Both tracks record fitting and base calibration through season end 2024. All 28 quoted sixes have push values from 16.887% to 17.108%, identical to the [price-specific structural calculation](2026-12-29-nhl-price-totals-replay.md) at stored precision. The empirical champion distribution has 163 sixes in 1,400 games, or 11.643%. Using the push column for the champion would add 5.24–5.47 percentage points. Keep that column with the price calculation. No archived fields were changed.

## Did the price challengers beat the market?

[All eight comparisons](../reproduction/nhl-2026-12-04/original_v2_audit.csv) reproduce both Brier and log loss values in the four-row V2 registry to within 1e-9. Use the same two normalized price sides as the historical archive. One conditional Over score per physical game, excluding pushes. The monitoring subset requires weeks 1–7, structural mean minus line from −0.5 inclusive to +0.5 exclusive, and a line from 6 to 6.5 inclusive. Recomputed every 2025 flag. No registry changes.

| Season and scope | Decisions / games | Calendar weeks | Market loss | GradientResidual | OffsetLinear |
|---|---:|---:|---:|---:|---:|
| 2022–23 all | 287 / 301 | 7 | .69212 | .71321 | .69061 |
| 2022–23 monitored | 270 / 281 | 7 | .69232 | .71826 | .69090 |
| 2024–25 all | 54 / 59 | 3 | .68917 | .68779 | .69991 |
| 2024–25 monitored | 48 / 53 | 3 | .68471 | .66598 | .68850 |

Lower log loss is better. October 11–November 27, 2022 was schema selection, using forecasts fitted through 2022. No 2023–24 paired evaluation in this edition. October 8–23, 2024 was the original holdout, with fits through 2024. The October 2026 registry describes already examined results. Its monitored subset overlaps the full sample. These results cannot independently validate the selected rule.

In monitored games, GradientResidual overpredicted Over by 3.94 percentage points in the earlier season and underpredicted by 2.79 points in the later season. Market errors were +1.43 and −2.27 points. Dropping one whole Monday–Sunday block at a time, GradientResidual minus market loss ranged from +.02225 to +.03017 in 2022–23 and −.02433 to −.01170 in 2024–25. Across all later games it ranged from −.00411 to +.00120. These are sensitivity ranges. Three later weeks cannot support a stable inference. Reported both specified scopes, both challengers and both seasons without selecting a winner or performing significance tests, tier search or P&L analysis.

The V2 registry describes GradientResidual and OffsetLinear only. It supplies no dated early puck-line composite, late Over consensus or missing-input dispatch for v0.1. That replay and dependent discovery remain blocked. Next verify the prior-season historical distribution against the separate probability shadow definitions, including the first Week 8 transition, using source evidence. Keep weekly timing and the sealed prospective sample separate.

## Evidence and reproduction

[Verifier](../reproduction/nhl-2026-12-04/original_v2_totals.py) · [Tests and four ledger hashes](../reproduction/nhl-2026-12-04/test_original_v2_totals.py). From the reproduction folder run

```powershell
python original_v2_totals.py "$HOME/Documents/ChatGPT/Gambling/outputs" "$HOME/Downloads"
python -m unittest test_original_v2_totals -q
```

The first check assumed two registry rows. The original contains two scopes for each of two models. Verified the four rows and all promotion flags. Two full executions reproduced the four ledgers. Five focused tests passed. SHA-256 evidence follows.

| Input | SHA-256 |
|---|---|
| V2 archive, also nested in V9 | 2ee416d4e51e6d70ef0bcd49982484b01b7ebe4abb192e1bf1480d310148eecd |
| October 7 V2 specification | ac7618501bd890b76292da9f15c88bd5580b9277e706d1f44adcf6680d6bc8e4 |
| V2 challenger registry | cc0248266a69c65b8691b59eb568211621f6e580c418ecc13ceb9faf12019189 |
| V2 frozen scores | d6415cf64170b743df418ffffe9d313b58ca129043481eab8ca7889c196e8fe3 |
| Clean master | 9eeb84d9a7a201380aa6118c14bfa03b59330172ee6ddbc351041274c2cb341f |
| Schedule | 79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8 |
| Walk-forward predictions | d79c2470637b94667948698c4dabd824ee230636d16ea4121b34d651aadcf902 |
| NHL game report in Gambling/outputs/NHL_V2_PRIOR_20261229T125830Z, received 12:58:37.981477 UTC | 35a1429e09b090db8af811ec4d9bca53647f67dbbaf8f1bc7b2c3fecb7877fe0 |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 326 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 7:04 a.m. Central.
