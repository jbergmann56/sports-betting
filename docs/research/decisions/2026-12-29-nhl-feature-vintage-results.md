# A missed Kings game in the October 27 V15 inputs

December 29, 2026. Began 1:19 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 15516842610d1d6e79103d9c9b81efea313bb9f6, main a49a4a255f3df1a775e8b55cc466081980d8decd. [Registered input audit](2026-12-29-nhl-feature-vintage-protocol.md).

**The first October 27 ten-game V15 totals run missed the Kings' October 26 game.** The recovered feature file matches the original joint-model manifest byte for byte. Keep the issued record and flag game 2026020190 as stale for future independent comparisons. No corrected forecast was scored. The November 19 rebuild used the complete history and showed no evidence of later games entering earlier inputs in the 12 fields tested per team.

## What changed

The archived scoring manifest dated October 27 at 14:53:15 UTC identifies 184 games through October 25. Three more games were final on the October 26 schedule. Only one participating team in the ten quoted matchups played that day. Los Angeles won 6–3 at the Rangers in [game 2026020185](https://api-web.nhle.com/v1/gamecenter/2026020185/boxscore). The Kings' previous game in the shorter history was October 24. Rest counts the difference in calendar dates.

| LAK at CHI input | October 27 original | Complete history through October 26 |
|---|---:|---:|
| Kings games available | 9 | 10 |
| Days since Kings played | 3 | 1 |
| Kings goals for, last ten or fewer | 2.3333 | 2.7000 |
| Kings goals against, last ten or fewer | 3.5556 | 3.5000 |
| Home minus away rest | −1 | +1 |
| Teams playing on consecutive days | 0 | 1 |

Four other inputs changed for LAK at CHI, including both matchup scoring averages, the combined recent scoring average and acceleration. [All game comparisons](../reproduction/nhl-2026-12-04/feature_vintage_comparison.csv). The nine other matchups have identical team values. Reproduced the ten archived V15 scoring means within 1e-12 using only the original inputs and pinned Conditional Count V6 coefficients. The October 27 joint manifest references the same feature file. The [October 27 delivery chronology](2026-12-29-nhl-oct27-delivery.md) separates this ten-game freeze from the later eleven-game communication and the different BetUS ten. No claim about which file a later run used.

The [14-game calibration analysis](2026-12-29-nhl-october-kelly-cohort.md) retains its original results. Its October 27 V15 comparison contains this game. It remains training evidence. A [separate sensitivity protocol](2026-12-29-nhl-oct27-influence-protocol.md) defines how to test its influence without changing the original forecast or the fitting record.

## Five verified files

The [history identities](../reproduction/nhl-2026-12-04/feature_vintage_history.csv) distinguish the data available in the different versions.

| Last result | Games | Check |
|---|---:|---|
| October 25 | 184 | October 27 original scoring manifest and identical file in the earlier rollout |
| October 26 | 187 | Prior-history digest in the October 28 receipt |
| October 27 | 198 | October 28 scoring manifest and game-level results |
| October 28 | 202 | Reconstructed the file named in the November 19 source audit by appending four independently verified games in official ID order |

The 202-game file has SHA-256 `fa89e34fe697db74e3cdef91a72a2f737de095d7fc16c574bbd9353dc12d9890`. The November script names NHL_OCT29_FROZEN_CONTINUATION_CORRECTED_2026.zip as its source. This recovers the contents of one input. The container, [198 forecast records and their separate target digest](2026-12-29-nhl-oct29-forecast-results.md) remain unverified.

The fifth file is the original October 27 matchup_feature_audit.csv, 1,912 bytes, SHA-256 `c857f5a597d66a9318acb0e5345d371c0599d64c0b28b2c9f1084d545883029d`. The first serialization used the ledger's stored no-vig covariate and missed the digest. Verified both archived side labels, prices, lines and game keys against the same original ten-game input. Applying the frozen engine's original arithmetic order for that field changed only two least-significant digits, by 1.11 × 10⁻¹⁶ each, and produced the [exact digest](../reproduction/nhl-2026-12-04/feature_vintage_identity.csv). No missing price was inferred. These are unverified book records, unsuitable for market-relative validation. Private copies were written to the new recovered subfolder of Gambling/outputs/NHL_FEATURE_VINTAGE_20261229T192127Z. The shared material excludes individual prices.

## Independent November 19 rebuild

The November 19 Week 8 and V15 archives have byte-identical history and input tables. Eight [league receipts](../reproduction/nhl-2026-12-04/feature_vintage_sources.csv) cover the schedule from September 29. Matched [358 games](../reproduction/nhl-2026-12-04/feature_vintage_games.csv) on date and ordered team abbreviations. Used official IDs after matching, never display order. The original tables lack full league IDs. Checked the IDs embedded in source URLs where present. All 346 earlier games matched the final score and finish type, including 271 regulation, 50 overtime and 25 shootout results. The last 144 also matched the independent transcription saved with Week 8. Used final goals including the shootout award for the rolling inputs. The 12 November 19 fixtures entered only as forecast targets, with blank results. No missing or ambiguous matchup remained. No standalone rolling win field was archived.

The [input checks](../reproduction/nhl-2026-12-04/feature_vintage_checks.csv) cover 716 team appearances across 52 dates. Recomputed every date with same-day and later results removed. All 8,592 comparisons including missing states agreed. Each team's first game had no prior rest, last date or rolling goals. The seven-day rating change was missing in 86 team appearances. Earlier results use a window of up to five or ten games. Dates are processed together. Ratings are based on final goal margins from 1,312 prior regular-season games with a zero-sum constraint, then a five-game prior and only earlier dates in the current season. Maximum absolute rating error was below 5 × 10⁻¹⁵. Independently replayed the calculation from its documented equations. The original archived script was not executed.

The two models use different inputs. For November 19 the Week 8 structural export matched all 168 checks of strength, prior, seven-day change, rest, back-to-back status and last-ten scoring by team. V15 used its original 32-team frozen table, SHA-256 `717d8b0cd167a6ebfc0c3baa2e6541ee9ad8a70a5a142d0ee2245b02edc8acea`. The same table is present in the October 28 package. All 72 non-market comparisons on October 28 and 120 on November 19 matched. The reconstructed historical data do not prove contemporaneous retrieval or forecast delivery.

## Recovery limits and verification

Consulted the [original training sources](2026-12-29-nhl-original-training-sources.md) and Gambling Model overview. Rechecked the October 7 v0.1 messages 13efdc6f and 5be6b662. No complete dispatch or endpoint rules. An incremental search of Gambling, Downloads and repository data since the [earlier October 29 scan](2026-12-29-nhl-oct29-forecast-results.md) found one new or changed candidate within its size and type scope. It did not match the missing forecast ledger or the named rules. A Drive title search for the execution package, registry components and research archive returned no match. Reproduced the registered-object scan covering 2,043 objects. No qualifying cohort added. Keep v0.1 and dependent discovery blocked, the Day-0 champion unchanged, and the [live watch](2026-12-29-nhl-prospective-watch.md) sealed.

The [verifier](../reproduction/nhl-2026-12-04/feature_vintage.py) reads pinned archives from repository data, Downloads and Gambling/outputs. It checks the archived model digest `88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff` and scoring source `9068f17e2248aa5d658a8b2fef9beb33bf4645bdccf3aee5665d27908bd8d2ff`. The receipt manifest digest is `15f85affe2ee8d72d8d14536e9ed505c640a80347d143f9fdcc356d78b3e6552`. SQLite SHA-256 `2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20`. No closing-price substitution, probability changes, account inference, settlement or application changes. No significance tests on this source audit.

In docs/research/reproduction/nhl-2026-12-04, 13 initial tests passed before writing recovered evidence. [17 focused tests](../reproduction/nhl-2026-12-04/test_feature_vintage.py) passed with the added output checks. All six reports and five recovered files reproduced byte for byte.

```text
python -m unittest test_feature_vintage -q
python feature_vintage.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data "$HOME/Downloads" --save --recover
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite
```

From root, `python -m unittest discover -s tests -p "*pre2023*.py" -q` passed four tests and `python -m unittest discover -s tests -p "test_nhl_run_pins.py" -q` passed eleven.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 640 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 1:31 p.m. Central.
