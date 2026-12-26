# N25-02 • 4 AM history reconstruction protocol

Night 20261225, December 26 Central. Continue unchanged PLAN.md from c4a564d1c92e54d800b6d7cba0693b3c8e9bd580. Both prior CI checks passed.

Hypothesis is that the known original history fingerprint ff540ad573c71f04d05a7d18a32b8dd00747959080349522f53a4f4d9afe0700 can be reproduced from the pinned R4 base and 52 added rows retained in the November 7 production history export. No performance selection or evaluation is allowed.

Use the pinned original R4 archive (41ba946b…0193d6), November 7 archive (058914eb…ea7f2c) and recovered November 6 snapshot (09a2c983…9813ef). Re-read the saved November 6 adapter as text to establish exact field schema, append/sort order, scores and serialization. Never execute source scripts or fetch current provider results. Reject any history record dated November 6 or later.

Preserve all 10,295 original base records with their original strings. Select all 52 added keys from the production export. Reconstruct only transformations justified by the saved adapter and frozen writer, such as integer scores and documented row ordering. Bound serialization to the documented CSV dialect and declared alternatives for newline compatibility. Record every candidate hash and rule. No unconstrained search, fuzzy row matching or edits to obtain a desired match.

Exact fingerprint equality establishes reconstructed content identity to the November 7 manifest input. It does not establish original November 6 use or contemporaneous availability. Retain reconstruction separately in private scratch. Deliver function, safe aggregate, tests and checkpoint, with no raw historical rows in public Git.
