# NCAABB November 10 V4 replay diagnostic

**Date:** 2026-12-04  
**Workstream:** Plan A, A3/A5  
**Status:** parity failed; research only

## Method

The three November 10 observations are embedded in the immutable rolling
archive. The first cohort's `events[*].raw_board_json` rows were loaded in
memory, assigned the archived Bovada event ID as `game_id`, and passed to the
unchanged legacy V4 `score_bundle` with the SHA-pinned production-candidate
model artifact. No outcomes or postgame fields were added.

The replay was compared to saved `NCAABB_V4_THROUGH2025` model-score rows by
event, market and selected side. This is a diagnostic comparison; it is not a
new production score archive.

## Result

| Measure | Result |
|---|---:|
| Replayed market rows | 168 |
| Selected-side keys matched | 168 / 168 |
| Missing selected-side keys | 0 |
| Maximum absolute probability difference | 0.1105636279 |
| Mean absolute probability difference | 0.0057856245 |
| Tier differences | 16 |

The largest observed discrepancy was Florida-Florida State moneyline: replay
selected Home probability 0.282116 versus saved selected-side probability
0.171552. Other large differences also concentrated in moneyline rows. Spread
and total rows were generally closer, but the complete replay still fails the
required exact parity gate.

## Interpretation and next gate

The embedded board rows contain enough fields to execute the scorer, but their
serialized feature inputs do not yet prove that they are the exact standalone
inputs used to produce the saved V4 rows. Candidate causes include a missing
model-input transformation, a source-row orientation difference, or a mismatch
between the locally available artifact and the historical scoring environment.

Do not use these replay probabilities, tiers, EV or Kelly values for current
operations. A3 and A5 remain pending. The next step is to recover the original
November 10 `V4_scoring_inputs.csv` or equivalent input manifest and compare it
field-by-field before changing any scorer or model artifact.

No model release, tier, wager authorization, historical score row or actual
cash P&L changed.
