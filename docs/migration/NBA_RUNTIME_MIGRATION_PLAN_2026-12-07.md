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
