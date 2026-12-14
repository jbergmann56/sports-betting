# PFPA component ledger — 2026-12-14

Objective: derive separate prior scoring/allowing components for the original376 feature IDs without changing PFPA or executing a scorer.

Source: saved NCAAFB_RESEARCH_AUTHORITY_R13.zip, SHA2565f93116453d6a00c736a375c593bb85c03256424ba68908ab8b51b5f1be9437e. Recovered after scratch maintenance. Members: data/feature_audit/cfb_retrospective_schedule.csv (765 rows) and cfb_retrospective_features.csv (376 rows). Include all original IDs,2026 weeks8–13. Use only completed same-season regular FBS/FBS games in strictly earlier nominal weeks. No price/tier/outcome filtering or same-event outcomes used as inputs.

For each target team,record prior game count,points scored/game and points allowed/game. Existing PFPA equals half the sum of the four averages. No coefficients fitted.

| Result | Value |
|---|---:|
| Original unique IDs reconciled | 376/376 |
| Prior-game denominators | 5–11 |
| Maximum absolute PFPA difference | 1.4210854715202004e-14 points |
| New probabilities/prospective games | 0 |

Source hash,unique IDs,source domain,positive denominators and component-sum assertions passed. No archived runtime executed. This is arithmetic/source validation,not predictive validation or a new unit/regression pass.

The ledger is explicitly DERIVED_RETROSPECTIVE_RESEARCH_ONLY. It does not replace originals,the two missing November26 snapshot values,or the unresolved native Week14 ledger. Existing total research label EXISTING-OU-RESEARCH-UNCHANGED,Under gate,54/99 scalar,Lean/zero allocation and integer conditional-only treatment remain unchanged. No quote was acquired. Declared feature cutoff Nov24 00:00UTC precedes declared source observation Nov27 03:50UTC;independent historical availability remains unverified.

No accuracy,calibration,ROI,EV,Kelly or cash P&L estimated. Numerical reconciliation does not establish independent offense/defense effects. No modeldata import.

Plan statuses: B1 all6 Partial;B2 six Partial/tiers Pending;B3 three Partial/three Pending;B4 PFPA and offense/defense Partial/four Pending;B5 all10 Partial;B6 all5 Pending;B7 Pending;B8 all8 Partial. Historical timing,Week13 native receipts,Week14 exact ledger and newer SP+ identity blockers remain.

Next: inspect offense/defense component variation and identifiability relative to the fixed sum,with season/week clusters and no outcome fitting or forecast changes.
