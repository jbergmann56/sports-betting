# Why V15 changed between December forecast editions

December 29, 2026 · Started 10:43:05 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 548761b1d9e75892908c0941c71ebfc0d3263681 · main a49a4a255f3df1a775e8b55cc466081980d8decd

**Of 12 games with two editions, nine changed only because the normalized market price changed. Two also incorporated updated team history. One stayed unchanged.** The frozen V15 Conditional Count V6 pipeline reproduced all 52 game forecasts and 104 Over/Under rows across eight successful historical attempts. These represent 35 unique games. This verifies the calculations and tested cutoffs. Original bookmaker observation and forecast publication remain unverified. Keep Day-0 unchanged.

## Edition differences

Followed the [committed protocol](2026-12-29-nhl-v11-feature-protocol.md), SHA-256 1933bf52aa6e01e9608d13cfadc01b8b2cf421612f43ded128e685cec1e94810. Reproduced the [V11 board, release and transfer verification](2026-12-29-nhl-v11-boards.md) first. Compared each superseded file with the corresponding transfer-selected file. Held the model and game fixed. Changed the history inputs first, then the total line, then the proportional no-vig Over probability. These differences are in expected goals and depend on the chosen order because the frozen regression uses a log link. The [full controls](../reproduction/nhl-2026-12-04/v11_features_changes.csv) also show isolated line and price changes relative to the original feature vector.

| December 16 game | Total | Original mean | Updated mean | History | Line | Price |
|---|---|---:|---:|---:|---:|---:|
| Islanders at Colorado | 6.5 | 6.04064 | 6.03103 | +.02136 | 0 | −.03097 |
| Rangers at Philadelphia | 5.5 to 6 | 6.23485 | 6.17171 | +.00225 | +.04229 | −.10767 |
| San Jose at Vegas | 6.5 | 6.38058 | 6.41334 | 0 | 0 | +.03276 |
| Vancouver at Anaheim | 7 | 6.29804 | 6.26872 | 0 | 0 | −.02932 |

For the Rangers game the normalized Over input fell from 54.75% to 48.92% while the total rose. This is a different threshold. Do not interpret the difference as same-line price movement. In the other three December 16 games the threshold stayed fixed.

On December 17 only the price input changed in seven games. Los Angeles at Pittsburgh had identical inputs. Replaying those changes accounts for the aggregate mean moving from 50.144294 to 50.196052, a rise of 0.051758 goals. The largest individual change was Dallas at Edmonton, +0.03164. The [archived GS calculation](2026-12-29-nhl-v11-boards.md) used the sum of these individual means. No December 18 aggregate board was created.

## Chronology and source quality

[All eight attempts](../reproduction/nhl-2026-12-04/v11_features_chronology.csv) · [Per-game inputs and errors](../reproduction/nhl-2026-12-04/v11_features_games.csv) · [NHL source URLs and hashes](../reproduction/nhl-2026-12-04/v11_history_manifest.json) · [Archived weekly schedules](../reproduction/nhl-2026-12-04/v11_history_schedules.zip)

| December date | Selected games | Prior results | Last included | Earlier edition |
|---|---:|---:|---|---|
| 14 | 5 | 530 | Dec 13 | Identical second copy, counted once |
| 15 | 11 | 535 | Dec 14 | None |
| 16 | 4 | 546 | Dec 15 | 535 through Dec 14 |
| 17 | 8 | 550 | Dec 16 | Same history |
| 18 | 7 | 558 | Dec 17 | Partial individual board |

All 558 games from September 29 through December 17 matched the archived NHL schedule by date and ordered teams, both goals and ending period (434 regulation, 80 overtime, 44 shootout). Verified IDs where present. Each state matched both CSV extracts. No duplicates, repeated teams on a date, short rolling windows, same-day results or future results appeared. Every result import timestamp followed the scheduled start and preceded its recorded run. The timestamps are internal records. A later official match alone cannot prove what was available at scoring time.

The earlier December 16 file was scored at 22:26:44 UTC December 15. The first of the 11 omitted December 15 games was scheduled for 00:00 UTC December 16. That first edition was an advance forecast. The refreshed file started at 14:25:57 UTC December 16 after all 11 results entered the local history. Only the two New York teams among the eight involved teams played December 15. Their 5/10-game scoring, rest and back-to-back inputs changed.

