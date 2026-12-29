# Adaptive league totals at Week 8

December 29, 2026 from 7:05 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head c20b71bfeec1defa464b7d66202edd4318124a47. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Comparison protocol](2026-12-29-nhl-adaptive-v2-protocol.md) · [Pregame watch](2026-12-29-nhl-prospective-watch.md) · [Source register](2026-12-29-nhl-original-training-sources.md)

**The documented 100-game prior reproduces all 1,398 saved forecasts.** In the historical 2024–25 test, the adaptive shadow reduced late regular-season calibration bias. Its small log-loss advantage disappeared with equal week weighting and reversed in the playoffs. Keep current Day-0 and V15 roles unchanged.

## How the weekly update worked

Revisited Cleanup NHL Dataset Modeling and Continue NHL Model Progress in Gambling, plus the archived NHL Model chat. The October 7 NHL-OU-AUTH-V1 specification in the Gambling settings export defines AdaptiveLeagueDistribution. Both exported V2 JSON copies agree with the packaged V2 specification after parsing. V2 carries this historical shadow. The V1 definition independently confirmed the weight suggested by the observed Week 8 change. This is a retrospective verification of an existing rule.

- The preceding season had 633 Overs at 6.5 in 1,400 games, including playoffs. The 314 games in weeks 1–7 all used that 45.2143% prior. At Week 8 on November 22, 2024, 136 Overs in 314 games received 75.85% of the weight and the previous season 24.15%. The forecast became 43.7716% for 46 games.
- At each active block, add 100 times the prior to the cumulative Over count from earlier analysis weeks, then divide by that earlier game count plus 100. No extra decay within the current season. Current-season weight reached 92.64% by Week 28 and 92.92% at the start of the playoffs. Rounds 91–94 updated separately. No Week 20 games.
- [All 31 blocks](../reproduction/nhl-2026-12-04/adaptive_v2_weeks.csv) agree with the archive, maximum absolute error zero in this calculation. All activated blocks start strictly after the preceding included league date. October 12 spans weeks 1 and 2, both using only the previous season. Preserved 59 source weeks, 1,253 reconstructed regular-season labels and 86 round-based labels. Block assignments do not prove pregame issuance.

## Historical loss and uncertainty

One Over 6.5 observation per physical game. [All scores](../reproduction/nhl-2026-12-04/adaptive_v2_metrics.csv) use the archived probabilities. The fixed reference is the historical V2 champion. Lower log loss is better. Differences subtract the fixed model.

| Sample | Games | Blocks | Fixed | Adaptive | Difference | Equal block difference |
|---|---:|---:|---:|---:|---:|---:|
| Weeks 1–7 | 314 | 7 | .684907 | .684907 | 0 | 0 |
| Week 8 onward, regular | 998 | 20 | .682357 | .681253 | −.001103 | +.000079 |
| Playoffs | 86 | 4 | .699982 | .707549 | +.007567 | +.014286 |
| Whole season | 1,398 | 31 | .684014 | .683692 | −.000322 | +.001894 |

The primary regular-season comparison had a 41.98% observed Over rate. Adaptive predicted 42.56% and fixed 45.21%, biases of +0.58 and +3.23 percentage points. Brier scores were .244069 and .244618. Omitting one entire analysis week at a time left the game-weighted difference between −.002890 and −.000407. Giving small weeks equal weight changed its sign. Across the whole season the omission range was −.001550 to +.000198. Playoff bias was −8.53 points adaptive versus −5.95 fixed. Only four rounds. These are sensitivity checks on already examined outcomes, with no new holdout, independent-week assumption, family of tests or tier search.

## Historical timing and market comparison

Checked the [104 selected Bovada boards](../reproduction/nhl-2026-12-04/adaptive_v2_boards.csv) against the [original V2 match ledger](2026-12-29-nhl-original-v2-totals.md). The prior season ended before the earliest capture. For current-season inputs, use at least 24 hours from scheduled start as a timing screen and inspect official NHL end minutes with a one-minute allowance for closer games. This does not establish the original publication time for prior results.

The January 16, 2025 22:56:28 UTC capture for Pittsburgh at Buffalo and Vegas at Carolina preceded the starts of 13 required Week 15 games. Two other recent games had ended. [All 15 reports](../reproduction/nhl-2026-12-04/adaptive_v2_clocks.csv) have separate URLs, times and hashes. Both January 17 boards fail the adaptive history check even though the team-only screen passed. One of those two matches 6.5. Of 31 matching lines, 30 remain across 13 dates. The other 73 lines are excluded. None has a verified original forecast receipt.

| Selected sample | Games | Blocks | Normalized market loss | Fixed | Adaptive |
|---|---:|---:|---:|---:|---:|
| Matched and timing screened | 30 | 7 | .693452 | .684948 | .690474 |
| After activation only | 13 | 5 | .700217 | .705134 | .717887 |

The subset with active weights covered December 12, 2024 to May 8, 2025. Seven Overs in 13 games. Adaptive predicted 43.24%, the market 49.09%. Adaptive minus fixed loss ranged from +.00402 to +.01891 when omitting each block in turn. This thin historical intersection is used for diagnostics only. Zero prospective additions. No change to v0.1, which still lacks dated definitions and dispatch, or to dependent discovery, production probabilities, betsheets, authorizations or sizing. No P&L calculation.

## Reproduction and next action

From the [reproduction directory](../reproduction/nhl-2026-12-04/adaptive_v2.py), with the original private archives and game reports, run

```powershell
python adaptive_v2.py "$HOME/Documents/ChatGPT/Gambling/outputs" "$HOME/Downloads"
python -m unittest test_adaptive_v2 -q
```

The [original master, schedule, probability release and score hashes](2026-12-29-nhl-original-v2-totals.md) are checked again. Additional SHA-256 values are below. Two executions after checking the V1 source reproduced the four [pinned ledgers](../reproduction/nhl-2026-12-04/test_adaptive_v2.py). Initially a timing label collided with HTTP status. Separated the fields before ledger creation. One synthetic test reused a derived row containing its own capture field. Retested with raw clock fields. All six focused tests passed.

| Source | SHA-256 |
|---|---|
| Gambling settings export, 14_NHL_TOTAL_MODEL_SPEC_V1.json | 9e3bb0cbfaaf5605da5d1a7bf7758ae1b79e788259d107db2af9f0be1b582012 |
| Settings copies 44 and 45, V2 | 63b7b16684b0a56dc3e2d1c44998627f6ca8eef34073b3e275c957fb6badbf4f |
| Protocol, LF | ce6b79ae2ba8b6774fe3115203e9ff8b3eeb1d0fe20c9925762f6d0eacfadf3e |
| Receipts 2024020707–719 concatenated in ID order | 0092e3b3d690e6ce0b58f89db4d48b88ab0bf802eb6ed4b3b9047466fc7a8abc |

Next use [the earlier-season replication protocol](2026-12-29-nhl-adaptive-earlier-protocol.md) to distinguish persistent weighting effects from a single season. Preserve historical discovery, selection and validation roles.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 332 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 7:12 a.m. Central.
