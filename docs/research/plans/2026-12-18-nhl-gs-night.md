# NHL Grand Salami | Night of December 18, 2026 CT

## 22:00 opening protocol, before testing

Continue [the approved plan](2026-12-03-nhl-grand-salami.md) from #39 at 64fdbce059c4434024304c5911db089a96a080b2, retained through #55. Base 8a35d1e74473fd8210cc200f069231e45b000f74. Keep these IDs through 06:00 December 19. The October 25 spread replay is complete except for quote timing. The 728 proxy and 536 clone dates remain separate.

0. Check for an operational receipt and independent SQLite readback. Both required. No imports.
1. Seek NHL_V15_DAY0_RESEARCH_20261106.csv and its issue/feature manifest. Require original bytes, release, pregame time and event parity. Three indexed values alone fail.
2. Audit December 18 recovery evidence. Hypothesis: the V13 schedule can isolate exactly one structurally valid block on some repeated dates. Recheck the 78 date / 581 game descriptive baseline and examine all 67 repeated rows before looking at outcomes. Require one literal total >=10 with contiguous same-date full regular schedule, exact away/home multiset and numeric lines 2–12. Report zero, one and multiple matches separately. Flag conflicting totals, never shift dates or promote duplicates into baseline. No model eligibility without direct same-book timed quotes, contract, prices, constituent coverage and frozen forecasts.
3. If eligible compare paired three-outcome Brier/log loss, calibration and clustered uncertainty versus market-sum Poisson under legal pushes. Require reproducible chronological improvement and protocol gates. No claims on proxy-only results.
4. Retain preregistered train-only sensitivity and prospective manual quote protocol. No tuning to observed finals.
5. Deliver verified counts, evidence hashes, exclusions, source index and dated decision checkpoint. Research only. Preserve V11, authorizations and private data. No operational changes.

## 22:00 checkpoint | P0–P5

P0/P1 remain blocked. Library title searches for modeldata, NHL_V15 (16 results), NHL_20261106 and the exact source name and Drive filename checks for modeldata, NHL_V15, 20261106 and NHL_GS did not locate a relevant receipt/readback pair or November 6 original plus pregame manifest. This does not rule out files inside other private archives. No operational readback claimed.

P2 descriptive audit completed. Reproduced 159 records on 121 dates (2021-03-30 through 2024-12-17) from the original 150 and nine extension entries. All 159 block classifications agreed. Verified the baseline game IDs and sums on 78 unique regular dates (581 games, 2021-04-02 to 2024-12-17). Fourteen other singleton dates failed. The 67 repeated entries span 2021-04-01 to 2024-11-27.

| Valid blocks per date | Dates | Rows | Valid rows | Dates with different stored totals |
|---|---:|---:|---:|---:|
| 0 | 5 | 13 | 0 | 4 |
| 1 | 23 | 52 | 23 | 16 |
| 2 | 1 | 2 | 2 | 0 |

Of the 23 dates (187 games), seven (56 games) have agreeing totals. The two valid blocks on the last date have identical team-line pairs and total (four games). The schedule isolates a block on 79.3% of repeated dates, but cannot identify the intended quote. These are deterministic counts within the workbooks, without a sampling or generalization claim. No finals used in selection. Zero dates added to either baseline or prospective scoring.

P3/P4 pending. This history predates the prospective protocol. There is no verified issue or capture cutoff, frozen forecast, same-book price pair or coverage contract from this recovery. New Brier, log loss, calibration, EV, ROI, Kelly and cash results unavailable. P5 retain research only. Next audit formula references and source-copy identity on seven agreeing dates and the double match separately, without changing eligibility. Accept original V15 evidence or complete prospective quotes first if available.

Verification: unpack the private archive, run `sha256sum -c SHA256SUMS` (7/7), compare the standalone matched CSV (identical), place both original workbooks and V13 CSV alongside the extracts. Run `python ../../../scripts/research/nhl_gs_duplicate_audit_20261218.py` with script path adjusted to checkout, Python 3.12.16/openpyxl 3.1.5. Two runs produced identical stdout via cmp. See [inputs and output hashes](../nhl-grand-salami-source-index.json) and [script](../../../scripts/research/nhl_gs_duplicate_audit_20261218.py). No runtime edits or runtime suite. The all-sport report requirement already appears in docs/engineering-policy.md.

## December 18, 23:00 CT | P2.4–P2.6 extension before outcomes

Continue P2, baseline unchanged. Initial inspection of repeated headers suggests later game dates beneath some headers. Test all 29 groups using contiguous game rows of one date up to the next marker or date change. Check official V13 regular schedule multiset, literal totals, cross-workbook agreement on original rows and exact formula range/cache if present. Never reassign an aggregate to a different date. Analyze seven agreeing dates plus the identical match once each as a separate sensitivity set if verified. Report formula-confirmed subset separately. Keep all conflicting dates in review even if the other blocks have different dates. Keep zero-match groups excluded. No new forecast or pricing cohort. Compare descriptive mean manual minus summed totals and paired absolute error vs actual goals for the baseline and baseline plus verified agreeing dates only. Resample observed ISO weeks with replacement (10,000, seed 20261218). No tuning, ranking or inference on independent future outcomes.

### Plan A linkage | A2 predeclared sensitivities

PR #30 at 8148635d5225db641566ada1e15fa2e9f35aae52 and its Plan A decision, carried through #55. The separate private 22:00 Plan A patch (SHA-256 ff3e84a8b7acae2a31a3b8e6dd0ee64ac92bca60b158beb512d9c0e650d57069) records A1 on 78 dates. Use that unchanged cohort for A2. Before running comparisons fix 5/10/20 prior-date warmups, half-point round-half-up versus continuous expanding mean, original-only versus extension and prior slate-size bins 1–3, 4–6, 7–9, 10–12, 13+. Compare paired line and goal MAE against the raw constituent sum. Primary 10-date half-point model. Require lower line error and a wholly negative paired 95% goal-error interval with seasonal persistence for outcome support. Use 20,000 week resamples, seed 20261218, nominal exploratory intervals. Never select a winning specification from the grid. Duplicate sensitivity stays separate. No operational work.
