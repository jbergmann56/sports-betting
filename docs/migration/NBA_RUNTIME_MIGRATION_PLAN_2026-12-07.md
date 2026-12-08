# NBA module and bet-sheet migration plan (sport 1 of 5)

**Date:** 2026-12-07 · **Owner:** Claude Code (operational) · **Base:** `integration/c1-operational-20261207` (#46)
**Goal:** one NBA runtime inside `python -m gambling` that produces the canonical NBA bet sheet from a pasted or captured Bovada board, certified by dual-run and cut over by the user. NBA also proves the shared `betsheet_run_v1` contract that the other four sports will reuse.
**Out of scope:** any model change. R4 stays champion, R3 challenger, V3 shadow (registry, migrations 0005/0010). R3-vs-R4 research (#27/#41), the Clippers history-name question and V27 refits stay with ChatGPT.

## 1. Inventory: what produces NBA sheets today

Frozen model code is **not** in question and is not touched: `legacy_models/nba_r4`, `nba_r3`, `nba_v3_full_market` and their adapters `gambling/models/nba/{r4_legacy,r3_legacy,fullmarket}.py` (hash-verified, golden `NBA_R4_20261112` and `nba_consolidated_20261128` exact). The duplication is in the layers around them:

| # | Entry point | Input | Output | Unique capability | Gaps |
|---|---|---|---|---|---|
| A | `python -m gambling daily NBA` (`gambling/pipeline/nba.py`) | Bovada **capture** `quotes.csv` | Shared 54-column sheet (`scoring.sheet`) + `fullmarket.csv`; recorded in `pipeline_runs` (0009) | CLI, ESPN history refresh from `official_game_results`, run recording, R3 BLOCKED-with-reason handling | No pasted-board intake; no cash P&L; no external baselines; no previous-run diff; status `UNVALIDATED_GENERALIZED_WRAPPER` |
| B | `python -m gambling.pipeline.nba_runtime score` | **Pasted** quotes (JSON 12-field / object) or capture CSV, `--as-of` | 66-column full-market workbook (`nba_fullmarket.ORDER`) | Pasted lines, accounts-DB actual P&L + open exposure, Dunks & Threes / Hoops columns, previous-run line/EV changes, partial boards, verification label | Not on the `gambling` CLI; writes no run record; second column schema |
| C | `gambling.pipeline.nba_export` → `NBA_SCORING_RUNTIME.zip` | — | Portable copy of B + frozen releases + history | Runs without the repo | A third place the runtime lives; every fix must be re-exported |
| D | `gambling.betsheets.nba.build_frozen_sheet` | Archived Nov 12 board only | Shared sheet | Adapter v2 golden test | Docstring still says R3 BLOCKED (stale); not an operational path |
| E | Outside the repo: ChatGPT V4.14 platform (live ledger 23,847 entries, closing observer, `NBA_LIVE_FEATURES_V1_R4`) and ChatGPT chat bet sheets | Chat-pasted lines | Chat tables / workbooks | Closing-line observations, paper ledger | Not reproducible from the repo; live feature engine not adopted (Nov 28 reconciliation) |

## 2. Keeper decision

| Criterion | A daily | B runtime | C package | D frozen sheet |
|---|---|---|---|---|
| Runs registered releases unchanged | yes | yes | yes | yes (Nov 12 only) |
| Golden parity exact | yes | yes (shares `fullmarket.run_frozen`) | yes | yes |
| Full contract (all rows, P(push), EV basis, Kelly status, cash P&L, external, new/changed) | partial | most | most | partial |
| Pasted Bovada board | **no** | yes | yes | no |
| CI tests | yes | yes | via repo | yes |

**Recommendation:** one runtime = **A's orchestration with B's features**. `python -m gambling daily NBA` becomes the only operational command. It takes either a capture or a pasted board, records the run, and writes one canonical row set; B's row builder (`nba_fullmarket.build_rows`) becomes the NBA extension of the shared contract rather than a second schema.
- B (`nba_runtime`) becomes a thin alias that calls the same code, kept for one release so existing commands keep working, then retired.
- C (portable package): retire unless you still need to run NBA outside the repo. You run everything from VS Code on your PC, so I recommend retiring it.
- D stays as a test fixture only (docstring corrected).
- E: ChatGPT's live ledger is imported as research evidence into model-data; its chat bet sheets stop being operational once cutover happens.

## 3. Contract: one row set, three views

Today NBA has two schemas: the shared 54-column `scoring.sheet.COLUMNS` and the 66-column NBA workbook. Target `betsheet_run_v1` (migration plan §4):

- **Core (all sports):** the 54 shared columns, plus `source_kind` (`USER_PASTED` / `PUBLIC_FEED_CAPTURE` / `ARCHIVED_CAPTURE`), `quote_freshness`, `book_quote_status` kept separate from `model_status` and `action_status`, `run_id`, and SHA-256 of the raw board.
- **Cash P&L block (all sports):** `historical_cash_pnl`, `cash_stake`, `n_bets`, `pnl_per_bet`, `cash_coverage` from the accounts DB only, null with reason when lineage is missing. The backtest and paper P&L columns stay separately labelled.
- **NBA extension:** V3 probability basis (P(win|decisive), break-even, conditional vs unconditional EV, frozen scorer EV), segment and sample size, Dunks & Threes / Hoops EV with status, model margin/total, structural win P.
- **Outputs:** `betsheet.csv` (every row), `betsheet.xlsx`, `betsheet.json`, `manifest.json` (hashes of board, history, releases, outputs). The positive-EV view for chat/mobile is a filter over the same rows.

A column map (54 → v1, 66 → v1) is committed with the contract, so every current column has exactly one destination or a documented drop reason.

## 4. Phases and exit criteria

| Phase | Work | Exit criterion |
|---|---|---|
| **N0 Base** | #46 merged (or work continues on its branch); `sync preflight` on your live DB clean | `unknown_to_code: []`, `hash_mismatch: []` |
| **N1 Parity baseline** | Run A, B and D on identical inputs (Nov 12 golden board, Nov 28 consolidated fixture, one recent pasted board) and diff row by row | Probabilities, EV, Kelly, tiers identical across A/B/D; every other difference listed and explained |
| **N2 Contract** | `betsheet_run_v1` core + NBA extension in `docs/betsheets/shared-contract.md`; 54→v1 and 66→v1 maps; contract tests | Tests prove row conservation (every quoted side × release present) and no-double-count |
| **N3 One intake** | `daily NBA --board <file> --as-of <UTC>` for pasted text/JSON/CSV alongside `--capture`; raw paste stored privately and hashed; time unknown → `HISTORICAL_OR_UNVERIFIED` | Same board via paste and via capture gives identical scored rows |
| **N4 One writer** | Canonical rows → CSV/XLSX/JSON/manifest; positive-EV filtered view; recorded in `pipeline_runs`; new/line-changed/price-changed vs previous run | XLSX and CSV row-equivalent; filtered view ⊂ full sheet |
| **N5 Joins** | Accounts cash P&L + open exposure (B's code), ESPN history refresh (A's code), external columns `UNAVAILABLE` unless supplied | Cash P&L null-with-reason when accounts coverage is short; never $0 |
| **N6 Retire duplicates** | B → thin alias; C → retired (or kept, per your decision); D → test only; `UNVALIDATED_GENERALIZED_WRAPPER` replaced by a per-run validation status | Full suite + golden green; no NBA code path left outside `daily NBA` |
| **N7 Dual-run** | Three complete NBA slates: `daily NBA` vs the current producer (§5) on the same board | Zero unexplained material differences (P, EV, Kelly, tier, status) |
| **N8 Cutover** | Your dated approval; receipt `APPROVED_DEPLOYED` for R4 champion pinned to the deployed SHA; rollback = previous commit + runtime alias | `sync reconcile` clean; cutover record in `docs/research/decisions/` |

N1–N6 is development; N7 depends on three NBA game days with your boards.

## 5. What I need from you

1. **Which NBA sheet is your current reference** for the dual-run: ChatGPT's chat sheets, the `nba_runtime` workbook, or `daily NBA` output. If it's ChatGPT, ChatGPT keeps producing it until N8; I need its sheet plus the exact board for each of the three slates.
2. **Portable package (C):** retire or keep.
3. **Accounts export after Nov 24**, so the cash P&L join has current coverage (otherwise it shows `UNKNOWN`, by design).
4. Three game days for N7. With N1–N6 done first, the dual-run can start within about a week.

## 6. Risks

- **Probability-basis mismatch is already known.** The frozen scorer's EV is conditional on a decisive result, while the V3 layer is unconditional (Nov 28 reconciliation). The dual-run must compare like with like; both stay on the sheet with labels.
- **History freshness.** The scorer rejects history more than 7 days stale. ESPN finals must be current before each run; the pipeline stops rather than scoring on stale history.
- **Team names.** The Clippers split stays as recorded; new ESPN names stop the run unless explicitly allowed.

## 7. N1 results (2026-12-07)

Test: `tests/test_nba_n1_parity.py` (5 tests, pinned model environment). Board: verified Nov 28 native capture (`nba_consolidated_20261128`) and the same board in the pasted 12-field JSON form. The Nov 12 frozen-sheet path (D) was already proven byte-identical to the daily pipeline (A) by `tests/test_pipeline_nba.py`.

| Comparison | Result |
|---|---|
| Runtime (B), pasted JSON vs captured CSV | 64 = 64 rows, same keys. **Every model field identical.** Only provenance differs: evidence category, verification, event/price/contract IDs, quotes hash, and tip time |
| Daily sheet (A, 54 cols) vs runtime (B, 66 cols): coverage | Same 60 contract × release pairs (30 quoted sides × R4, R3) |
| A vs B on the 4 rows the frozen scorer evaluated (3 R4 PRODUCTION_QUALIFIED, 1 R3 QUALIFIED_NOT_WAGER_AUTHORIZED) | P(win), P(push), P(loss), EV, Full Kelly identical; Adjusted Kelly within 7e-17; original tier identical |
| Quote identity | All 60 A `quote_id` values equal `BOVADA:` + B `Price ID` |

**Conclusion:** there is one model computation and it agrees exactly everywhere. Consolidation is a presentation and intake problem, not a scoring problem.

**Divergences to resolve in N2** (asserted in `test_known_divergences` so they are changed deliberately):

| # | Divergence | Rule / recommendation |
|---|---|---|
| D1 | The runtime gives the 30 sides the frozen scorer never evaluated an original tier of **Pass**; the daily sheet labels them `NOT_EVALUATED_BY_MODEL` / tier `NONE` | Project rule 3: not evaluated ≠ Pass. Contract keeps the daily sheet's labels |
| D2 | Same Adjusted Kelly value, two labels: `LEGACY_NOT_PORTFOLIO_CERTIFIED` vs `SHADOW_ONLY: … not certified; open exposure NOT SUPPLIED` | One vocabulary in the contract (`adjusted_kelly_certification` + reason, including exposure coverage) |
| D3 | The daily sheet carries no probability on 56 of 60 rows; the runtime gives a broad V3 calibrated probability on every row (research only, not authorized) | Keep the authorized P where the frozen scorer evaluated; carry V3 broad P/EV as research columns with the source named, never as a tier. *(N2 implemented this as `research_*` with source `BROAD_V3_CALIBRATED`, not `derived_*`; see §8.)* |
| D4 | A pasted 12-field board has no start time (`Tip CT` = UNKNOWN), so chronological order is lost | N3 intake: accept `start_utc` per game, or join the ESPN schedule and label the source; never invent a time |

Not yet done in N1: a recent user-pasted board compared against your current reference sheet. That needs the board and sheet from you (§5).


## 8. N2 results (2026-12-07)

Module `gambling/betsheets/contract.py`; tests `tests/test_betsheet_contract_v1.py` (23 tests: 14 run without the model environment, 9 more need it and cover the Nov 28 golden merge). Contract text: `docs/betsheets/shared-contract.md` § betsheet_run_v1.

| Step gate (plan) | Result |
|---|---|
| 54→v1 map | v1 begins with the 54 shared columns in order; the merge leaves all 54 byte-equal to the daily sheet on all 60 rows |
| 66→v1 map | Every runtime column has one documented destination; a test fails if a column is added without a decision. Three columns are dropped only because the test recomputes them from kept fields (break-even, edge, conditional EV) |
| Row conservation | 64 runtime rows + 60 daily rows → 60 v1 rows, unique `(quote_id, model_release_id)`, `validate_v1` clean |
| No double counting | The runtime positive-EV view lists a contract twice when both its original-tier and broad rows are positive; the v1 view lists it once. The test asserts the exact difference and that the fixture exercises it |

| Divergence | Resolution in v1 |
|---|---|
| D1 | 30 not-evaluated sides keep tier `NONE` and no pricing; the runtime's `Pass` becomes `research_tier` |
| D2 | One vocabulary: certification `LEGACY_NOT_PORTFOLIO_CERTIFIED` plus exposure status `OPEN_EXPOSURE_NOT_SUPPLIED` on the 4 sized rows; null elsewhere |
| D3 | Broad V3 probability on all 60 rows as `research_*`, `RESEARCH_ONLY_NOT_AUTHORIZED`; frozen `p_win` still empty on the same 56 rows |
| D4 | Contract carries `start_time_status` and the validator rejects an invented time. Accepting or joining a real start time is N3 |

Other results: a pasted board and the captured board give identical research columns; a tampered runtime row (EV changed) or an unmatched runtime row raises `ContractError`.

**What N2 did not do.** The runtime's own outputs are unchanged and the golden fixtures still pin them, so the runtime still prints `Pass` and `SHADOW_ONLY` until N4 replaces its writer; `test_known_divergences` in the N1 test keeps asserting that legacy output on purpose. No sport writes v1 files yet. One production-code line moved: the runtime's "not evaluated" reason string became the constant `NOT_EVALUATED_REASON` (same text; fixture hashes unchanged).

**Deviation from §7.** D3 was planned in `derived_*` with source `V3_BROAD_SHADOW`. `derived_*` carries no EV or Kelly by decision 3, but the approved presentation standard shows research EV, so v1 uses a separate `research_*` set.

**Next: N3**, one intake path for captured and pasted boards (start time from the board, or the ESPN schedule with its source labelled; never invented).


## 9. N3–N5 results and N6 status (2026-12-07)

Code: `gambling/pipeline/nba_board.py` (intake), `gambling/pipeline/nba_v1.py` (writer and accounts joins), `run_nba_daily(board=…, accounts_db=…)`, CLI flags `--board`, `--as-of`, `--accounts-db`, `--no-accounts`. Tests: `tests/test_nba_n3_n5.py` (12 tests; 4 need the model environment).

### Operational command

```
python -m gambling daily NBA --date 2026-12-07 --board board.md --as-of 2026-12-07T17:30:00Z
python -m gambling daily NBA --date 2026-12-07                       # newest Bovada capture
```

`board.md` is the pipe table you already paste (`| Game | Away spread | Home spread | Away ML | Home ML | Total |`, rows like `| ORL @ WAS | -4 (-105) | +4 (-115) | -165 | +140 | 218.5 O/U -110 |`; optional `Tip` column, ISO UTC). The scorer 12-field `.json` and a capture `quotes.csv` are also accepted. The run folder gets `betsheet_v1.csv/.json/.xlsx` and `betsheet_v1_positive_ev.csv` beside the existing `betsheet.csv` (still the recorded sheet) and `fullmarket.csv`.

| Step | Exit criterion | Result |
|---|---|---|
| N3 one intake | Same board pasted and captured gives identical scored rows | Nov 28 board as pipe table vs native capture: 60 = 60 rows, same keys; every model column identical. Differences limited to 17 provenance columns (event/quote/contract IDs, start time and its status/source, run id, source kind, freshness, board hash, score/scored time, verification, evidence category, previous-run label) |
| N3 start times | Board, else stored ESPN scoreboard (source named), else unknown; never invented | Implemented; validator rejects an invented time; pregame guard refuses lines read at/after a known tip |
| N3 incomplete boards | — | Refused with the list of missing prices (the runtime's partial-board research mode is not carried over; see N6) |
| N4 one writer | XLSX and CSV row-equivalent; filtered view ⊂ full sheet; new/changed vs previous run | Proven in tests; previous run matched by game identity, so a pasted refresh compares against a captured run of the same slate (Nov 28: 60 UNCHANGED) |
| N5 joins | Cash P&L null-with-reason when coverage is short; never $0 | `cash_*` only through strict pre-bet release/market/tier links; otherwise null with `cash_coverage` reason. Open exposure counted only when the accounts export covers the quote time (`open_exposure_status`). Accounts DB is joined by default when `data/accounts/accounts.sqlite` exists |

On the Dec 7 snapshot of your accounts database the join reports `NO_STRICT_PREBET_LINKS` (accounts run 4, NBA placements through 2026-11-09) and exposure `UNKNOWN_COVERAGE`: the accounts export ends before the slate. That is the designed result until the post-Nov-24 export is imported.

### N6 status — partial

| Item | Status |
|---|---|
| Per-run validation status | `manifest.run_validation` (hash verification, history staleness, quote source/freshness, v1 contract, dual-run pending). `validation_status` stays `UNVALIDATED_GENERALIZED_WRAPPER` until N7 |
| D (`build_frozen_sheet`) | Test fixture only; docstring already current |
| B (`nba_runtime`) → alias | **Not yet.** B still has three capabilities `daily NBA` lacks: Dunks & Threes / Hoops probability files, partial-board research rows, Basketball-Reference history refresh. Making B an alias would drop them. Port or retire each (your call), then alias |
| C (`NBA_SCORING_RUNTIME.zip`) | Awaiting your keep/retire decision (§5.2) |

**Known divergence D5 (new):** for a pasted board, Clippers games are not scored while the history holds both Clippers spellings (the runtime's rule, kept); a capture is scored as before. Listed in the manifest and printed by the CLI. Resolves with the Clippers history decision (ChatGPT).

**Next:** N7 dual-run needs three NBA slates with your board and your current reference sheet (§5.1).

## 10. N6 complete, N7 complete, N8 prepared (2026-12-08)

- **N6:** `daily NBA` takes `--dunks-probabilities` / `--hoops-probabilities` (documented external probabilities; stored,
  hashed, comparison only) and falls back to Basketball-Reference monthly schedules when recorded ESPN finals leave
  the history more than 7 days stale (`--no-bref-fallback` to disable; raw pages stored). `nba_runtime score` prints a
  deprecation notice (alias for one release); `nba_export` is retired (refuses without `--allow-retired`). Partial-board
  research rows dropped (user decision). Tests: `tests/test_nba_n6.py`.
- **N7:** dual run against ChatGPT's own V4.14 runs: 269/269 rows exact on identical inputs; one material defect found
  and fixed (Clippers split identity now blocked for captures too, D5 resolved). Details and evidence:
  `docs/research/decisions/2026-12-08-nba-operational-cutover.md`; tool `gambling/pipeline/nba_dualrun.py`; tests
  `tests/test_nba_n7_dualrun.py`.
- **N8:** cutover record prepared, awaiting the user's dated approval.

