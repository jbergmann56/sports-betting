# NHL segment workbook audit

December 3, 2026. The recovered model_segment_pnl_ranked_2026-11-10_REPRODUCED.xlsx is a research-performance view, not the frozen v0.1 segment registry.

The workbook contains 103 cross-sport ranked rows. The NHL subset contains 39 rows. It reports realized segment P&L, but it does not provide the immutable segment definition, original pre-bet score linkage, quote-level provenance, or a complete market contract for each row. It also includes duplicated Champion and Challenger rows that can refer to the same bets. Its own notes warn against summing those roles.

The largest positive NHL rows are:

| Role | Market | Label | Bets | Profit | ROI |
| --- | --- | --- | ---: | ---: | ---: |
| Challenger | Total | Not classifiable from available as-of inputs | 23 | $227.63 | 40.6% |
| Champion | Total | Not classifiable from available as-of inputs | 25 | $221.32 | 35.1% |
| Champion | Total | Pass / Not scored | 18 | $209.44 | 34.9% |
| Challenger | Total | Pass / Not scored | 24 | $181.89 | 27.1% |
| Challenger | Puck line | Unscored / no independent PL probability | 34 | $144.93 | 13.6% |
| Champion | Puck line | Pass | 34 | $144.93 | 13.6% |

The rows are not eligible for authority qualification. The positive rows do not meet the project evidence contract because their tier and/or score eligibility is unresolved, and the P&L view does not establish distinct reconciled Bovada ticket identities. The 30-bet governance threshold cannot be applied to this workbook as actual-ticket authority.

Other rows reinforce the same limitation. Grand Salami rows range from one to twelve bets and are marked missing full slates, challenger not frozen, no exact tier, or not scored. Moneyline rows range from one to nine bets. A 57-bet Challenger total row labeled B reports -$662.21, while a 68-bet Champion total row labeled Pass reports -$569.82. These are descriptive workbook rows and do not establish a frozen registry or a promotion decision.

The workbook is retained as an external Drive source with its source ID and retrieval date in the local research package. The binary remains outside Git. No model probability, tier, authorization, daily betsheet result, or actual P&L record changes.

## Decision

Do not use this workbook to run the unchanged v0.1 replay or to promote a segment. Continue searching for the frozen registry and quote-linked source rows. If the registry is recovered, use this workbook only as a cross-check after exact segment keys and original ticket links are reconstructed.
