# November 1 NCAABB prior-rating offline reproduction

Objective: independently rebuild the fixture's 2026 prior ratings from the recovered, manifest-pinned source package. Hypothesis: the archived ridge graph builder reproduces every prior-rating cell within 1e-9.

Source: saved file `libfile_9f19703d4d988191ab1d661129f15713`, `GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip`, SHA-256 `77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a`. The 2021–25 master and 2026 schedule match the fixture manifest hashes recorded in the source-package recovery note. The builder used 5,752 final 2026 D1-versus-D1 games from the schedule; it excluded nonfinal games, games missing either conference ID, and duplicate IDs. The output population was 365 rated teams, eight columns. This is the November 1, 2026 fixture, with a 2026 historical rating season. The source package's Bovada capture was restored to `2026-11-01T20:34:07.379540Z`; that quote timestamp does not define the cutoff of the historical rating games.

Method: extracted the package to a temporary directory and invoked its original `NCAABB/rebuild_nov01_offline.py` with `requirements-models.txt` in a clean virtual environment. This runs the original `prepare_and_score.py`: ridge graph prior weight 5, reconstructed 2025 end-of-year prior, 2025 league baseline, and 2026 final-game filter. Compared rebuilt `prior_2026_ratings.csv` to `tests/golden/fixtures/NCAABB_V4_20261101/expected/prior_2026_ratings.csv` for row count, ordered columns, numeric values, nonnumeric values and exact bytes.

| Check | Result |
|---|---:|
| Rebuilt versus expected rows | 365 / 365 |
| Ordered columns | 8 / 8 identical |
| Maximum absolute numeric difference | 0 (threshold 1e-9) |
| Nonnumeric mismatches | 0 |
| Exact bytes | identical, 61,041 bytes |
| Rebuilt SHA-256 | `e1e3cc4dbef8a08b30154e0d68069df1a3ea9966854ecd9808e00889acb16efa` |
| Builder's 2025 pregame self-check maximum error | 3.552713678800501e-15 (threshold 1e-7) |
| Rebuilt 2026 per-team baseline | 74.7172287899861 |

The archived builder also reported 13 ready of 14 bookmaker events and 35 scored market rows; these counts are context, not a market-parity claim in this checkpoint. Frozen V4 model artifact SHA-256 `0f5f198fdc448755fd4dd0be48e32434097d14635aa9b868f093d1c402e4fd90`; no refit, calibration, role, tier or sizing change. The run used host Python 3.12 and the repository requirements pins, while the manifest specifies Python 3.13.18. Exact output bytes and numeric parity passed in this environment, but the Python version difference limits claims about full environment identity.

Evidence class: offline retrospective source reproduction. There are no predictive error, calibration, return, prospective or actual cash metrics in this check. This resolves the November 1 prior-rating A7 source and replay subgate. It does **not** certify November 8–10 current-season SRS, their as-of game cutoff, independently timed features, quotes, or full model scoring parity. Next: audit source game timestamps and the separately archived November 8–10 current-season SRS input and cutoff chain before any certification.
