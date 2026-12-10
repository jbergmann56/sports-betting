# Checkpoint 58 — genuine current nfelo source evidence (2026-11-30)

Verified upstream repository: https://github.com/greerreNFL/nfelo
Upstream source commit: becddadfd09cfc0368b6a2b29fcb97e2bd5d8995
Commit author/committer time: 2026-11-30T02:42:55Z
Commit message: Automated Update
Source file: output_data/historic_projected_spreads.csv
Source raw URL: https://raw.githubusercontent.com/greerreNFL/nfelo/becddadfd09cfc0368b6a2b29fcb97e2bd5d8995/output_data/historic_projected_spreads.csv
Source version: nfelo 4.4.0

Exact current 2026 Week 12 row:
2026_12_CAR_TB,4.4.0,2026,12,CAR,TB,-3.0,-1.5,0.5652,-1.5,0.3803,0.0,0.6197,0.1832,0.6197,0.0,0.3803,-0.2741,0.1832

Columns:
game_id,nfelo_version,season,week,away_team,home_team,home_line_open,home_closing_line_rounded_nfelo,home_probability_nfelo,home_line_pre_regression,away_loss_prob,away_push_prob,away_cover_prob,away_ev,home_loss_prob,home_push_prob,home_cover_prob,home_ev,sort

This is a genuine upstream current forecast record and the source commit is pinned. The commit timestamp is the observable repository publication time, not independently authenticated internal model-generation time. The CSV does not provide game kickoff timestamp or explicit quote-receipt timestamp. Do not infer the start time from a displayed page placeholder. The existing provisional comparison pathway requires kickoff and quote fields, so this forecast is verified as an upstream row but not admitted to a quote-level EV comparison.

The upstream row indicates projected home line -1.5, home win probability 0.5652, and spread probabilities at that model line: away cover 0.6197 / push 0 / loss 0.3803; home cover 0.3803 / push 0 / loss 0.6197. These are upstream model values, not bets against current Bovada lines.

Current forecast source coverage is confirmed for at least CAR-TB, 2026 Week 12. No all-slate completeness claim. Current user-pasted Bovada odds are separate evidence. The provisional importer mapping, kickoff join and fresh-quote comparison remain pending. No model calibration or promotion.

## December 1 native ingestion recheck

Ran `python -m gambling.betsheets.nfl.nfelo_ingest` against the complete pinned upstream CSV, with actual retrieval at `2026-12-01T16:03:17.6159487Z`, and a CAR-TB schedule reference verified against the official Week 12 schedule change. It returned `NO_ADMISSIBLE_FORECASTS`. CAR-TB was rejected as `NOT_OBSERVED_PREGAME`. The other source rows were outside the one-game reference. No quote-level comparison was admitted.

The Dec 6–7 audit workbook was reopened and verified for its source hash, 84 manual contracts, 168 blocked model records, refund treatment, missing numeric fields and XLSX integrity. No model release, tier, P&L or previously recorded score changed.

## Recovered Phase Y research execution

The attached Phase Y package was recovered from the NFL Betsheet chat and executed as a separate research observation. Adapter tests passed 18/18. Phase Y repricing tests passed 9/9. The repricer produced 16 games, 96 contracts and 192 model rows, with 52 positive research rows, 25 Champion and 27 Slope challenger. Registry observation timestamps are `2026-11-24T23:29:14.389Z`; the repricer execution generated a new manifest at `2026-12-02T00:32:35.673Z`. Market quote timestamps were `NOT_PUBLISHED`. The result remains research-only with zero production authorization and no cash attribution.

The package-generated workbook had an invalid worksheet title containing `/`. It was rebuilt from the verified CSV and manifest as `NFL_WEEK12_PHASE_Y_RECOVERED_RESEARCH_20261124.xlsx`. ZIP integrity, 192 model rows and zero spreadsheet error cells passed.

The repository now includes a portable recovered-Phase-Y exporter and regression test. It regenerates the workbook with safe worksheet names without requiring the unavailable historical artifact_tool version. The portable export passed ZIP and spreadsheet-error checks.
## Recovered Phase Y exporter CLI recheck (2026-12-02)

Added a command-line wrapper to `gambling/betsheets/nfl/recovered_phase_y_export.py`.
It requires explicit model-row CSV, market-observation CSV, manifest JSON and a
new XLSX output path, then performs the same ZIP and spreadsheet-error checks as
the library API. Focused tests passed 2/2 with the bundled interpreter. This is
portable research presentation only: it does not score, authorize wagers, infer
cash P&L, or change the frozen model. A repository-wide rerun was attempted but
the current Windows sandbox could not open its temporary SQLite URI during the
database fixture and top-level test discovery lacked the historical package
import context; the last configured complete run remains 265 tests, 232 passed,
33 skipped.

The subsequent acceptance recheck also completed: `python -m gambling audit` and
`python -m gambling replay --date 2026-11-11` exited 0. The Dec. 6-7 blocked
workbook reopened with 4 sheets, 84 contracts, 168 model records and zero
spreadsheet error cells. Its unavailable quote, kickoff, sizing and cash-P&L
fields remain blocked rather than inferred.

A disposable frozen-package replay was attempted after that recheck. Payload
verification passed, but the first scorer import stopped with
`ModuleNotFoundError: scipy` in the bundled Windows interpreter. Consequently,
the package's 64 output hashes were not asserted as verified in this runtime;
the original evidence remains untouched.

The local evidence search also found no reconciled Bovada account export or
wager-settlement file. Available NFL forecast material is limited to archived
Nov. 18 inputs and a CAR-TB schedule review whose forecast fields are blank;
no current time-eligible benchmark was admitted and no cash P&L was inferred.

