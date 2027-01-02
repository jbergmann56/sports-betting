# Single-response NHL slates across three seasons

December 29, 2026, started 12:43:13 p.m. Central. [Research PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 35899f8a08ffb340106c322a7a5f992e6bd8ba21, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**All 30 complete dates have a single Bovada response covering every game before the first scheduled start.** This confirms the [earlier audit](2026-12-29-nhl-club-clock.md) after adding eight summer observations. The count falls to 18 dates if the capture must also be within 24 hours of every reported start. Seventeen of those dates pass the pregame input checks for the whole slate. Zero historical forecasts have verified issuance.

## What the archive supports

Followed the [receipt protocol](2026-12-29-nhl-slate-receipt-protocol.md), SHA-256 144360cebf0efd7cdc6b8be13246761f4a18752de355f9d17e665e79ba62cadf. Rechecked the [Gambling modeling and cleanup records](2026-12-29-nhl-original-training-sources.md), original October 6 clean master 9eeb84d9a7a201380aa6118c14bfa03b59330172ee6ddbc351041274c2cb341f and 96 official club schedules. Both teams' dates, IDs and scheduled starts agree. Preserve the original 2022–23 schema selection, 2023–24 development and inspected 2024–25 holdout roles. No current holdout or historical outcome scoring.

| Season | Official games | Individual boards | Before first start | Complete dates / scheduled | Games on complete dates | Complete captures by date |
|---|---:|---:|---:|---:|---:|---:|
| 2022–23 | 1,400 | 21 | 14 | 2 / 222 | 4 | 2 |
| 2023–24 | 1,400 | 93 | 80 | 12 / 232 | 73 | 13 |
| 2024–25 | 1,398 | 104 | 92 | 16 / 224 | 91 | 29 |
| All | 4,198 | 218 | 186 | 30 / 678 | 168 | 44 |

- [Date-by-date availability](../reproduction/nhl-2026-12-04/slate_receipt_dates.csv). Across all 678 dates the largest single response covered exactly as many eligible games as the union. Minimum receipts required were one for each complete date. Even pooling captures leaves the other 648 dates incomplete. There were 631 dates with no retained board and 17 with partial individual coverage. Thirty-two of the 218 games have coverage only after the slate cutoff. The other 3,980 scheduled games lack an individual board. All absences remain UNSCORED.
- [Response inventory](../reproduction/nhl-2026-12-04/slate_receipt_receipts.csv). Rechecked the [46 retained responses](../reproduction/nhl-2026-12-04/summer_coupons_sources.csv) against raw bytes, URLs and capture and retrieval records. Four had no NHL game and one had only live games. Excluded the postponed Chicago–Buffalo event 12834526. The other 41 responses supplied 272 board observations, 816 paired markets and 1,632 sides. Counting responses once per league date gives 44 complete, 13 partial before first start and nine late. The 44 complete observations came from 30 distinct responses covering 212 game observations. The two summer captures add four complete observations across October 4 and 8, 2024. No new physical game.
- [Latest complete slate prices](../reproduction/nhl-2026-12-04/slate_receipt_latest_sides.csv), SHA-256 6361294f30be84509bcff0468980d8e3a3eb0aee65f264bb6844332e2919d087. This separate reconstruction uses 25 distinct responses and retains identifiers, both ML, PL and OU sides, terms, original event modification, capture and later retrieval times, and the prior selection for all 1,008 rows. The [previous selection](../reproduction/nhl-2026-12-04/selected_game_boards.csv) used a different capture for Colorado at Utah on December 27, 2024. The 21:59:46 UTC complete response had −133/+112 ML. The 22:20:26 UTC single game had −135/+115. The other four terms agreed. Original records preserved. An archive observation supplies no proof that all prices remained available later.

## How the clock changes the answer

The [capture windows](../reproduction/nhl-2026-12-04/slate_receipt_windows.csv) use the scheduled first start as the exclusive deadline. The following additional descriptive checks apply a maximum age to the same response for *every* game. Use the reported minute only as a retrospective sensitivity. All captures precede the first scheduled and reported starts and each book start on those complete slates. Exact upper age bounds are included. The input screen requires the established [common history timing checks](2026-12-29-nhl-early-quotes.md) for every member in the same response. Counts are cumulative.

| Maximum age | First scheduled game | Every scheduled game | Every reported start | Every reported start plus inputs | Games after both checks |
|---|---:|---:|---:|---:|---:|
| 1 hour | 6 | 1 | 1 | 1 | 2 |
| 6 hours | 9 | 8 | 8 | 8 | 81 |
| 12 hours | 12 | 10 | 10 | 10 | 88 |
| 24 hours | 22 | 20 | 18 | 17 | 120 |
| 48 hours | 27 | 27 | 27 | 21 | 128 |
| No limit | 30 | 30 | 30 | 23 | 130 |

[Individual response clocks](../reproduction/nhl-2026-12-04/slate_receipt_clocks.csv) · [Full timing results](../reproduction/nhl-2026-12-04/slate_receipt_limits.csv). At 24 hours, measuring to the final scheduled game drops March 11 and May 17, 2024. Reported starts additionally exclude January 10 and June 15, 2024, which exceeded the limit by 197 and 175 seconds respectively. Requiring all inputs leaves 120 games instead of 123 under the earlier first-start rule.

**Two matching totals cannot be counted together in one 24-hour response.** On October 9, 2024 Colorado at Vegas matched the historical forecast track's line and both prices at 13:40:22 UTC. Rangers at Pittsburgh matched at 18:11:16 UTC. Neither capture matched both games. Across unrestricted complete editions, 12 totals match at least once, six if the entire response must pass input checks. Taking the latest qualifying edition per date leaves four and two respectively. No ML or PL price track clears those same checks. [Coverage bounds](../reproduction/nhl-2026-12-04/slate_receipt_bounds.csv) count distinct games and the maximum number of matches possible from one response per date. These are inventory bounds only. No outcome-based edition choice or post hoc performance comparison.

## Verification and decision

No fresh quote, original-cell repair, inference, confidence interval, multiplicity test, segment or sizing decision. Source counts are deterministic and archival coverage is selective. Continue Day-0 unchanged. The [original v0.1 composite rules](2026-12-29-nhl-october-registry-delivery.md) still lack the executable release, range endpoints, missing-feature treatment and dispatch. Replay and dependent discovery remain blocked. The [pregame watch](2026-12-29-nhl-prospective-watch.md) confirmed 11 native pairs on December 29 and 16 sealed across two dates. No change to authorizations, daily application, P&L or frozen evidence. Next [compare the fixed historical totals models with the market on complete slates](2026-12-29-nhl-complete-clock-totals-protocol.md).

From the reproduction folder ran [slate_receipt.py](../reproduction/nhl-2026-12-04/slate_receipt.py), [slate_receipt_limits.py](../reproduction/nhl-2026-12-04/slate_receipt_limits.py) and [slate_receipt_bounds.py](../reproduction/nhl-2026-12-04/slate_receipt_bounds.py) with `python <filename> --save` twice. Seven output digests repeated. Rebuilt the original date, selection and edition records from the archived inputs. [13 focused tests](../reproduction/nhl-2026-12-04/test_slate_receipt.py) passed via `python -m unittest test_slate_receipt -q`. Repeated `python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data` and `python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite` on read-only SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. The 2,043-object registry screen reproduced unchanged. From root `python -m unittest discover -s tests -p "*pre2023*.py" -q` passed four and `python -m unittest discover -s tests -p "test_nhl_run_pins.py" -q` passed eleven.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 593 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 12:53 p.m. Central.
