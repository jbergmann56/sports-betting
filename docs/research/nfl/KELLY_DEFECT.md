# NFL-B07 — Adjusted Kelly input identity defect

Recorded December 3, 2026 (America/Chicago). Research status remains **Identified**; correction and model adoption remain open.

## Pinned evidence and failure mode

The existing [NFL recovery checkpoint](../../handoff/NFL_RECOVERY_CHECKPOINT_2026-11-28.md) at branch `sport/nfl-checkpoint-20261128`, commit `0953c6d2a65cdacb48984ad125452c60e559a512`, records checkpoint 47's independent synthetic audit of the recovered November 22 research optimizer. It reports two reproducible defects:

1. A reversed, equal-length exposure vector passes shape validation and changes allocation. Positional length cannot prove which physical scenario an existing return belongs to.
2. Duplicate contract IDs overwrite keys in the optimizer's output mapping.

The report says the original seven sizing tests passed, while the new audit found these failures. Its private audit ZIP and script SHA256 values are reported in the checkpoint; they were **not rehashed or rerun** in this PR. The branch's `legacy_models/nfl/core.py` also accepts a positional `existing_returns` array using a shape comparison; that illustrates the same alignment trust boundary. It is a distinct source path, and this document does not assert that its implementation is byte-identical to the recovered optimizer.

Checkpoint 47 reports that the November 29 ledger kept Adjusted Kelly null: 135 records lacked calibrated probabilities and nine lacked validated joint scenarios/exposure. Those are archived checkpoint counts, not a newly run current board. No real allocation was recomputed here.

## Research guard

[kelly_guard.py](../../../research/nfl/kelly_guard.py) requires unique scenario and contract IDs; exact keyed probabilities, candidate contract returns and existing exposure for every scenario; finite values; coherent probability sum; positive existing bankroll. It then arranges arrays in explicit scenario/contract order. A same-length reversed mapping's insertion order cannot silently reverse exposure, while an unkeyed list, a missing key or duplicate contract identity is rejected. [Synthetic tests](../../../tests/test_nfl_kelly_guard.py) exercise those boundaries.

The guard is a **candidate input contract**, not a corrected optimizer. It does not independently verify physical scenario identities, validate a joint predictive score distribution, optimize stakes, read positions or authorize a wager. The original optimizer is unchanged. Before correction can be marked complete, recover and inspect the exact optimizer source; place the keyed checks at its boundary and output mapping; reproduce both failing original fixtures; compare analytic optimum and frozen baseline behavior; validate scenario-aligned actual exposure and predictive calibration on independent data. Preserve historical allocations and release IDs. Any promoted change requires a separate versioned release and Plan A integration decision.


## December 4 source-boundary review

The committed legacy reference at
legacy_models/nfl/core.py contains joint_kelly at the NFL Plan B branch
boundary. It accepts a positional existing_returns array and validates only
shape and positive bankroll; it does not establish physical scenario identity.
This is consistent with the class of defect reported by checkpoint 47, but the
file is REV1 reference code and is not asserted to be byte-identical to the
recovered November 22 optimizer.

The checkpoint document identifies the recovered R7 audit package and hashes,
but the private archive and audit script are not present in this repository run.
The recovery importer on feature/core-nfl-recovery-import is separately pinned
to an R2 archive and is an evidence importer, not the recovered optimizer.
Therefore B07 remains Identified: no optimizer patch, real allocation, or
release correction is claimed.


## Exact recovery and numerical research correction — December 4, 2026

The earlier exact-source availability blocker is resolved. CP47 ZIP SHA256
516fa9be722d76a14e2ad7d57702db5a5ea4820d3435d1856cf68e5273d8c6c2 and its audit
script hash match. Optimizer module SHA256
9bd4d4535de6af1c8da96ac240d68f12838e22801618fc9862a977e5e8c6b3e2 matches the
already recovered November 22 module byte-for-byte. Both defects reproduce;
seven original tests pass.

The separate research/nfl/keyed_kelly.py candidate uses kelly_guard alignment
and an actual weighted joint-log-growth solver. Eleven exact/invariant tests
pass, including original aligned-objective parity, rejection of unkeyed
exposure and duplicate IDs, and preservation of unique redundant contracts.
[Full method and measurements](2026-12-04-kelly-defect-review.md) distinguish
synthetic numerical correction from calibration and operational integration.
The original optimizer remains unchanged; original allocations and release
authority are preserved. B07 remains Identified overall pending scenario/
exposure integration and validated joint predictive evidence.
