# NCAABB operational replay workflow

Status: same-date replay only; research authorization. No fresh-date feature certification.

1. Save the manually pasted Bovada board as `paste.txt`.
2. Supply a same-date, independently prepared feature reference CSV containing the original frozen model inputs and baseline forecasts. Do not reuse a different date's features. Missing or ambiguous reference matches fail closed. Reference tip times are retained if the paste omits them.
3. Use the recovered scorer bundle as `MODEL_ROOT` (contains run28, overlay and stage). Run in a new output directory:

```sh
python replay_board.py paste.txt --reference "$REFERENCE" --date YYYY-MM-DD --root "$MODEL_ROOT" --output "$RUN_DIR"
python export_board.py "$RUN_DIR" --data-root "$PRIVATE_DATA_ROOT" --output "$OUTPUT.xlsx"
```

For a subsequent same-date board, pass `--previous "$PREVIOUS.positive.csv"` to the exporter. Use only a prior CSV that contains Game ID, Market, Side and Model columns. The positive CSV is the chat presentation source; the workbook preserves all contract sides, including missing prices and blocked rows.

The cash loader requires `cash_manifest.json` in PRIVATE_DATA_ROOT with `schema_version: 1`, `sport: NCAABB`, `as_of_date` (ISO calendar date), `covered_markets` (lowercase list of markets in parent cohort report), `settled_totals` (bets, pnl_cents, risk_cents), and `sources` entries for `ledger`, `cohorts`, `exact_segments` (each with relative path and SHA-256). Supply independently reconciled control totals and refreshed cohort evidence for each ledger version. The loader checks hashes, unique settled wager IDs, cutoff dates, control totals and parent market reconciliation. Exact and retrospective cohort membership still relies on the supplied attribution report; this is not independent wager-level attribution certification. Never commit private ledgers or wager-level exports. Exact structural segment, original model-tier, retrospective role-tier and market-only returns are distinct, nonadditive cohorts. Unknown is not zero. Baseline forecasts must carry their capture date. No paper substitution, model promotion or automatic wager authorization.

Regression evidence: 45-game replay (44 scored) and 7-game replay (7 scored); prior numerical scorer parity 24,480 cells. Repeated evening export after Game ID fix: 4/4 existing, zero false new. Fresh-date input acquisition and refreshed T-Rank retrieval remain outside this replay implementation. Prior raw paste fixtures were reconstructed, not independently archived.

Repository acceptance: the exporter and replay interface must be tested together with the committed parser and cash loader before release. The pregame metadata gate is separate and does not authenticate sources. Do not consider a gate pass production authorization.

## December 1 authoritative cash refresh

For the fixed Bovada accounts snapshot `bovada_pnl_authoritative_2026-12-01.sqlite`, create a new, empty **private** directory and run:

```sh
python refresh_cash.py /path/to/bovada_pnl_authoritative_2026-12-01.sqlite /private/ncaabb_cash_2026-12-01
```

Point `export_board.py --data-root` at that directory. The exporter checks the database's sport and market controls, hashes all output CSV files, and excludes three void tickets from the settled-only manifest. Verified totals: 281 settled NCAABB tickets, $3,685.14 stake, -$1,152.03 realized ticket P&L through December 1 (market-only attribution). The original database summary includes 284 tickets and $3,697.14 stake because it counts those voids. The new 82 tickets settled after November 24 carry `NOT_EVALUATED` prebet evidence; no model-tier or segment cohort may be derived from them. The script emits an empty exact-segment table and parent market cohorts only. Do not combine the previous cohort CSV with this ledger. The source DB and generated outputs are private and must not be committed.

The December 1 research workbook still uses the November 24 cash cohorts. A new workbook export using the refreshed manifest must be identified as a separate version and retain the market-only attribution label. Its archived T-Rank capture is November 26, 13:48:22 UTC across all 80 listed forecasts; a current December 1 forecast capture was not verified. These remain research-only figures.

## Preserve replay evidence

Each new `replay_board.py` run now copies the exact supplied `paste.txt` and feature reference bytes to `source_paste.txt` and `source_reference.csv` inside the run directory. `report.json` records their SHA-256 hashes and lengths. Retain the entire run directory with the workbook so future reviewers can reproduce its inputs. This archive does not prove that the reference was captured before tip; `feature_capture_time` remains `unverified` unless independently evidenced. Older December 1 and December 2 research workbooks cannot be retroactively certified from their scored contract rows alone.
