# NCAABB November 10 all-cohort replay extension

**Date:** 2026-12-04  
**Workstream:** Plan A, A3-A5  
**Status:** selected-side V4 and full saved-row V5 parity passed across all three cohorts

The corrected preprocessing and frozen artifacts were applied to all three
November 10 capture cohorts, preserving their separate quote timestamps and
IDs.

| Cohort | Events | Saved V4 rows | V4 selected-side matches | V4 max probability diff | Saved V5 rows | V5 max probability diff | V5 tier/segment matches |
|---|---:|---:|---:|---:|---:|---:|---:|
| 13:26:10Z | 56 | 331 | 168/168 | 1.1e-16 | 326 | 1.1e-16 | 326/326 |
| 14:21:04Z | 56 | 331 | 168/168 | 1.1e-16 | 326 | 1.1e-16 | 326/326 |
| 18:11:49Z | 56 | 331 | 168/168 | 1.1e-16 | 326 | 1.1e-16 | 326/326 |

V4 selected-side means were 1.2e-17, 1.2e-17 and 1.2e-17 respectively. The
selected-side gate intentionally compares the scorer's selected market side;
the remaining 163 saved V4 rows in each cohort are additional saved rows with
opposite/non-selected keys and are not silently treated as certified.

This extension certifies the named November 10 cohorts only. It does not
certify November 15, feature timing generally, profitability, calibration,
Adjusted Kelly or production promotion. No model release, tier, wager
authorization, historical score row or actual cash P&L changed.
