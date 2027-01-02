# December 30 NHL moneylines before puck drop

December 30, 2026 · Started 1:42:04 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) started at a4a4db72248c89b56b7a83b318769c0d5981a4a2. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Progress and overnight summary](nhl-plan-a-current-progress.md).

**Day-0 and PuckCast agreed on all five favorites. Week 8 favored Vancouver over Seattle by a narrow margin.** PuckCast’s five home win probabilities were identical across its preliminary and first verified game-day editions. The two editions are paired observations of the same games. They provide no extra independent sample.

## Home win probabilities

| Game | Day-0 ML V1 | Week 8 Structural | PuckCast preliminary | PuckCast game day |
|---|---:|---:|---:|---:|
| Washington at NY Islanders | 40.85% | 38.21% | 43.53% | 43.53% |
| Buffalo at Florida | 61.85% | 63.98% | 58.90% | 58.90% |
| Edmonton at Boston | 43.22% | 40.57% | 44.91% | 44.91% |
| Seattle at Vancouver | 49.67% | 51.24% | 41.82% | 41.82% |
| Toronto at Los Angeles | 64.46% | 66.59% | 64.84% | 64.84% |

For each pair subtract the second home probability from the first, then average across the same five physical games. Absolute gaps average the magnitudes. Favorites require strictly more than 50%. No ties.

| First minus second | Signed mean, points | Mean absolute, points | Largest absolute, points | Different favorites |
|---|---:|---:|---:|---:|
| Day-0 minus Week 8 | −0.11 | 2.23 | 2.65 | 1/5 |
| Day-0 minus preliminary | +1.21 | 3.11 | 7.85 | 0/5 |
| Day-0 minus game day | +1.21 | 3.11 | 7.85 | 0/5 |
| Week 8 minus preliminary | +1.32 | 5.18 | 9.42 | 1/5 |
| Week 8 minus game day | +1.32 | 5.18 | 9.42 | 1/5 |
| Preliminary minus game day | 0.00 | 0.00 | 0.00 | 0/5 |

The single disagreement is game 2026020640. Week 8 put Vancouver 1.24 points above even and Day-0 put it 0.33 below. Proximity to an external forecast measures agreement only. No outcomes, scoring, fitting, testing, interval or winner selection. Five games from one slate cannot establish historical calibration or independent validation. No multiple-testing family.

## Provenance, cutoffs and exclusions

Applied the [December 30 protocol](2026-12-30-nhl-external-editions-protocol.md) 123d13c90d00173b3371e06b17ee7791dbbc219834e172a50996251eb6421b57. Revisited the [Gambling and archived model conversations](2026-12-29-nhl-original-training-sources.md). This run uses the December 30 issued export only. The [frozen pairs](../reproduction/nhl-2026-12-04/dec30_export_pairs.csv) and [17 sources](../reproduction/nhl-2026-12-04/dec30_export_sources.csv) reproduce the December 30 board revision 80855113fb35a5da, with feature cutoff exclusive December 30 and history through December 27–29. Reconciled all 90 delivered scoring rows by contract and release. Selected 10 Day-0 and 10 Week 8 sides. Excluded 10 empty V15 moneyline placeholders. Retained the approved Day-0 release and descriptive challenger separately. No model substitutes, shadow selections or inferred book prices.

