# NCAABB operational replay workflow

## One NCAABB command for both assistants • December 26, 2026

From the repository root use a pinned model interpreter and a private working data directory. Use the same completed run across assistants. These examples take paths to private local files. No odds fetch or wager submission is needed for replay.

~~~sh
python -m gambling daily NCAABB --date "$DAY" --capture "$QUOTES_CSV" --current-schedule "$CURRENT_CSV" --prior-schedule "$PRIOR_CSV" --ncaabb-history "$ACCOUNT_CONFIG" --no-record
python -m gambling daily NCAABB --date "$DAY" --board "$PASTE" --ncaabb-mode inferred --ncaabb-sources "$RECEIPTS" --as-of "$OFFSET_TIMESTAMP" --ncaabb-root "$PINNED_ROOT" --ncaabb-history "$ACCOUNT_CONFIG" --ncaabb-out "$NEW_OUTPUT"
~~~

Capture uses the registry in GAMBLING_DATA_DIR when present, even with --no-record. Restore the original registry context for replay. Preserve both schedule files and their digests separately. Omit --ncaabb-history only for a capture without account columns. Use a private store separate from the read-only account and scoring databases. An account cutoff after the slate's first tip cannot supply pregame cash.

Manual options include --ncaabb-mode archive for eligible earlier dates, official for the gated intake check, --ncaabb-retrospective for a matching private review, --ncaabb-previous for a prior positive CSV, and --ncaabb-payload-only for a run without Excel. Required receipts and root layout are below. Never mix a manual board with capture arguments. A stale review fails validation. Recheck the complete decision inventory and terms against that exact account revision before generating a new review.

Use inline.html, ledger.json and master_betsheet_pos_ev files at the capture run root or in the manual publication/ folder. Check the capture with python -m gambling archive verify "$RUN_DIR". For a manual run verify the publication and delivery hashes in daily.json. The full manual board.xlsx and source board.json are preserved for audit. The earlier board.html is a compatibility export. Use publication/inline.html for cross-assistant comparisons. Older dated commands below remain available for evidence replay.

## Phase 4 · Daily research entry point

Run from this directory with a new private output path, reconciled account configuration and verified Python and Node environments. No network fetch or model installation occurs.

~~~sh
python daily_score.py --day "$DAY" --mode inferred --paste "$PASTE" --sources "$RECEIPTS" --cutoff "$OFFSET_TIMESTAMP" --root "$PINNED_ROOT" --out "$NEW_OUTPUT" --ncaabb-history "$ACCOUNT_CONFIG" --retrospective "$REVIEW_DIR/review.json"
~~~

1. Use YYYY-MM-DD in America/Chicago and an ISO timestamp with offset. Supply the original paste and Phase 1 manifest.json plus ESPN YYYYMMDD.json files from November 1, 2026 through the day after the slate and trank.json. Archive may omit the following day. Each receipt must be available by cutoff. Keep all original observation times and hashes.
2. In a clean, separate directory copy the 11 files listed in phase4_pins.json from the verified source bundle at their exact relative paths. Unpinned executable files including bytecode fail validation. Never edit the source bundle or regenerate pins from unreviewed files.
3. Choose inferred for pregame research as of the same CT date with fresh receipts at cutoff. Choose archive for an earlier CT date with Week 8 and later blocked. Choose official for current intake with real-time freshness checks and all offered rows blocked until certification. No mode grants production eligibility. Keep the original paste timestamp uncertainty visible.
4. Omit --retrospective for verified history only. Use --previous with a previous same-day positive CSV for movement. Use --payload-only to omit Excel. Only consume a completed daily.json with verified manifest and delivery hashes. It records clocks, releases, input and code digests, eligibility and cash fingerprint. Retain failed folders separately. Revert by using the previous reviewed entry point with its original inputs in another directory.

### Candidate verification

