# NFL-B07 keyed research optimizer decision — December 4, 2026

Decision: retain NFL_KEYED_JOINT_KELLY_V1_RESEARCH_20261204 as a separate
research candidate. Do not patch or promote the frozen optimizer.

The exact CP47 archive/audit/source hashes match. Seven original tests pass,
and both additional identity defects reproduce. Eleven new mathematical
regressions pass for the keyed solver. Correctly aligned sampled objectives
agree; reversed exposure and duplicate IDs are rejected at the input boundary.

See ../nfl/2026-12-04-kelly-defect-review.md and its JSON results. Source recovery
is no longer a B07 blocker. Physical scenario/exposure integration, calibrated
joint uncertainty/dependence, independent validation and adoption remain open.
No actual allocation, account query, release or operational change occurred.