Only 95 of the final 558 records came with native NHL response evidence in this catalog. The remaining 384 staging and 79 user-supplied results matched the schedule but retain their historical evidence labels. In the 35 selected games the two 10-game windows contribute 700 positions, including repeats. Native responses account for 337, user-supplied records 329 and staging 34. Every selected forecast includes at least one user-supplied record. [Next check the underlying source receipts](2026-12-29-nhl-v11-history-protocol.md).

## Frozen fit and numerical checks

Consulted [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the separate archived NHL Model](2026-12-29-nhl-original-training-sources.md). The [training reconstruction](2026-12-29-nhl-v15-count-training.md) identifies 5,599 games from October 12, 2021 through June 17, 2025, including all 1,398 games originally labeled holdout_2025. Those observations are in-sample for this final binary. The serialized model stores the count without a separate cutoff field. No new outcome validation, date selection, resampling, clustering or multiplicity test applies to this deterministic audit. The prospective study remains sealed.

Rebuilt all 624 input values from dated source rows, frozen prior SRS and the recorded board. Matched the 12-field order, team windows, rest, flags, total and price transforms exactly. Loaded only the pinned binary in an isolated process with the V11 runtime versions. Corroborated every replay and control prediction independently from frozen parameter bytes. Checked both sides with a separate Poisson recurrence including integer pushes. Maximum absolute error across expected goals, win, loss and push fields was 5.0 × 10⁻¹⁶. No replacement odds, EV, tiers, sizing or cash calculations.

| Pinned input | SHA-256 |
|---|---|
| Count V6 binary | 88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff |
| Score transformation | efe1f509b2a5f69f5baffffb8550348a67d5aaf571356993e9df7a3096ed8263 |
| History transformation | 3f7e8aa3eb32685eab33231ef3293c2c020a08c40b8a7afa1d91ef2b3ef8c01e |
| Prior SRS | 717d8b0cd167a6ebfc0c3baa2e6541ee9ad8a70a5a142d0ee2245b02edc8acea |
| Schedule manifest | 5e99761263ddcf5256905920d877cec2e5b051d4ec18ef9031a690fe2d7d61fe |
| Change ledger | cf1b1d7fba77a3fcec3d627c10758f4b84edd5e34465833a429f813dd0021446 |

## Historical gaps and monitoring

A Drive listing of 85 revisions of [NHL_DB_Gamble_2021](https://docs.google.com/spreadsheets/d/1NuuKXsfCao6cbL1b9KbKbD94J8CKqBa4pjjJruqGsis/edit) surfaced 13 older IDs. [Revision ledger](../reproduction/nhl-2026-12-04/june_revisions.csv) records three reproducible projections and ten unresolved. Revision 23890 responded once during an availability probe. The content was not retained and subsequent attempts returned 404. The other nine missing exports also returned 404. Listings varied, so these are access limits only.

The June 21, 23 and 24 projections each agree with all 461 mapped rows, including ordered teams, date and 3,227 market cells covering 424 gap games and 435 missing fields. Another 585 games have no mapped row. No new field or receipt. Keep all 1,086 original gaps open. The projections preserve only C, K, L and O–U in Gambling/outputs/NHL_WORKBOOK_FIELDS_20261229T1644Z. The recorded modification dates do not establish quote times.

Rechecked the 479 registered sources under the prior screen. No verified v0.1 definition, original dispatch order or qualifying historical quote cohort. Keep replay and discovery blocked. [Pregame check](2026-12-29-nhl-prospective-watch.md) retained all 11 pairs with outcomes sealed. No release, application or authorization changes.

## Reproduction

From the [research folder](../reproduction/nhl-2026-12-04/), run `python v11_boards.py`, `python october_named_sources.py`, `python june_revisions.py` and `python v11_features.py <isolated-python-path>` with the verified private inputs. The isolated interpreter uses Python 3.11.9 with numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, scikit-learn 1.8.0 and joblib 1.5.3. The default and project interpreters had different package versions. A separate environment under Gambling/outputs/NHL_V11_FROZEN_REPLAY_20261229T1644Z passed `python -m pip check`. The first state comparison stopped at the SQLite ag/hg versus CSV away_goals/home_goals names. Explicitly mapped them before comparing every field. Final feature and June ledgers reproduced twice by digest.

Eight focused tests passed with `python -m unittest test_v11_features -q`. From the repository root, `python -m unittest discover -s tests -p "*pre2023*.py" -q` passed four tests and `python -m unittest discover -s tests -p "test_nhl_run_pins.py" -q` passed eleven.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 496 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 10:57 a.m. Central.
