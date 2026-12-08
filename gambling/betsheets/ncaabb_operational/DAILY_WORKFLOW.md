# NCAABB operational replay workflow

Status: same-date replay only; research authorization. No fresh-date feature certification.

1. Save the manually pasted Bovada board as `paste.txt`.
2. Supply a same-date, independently prepared feature reference CSV containing the original frozen model inputs and baseline forecasts. Do not reuse a different date's features. Missing or ambiguous reference matches fail closed. Reference tip times are retained if the paste omits them.
3. Use the recovered scorer bundle as `MODEL_ROOT` (contains run28, overlay and stage). Run in a new output directory:

```sh
python replay_board.py paste.txt --reference "$REFERENCE" --date YYYY-MM-DD --root "$MODEL_ROOT" --output "$RUN_DIR"
python export_board.py "$RUN_DIR" --data-root "$PRIVATE_DATA_ROOT" --output "$OUTPUT.xlsx"
```

If the Python `artifact_tool` package is unavailable, create the same contract
and positive-signal payload with `--payload-only`, then build the workbook
with the supported JavaScript runtime:

```sh
python export_board.py "$RUN_DIR" --data-root "$PRIVATE_DATA_ROOT" --output "$OUTPUT.xlsx" --payload-only
node build_workbook.mjs "$OUTPUT.json" "$OUTPUT.xlsx"
```

The payload includes the full contract inventory, positive-signal rows, cash
attribution labels, baseline rows and provenance. `--provenance` accepts an
optional JSON file documenting the feature source, archived game counts,
venue assumptions and season-week inference. For integer spreads and totals,
V5 shadow EV uses the V4 push estimate under the refund-on-push policy; a
missing estimate leaves V5 EV blank for that side.

For a subsequent same-date board, pass `--previous "$PREVIOUS.positive.csv"` to the exporter. Use only a prior CSV that contains Game ID, Market, Side and Model columns. The positive CSV is the chat presentation source; the workbook preserves all contract sides, including missing prices and blocked rows.

The cash loader requires `cash_manifest.json` in PRIVATE_DATA_ROOT with `schema_version: 1`, `sport: NCAABB`, `as_of_date` (ISO calendar date), `covered_markets` (lowercase list of markets in parent cohort report), `settled_totals` (bets, pnl_cents, risk_cents), and `sources` entries for `ledger`, `cohorts`, `exact_segments` (each with relative path and SHA-256). Supply independently reconciled control totals and refreshed cohort evidence for each ledger version. The loader checks hashes, unique settled wager IDs, cutoff dates, control totals and parent market reconciliation. Exact and retrospective cohort membership still relies on the supplied attribution report; this is not independent wager-level attribution certification. Never commit private ledgers or wager-level exports. Exact structural segment, original model-tier, retrospective role-tier and market-only returns are distinct, nonadditive cohorts. Unknown is not zero. Baseline forecasts must carry their capture date. No paper substitution, model promotion or automatic wager authorization.

Regression evidence: 45-game replay (44 scored) and 7-game replay (7 scored); prior numerical scorer parity 24,480 cells. Repeated evening export after Game ID fix: 4/4 existing, zero false new. Fresh-date input acquisition and refreshed T-Rank retrieval remain outside this replay implementation. Prior raw paste fixtures were reconstructed, not independently archived.

Repository acceptance: the exporter and replay interface must be tested together with the committed parser and cash loader before release. The pregame metadata gate is separate and does not authenticate sources. Do not consider a gate pass production authorization.
