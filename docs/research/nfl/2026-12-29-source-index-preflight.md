# NFL Plan B source-index preflight — December 29, 2026 00:10 Central

This is an independent preflight between the midnight checkpoint and the 1 AM scheduled slot. It does not replace the scheduled run and does not alter production.

## Objective and hypothesis

Use the authoritative NFL Plan B source index to verify the current admission boundary for B01/B13 and the remaining B06/B07/B09 row-level requirement. The hypothesis was that the source index would identify a usable authenticated paired cohort or a specific reproducible blocker.

## Sources accessed

- Live draft PR #209 and branch `research/nfl-plan-b-recovery-20261228`.
- `docs/research/JOB_SCOPE_RULES.md`.
- `docs/research/nfl/PLAN_B.md`.
- `docs/research/nfl/2026-12-28-plan-b-restart.md`.
- `docs/research/nfl/SOURCE_INDEX.json` on both the recovery branch and the original `research/nfl-plan-b-20261129` branch.
- Recovered original Gambling-project NFL Model/NFL Data Clean file-origin evidence and the midnight exact-ledger search results.

The source index is a public registration of pointers and status; private source bytes and account data remain outside Git. Complete original chat transcripts and exact titles remain unverified.

## Verified findings

| Admission check | Result |
|---|---:|
| Archived snapshots inspected | 4 |
| Quote candidates per snapshot | 19 |
| Physical game keys per snapshot | 6 |
| Complete original-role vector pairs per snapshot | 0 |
| Archive pairs admitted | 0 |
| Live shared-store query | No |
| B01 real cohort | Not admitted |
| B13 prospective cohort | Not admitted |
| B06/B07/B09 row-level attribution | Blocked |

The source index identifies the exact remaining requirement: an authenticated private current modeldata snapshot with original quote/feature receipts for B01/B13, and keyed prior/projected vectors plus settlement-cell IDs for B06/B07/B09. The aggregate 974-game receipt is not a substitute. No fitting, tuning, probability change, tier change, allocation, or production promotion is supported.

## Decision and next action

The index resolves a previous path lookup error but does not resolve the evidence blocker. The 1 AM slot should use this index as its admission boundary. If the private snapshot and receipts remain unavailable, record the blocker and advance only a distinct research-boundary task; do not repeat completed chronology or overlap audits.

[Source Index](https://github.com/jbergmann56/sports-betting/blob/55a9251567f78732a7236e21e6df716298077d9c/docs/research/nfl/SOURCE_INDEX.json) · [Draft PR #209](https://github.com/jbergmann56/sports-betting/pull/209)
