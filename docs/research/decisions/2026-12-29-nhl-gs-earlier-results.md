# What earlier seasons tell us about Grand Salami margins

December 29, 2026 · [Research PR #80](https://github.com/jbergmann56/sports-betting/pull/80) · starting head 1f4840a4d2308a687d3ab98cd2388479f04510dd · main a49a4a255f3df1a775e8b55cc466081980d8decd

**Keep V13 and Day-0 unchanged.** Grouping games by market strength improved all three scores against the same season’s pooled distribution in 2022–23. None cleared the six-test correction in 2021–22. The [later comparison](2026-12-29-nhl-gs-handicap-results.md) found a similar gain in 2023–24 and an inconclusive result in 2024–25, including against V13. This evidence cannot establish a preferred training window. [Next compare one versus two years with otherwise identical methods](2026-12-29-nhl-gs-window-protocol.md).

## Matched results

Followed the [frozen design](2026-12-29-nhl-gs-earlier-protocol.md) and [additional mapping checks](2026-12-29-nhl-gs-earlier-checks.md) recorded before older fits. First reproduced all five later one-season tables and both earlier ML tables byte for byte. Checked all 2,353 earlier results against both official clubs and the 3,936 later regular games against the 96 archived schedules. Both earlier evaluation seasons were development data. These are retrospective tests conditional on historical price mappings. Market availability across the slate at first puck drop is unverified.

The one-year candidate uses five away moneyline probability groups, each shrunk toward that season’s pooled distribution by 100 games. Both methods use only the prior season. Each date receives one vote. Exact integer convolution confirmed the independent margin probabilities. Negative differences favor grouping. Intervals are pointwise 95% paired Monday-week cluster intervals. Holm adjustment covers these six tests.

| Season | Score | Grouped | Pooled | Difference [95% interval] | Adjusted p |
|---|---|---:|---:|---|---:|
| 2021–22 | Margin ranked probability | 3.8252 | 3.9271 | −0.1019 [−0.1939, −0.0100] | .0932 |
| | Four-spread Brier | .19963 | .20506 | −.00542 [−.01096, .00011] | .1091 |
| | Decisive home log loss | .66941 | .67989 | −.01048 [−.03074, .00977] | .2981 |
| 2022–23 | Margin ranked probability | 3.3771 | 3.5737 | −.1966 [−.2908, −.1023] | .0013 |
| | Four-spread Brier | .18561 | .19828 | −.01267 [−.01880, −.00654] | .0013 |
| | Decisive home log loss | .64876 | .68654 | −.03778 [−.06427, −.01130] | .0275 |

The 2021–22 test covers 189 dates, 1,312 games and 29 weeks. The 2022–23 test covers 177 dates, 1,299 games and 28 weeks. Missing ML on 2022020485 excludes all 13 games on December 17, 2022. Only log loss omits ties (9 and 13 dates). Each estimate stayed negative when any one week was removed. Home handicaps are +1.5, −0.5, −4.5 and −7.5. No inference about prices offered, cash returns, portfolio sizing or settlement.

[Training cutoffs and bins](../reproduction/nhl-2026-12-04/gs_earlier_fits.csv) · [Excluded dates](../reproduction/nhl-2026-12-04/gs_earlier_excluded.csv) · [Scores by date](../reproduction/nhl-2026-12-04/gs_earlier_dates.csv) · [Six tests and week omissions](../reproduction/nhl-2026-12-04/gs_earlier_tests.csv)

## Original training data and stability

Rechecked [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). The cleanup conversation identifies the source editions. The progress handoff establishes chronological roles. Traced model claims from the archived conversation to [V13 files](2026-12-29-nhl-gs-margin-results.md). No conversation text substitutes for an observed prediction or quote.

- Shortened 2020–21 training through May 19 used 339 workbook and 527 unspecified-book closing observations. Two games lacked usable ML. The 2021–22 data through May 1 used 1,259 workbook, 52 unspecified closing and one direct DraftKings selection. The 2022–23 regular season had 1,308 latest and three opening fallback selections before whole-date exclusions. Source changes confound season comparisons.
- [Early source ledger](../reproduction/nhl-2026-12-04/gs_earlier_audit.csv) references workbook rows, zero-based closing archive indices or direct observation IDs. Reconciled 1,593 exact workbook matches, three recorded one-day shifts, one recovered date and one reversal. The [six Seattle normalizations](2026-12-29-nhl-early-normalization.md) use verified closing pairs. No playoff supplement entered the fit. Without them, six dates and 36 games drop from 2021–22, changing the ranked score difference to −.09695. The next fit loses six games and its difference becomes −.19618.
- January 22, 2022 row 1178 lists NYI at TOR with −175/+150. Official order is TOR at NYI, final 3–1. V3 and V13 carry prices with the teams as +150/−175. The separate closing archive lists −170/+155. Keep the interpretation open. Omitting that entire 11-game date and separately the one training game gives −.09617 and −.19619. No substitution.
- [Seven Caesars selections](../reproduction/nhl-2026-12-04/gs_earlier_review.csv) at −208/+175 have exact away probability 13/20. The V3 script subtracts normalized home from one, yielding 0.6499999999999999, in the adjacent lower group. Preserved that convention. Using exact fractions changes five assignments in 2022–23 and one in each later season. Across four seasons the largest absolute shift in the ranked score difference is .00103. No score changes direction in any [separate diagnostic](../reproduction/nhl-2026-12-04/gs_earlier_checks.csv). No new inference.

## October workbook search

The [original Drive workbook](https://docs.google.com/spreadsheets/d/1NuuKXsfCao6cbL1b9KbKbD94J8CKqBa4pjjJruqGsis/edit) returned 72 revisions in this listing, extending the [earlier audit](2026-12-29-nhl-october-drive-fields.md) to October 23, 2022. [Projection hashes, revision IDs and timestamps](../reproduction/nhl-2026-12-04/oct23_revisions.csv) identify restricted exports in Gambling/outputs/NHL_WORKBOOK_FIELDS_20261229T1609Z. Compare first-sheet columns C, K, L and O through U only. All three postdate the October 20 and 21 captures. Modification time cannot establish issuance.

For each revision, checked 2,096 row positions through original row 2097 by date and ordered teams. Skipped 13 inserted records in 24267 and excluded trailing rows outside the comparison. Row 1984 has an inconsistent team pair in 24267 and 24414, resolved in 24610. Each projection has 170 equivalent formatting differences and one malformed difference on aggregate row 1454. Neither exception affects the mapped gaps. All three preserve the reversed row 1178. Identical coverage of 424 gap games and 435 missing fields, 585 games with no mapped row. Zero fills. All 1,086 original missing fields remain open. No new verified Bovada cohorts.

Repeated the [registered-source scan](2026-12-29-nhl-early-normalization.md) over 452 files with the same catalog fingerprint and no exact registry hit. The frozen v0.1 definition, provenance-complete historical cohorts and verified issuance remain outstanding. Keep replay and dependent discovery blocked. [Native enrollment check](2026-12-29-nhl-prospective-watch.md) is separate. Outcomes sealed.

## Reproduction

From [the research directory](../reproduction/nhl-2026-12-04/), run `python gs_one_year.py`, `python earlier_ml.py`, `python october_named_sources.py`, `python oct23_revisions.py` and `python gs_earlier.py` with the pinned private inputs. Both new analyses reproduced twice with identical output hashes. The six-test CSV SHA-256 is 7b99f1d957f1237b5f76b1221857bb7988c24a1a461c5a7a9cf5d4654d28638d. Six new tests passed with `python -m unittest test_gs_earlier -q`. From repository root, `python -m unittest discover -s tests -p "*pre2023*.py" -q` passed four tests.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 470 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 10:18 a.m. Central.
