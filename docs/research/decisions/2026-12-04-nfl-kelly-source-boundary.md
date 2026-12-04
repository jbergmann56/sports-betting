# NFL-B07 source-boundary review — December 4, 2026

## Finding

The branch's committed legacy reference, legacy_models/nfl/core.py, exposes a
joint_kelly function that accepts existing_returns positionally and validates
shape, probability coherence, finite returns, and positive bankroll. Shape
validation alone cannot prove physical scenario identity.

This is relevant corroborating repository evidence for checkpoint 47's reported
reversed-exposure defect, but it is not proof that the legacy REV1 function is
byte-identical to the recovered November 22 optimizer.

## Evidence boundary

The checkpoint document pins the recovered R7 audit package and its hashes, but
the private archive and audit script are not present in this repository run.
The separate recovery importer is pinned to an R2 archive and is explicitly an
evidence importer, not the recovered optimizer. No source bytes were
rehashed or executed here.

## Decision

Keep NFL-B07 Identified. Preserve the original optimizer and historical
results. The research-only keyed input guard remains a candidate boundary
contract, not a correction. Do not run actual allocations, alter Kelly values,
change probabilities or tiers, create a new release, or integrate with Plan A.

## Next step

Obtain the exact recovered optimizer and audit package, reproduce both identity
failures with physical scenario keys, compare against an independent reference,
and only then consider a separately versioned research correction.
