# Why Day-0 stayed close to the market at seven

December 29, 2026 from 6:49:19 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) head bad4419f2d41b51acb4559be4f31fc76b652da82 at start. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Monitoring](2026-12-29-nhl-prospective-watch.md) · [Original conversations and evidence](2026-12-29-nhl-original-training-sources.md)

**The near-zero adjustment hides large opposing contributions.** This run traces the November 7 Vancouver at Edmonton total to the actual frozen Day-0 OU V1 release of October 25. We tested whether the prior strength of 200 determines the push estimate and whether the original holdout can independently validate that release. Neither condition holds.

## Two calculations, two denominators

[Both archived sides](../reproduction/nhl-2026-12-04/day0_totals_trace.csv) reproduced. The November 7 retry at 05:59:41.179098 UTC had a 7 total, +107 Over and −128 Under. The normalized Over probability was 46.2512%. Adding the frozen adjustment gave 46.2357% conditional on a decision. Pair normalization made no further change. With the push probability included, the archived distribution was 45.2664% Over, 2.0964% push and 52.6372% Under. This is a historical reconstruction. The [receipt and saved probabilities](2026-12-29-nhl-earlier-november.md) cannot establish model delivery time.

- **Conditional adjustment.** On 467 decisions, sum the Over outcome minus normalized Over probability and divide by 467 + 200. The sum was −0.103604. The result was −0.01553 percentage points. For each source or line, divide that subset's residual sum by the same 667. This is an accounting identity for the frozen coefficient. No subgroup fit or optimization.
- **Push probability.** Ten pushes divided by all 477 games in the high band. No 200 term. The 27 actual sevens were all literal workbook entries on 25 dates in 2022 with exact game matches. The other 450 were half lines and could never push. Day-0 sets the applied push probability to zero for half lines. The 10/27 training fraction cannot justify changing the release.

| Contributions to high-band Over adjustment | Games | Decisions | Percentage points |
|---|---:|---:|---:|
| Workbook except the 9.5 outlier | 469 | 459 | +0.11728 |
| Buffalo at Pittsburgh, workbook row 2630 | 1 | 1 | +0.08748 |
| SportsbookReview historical page, March 2, 2024 | 7 | 7 | −0.22029 |
| Frozen total | 477 | 467 | −0.01553 |

The seven historical-page rows on one date outweigh all 470 workbook records combined in the coefficient numerator. By exact line the contributions were +0.15432 at 6.5, −0.34864 at 7, +0.09131 at 7.5 and +0.08748 at 9.5. The season ending 2022 contributed +1.23946 points, 2023 −1.05724, 2024 −0.22029 and 2025 +0.02254. These are alternative partitions of the same coefficient. Near agreement with the market offers little evidence of stability across seasons or source types.

## What the original files prove

Revisited Cleanup NHL Dataset Modeling and Continue NHL Model Progress in Gambling, and the archived NHL Model thread. Used their historical roles and source distinctions. Followed [V13 price lineage](2026-12-29-nhl-day0-price-lineage.md) rather than inferring the training rows from the name of a later release.

- [1,635 physical training games](../reproduction/nhl-2026-12-04/day0_totals_training.csv) cover October 12, 2021 to October 23, 2024, including 1,563 before calendar 2023. Checked both OU controls against V13, date, teams and official results. Excluded playoffs, games absent from OU controls and all other markets. [All six coefficients](../reproduction/nhl-2026-12-04/day0_totals_attribution.csv) reconcile by line, year, role and source. Over adjustments were +2.11014 points on 507 low totals and +3.02717 points on 651 sixes. Estimates describe in-sample contributions only.
- Checked original workbook cells T/U and normalized identities. Of 1,622 workbook-labeled records, 1,620 had literal paired values without the flagged outlier, one had the raw 9.5 in place of a separate inferred 6, and one used the archive Under on row 707. Kept all frozen values unchanged. The other 13 games came from one dated page and retained the earlier missing-market flag. None provided authenticated training receipt times. No backfill.
- [Two identical original totals files](../reproduction/nhl-2026-12-04/day0_totals_v2.csv) cover 1,398 games. All 59 priced rows from October 7 authority V2 were early regular-season records and exactly match the 59 original 2025 holdout totals used in the later Day-0 fit. All 59 carry unverified timing. Only 25 actual lines equal the original fixed champion target of 6.5. No 2025 row here can independently test the full-history Day-0 fit.
- [Archive intersections](../reproduction/nhl-2026-12-04/day0_totals_overlap.csv) use 232 total editions on 218 selected games. Thirty editions covered 24 training games. Counting one selected edition per game, 10 matched line and both prices, 11 had at least one price difference at the same line and three differed on line. The two pre-2023 matches were October 20 and 21, 2022 and both differed in price. Zero overlap with the 27 sevens. Only three games matched the V2 champion target and both prices, IDs 2024020014, 2024020015 and 2024020020. Matching values alone cannot transfer a receipt. The other six editions across three games add two numerical matches and zero additional games.

This complete enumeration measures source contributions, with no estimated out-of-sample edge, confidence interval, test family, threshold search or clustered inference. Games sharing one date are dependent. No prospective outcomes accessed. No new authorization, probability change, P&L, sizing, tier or betsheet change. Frozen v0.1 still lacks dated membership, endpoints, missing-input rules and dispatch. Unverified issuance remains a separate barrier. Keep replay and discovery blocked. Next trace the original V2 target construction and training cutoff for the three matching games without imputing forecast receipts.

## Reproduction

Use [the verifier](../reproduction/nhl-2026-12-04/day0_totals_attribution.py) in its directory with the archived inputs. Original V2 score CSV SHA-256 d6415cf64170b743df418ffffe9d313b58ca129043481eab8ca7889c196e8fe3 in both NHL_TOTAL_MODEL_AUTHORITY_V2_PACKAGE.zip and NHL_UNIFIED_MODEL_AUTHORITY_V9_PACKAGE.zip. The [workbook and source map](2026-12-29-nhl-workbook-market-origins.md), [controls and V13](2026-12-29-nhl-day0-price-lineage.md) and [release hashes](2026-12-29-nhl-direct-day0.md) were checked. Tests independently recompute denominators, signs, probabilities and training intersections. [All five output digests](../reproduction/nhl-2026-12-04/test_day0_totals_attribution.py) use LF.

```powershell
python day0_totals_attribution.py "$HOME/Downloads" C:/Github/Sports-Betting/data "$HOME/Documents/ChatGPT/Gambling/outputs"
python -m unittest test_day0_totals_attribution -q
```

The first trace reused the price field name for a quote identifier. Renamed the identifier before writing the tables. Two full runs including the V2 intersection then reproduced all five files and passed the embedded golden replay and Day-0 controls. Six focused tests passed.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 321 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 6:56 a.m. Central.