From repository root, python -m gambling audit and python -m gambling replay --date 2026-11-11 passed. Python 3.13 unittest discover -s tests -p 'test*ncaabb*.py' -v ran 174 tests with 2 skipped. Discovery under gambling/betsheets/ncaabb_operational ran 29 passing tests. December 21 reproduced 40 of 41 games, 324 scores, 108 unevaluated V4 complements, 48 unoffered rows and 12 missing-prior blocks. The 18 V4 and 7 V5 positive rows span 24 contracts. All 120 scored totals were nonpositive. Separate simulated official intake blocked all 444 offered rows. Stale live intake failed. A synthetic held-out neutral reversal exercised the same inferred path. Private receipts and account files stay outside Git.

## Phase 3 private comparison

For the 2026 season from September 20 the exporter applies the owner's partial reporting start by default. The calendar cutoff and continuous coverage checks still apply. Rolling four weeks remain independent. An optional later start affects the labeled YTD window only.

```sh
python export_board.py "$RUN_DIR" --data-root "$PRIVATE_DATA_ROOT" --output "$OUTPUT.xlsx" --ncaabb-history "$ACCOUNT_CONFIG" --retrospective "$REVIEW_DIR/review.json"
```

Back up accounts, scoring and history databases first. Use the reconciled account revision. Run the separate frozen research review before exporting. Keep all files private. The input is a reviewed packet, not a generalized historical feature builder. For a pre-sealing historical run also supply --historical-export. Missing, changed or stale research evidence stops comparison export. Omit --retrospective to export only verified original history.

- The review manifest uses schema ncaabb-retro-v1, releases mapping V4 binary and V5 parameter SHA-256 digests, and sha256 entries for packet.json, decisions.json, variants.csv and retro.csv. The review must preserve source receipts, cutoff rules, model and scorer hashes, and alternate snapshot results. File digests check consistency. They cannot authenticate a decision.
- The packet contains fingerprint from the private history snapshot and tickets for all unmatched settled pregame singles. Each has ref, market, side, line, odds, regime and V4 and V5 objects with ev and segment. Use null EV for both if either model cannot be compared reliably. Empty segments cannot match an exact cohort. Original ticket facts come from accounts. Validate unique references, price, side, market, line and revision at export. Net values come only from the settled ledger.
- Stop and regenerate the review if the ledger changes. Do not relabel an old packet with a new fingerprint. Repeated exports do not create links or change cash. Check the Retro decisions partition against the reviewed subset and the separate Cash coverage tab against the entire ledger. Remove the optional argument to return to verified-only output. Synthetic tests use no real account data.

## Legacy replay with a prepared reference

Research only. Receipt validation covers live schedule and forecast intake. Same-date model inputs remain independently prepared. Week 8 feature certification is open.

1. Save the manually pasted Bovada board as `paste.txt`.
2. Supply a same-date, independently prepared feature reference CSV containing the original frozen model inputs and baseline forecasts. Do not reuse a different date's features. Missing or ambiguous reference matches fail closed. Reference tip times are retained if the paste omits them.
3. Use the recovered scorer bundle as `MODEL_ROOT` (contains run28, overlay and stage). Run in a new output directory:

```sh
python replay_board.py paste.txt --reference "$REFERENCE" --date YYYY-MM-DD --root "$MODEL_ROOT" --sources "$SOURCES" --output "$RUN_DIR"
python export_board.py "$RUN_DIR" --data-root "$PRIVATE_DATA_ROOT" --output "$OUTPUT.xlsx"
```

Run from this directory with the project installed or on PYTHONPATH. Use a fresh output stem. For private reconciled history pass `--ncaabb-history CONFIG` or use the local account configuration. Supply `--history-start 2026-09-20` for the requested partial-year display. Coverage must be continuous through the ledger cutoff. The default remains calendar YTD. Current history after the first tip cannot be used to restate an older board. An isolated historic ledger still requires `--legacy-cohorts` and a validated cash manifest.

The source folder contains a JSON array in `manifest.json` and the original response bytes. Each entry has `file`, `url`, `captured` (offset ISO timestamp) and `sha256`. Use ESPN Division I men's scoreboard files YYYYMMDD.json for yesterday, today and tomorrow, plus trank.json from the current season's Bart Torvik super schedule. The required set must be no older than 30 minutes. Older history files retain their original capture times. Preserve official team IDs, neutral venue, original event ID, and tip. A single reversed neutral match is permitted. Started, unavailable or uncertified games stay blocked. The current live feature gate closes from December 21, 2026 until the transition is certified separately.

