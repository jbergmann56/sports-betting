# Ordered totals outcome comparison on four paired forecast dates

December 20, 17:34 UTC scheduled run. Base cd14e2b. Does the previously observed V15 totals advantage persist when the loss distinguishes a missed push from a prediction on the opposite side of the line? This retrospective sensitivity uses existing predictions without tuning.

Use archived Day-0 NHL-OU-DAY0-V1-2026-10-25, Week 8 Legacy SegmentChampion (research), and NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22. One matched line and verified final per physical game. December 11, 12, 13 and 19 contribute 4, 13, 4 and 9 games. Date-exclusive team histories; original forecast issue and sportsbook quote times lack independent certification. Source commit 66d9f2d holds the market-calibration, expansion and 80-game JSON, SHA-256 respectively 85cf11e5a5684d6dd90e37e0ce556cf58bea087bf0cb397121f4e007d9adcd16, 0b52ebcd3cae73cf026cc5231f1a25fb072cba66fbd1205c6fd434418de97580, ae2fc84ea2a33f1994ca043c80b8702de2b970e4bf92c92f5bbceaf728db4c8c. The other 50 games in the broader analysis are outside these game-level fixtures.

For Under, Push, Over in order, normalized ranked probability score equals half the sum of squared errors for Under and Over indicators. Lower is better. Use paired game differences; exhaust all 256 ordered four-date block resamples, keeping every selected game's weight equal. Percentile intervals are nominal descriptive sensitivity intervals with only four dates. All dates were previously graded; December 19 is the latest chronological check, with no untouched holdout. Two exploratory contrasts, no multiplicity adjustment or selection.

| Forecast | Mean score | Difference vs Day-0 | Nominal 95% date-block interval | Dec 19 difference |
|---|---:|---:|---:|---:|
| Day-0 | .24608 | — | — | — |
| Week 8 | .25057 | +.00449 | [−.00325, +.01118] | −.00424 |
| V15 | .23639 | −.00969 | [−.01164, −.00720] | −.00679 |

V15 improves on every observed date; Week 8 changes direction. This supports prospectively tracking ordered totals error on new dates. It supplies no independent promotion or sizing evidence. Price-relative calibration, EV and cash returns were outside this outcome-only comparison. Historical registry and discovery gates persist; no release or operating changes.

Verification: python scripts/research/nhl_totals_ordinal_replay.py reproduced the table and checked uniqueness, contracts, probability sums and block sizes. All 30 scoped tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.
