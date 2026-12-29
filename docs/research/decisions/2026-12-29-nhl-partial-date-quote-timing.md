# Historical quote timing on incomplete NHL dates

Across 17 dates outside the complete-date cohort, all 50 recovered games had at least one archived six-side ML/PL/OU edition before their own scheduled start. Eighteen also had an edition before the first scheduled start on their league date. The other 32 qualify only under an individual-game deadline. The 30 complete dates remain the slate-wide reference cohort.

| Season | Before first slate start | Before game start only |
|---|---:|---:|
| 2022–23 | 10 | 7 |
| 2023–24 | 7 | 13 |
| 2024–25 | 1 | 12 |

Base ba05a1d. The [audit](../reproduction/nhl-2026-12-04/partial_date_quote_timing.py) groups the previously raw-verified archive by game, capture time, URL, response SHA-256 and bookmaker event. It requires one row per market in the same edition. The slate deadline is the minimum scheduled start across the entire league date, including games without archived prices. Both comparisons are strict UTC inequalities. The [game-level ledger](../reproduction/nhl-2026-12-04/partial_date_quote_timing.csv) reports all-edition counts and the two eligible counts. Run the audit with Python to reproduce the CSV on standard output. A separate SQLite window-function and grouped-join calculation reproduced all 50 game-level edition counts at both deadlines. All 34 scoped NHL research tests passed.

Together with the 168 complete-date games, 218 games have three two-sided markets before the individual scheduled start. Within those 218, 186 have all three markets before the first slate start. These are availability counts. The partial dates still lack full-slate coverage, and quote timestamps alone cannot establish when a frozen model forecast was issued. No outcomes, EVs or segments entered this audit. The dated v0.1 definitions and dispatch order remain missing; replay and discovery remain blocked.