For prior CT dates use `--archive` on replay. A historical source manifest may omit the next day. Without sources this option only replays a frozen same-date reference. Use `--historical-export` on the exporter only for old reports that predate per-file hash recording. Keep the originals. Do not reclassify these exports as fresh intake. No sportsbook requests occur. Manual paste time and bookmaker event and market-side IDs remain unknown. Never use ESPN IDs as bookmaker IDs.

The default exporter uses Node with the bundled artifact-tool runtime. Set NODE_BINARY and CODEX_PRIMARY_RUNTIME_NODE_MODULES if needed. It produces .json, .positive.csv, .html and .xlsx plus a .manifest.json containing their hashes and revision. Check the manifest before consuming any output. Use `--payload-only` to omit Excel. Each delivery uses one ledger snapshot and leaves unsupported cash blank. Keep all inputs and outputs private.

The payload includes the full contract inventory, positive-signal rows, cash
attribution labels, baseline rows and provenance. `--provenance` accepts an
optional JSON file documenting the feature source, archived game counts,
venue assumptions and season-week inference. For integer spreads and totals,
V5 shadow EV uses the V4 push estimate under the refund-on-push policy; a
missing estimate leaves V5 EV blank for that side.

For a subsequent same-date board, pass `--previous "$PREVIOUS.positive.csv"` to the exporter. Use only a prior CSV that contains Game ID, Market, Side and Model columns. The positive CSV is the chat presentation source; the workbook preserves all contract sides, including missing prices and blocked rows.

The cash loader requires `cash_manifest.json` in PRIVATE_DATA_ROOT with `schema_version: 1`, `sport: NCAABB`, `as_of_date` (ISO calendar date), `covered_markets` (lowercase list of markets in parent cohort report), `settled_totals` (bets, pnl_cents, risk_cents), and `sources` entries for `ledger`, `cohorts`, `exact_segments` (each with relative path and SHA-256). Supply independently reconciled control totals and refreshed cohort evidence for each ledger version. The loader checks hashes, unique settled wager IDs, cutoff dates, control totals and parent market reconciliation. Exact and retrospective cohort membership still relies on the supplied attribution report; this is not independent wager-level attribution certification. Never commit private ledgers or wager-level exports. Exact structural segment, original model-tier, retrospective role-tier and market-only returns are distinct, nonadditive cohorts. Unknown is not zero. Baseline forecasts must carry their capture date. No paper substitution, model promotion or automatic wager authorization.

Regression evidence: 45-game replay (44 scored) and 7-game replay (7 scored); prior numerical scorer parity 24,480 cells. Repeated evening export after Game ID fix: 4/4 existing, zero false new. Source acquisition remains external. The receipt-backed path validates the supplied responses. Prior raw paste fixtures were reconstructed, not independently archived.

Repository acceptance: the exporter and replay interface must be tested together with the committed parser and cash loader before release. The pregame metadata gate is separate and does not authenticate sources. Do not consider a gate pass production authorization.

## Saved capture comparisons

Both assistants may add --ncaabb-comparisons FILE and --ncaabb-comparisons-sha256 DIGEST together to the capture command above. Use only an independently reviewed pregame bundle. See [schema and checks](../ncaabb/capture_comparisons.py). Verify the original provider and scorer receipts before pinning. The check validates the bundle against the capture and frozen V5 parameter identity. It cannot authenticate the external producer or recover missing scores. Retain the bundle with the capture. Do not populate it with forecasts retrieved later.

Compare the same sealed ledger and run ID. V5 stays research only and T-Rank stays a separate moneyline benchmark. See inline details and the separate comparison worksheet in the master workbook. Missing comparisons never promote, suppress or replace a V4 signal. The calendar now starts November 1 for season 2027, with December 20 in week 8. Replaying the prior calendar requires its original application version.
