# Phase 7 · NCAAFB calibration and forward test

December 19, 2026 Central · Research only · No promotion

**Decision.** Retain Phase 6 unchanged. Keep the joint calibration candidate frozen for comparison.
Its biggest improvement came on regular-season totals. None of the three pooled Brier
differences excluded zero in paired game resampling, and the postseason totals result
went in the other direction. No production, qualification, allocation, original
authorization, scheduled scoring or historical record changed. No wager is inferred.

## Forward observation

The prospective comparison is locked under the private data directory at
`daily/NCAAFB/phase7_20261219/commitment`. Its 34 games run December 21 at
10 a.m. through January 2 at 6:30 p.m. CT. The lock was sealed December 19 at
10:48:29 p.m. CT, over 35 hours before kickoff. Both versions have 204 predictions
and identical Bovada event, contract, source time and price IDs. Six suspended
Miami Florida–Utah sides are in excluded_board.csv. The live game was outside
the original pregame slate. No replacements are allowed. No eligible game
had started when checked. The initial review shows all 34 awaiting a later
scoreboard snapshot. Zero observed finals means metrics are unavailable.

This pre-kickoff commitment tests outcomes against a fixed December 19 9:41:49 p.m.
CT quote snapshot observed at 9:43:08. The model was frozen later. This is not
a contemporaneous executable-price study. The feature cutoff was December 15,
22:18:26 UTC. The inputs were reconstructed retrospectively and were on disk
before the forward lock. No future score can enter the locked forecasts.

| Market | Scored sides | Phase 6 positive | Phase 7 positive | Changed sign classification |
|---|---:|---:|---:|---:|
| Moneyline | 68 | 30 | 28 | 2 |
| Spread | 68 | 26 | 26 | 0 |
| Total | 68 | 31 | 26 | 7 |
| All | 204 | 87 | 80 | 9 |

Eight signals dropped below the positive filter and one entered. This is a change
in estimates only. Full Kelly is an unadjusted diagnostic. Twenty-one diagnostics
exceeded 25% in each version, with the maximum increasing from 56.86% to 59.02%.
Both versions keep adjusted Kelly at 0%. No sizing or commercial decision is supported.

## Frozen approach and chronology

[Protocol](../ncaafb/PHASE7_PROTOCOL.md) recorded in dc51aab before fitting.
Research base c540a47129ff8139c79e06458c213341cb8aa81c with unchanged
Phase 6 commit 7dabb02 carried onto branch codex/ncaafb-phase7-20261219
at 61fbaadc86457be320f684fd13fb8c4809fc7142. Primary checkout preflight
5f5380f7e07adaa0 flagged existing edits and branch divergence. Work was isolated.

Phase 6 `NCAAFB_JOINT_ANALOG_P6_20261219_V1` retains its original 2,851-game
historical support from 2015–19 and 2021–22. Both orientations of each final
stay together. Phase 7 `NCAAFB_P7_JOINT_TILT_20261219_V1` estimates five
coefficients on the fixed support. Multiply each score weight by the exponential
of the five-term linear predictor and normalize within game. Estimate coefficients
by minimizing the sum of game log normalizers minus observed moment products,
plus 12.5 times squared coefficient norm. Bounds are ±0.35. For strength
difference S, prior typical combined points P, signed final margin M and total T,
the terms and frozen 2026 coefficients are

| Term | Coefficient |
|---|---:|
| S × M / 300 | 0.107136771 |
| (P − 55) × (T − 55) / 200 | 0.170411778 |
| (T − 55) / 20 | −0.029324773 |
| M² / 400 | −0.064088507 |
| (T − 55)² / 400 | −0.072046005 |

A single normalized distribution determines all six prices including exact
whole-point refunds, preserving opposite sides and the no-ties moneyline.
Use shared unconditional pricing. Boundaries include no fallback probabilities,
prior weeks only, at least 24 hours of separation, no withheld future games
in fitting, and no market-price predictors. See [estimator](../../../scripts/research/ncaafb_p7.py).

