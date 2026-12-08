# NCAAFB Shadow V3 and Challenger 2 branch recovery check — 2026-12-04

## Result

A repository-wide branch check did not recover the three Shadow V3 frozen artifacts referenced by the recovery manifest, and did not identify a distinct Challenger 2 release. The existing blocker is confirmed across all NCAAFB-related branches returned by the repository branch search.

No production model, probability, tier, eligibility rule, sizing rule, betsheet, or actual cash P&L changed.

## Method

Checked repository branches matching NCAAFB, shadow, and research. The NCAAFB branch inventory was:

- `ncaafb-r6-recovery`
- `feature/ncaafb-r13-authority`
- `research/ncaafb-plan-b-20261129`
- `sport/ncaafb`

For each branch, checked the exact paths named by the Shadow V3 freeze manifest:

- `NCAAFB_WEEK12_FROZEN_FORWARD_FUTURE61_V2.csv`
- `NCAAFB_SLOPE_SIGNAL_FORWARD_VALIDATION_ROWS.csv`
- `NCAAFB_SLOPE_SIGNAL_FORWARD_AUDIT_V0.json`
- `NCAAFB_WEEK12_COHERENT_SHADOW_V3_PREGAME.csv`

Also searched repository code and commit history for the exact artifact names, the Shadow V3 release identifier, and Challenger 2 references.

## Findings

| Branch | Freeze manifest | Missing frozen inputs/output |
|---|---:|---:|
| `ncaafb-r6-recovery` | Present | 4/4 absent |
| `feature/ncaafb-r13-authority` | Absent | 4/4 absent |
| `research/ncaafb-plan-b-20261129` | Absent | 4/4 absent |
| `sport/ncaafb` | Absent | 4/4 absent |

The manifest itself remains authoritative for the expected hashes:

- Frozen source: `fca61cfa25ede6ca6374ddc1bf7f1de17d09f1d6adba3c3312855a516bb7a70a`
- Historical features: `3e9f0027c5e4e5a11aa1d373c07eef0df7712888dad63847ecf67bbf95f1ad30`
- Parameters: `aee4ca9e0623199ce0f823e179a31e3f27e2d4cce12dfc8e724c243b5bc784f3`
- Shadow output: `d6313cff7d1fa3663ebaa07e32864f9165b7fbe09c2a9c5bb33bf11d17dd607c`

Exact-name repository searches and commit-history searches returned no additional copies or historical commits containing these artifacts. No distinct Challenger 2 release identifier was found.

## Decision impact

This confirms that artifact recovery, not branch selection, is the blocker. The existing Shadow V3 identity remains research-only and cannot be independently replayed from the repository. Challenger 2 remains unavailable and must not be inferred by relabeling Champion V2 or Challenger 1.

The identical chronological comparison remains pending until the frozen files, or an independently verifiable equivalent bundle with matching hashes, is supplied.

## Next step

Search authorized external/local archives for files matching the four expected artifact hashes. If none is found, record the artifacts as unavailable and proceed only with research-contract tests and supported-cohort diagnostics that do not claim Shadow V3 replay or model promotion.
