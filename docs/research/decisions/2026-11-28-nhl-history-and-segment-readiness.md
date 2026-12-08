# NHL historical coverage and segment readiness

November 28, 2026. Research decision based on local main at `734d44c7dd7b53d16e43cccc682628e4361a6f34`.

## Results audit

The official NHL schedule and the `NHL_Games` sheet in `NHL_DB_CLEAN_REBUILT_2025.xlsx` contain the same 6,551 unique regular-season and playoff game IDs for 2020–21 through 2024–25. Date, away and home abbreviations, and both final scores agreed for every ID. This covers 2,937 games before January 1, 2023. No missing result cells in the audited fields needed filling. The new ledger adds official start timestamp, franchise IDs, neutral-site and period-of-finish fields with one source URL, raw-response SHA-256 and retrieval time per weekly response. [Official schedule example](https://api-web.nhle.com/v1/schedule/2022-10-07) · [Rebuilt master](https://drive.google.com/file/d/1IrqDrxb9Ykb5CYn6qIg37cjHQDypEXA1/view)

| Season | Regular | Playoffs | Paired ML cells | Total line cells |
| --- | ---: | ---: | ---: | ---: |
| 2020–21 | 868 | 84 | 948 | 948 |
| 2021–22 | 1,312 | 89 | 1,395 | 1,396 |
| 2022–23 | 1,312 | 88 | 301 | 301 |
| 2023–24 | 1,312 | 88 | 0 | 0 |
| 2024–25 | 1,312 | 86 | 37 | 59 |

## Market reconstruction

The target slate covers all 4,198 official games in the three requested seasons. Its market availability is BLOCKED wherever a verified paired pregame quote is absent. The workbook summary counts 300, zero and 12 PL price records by season and 301, zero and 59 prices per OU side. These are source-reported coverage counts. The game-level sheet supplies ML pairs and total lines, with incomplete quote provenance. Selected prices on the wager tab do not establish paired markets.

A saved May 10, 2023 Bovada page displays ML, PL and OU for four identifiable playoff games, plus a separate Grand Salami. The sample has the original board URL but no verified capture UTC, bookmaker event ID or market-side quote IDs. It establishes that the saved HTML is worth inspecting as a historical display source. The sample supplied zero eligible pregame quotes. The repository SQLite files' inspected NHL quote rows are from November 2026. No other-book observations were assigned to Bovada. [Historical provider snapshot documentation](https://the-odds-api.com/historical-odds-data/) · [Historical provider season-query documentation](https://puckapi.com/docs/get-odds)

## Frozen replay and discovery

The referenced chat specified an unchanged v0.1 replay on 2023–24, followed by a candidate update and a 2024–25 test. The frozen v0.1 registry, executable definitions and a qualifying later price cohort were unavailable. Replay and the dependent discovery pass are blocked. No research tier can be assigned from this audit. The November 11 application replay is an independent archive check.

For the research pass, freeze the registry, source-specific quote cutoff, eligible segments and candidate family before revealing performance. Use 2020–21 to 2022–23 for expanding chronological discovery and development. Reserve 2023–24 for the frozen replay before any updates. Lock new candidate membership and calibration before testing 2024–25. Mark any previously inspected edges retrospective and use a prospective cohort for confirmation. Construct features strictly from information available at quote time, grouping opposing sides and all markets from the same physical game. Include price bands, sign, site, rest, prior strength and form, and scoring environment. Evaluate market disagreement only where comparable contemporaneous pairs exist.

Anchor calibration to the paired same-book no-vig probability conditional on a decision. For integer totals, estimate push probability separately using only prior data and validate win/push/loss on the exact quoted line. Report matched market-relative Brier and log loss, observed minus expected wins, flat-unit return, decisive counts, pushes, coverage and season stability. Use physical-game groups and calendar-block resampling for overlapping outcomes and serial dependence. Control the frozen hypothesis family across markets and interactions with Holm-adjusted confirmation tests. Inspect sensitivity to block length and season. Report A for confirmed, stable positive evidence with prospective replication, B+ for positive adjusted holdout evidence pending prospective replication, B for repeatable out-of-sample evidence with material uncertainty, Lean for exploratory evidence and Pass for tested rules that fail selection. Ineligible inputs remain BLOCKED.

The current-season 30-bet rule requires distinct matched Bovada tickets and strictly positive realized P&L for the exact frozen segment. Qualification is unresolved in this package. NHL scoring and probability authority retain their recorded status. This audit provides no promotion evidence.

## Reproduction

The local package is under `C:/Users/jberg/Documents/ChatGPT/Gambling/outputs/NHL_RESEARCH_20261128`. `official_results.py` verifies the 180 raw response hashes and creates `official_results.csv`. `audit_master.py` joins one-to-one by official game ID and generates `historical_gap_audit.csv` and `target_market_slate.csv`. Both scripts use exclusive creation for outputs. Reproduce in a fresh copy with the source files and Python 3.12 plus openpyxl. Workbook SHA-256 is `bfbff62d7cd8ba4c2ca8082c39d1f826f64fa1eb9942a612480cdae6a44aa4fb`. Official ledger SHA-256 is `04f7d83be925db5b733153bd8c6ce96f135fa8b03dbe7998662b5e89c08aac91`. Saved HTML SHA-256 is `1fe0b232e03692c66fc590750449791103d1066eeeb20a8983ab8c599dce9181`.

Repository checks using Python 3.12 and the cached time-zone database passed. `python -m gambling audit` reported integrity OK and zero foreign-key errors. `python -m gambling replay --date 2026-11-11` returned 41 games and 289 score records. `python -m unittest discover -s tests -v` passed 58 tests using a temporary directory without a hash character in its path.

Next research gate is recovery of the exact v0.1 export and original pregame quote captures or a documented historical cohort with sufficient identifiers. Compare 2022–23 overlapping lines and prices before running the registry on 2023–24. Leave 2024–25 performance sealed for the locked candidate test.

The [reproduction scripts](../reproduction/nhl-2026-11-28/) are available in Git. Copy them into a separate working directory with the original workbook and raw results. The private source archive and derived data stay in the local research package.