## Walk-forward results

Separate historical tests from genuinely prospective final scores. Regular weeks
8–15 and each team's first postseason game use the [Phase 6 eligibility and
pinned ESPN inputs](2026-12-19-ncaafb-phase6.md). The 2026 evaluation uses
the sealed R13 regular-season results. No current bowl outcomes entered fitting.
Phase 6 had already examined earlier seasons and the eight December games.
The 2024 and 2025 folds test later seasons than their fit, without claiming
the research design was blind to earlier analysis.

| Fit through | Calibration games | Test | Games | ML Brier, raw → calibrated | Spread | Total |
|---|---:|---|---:|---:|---:|---:|
| 2023 | 415 | 2024 | 443 | .20293 → .20315 | .19347 → .19372 | .21684 → .21780 |
| 2024 | 858 | 2025 | 448 | .18846 → .18818 | .18539 → .18514 | .22058 → .21998 |
| 2025 | 1,306 | 2026 regular | 387 | .20697 → .20737 | .19505 → .19528 | .21442 → .21143 |

The primary measure is half the summed squared error across win, push and
loss. Lower is better. Spread margin thresholds are ±3, ±7 and ±14, and
totals are 40 through 65 by fives. They are diagnostic test thresholds.
Average thresholds within game. Resample whole games in pairs 4,000 times
with seed 71219. The intervals are descriptive percentiles, with possible
season and repeated-team clustering beyond games. There was no multiplicity
correction and no threshold selection after observing scores.

| Pooled 1,278 games | Phase 6 | Phase 7 | 95% range for change | Log loss, raw → calibrated |
|---|---:|---:|---:|---:|
| Moneyline | .199084 | .199177 | −.000348 to +.000556 | .580431 → .580925 |
| Spread | .191116 | .191182 | −.000229 to +.000375 | .644250 → .644132 |
| Total | .217418 | .216637 | −.002065 to +.000517 | .691009 → .689073 |

Across 1,200 regular games total Brier moved from .21674 to .21580.
Across 78 postseason games it rose from .22791 to .22958. The mean
predicted away win rate moved from 45.27% to 45.10%, still above 42.33%
observed. The mean total Over rate moved from 50.03% to 48.34% against
47.43% observed. Mean total push probability moved from 2.16% to 2.20%
against 2.35% observed. These averages do not establish calibration in the tails.

## Actual archived quotes, retrospective only

Use November 11 capture `20261111T190119Z_dd69e0` and December 15 capture
`20261215T222321Z_e9d24c`. [ESPN Week 11](https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?dates=2026&seasontype=2&week=11&groups=80&limit=500)
was observed December 20 at 04:43:13 UTC, digest
`5c210586eea4c2883e9b9c380df9f2743c7670a95e65b0fbbd38368491f8358d`.
All 67 finals agreed with the sealed input scores. Ten of 64 quoted matchups
had time conflicts. Exclude their 60 sides and two other unavailable sides.
The remaining 322 sides cover 54 games. December uses the same 48 sides
and eight confirmed finals as Phase 6. Use each paired game once per market.
For the direct market comparison remove pushes, condition each estimate on a
decision and normalize reciprocal decimal prices. Lower decisive Brier is better.

| Cohort | Market | Decisions | Phase 6 | Phase 7 | No-vig market | Hypothetical units, raw → calibrated |
|---|---|---:|---:|---:|---:|---:|
| November | Moneyline | 53 | .2101 | .2107 | .2007 | −2.75 → −8.17 |
| November | Spread | 53 | .2551 | .2551 | .2472 | −4.08 → −4.10 |
| November | Total | 53 | .2742 | .2621 | .2510 | −18.26 → −10.26 |
| December | Moneyline | 8 | .1613 | .1589 | .1587 | −2.25 → −0.72 |
| December | Spread | 8 | .2669 | .2704 | .2536 | −1.12 → −0.12 |
| December | Total | 8 | .1776 | .1854 | .2468 | +5.36 → +4.36 |

