# NFL ChatGPT artifact reconciliation (2026-12-24, Claude Code)

**Inputs:** ChatGPT "NFL Betsheet — Unmerged Artifact and Logic Audit" and its follow-up prompt (both 2026-12-22). They name two ChatGPT Library workbooks:

| Artifact | Captured | Reachable here | Workbook hash |
|---|---|---|---|
| `NFL_CURRENT_ALL_SCORES_20261118_191501CT.xlsx` | 2026-11-18 7:15:01 PM CT | **No.** The ChatGPT Library links need a ChatGPT session; the file is not on the PC, in Drive backups or in `backup_files` | Not verified |
| `NFL_ALL_SCORES_DUAL_EV_20261118_080446CT.xlsx` | 2026-11-18 8:04:46 AM CT | **No** (same reasons) | Not verified |

**Source hashes in the morning workbook:**

- **Bovada** `8f57a554…466b` is the Nov 18 raw Bovada response recorded in `NFL_RECOVERY_CHECKPOINT_2026-11-28.md` (`NFL_NFELO_BASELINE_V1/captures/current_20261118/bovada.json`, receipt 14:04:46 UTC). Native replay of that capture reproduced its `quotes_csv` byte for byte on 11/28.
- **nfelo** `9772aa51…eaf` does not appear in the repository or in `gambling.sqlite`.
- **Neither source file is on the PC.** Both were searched for by name and by hash in the live database on 12/24.

The historical workbooks therefore stay **comparison inputs only, not golden fixtures**. Parity is not claimed.

## Matrix

Status key: **On main** (path), **Overlay** (post-kickoff, retrospective only), **Not shown** (kept as audit or model input, not a user column), **Not adopted** (with reason), **Unverified** (needs the workbook).

| Recovered field or rule | Status on `main` | Where |
|---|---|---|
| Opening spread/total/ML line and price, every side | **On main** (nfl/5, display) | `nfl_v1.opening_prices`, `_opening`: first public Bovada pregame quote at or before the run; sheet columns Opening Line / Odds / Quote CT |
| Movement from open (line and price) | **On main** | `nfl_open_line_change` (signed line), `nfl_open_decimal_change` (decimal odds); HTML "From open"; short sheet since #157 |
| Closing line and price | **Overlay** | `scripts/nfl_history.py`: last fresh pregame observation; never on the pregame sheet (closing is post-kickoff) |
| `home/away_clv_from_open`, CLV | **Overlay** | `nfl_history.py` computes CLV against the last fresh pregame observation, and only when the line did not change; "unavailable" with a reason otherwise. The workbook's open-based CLV formula is **unverified** |
| `home/away_open_ev`, `home/away_close_ev` | **Not adopted** | EV at a different price or line needs the frozen scorer to re-score that quote. The scheduled sheet shows EV only at the captured price. Open/close EV would be a research overlay, not a sheet column |
| Cover, push, loss probabilities | **On main** | Model: `p_win`/`p_push`/`p_loss` (model-only fields). nfelo: `nfelo_ingest` columns `nfelo_{home,away}_{cover,push,loss}_prob_close`; `nfelo_guard` rejects a nonzero push on a half-point line |
| `forecast_observed_utc`, `source_commit`, `cohort` | **Not shown** (audit) | `nfelo_ingest`/`nfelo_guard`: approved commit, `PROSPECTIVE_CAPTURE` cohort, observation before kickoff. Scheduled nfelo source: `manifest.inputs.nfelo` (url, commit, retrieved_utc, sha256) |
| Quote capture CT/UTC, source SHA-256, batch ID | **On main** | `quote_as_of_utc`, `quote_id`, `source_quotes_sha256_16`, `board_sha256`; run manifest and `run_archive.json` seal |
| nfelo adjustments (home field, bye, division, surface, time, QB) | **Not shown** | Inputs of nfelo's published probability; the sheet uses the published value only. Not re-derived |
| Exact-handicap nfelo cover probability | **On main, tested** | `gambling/models/nfl/nfelo.baseline` (`LINE_MISMATCH` unless the Bovada line equals the published line to 1e-8); `nfelo_provisional` `HANDICAP_MISMATCH`. Tests: `test_nfl_v1`, `test_nfl_v5_sheet`, `test_nfelo_provisional` |
| No nfelo totals forecast | **On main, tested** | `UNSUPPORTED_TOTAL`; `test_nfl_v1`, `test_nfl_v5_sheet`, `test_nfl_reconciliation_rules` |
| Moneyline tie mass unspecified | **On main, tested** | Status `WIN_PUBLISHED_TIE_HANDLING_UNSPECIFIED`; the EV is binary b·p − (1 − p), labelled as such |
| Missing calibrated values are N/A, not zero | **On main, tested** | Dash with reason in the sheets; `baseline_ev` returns None; `test_nfl_reconciliation_rules` |
| 4W/YTD cash | **On main** (shared) | `gambling/accounts/cash_windows.py`; tracked YTD from 9/19 CT (`docs/betsheets/tracked-cash.md`); boundary, DST and coverage tests in `test_nba_cash_windows` |
| Bet Status | **On main** (shared rule) | `nfl_v1.bet_status` with the NBA rule on primary single-ticket NFL links (`ticket_sheet_links`) |
| Cash cohort and duplicate tickets | **On main** (shared) | `cash_windows.distinct_links`: one entry per Bovada reference; a conflicting duplicate makes the cohort `INVALID_SETTLEMENT` (tested) |
| Push settlement in cash | **On main** | Cash is the reconciled Bovada `net_pnl_cents`; a push counts as a settled bet at $0. No inference from quote outcomes. Not checked against the workbook (unverified) |
| Line-movement labels and thresholds | **Unverified** | Main shows the numeric move, without labels or thresholds |
| Column order, formats, filters | **On main** | `docs/betsheets/all-sports-inline.md` and `claude/betsheet-standard.md` columns 1–24 plus NFL additions; no documented NFL difference found |
| Injury, weather, rest beyond bye, consensus or handle %, other benchmarks | **Not adopted** | Not recovered by ChatGPT either; no model uses them |

## Tests run (2026-12-24)

- `tests/test_nfl_reconciliation_rules.py` (new, 4 tests, OK): American-to-decimal conversion; nfelo EV math for moneyline and half-point spread; no value for an integer spread, missing line, total, missing probability or missing price; move from open.
- Existing tests that cover the other rules: `test_nfl_v1`, `test_nfl_v5_sheet`, `test_nfelo_provisional`, `test_nfelo_guard`, `test_nba_cash_windows`, `test_sheet_links`.

## Open items for ChatGPT

1. Export the two workbooks (or their Inputs tab as CSV) with SHA-256 hashes, so a parity comparison can be run.
2. Give the open-based CLV formula and any line-movement label thresholds used in the workbooks.
3. Provide the nfelo source file with SHA-256 `9772aa51…eaf`, if it still exists.

No model release, tier, role, calibration, sizing or authorization changed.