The latest ingestion report (retrieved 2026-12-01) still records `accepted: 0`;
the CAR-TB candidate is rejected as `NOT_OBSERVED_PREGAME`. This keeps the
current benchmark gate blocked and leaves production scoring unchanged.

The Gambling P&L chat also contains a settlement export attachment covering
2026-11-24 through 2026-12-01: 485 transaction records, SHA-256
`f77dae0d962630ad4e35aee9ef87d86d6193a47c2afd57c5c8add767de9460ab`. Its NFL
subset has 19 settled wagers and corresponding placement records. This is now
usable as a separate actual-cash source, but it has no verified model
prediction IDs; no unsupported wager-to-model links were created.

This export is the standing weekly cash authority until a newer export extends
or supersedes its coverage. Weekly NFL sheets should reuse it rather than
requiring a duplicate upload.

The new read-only `cash_reference.py` adapter preserves settled ticket facts,
wallet-fund components and source provenance for a separate cash reference
sheet. It emits `SOURCE_SETTLEMENT_FACTS_ONLY` and `NOT_INFERRED` statuses rather
than calculating model P&L. Focused adapter/export tests passed 4/4.

The adapter was then run against the real recovered export: 485 source
transactions yielded 213 settled sportsbook rows and 19 settled NFL rows. All
19 retained the source-only cash and unlinked-model statuses.

The complete NFL-focused regression set then passed 60 tests with 29 skips for
unavailable optional dependencies/fixtures. The run used the authority
exporter and repository-root import context; no frozen evidence or model
authority changed.

The pinned replay dependencies were subsequently installed successfully:
numpy 2.5.5, pandas 3.1.1, SciPy 1.18.1, scikit-learn 1.8.0 and joblib 1.6.0.
The scorer reached workbook export using a temporary `artifact_tool_v2` module
alias and UTF-8 mode, but the artifact RPC daemon timed out even after a
60-second startup allowance. The 64 deterministic replay hashes therefore
remain unverified; no archived evidence was modified.

The settlement adapter now also has a CLI. Against the standing export,
`--sport NFL` produced 19 audit rows; the focused cash-reference suite passed
3/3. The output remains source-only and unlinked to model predictions.

The Windows scorer/archive recheck then found and fixed a byte-level defect:
`Path.write_text` converted the normalized paste hash from LF to CRLF before
archive registration. `manual_run.py` now writes `paste.txt` as UTF-8 bytes;
the new regression test passed. A real 13-game Dec. 6–7 replay subsequently
registered its append-only archive receipt and produced 78 contracts/156 model
rows. All 156 rows were `AUDIT_ONLY_BLOCKED` because target kickoffs were not
independently verified and the pinned history lacked prior finals; numerical
EV coverage and positive records were both zero. The workbook rendered and
reopened with no Excel error cells.

The remaining fourteenth pasted game, Kansas City–Los Angeles, is retained in
the existing 14-game audit workbook but has no pasted kickoff; frozen history
places it on Dec. 3. It therefore remains explicitly blocked rather than being
assigned a Dec. 6 date. This is a provenance boundary, not a model failure.

An append-only chronology overlay was then built outside the frozen archive.
It records the official Week 13 schedule from
`https://www.nfl.com/schedules/2026/by-week/week-13` and cross-checks the 16
Week 12 final scores against
`https://downmarker.hedwire.com/schedule/2026/12` and
`https://www.southernindianasports.com/story.php?slug=nfl-scores-for-week-12-november-25-30-2026`.
The overlay is explicitly not raw final-receipt evidence. The replay admitted
all 13 date-bearing pasted games to the research path, then failed closed with
`NO_EXACT_RUN_CUTOFF`, `PRIOR_FINAL_AVAILABILITY_UNVERIFIED`, and
`MISSING_EXACT_QUOTE_TIMESTAMPS`; no scorer rows or EV were produced.

The NFL, NHL, NCAABB and NBA betsheet chats were searched for pregame quote
evidence. They contain manually pasted Bovada lines, but no attached receipt
with authenticated retrieval time, bookmaker event ID and market-side quote ID.
Those pastes remain manual odds evidence only; the quote-receipt gate stays
blocked.

Per the updated project policy, missing pregame receipts will now be handled as
`MISSING_PREGAME_RECEIPT`: the affected quote/wager is excluded from eligible
scoring or attribution but retained as an audit-only excluded row. The board
will not remain open waiting for a receipt that is not present.

The next Windows replay recheck identified and addressed three disposable-run
runtime defects without modifying the frozen archive: the installed
`artifact_tool_v2` package is exposed to the frozen exporter as `artifact_tool`,
the child scorer is forced into UTF-8 mode, and artifact-daemon startup is
allowed 120 seconds. The focused NFL recheck passed 11/11. The replay reached
workbook creation but the restricted session still timed out waiting for the
artifact daemon, so no scorer rows or EV were admitted and the overlay remains
blocked on provenance plus runtime availability.

The same replay was then rerun in the full execution context after adding the
parent presentation import fallback. It completed successfully and registered
run `2aa57dc809e1cbfbe8d9fb727d4a89ec8c25ca47de2929944324e1f97817dc42` with
156 model records. The output contains 78 contracts, 156 model rows, 11
numerical EV rows and one positive research record; the XLSX ZIP reopened
cleanly with no spreadsheet error markers. The report is
`RESEARCH_REPLAY_NOT_CERTIFIED`, not production-authorized: exact cutoff,
independent prior-final availability and authenticated quote timestamps remain
missing, and no nfelo or model-linked cash attribution was added.

