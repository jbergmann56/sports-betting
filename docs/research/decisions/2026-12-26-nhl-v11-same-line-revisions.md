# Sensitivity of paired totals loss to the December 16–17 edition

Base a66fc80d97e799ee084528e2972eca6dd66be274. Test whether the December 16 and 17 refreshes changed the direction of the retrospective V15 versus Day-0 totals comparison. Hold the game, main total, official final, model versions and scoring rule fixed across both editions. The [11-game fixture](../results/2026-12-26-nhl-v11-same-line-revisions.csv) counts each game once.

| League date | Matched games | Superseded V15 minus Day-0 | Delivered-labeled V15 minus Day-0 |
|---|---:|---:|---:|
| Dec 16 | 3 | +.023044 | +.024973 |
| Dec 17 | 8 | −.007389 | −.005807 |
| Both dates | 11 | +.000911 | +.002587 |

Lower normalized ranked probability score is better. The refresh increased V15's mean loss relative to Day-0 by .001676 across the common contracts. Edition choice preserved the direction on each date. Date choice reverses it. The one omitted December 16 game had a different total across editions; its delivered-labeled score remains in the [35-game report](2026-12-26-nhl-v11-retrospective-totals.md).

Reproduce by verifying the per-model CSV hashes in the [output identity ledger](../results/2026-12-26-nhl-v11-output-identities.csv) against the SQLite source chunks, using the [run labels](../results/2026-12-26-nhl-v11-native-receipt-chronology.csv). Select the Over row for fixed releases NHL-OU-DAY0-V1-2026-10-25 and NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22. Intersect unique game and numerical total keys across the four panels before scoring. For each final in the previously hash-verified NHL schedule, average the squared errors of the Over and Under probabilities. All delivered-labeled scores reproduced the prior game fixture within 1e-12. The two date rows are also the leave-one-date-out sensitivity values. Two dates are insufficient for a reliable calendar-block interval. One retrospective diagnostic, no formal significance test, prospective enrollment or promotion. Delivery times remain unverified. All 34 scoped NHL research tests passed.
