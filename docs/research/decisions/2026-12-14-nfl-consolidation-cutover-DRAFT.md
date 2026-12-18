# NFL consolidation cutover (C20) — DRAFT, not for approval yet

Status: SUPERSEDED 2026-12-17 by `2026-12-17-nfl-consolidation-cutover.md` (kept as history). Was DRAFT_PENDING_C18_C19. Prepared 2026-12-14 CT by Claude Code. This record asks for no change to any model release, tier, calibration or sizing. It would close the ChatGPT-to-repo NFL consolidation: the repo becomes the only NFL bet-sheet, attribution and model-data workflow, with ChatGPT verifying from model-only exports.

## Criteria and state

| # | Criterion | State 2026-12-14 |
|---|---|---|
| 1 | Strict INTACT attribution, matched cohorts, conditional/unconditional semantics, canonical look-back keys (C15) | Implemented (PR for branch `feature/nfl-consolidation-c15-c23`) |
| 2 | Model-only exchange (C23) | Implemented; **not a gate** since 2026-12-15 (personal app): privacy scans report, they do not block |
| 3 | Database-only reproduction of live runs (C16) | 12/12 Week 14 runs REPRODUCED_FROM_STORE on a live-DB copy |
| 4 | Independent cross-assistant parity (C17) | Exports and receipt delivered; ChatGPT's independent verification pending |
| 5 | Real weekly import reconciles; ten hand checks; one primary link per ticket; idempotent (C18) | Dry run on the Dec 8 import balanced; real 2026-12-15 import pending |
| 6 | One clean week of scheduled runs, each INTACT and CERTIFIED (C19) | 12/12 runs CERTIFIED through 2026-12-14 13:31 UTC; week closes with the Thursday 2026-12-17 run |
| 7 | C5: three independently timestamped slates with no unexplained material differences | Week 14 counts as one week of repeated captures; needs Week 15 |

## Decision requested later (owner)

Approve the NFL consolidation cutover once rows 4, 5, 6 and 7 are met, with this record updated to the evidence.
