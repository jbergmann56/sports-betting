# Historical NHL quote-to-forecast coverage in private SQLite exports

December 20, 2026, 11:05 Central. PR #80 base 8e0ef44. Can any of the verified historical quote pairs be compared with an observed frozen pregame forecast from the Gambling SQLite exports?

The selected-side ledger from ba5470f (Git blob content SHA-256 869357110a9a74c41eac9fb730637ef9a9842af88e5182dce8addef4629e7399) covers 203 distinct NHL game IDs on 45 league dates from October 20, 2022 through June 4, 2025. Each game has three verified two-sided markets. Inspect the private exports read-only.

* Under Gambling/outputs recursively enumerate nhl.sqlite and deduplicate by SHA-256. The 30 paths yield 16 distinct files. Across these copies the snapshots table has 16 rows counting repeated snapshots in different copies. All dates are November 23, 2026. Compare snapshots.date with the ledger league dates and search forecast_json for each official game_id. Both checks yield zero matching rows.
* In Gambling/bovada_history.sqlite run SELECT MIN(start), MAX(start), COUNT(*), COUNT(start) FROM scores. All 30,287 rows have starts, from November 16 through December 1, 2026 UTC. The entire observed score table falls outside the historical cohort.
* These two sources yield zero eligible frozen forecasts for 203 moneyline, 203 puck-line and 203 total pairs. This is an inventory result for these exports. Other archives and versioned point-in-time retrospective evaluations require separate provenance checks. No outcomes were used and no model comparison, uncertainty estimate, tier or promotion follows.

Verification: python -m unittest discover -s tests -p 'test_nhl_*audit.py' -q passed all 75 tests. Registry recovery remains open. Next inspect historical per-game prediction artifacts for release identity, feature cutoff, generation time and contract before deciding whether they can support a separately labeled retrospective evaluation.
