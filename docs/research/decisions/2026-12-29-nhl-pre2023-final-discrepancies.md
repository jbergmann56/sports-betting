# Two publisher final-score discrepancies in the pre-2023 gap population

Both archived NHL club schedules agree with the rebuilt result for all 1,009 gap games. The secondary publisher differs on two finals. Neither discrepancy follows the pattern of a tied score before an overtime or shootout winner.

| Game | Official away–home final | Publisher final cells | Finding |
|---|---|---|---|
| Montreal at Toronto, January 13, 2021 | 4–5, overtime | 0–1 | The winner and one-goal margin agree, but the total is eight goals too low. |
| Toronto at Vancouver, March 4, 2021 | 1–3, regulation | 1–F | The home final is nonnumeric. |

The [discrepancy ledger](../reproduction/nhl-2026-12-04/pre2023_score_discrepancies.csv) preserves the original literals and workbook row references. The official result needs no fill for either game. The publisher rows supply no new evidence of the source or timestamp of missing market prices. The count of open original market cells remains 1,086.

Base aa0c7d8. Run the [replay](../reproduction/nhl-2026-12-04/pre2023_score_discrepancies.py) with the private NHL_SBRO_PUBLISHER_20261218 directory. It checks the publisher workbook hashes and row identities using the existing verifier and checks each archived NHL club schedule against its pinned SHA-256. Both club records must agree on final period and score. The two discrepancy IDs exactly match the prior publisher audit. All four pre-2023 coverage tests passed. No frozen release or prospective outcome was used.