| Forecast | Received UTC on December 30 | Hours before scheduled start | Source SHA-256 |
|---|---|---:|---|
| NHL-ML-DAY0-V1-2026-10-25 | 06:43:13.767605 | 14.28–20.28 | 6fe346040fb71e8029fd75380da928553c7357ee2c7099239ef6be013452ed41 |
| Week 8 Legacy SegmentChampion (research) | 06:43:13.770929 | 14.28–20.28 | 277828ef65ddfdb787a86344a4d7fceb897bfcbf31266c905b0b4217ac47e1af |
| [PuckCast preliminary](https://puckcast.ai/predictions/2026-12-30) | 07:14:59.000807 | 13.75–19.75 | 5637fcab5ca878d424a0d5e12ba887a0e40549a28b554de4d971c0e9c44eb0ad |
| [PuckCast game day](https://puckcast.ai/predictions) | 07:42:33.287735 | 13.29–19.29 | a8aebd2b3c9a5ce6dc6c058b8176f63bd8d54a1a4f668279740e8d4b7b68245c |

Week 8 package 88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0. Verified both sides, identity, exact starts and zero pushes against the delivered ledger 316c76edc22f927e4ee8e0e02893ef30fbcdf5722461f8f2be3068c20f66ed01. These are observation times. Pasted quotes lack a verified bookmaker timestamp.

PuckCast v2.0.0 showed December 29 at 2:17 p.m. ET and December 30 at 2:17 a.m. ET. The latter page reported modification at 07:17:43.558968 UTC. Our earlier 07:18:01 check still served December 29. Use the first verified receipt for timing. Matched all official IDs, ordered clubs, times, displayed favorites and percentages against both embedded probabilities. Used the primary home probability. The separate lens field is retained for provenance. Market fields were present in 0/5 preliminary and 5/5 game-day records. This change does not show that prices entered the primary forecast.

[MomentumNHL](https://www.renenunez.dev/nhl/games) receipts at 07:42:37.710892 and 07:42:49.998286 UTC both had only December 29 IDs. Zero December 30 matches. No displayed, raw or pure forecast was admitted. Both page hashes, requested URLs, individual official receipts and private directories are in the sources ledger. The stale-page check used only dates and game IDs. No target outcomes were read.

## Artifacts and checks

| File | Rows | SHA-256 |
|---|---:|---|
| [Game-day probabilities](../reproduction/nhl-2026-12-04/puckcast_dec30_gameday_ml.csv) | 5 | 30e9771a868898a2b7597e7d60d6d6f1213a359d538f439e49eec4375f39a614 |
| [Per-game home probabilities and timing](../reproduction/nhl-2026-12-04/dec30_editions_games.csv) | 5 | d06e330f59e26a807602a26d2653f1daa2bd90d6fe6ba1ee1cf590c7475c919b |
| [Paired gaps](../reproduction/nhl-2026-12-04/dec30_editions_comparisons.csv) | 6 | d60dbc86d2c7d721307677b7b8258e925598d13d3113644b44a1df68d14da9d9 |
| [Sources](../reproduction/nhl-2026-12-04/dec30_editions_sources.csv) | 4 | b2b4987a2e34466b0d5494ddb1b8c6d2f3353046250f601915c96a6679ae9f80 |

The game-day forecast file matches the [preliminary forecast](../reproduction/nhl-2026-12-04/puckcast_dec30_preliminary_ml.csv) byte for byte while the source pages have distinct digests. Retain both edition receipts. The two PuckCast captures.json files are byte-identical copies of receipts.json for the existing loader. A separate float-based calculation reproduced all six decimal comparisons within 1e−12 and all favorite counts. A first inspection command joined two lines incorrectly and failed before execution. The corrected inspection and verified replay succeeded.

[Forecast watch](2026-12-29-nhl-prospective-watch.md). All 21 totals pairs remain sealed. Live SQLite SHA-256 74b160ab38ba97b1ab8c9246f1f122c13a01e053437c0b8fd0069d6c0602eefb unchanged. Reverified the 2,080-object pinned audit. No new v0.1 dispatch or historical issuance evidence. Replay and dependent discovery stay blocked. No change to Day-0, probability authority, sizing or daily application. Next [compare pregame goal projections and recheck MomentumNHL](2026-12-30-nhl-external-goals-protocol.md).

From docs/research/reproduction/nhl-2026-12-04 with private source files, these passed. Six focused tests preceded the new reports.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python dec30_export.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python dec30_editions.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python -m unittest test_dec30_editions -q
python dec30_editions.py "$HOME/Documents/ChatGPT/Gambling/outputs" --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py" -q` passed 945 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 1:47 a.m. Central.
