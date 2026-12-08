# NFL-B03 integer-spread push boundary — December 4, 2026

## Decision

Keep NFL-B03 Promising candidate, but research-only. The immutable source
archive and independently authenticated integer-spread observations were not
available in this repository run.

Add a fail-closed boundary that requires an exact integer spread, verified push
evidence, immutable quote/outcome/model hashes, registered releases, and
chronological pregame evidence. It computes no push rate or calibration metric.

Half-point spreads are rejected from this boundary. A “promising candidate”
status is not a probability change, tier change, release, or operational
authorization.
