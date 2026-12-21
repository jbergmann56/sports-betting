# NCAAFB Phase 7 paired market comparison · December 20, 2026 CT

**Research only.** Keep both versions frozen and wait for eligible finals.
The new report supplements the [locked analysis](2026-12-19-ncaafb-phase7.md)
without changing the [protocol](../ncaafb/PHASE7_PROTOCOL.md), original grader,
models, allocation, validation schedule or morning application.

## Evidence and coverage

Research base `0ec240e7c637c026acb30aa652cf543704aea259`. Phase 6
`NCAAFB_JOINT_ANALOG_P6_20261219_V1` and Phase 7
`NCAAFB_P7_JOINT_TILT_20261219_V1` retain the December 15 22:18:26 UTC
feature cutoff. The separate five-coefficient calibration used 2023–25
and the frozen Phase 6 support through 2022. No refitting in this review.
The December 20 03:41:49 UTC quotes predate the 04:48:29 UTC forecast seal.
Those prices are archived comparisons only. Six suspended sides remain excluded.

The 04:29:42–04:29:46 UTC December 21 review independently reconstructed 204
priced sides and screened 21 run folders. Four post-seal snapshots qualified.
Latest ESPN observation 2026-12-20 13:50:34 UTC. Both the observations and
the 34 pending states match the 21:10 UTC December 20 review exactly.
No new final, conflict or eligible grade. First kickoff December 21 at
10 a.m. CT. The final scheduled kickoff is January 2 at 6:30 p.m. CT.
All prospective performance estimates remain unavailable. The 87 Phase 6 and
80 Phase 7 positive signals have no observed returns yet. Adjusted Kelly stays
zero. The independent 31-game challenger is outside this comparison.

| Private evidence | SHA-256 |
|---|---|
| Phase 6 model | 916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461 |
| Calibration | a3b8ad757f73fd8412a58d61a0f6799bc7c2d4625e791ef8e9c083a1f6ce8a76 |
| Lock | c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b |
| Forward ledger | 4b8bf279c2e85e02ceea1aa51446713b9fbc862c5d50c75f98c8eafdd9b8b9c9 |
| Latest scoreboard | bfb0d38111c2a91cfa67c36de8ae5552947821a811a62d90a7ccee28d59d927b |
| review_20261221T042942923062Z/review.json | 9341936c28b28abbc7976c3e5304db3dbd7d2ad538ee4175f7563d3483f5114b |
| review_20261221T042942923062Z/matched.json | b2ce876ea99f7801413b09d7b2eaa3e10e58d75a812a3b766ce1b9246c4fb1b2 |

## Does calibration improve decisive log loss relative to the market?

Use one away or Over outcome per paired game per market. Remove pushes for the
three-way comparison. Divide each model's win probability by win plus loss.
Normalize the two reciprocal decimal odds for the market. The original
push-aware losses, positive-EV counts and hypothetical unit results remain in
the parent review. No cash performance is inferred. The supplementary report
also records mean forecast minus observed frequency, Brier and paired changes
for all three comparisons. Lower losses are better.

| Retrospective games | Decisions | Phase 6 | Phase 7 | No-vig | 95% range for Phase 7 minus Phase 6 |
|---|---:|---:|---:|---:|---:|
| Nov 11 moneyline | 53 | .60875 | .61106 | .58642 | −.00718 to .01330 |
| Nov 11 spread | 53 | .70395 | .70413 | .68755 | −.00643 to .00715 |
| Nov 11 total | 53 | .74176 | .71720 | .69523 | −.03909 to −.00955 |
| Dec 15 bowls moneyline | 8 | .48397 | .47461 | .48510 | −.02080 to .00388 |
| Dec 15 bowls spread | 8 | .72911 | .73792 | .70044 | −.01538 to .03788 |
| Dec 15 bowls total | 8 | .54417 | .56131 | .68672 | −.00434 to .04018 |

One November spread and one November total pushed. November totals improved
against Phase 6, but the no-vig market still had lower log loss. The mean
Over probability exceeded the observed rate by 19.36 percentage points
before and 17.17 points after calibration. In the eight bowls the mean
Over forecast undershot by 9.11 and 10.58 points respectively. These samples
were already examined. No independent prospective superiority follows.
Percentiles use 4,000 paired game draws with seed 71219 within each market.
No multiplicity correction or team and season clustering adjustment.
No interval for fewer than two decisions. No promotion or threshold change.

## Reproduction

From this research checkout with the model environment, set `NCAAFB_DATA`
to the private data directory and `OPENBLAS_NUM_THREADS=1`. The following
creates a fresh read-only review of all eligible source snapshots and writes
new results only. It never modifies either commitment.

```python
from datetime import datetime, timezone
import os
from pathlib import Path
from scripts.research.ncaafb_p7_matched import assess

root = Path(os.environ["NCAAFB_DATA"]) / "daily/NCAAFB"
dest = root / "phase7_20261219" / datetime.now(timezone.utc).strftime("review_%Y%m%dT%H%M%S%fZ")
print(assess(root, dest))
```

`python -B -m unittest scripts.research.test_ncaafb_p7_matched scripts.research.test_ncaafb_p7 scripts.research.test_ncaafb_p6`
passed 22 tests. A synthetic 34-game fixture in temporary storage exercised
204 grades. Independent opposite-side decimal-odds checks reproduced all 18
historical log losses to 1e-12. Run this supplement alongside final analysis
after the pinned grader verifies all 34 games and resolves any conflicts.

## Independent check of a scheduled review

Run the following after the pinned Phase 7 grader, with `source` set to
its **new** review folder. Choose a fresh destination for an earlier review.
The procedure reruns the matched comparison in temporary storage and verifies
the source receipts, scoreboard observations, states, market summary and
ledger hashes. Only the new check time may differ. Any prior changed team
identity, kickoff, invalid final or inconsistent final clock needs review even
if a later snapshot appears normal. A failed check blocks publication of
the supplement and leaves the two primary daily evaluations independent.

```python
from scripts.research.ncaafb_p7_matched import verify_review
verified = verify_review(root, source, source / "matched.json")
```

The December 21 04:32:45 UTC independent check of the 04:29 UTC review
confirmed all 21 run folders, four eligible observations, 34 pending games,
zero settled sides, unchanged historical comparisons and unchanged hashes
for 28 input and review files. No forward Brier, log loss, returns or
uncertainty estimates exist yet. The new evidence check leaves the recommendation
unchanged. Require 34 verified finals and 204 grades before final analysis.
The separate audit output `paired_audit_20261221T043241538393Z/matched.json`
has SHA-256 `436a54ccf3bca4a6f40c912aa6a0dd195898b77da2f5080109a900c8b5393890`.
The same three-module unittest command now passes 24 tests, including a complete
synthetic replay, changed evidence rejection and historical kickoff conflict.