Hypothetical net uses one unit per positive model EV, zero on a push.
Selection counts in table order were 38→40, 43→42, 46→38, 5→5, 7→6
and 6→7. No bankroll simulation or verified cash returns. These samples
overlap the regular-season grid or previous bowl work and are descriptive.
Totals improved in November but trailed market probabilities. The same
improvement did not transfer to December. No market earned promotion.

## Verification and handoff

The candidate was evaluated and sealed at 04:48:24–04:48:29 UTC on December 20.
The verified Phase 6 receipt digest is
`03804f0ae0dc08335a9c24dd9e028ee104aa3f4acd2aebee0ab81f480890f257`.
The Phase 7 lock digest is
`c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b`.
The parameter and paired forecast digests are
`a3b8ad757f73fd8412a58d61a0f6799bc7c2d4625e791ef8e9c083a1f6ce8a76` and
`4b8bf279c2e85e02ceea1aa51446713b9fbc862c5d50c75f98c8eafdd9b8b9c9`.
The lock retains source and output digests. Use only the original commitment
for prospective assessment. An offline reconstruction reproduced all files
except the new candidate timestamp on forecast rows. A scalar reconstruction
from frozen Phase 6 support verified both probabilities, push mass, EV and Kelly
on all 204 contracts. All Phase 6 and R13 source files matched their sealed digests.

From the Phase 7 research checkout with the private data location set, run

```powershell
$env:NCAAFB_DATA = 'C:/Github/Sports-Betting/data'
$env:OPENBLAS_NUM_THREADS = '1'
$py = 'C:/Github/Sports-Betting/.venv/Scripts/python.exe'
& $py -B -m unittest scripts.research.test_ncaafb_p7 scripts.research.test_ncaafb_p6 -v
& $py -B -m unittest discover -s tests -p 'test_ncaafb*.py' -v
& $py -B -m tests.golden.replay --fixture NCAAFB_20261102 --require-execution
```

All 17 Phase 6 and 7 research tests passed, plus 227 existing NCAAFB tests and the
November 2 golden replay. The candidate is isolated to research paths. The
repository-wide suite was not repeated for this research branch. The prior
Phase 6 work records three unrelated Windows newline-sensitive parlay tests.

To evaluate the next set of completed morning archives, use the following
research check. It never writes to the source directory. Run from the same
research checkout in the project model environment. No new model is fitted.

```powershell
@"
from pathlib import Path
from datetime import datetime, timezone
import os
from scripts.research.ncaafb_p7_forward import review
from scripts.research.verify_ncaafb_p7 import check
data = Path(os.environ["NCAAFB_DATA"])
root = data / "daily/NCAAFB"
p7 = root / "phase7_20261219"
locked = p7 / "commitment"
pin = "c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b"
print(check(root / "phase6_20261219_verified", locked))
runs = [p.parent for p in root.glob("202*-*-*/2*/run_receipt.json")]
out = p7 / datetime.now(timezone.utc).strftime("review_%Y%m%dT%H%M%S%fZ")
print(review(locked, pin, runs, out))
"@ | & $py -B -
```

[The grader](../../../scripts/research/ncaafb_p7_forward.py) uses post-lock ESPN
observations only, verified against their parent refresh receipts. Live,
rescheduled, disputed, duplicate and missing observations cannot generate a
new final. Matching repeats count once. Conflicting finals are quarantined.
Any changed source hash invalidates the run. Never backfill an unavailable
market or replace an earlier price. Keep grading and reporting actual fresh
snapshots separate from model calibration. Retain all versions, pending states
and report timestamps. Finish the prospective comparison after the last
confirmed final and resolve any disputed outcomes against archived evidence.
