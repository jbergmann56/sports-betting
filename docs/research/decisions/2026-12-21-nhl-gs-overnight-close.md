# NHL Grand Salami overnight close — December 20, 2026 night

**Checkpoint:** 2026-12-21 06:00 CST  
**Authority:** PR #39 plan; continuation PR #94  
**Evidence class:** retrospective evidence-coverage reconciliation plus earlier synthetic controls; no model scoring or operational authority

## Objective and hypothesis

Close the December 20 night by testing whether the real archived capture population is merely missing isolated fields or remains systematically ineligible for the registered paired-cohort comparison. The hypothesis was that the archives contain useful structural controls but still fail one or more primary provenance and chronology gates. The baseline is the registered P2 requirement: complete official slate identity, authenticated direct and constituent same-book quotes, explicit rules, original timestamps inside the five-minute pre-puck window, and pre-outcome features.

## Data, population and chronology

The only closing input is `docs/research/results/2026-12-20-nhl-gs-paired-cohort-readiness.json`, Git blob `5bcb7a790f0671f09417dee0058291441d8212ff`, SHA-256 `de24f97d9cc847b9ffa4c0dd0e563cc50a1f549a7e6cf8b20be0a0a0f7f4ee3f`. Select the latest archived run per Central Time date for December 11, 12, 13 and 19: four dates, 30 official games represented, eight direct total sides and 60 constituent total sides. Earlier duplicate run versions, private rows, account fields, outcomes, prices not preserved in the committed readiness result, postponed/cancelled games and dates outside the four-date inventory are excluded.

All four selected runs began before first puck and use strictly prior feature history. These controls are necessary but not sufficient; archive run time is not substituted for an original quote time.

## Method and numerical result

For each date, map every registered primary gate to its explicit committed blocker. A gate passes only when its blocker is absent. This is compared with the zero-date prospective baseline; no outcome, probability, price, calibration or return metric is computed.

| Registered primary gate | Dates passing | Dates blocked |
|---|---:|---:|
| Complete official slate membership | 0/4 | 4/4 |
| Stable official game IDs | 0/4 | 4/4 |
| Authenticated direct GS quote | 0/4 | 4/4 |
| Explicit direct settlement rule | 0/4 | 4/4 |
| Original direct quote times | 0/4 | 4/4 |
| Original constituent quote times | 0/4 | 4/4 |
| Independently verified same-book identity | 0/4 | 4/4 |
| Verified five-minute pre-puck window | 0/4 | 4/4 |

Structural controls are present on 4/4 dates: a direct Over/Under pair, strictly prior features and a run start before first puck. Nevertheless, each date lacks all eight primary gates. Eligible dates remain 0/4 and prospective rows added remain zero.

## Model and release context

This close is model-independent protocol evidence. Registered comparators remain V14 original, integer split, parity matched and the market-sum Poisson control; exact frozen V15 may enter only after its original issued ledger is recovered and verified. The known V15 identity remains `V15-INDEPENDENT-POISSON`; the totals authority remains `NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22`. Frozen V11 scoring and operational behavior are untouched.

## Uncertainty, limitations and decision

The committed readiness summaries are not raw-response recertification. They cannot authenticate sportsbook identity, recover original capture timestamps, prove official membership or settlement terms, or establish between-source independence. Because eligibility is zero, calibration, Brier/log loss for the prospective cohort, EV, ROI, CLV, Kelly, tier, stake, prospective performance and actual cash P&L are unavailable.

Decision: keep the primary paired cohort empty and all releases unchanged. The four-date retrospective fallback remains descriptive only: V15 minus market-sum Brier `-0.0160831432` with date-bootstrap interval `[-0.0572565350,+0.0250902486]`; log loss `-0.0166731575` with interval `[-0.0588011151,+0.0254548002]`; V15 lower on 2/4 dates. Intervals cross zero and do not support promotion.

## Validation and next task

Four focused unit tests pass. The checked-in JSON exactly reproduces normalized generator output. Artifact hashes are recorded in the source index. No wager, account import, model promotion, frozen V11 change, operational SQLite claim or production change was made.

Next task: capture one complete future same-book slate with stable official IDs and complete membership, authenticated direct and constituent pairs, explicit settlement rules, original per-quote timestamps inside the registered five-minute pre-puck window, and an immutable pre-outcome feature/score manifest. If that evidence remains unavailable, resume P1 only with an immutable exact issued V15 ledger or original October 25 book receipt; do not repeat completed audits.
