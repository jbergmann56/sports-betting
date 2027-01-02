# A7/A9 | December 19, 04:00 Chicago | Night of December 18, 2026

[Predeclared comparison](2026-12-19-ncaabb-03.md) on PR 78 at c740082, current main d9e9e5f. Opening plan R1–R3 complete. A12 chronology remains blocked. Test whether updating SRS on day 50 improves the raw point-margin estimate before the stored week-eight switch. Neither arm includes a home adjustment. The prior arm uses both teams' stored prior SRS and the current arm uses the same prior with ridge weight five and only same-season D1 games strictly before the target game date. Subtract home from away in both arms. Score against actual away points minus home points. No quoted line, price, spread cover, probability or wager selection.

## Data and validation

Call paired_games(package), then compare(frame) in scripts/research/ncaabb/week8_margin.py. GAMBLING_DAILY_FEATURE_SOURCE_REPRO_20261112.zip (libfile_9f19703d4d988191ab1d661129f15713) SHA-256 77d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a. Both CSV hashes checked against tests/golden/fixtures/NCAABB_V4_20261101/MANIFEST.json. Use NCAABB/basketball_audit/v4/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv (9d2e77c0ebf2815c3a2b073f1959e1d5372b043e47c36c0b5793d111100bf179). Eligibility frozen before error comparison by sorted season, date, game ID digest 708cab438548ed946ab2dde1710737dd42d1db9596a87a4740e2e1506d6610eb.

All 2,177 original games on 53 dates, seasons 2022–25. No stored week 8 for 2021. Day 50 is the first D1 date plus 49 days. Stop before the first stored week 8 date. Compare reconstructed SRS against each pregame value and prior against each stored V4 input at 1e-9. Verify no-future flags, as-of and maximum result dates. Whole-date paired bootstrap (10,000 draws, seed 27052025), game-weighted MAE primary and RMSE secondary. Negative changes favor current SRS. Omission tests keep the forecasts fixed. No claim about contemporaneous score publication. No change to V4 or V5.

## Results

[Detailed error table](2026-12-19-ncaabb-04-margin.csv). All changes in points.

| Season | Games | Prior MAE | Current MAE | Change | Prior RMSE | Current RMSE |
|---|---:|---:|---:|---:|---:|---:|
| 2022 |389|9.677|9.166|−0.511|12.288|11.446|
| 2023 |610|10.006|9.018|−0.988|12.449|11.241|
| 2024 |461|10.755|9.490|−1.265|13.510|11.960|
| 2025 |717|10.767|9.670|−1.097|13.711|12.312|
| All |2177|10.356|9.359|−0.997|13.076|11.791|

MAE fell 9.63%, paired change 95% interval [−1.229, −0.762]. RMSE fell 9.82%, change −1.284 [−1.513, −1.056]. Current was closer in 1,227 games, prior in 950. Omit any season and MAE change remains −1.103 to −0.925, RMSE −1.376 to −1.211. Omit any single date and MAE change stays −1.025 to −0.935. Individual 2022 MAE interval crosses zero. Neutral games (28 on nine dates) change −0.046 [−1.585, +1.413], nonneutral (2,149) −1.010 [−1.241, −0.776]. Mean prediction minus actual remains +3.108 prior and +3.095 current. The diagnostic omits home advantage. Repeated teams, overlapping histories, few seasons and inferred week labels limit inference. No market benchmark or totals inference.

The predeclared follow-up screen passed. Script SHA-256 0ca8936a4255b75a557c591588bc478d3777498ce8e16c2f70fe51b832084aac. CSV e5616f94efe24d907216361c72fa01709a5f0659aad265e621da8bea6815e0b2 reproduced exactly. All 52 sklearn loss comparisons passed. Targeted NCAABB discovery 38 passed, two external skips. Six research guard tests passed. Frozen audit integrity OK, zero foreign-key errors.

## Follow-up declared before season 2026 error comparison

Use the same package's NCAABB/nov01_v4_inputs/mbb_schedule_2026.csv. Previously used in November 1 prior reproduction, so this is a later-season retrospective replication. Freeze before computing errors. Filter STATUS_FINAL, both conference IDs present, deduplicate id. Convert scheduled dates to Chicago local dates. Use December 22, 2025 through January 10, 2026 inclusive (day 50 to before Thanksgiving plus 45 days). 763 games on 17 dates, two neutral. Sorted date,id SHA-256 57f8871cd3957058f76825acbf2a1da509d7549ec6316f887137b19b2dd5af9c. Use only 2025 end-of-year ratings as priors, zero for absent teams per frozen builder. Recompute earlier-only 2026 ratings. Same raw margin definition, paired date bootstrap, MAE and RMSE screen, replace season omissions with date omissions for a single season. Keep separate from the historical sample. No production decision.
