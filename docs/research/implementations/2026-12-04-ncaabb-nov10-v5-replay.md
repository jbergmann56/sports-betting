# NCAABB November 10 V5 replay checkpoint

**Date:** 2026-12-04  
**Workstream:** Plan A, A4/A5  
**Status:** exact V5 replay parity passed for the named cohort

## Method

The first November 10 cohort was loaded from the immutable rolling archive.
The corrected V4 replay supplied the authoritative V4 rows to the frozen V5
shadow wrapper. V5 freeze parameters and wrapper source were read from the
private transfer archive without modification:

- freeze parameters SHA-256: `59E68D1AF7A74378DCDA6A132CA7362D1119E6373A5352993FF1C01B2F16D7E2`
- wrapper source SHA-256: `153C76F37757FF180B93892FABDE0D8DB55E4B35A02134B2B9E5664EF811807B`

Outputs were paired to saved `NCAABB_V5_PROSPECTIVE_SHADOW` rows by event,
market and selected side. The comparison covered the saved selected-side
probability, research tier and matched segment IDs.

## Result

| Measure | Result |
|---|---:|
| Saved V5 rows compared | 326 |
| Probability maximum absolute difference | 1.1e-16 |
| Probability mean absolute difference | 1.5e-17 |
| Probability rows exact within 1e-12 | 326 / 326 |
| Tier rows matched | 326 / 326 |
| Segment IDs matched | 326 / 326 |

This passes the exact V5 probability, tier and structural-segment replay gate
for the named November 10 cohort and frozen shadow parameters. It does not
certify November 15, other cohorts, V5 profitability, calibration, or V5
Adjusted Kelly. The freeze explicitly leaves Adjusted Kelly pending
posterior-aware joint-portfolio implementation.

No model release, production tier, wager authorization, historical score row
or actual cash P&L changed. V5 remains a challenger/research shadow and does
not block daily betsheet generation.
