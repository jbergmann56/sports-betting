# NFL consolidation cutover (C20) — packet for the owner's decision

Status: READY_FOR_OWNER_DECISION. Prepared 2026-12-17 CT by Claude Code; supersedes `2026-12-14-nfl-consolidation-cutover-DRAFT.md`. This record asks for no change to any model release, tier, calibration or sizing. Approving it closes the ChatGPT-to-repo NFL consolidation: the repo becomes the only NFL bet-sheet, attribution and model-data workflow, with ChatGPT verifying from model-only exports.

## Criteria and evidence

| # | Criterion | State 2026-12-17 |
|---|---|---|
| 1 | Strict INTACT attribution, matched cohorts, conditional/unconditional semantics, canonical look-back keys (C15) | Implemented on PR #79 (head 309b595); ChatGPT re-verification of the corrections not posted yet |
| 2 | Model-only exchange (C23) | Implemented; not a gate since 2026-12-15 (personal app) |
| 3 | Database-only reproduction of live runs (C16) | 12/12 Week 14 runs `REPRODUCED_FROM_STORE` (2026-12-15) |
| 4 | Independent cross-assistant parity (C17) | Exports and receipt delivered 2026-12-15; ChatGPT's verification pending |
| 5 | Real weekly import reconciles; hand checks; one primary link per ticket; idempotent (C18) | **Met.** 2026-12-15 import on the live accounts DB: DQ run 7 PASSED, link run 1 (1,577 tickets, 1,592 links), weekly report `balanced: true`, rerun UNCHANGED; NFL signal links hand-checked against the sealed sheets. Report kept off Git (`data/accounts/reports/weekly-2026-12-15/`) |
| 6 | Week of scheduled runs, each INTACT and CERTIFIED (C19) | **Closed 2026-12-17 with two documented failures (owner accepted).** Every run that completed is CERTIFIED; see below |
| 7 | C5: three independently timestamped slates, no unexplained material differences | **Met** on Week 15; see below |

### C19 watch week, 2026-12-11 → 2026-12-17

Certified earlier (2026-12-15): all 12 Week 14 runs 2026-12-09 → 2026-12-14 13:31 UTC.

Added 2026-12-17 (re-scored from each sealed folder with PR #79 code; certification needs INTACT seal, matching inputs, reproduced scorer, exact 53-field sheet, exact 93-field v1 model-only rebuild, exact `new_vs_previous`, conserved views):

| Run (UTC) | Slot | Result |
|---|---|---|
| 20261215T003427Z | Mon 12/14 6:15 PM pre-kickoff (W14) | CERTIFIED (v1 EXACT 24 rows; previous EXACT vs 20261214T133106Z) |
| 20261215T133110Z | Tue 12/15 7:30 AM (W15) | CERTIFIED |
| — | Wed 12/16 7:30 AM | **FAILED, no sheet**: Bovada NFL CDN served stale objects on every URL (Age 3,542 s > 900 s). Correct refusal |
| 20261216T161102Z | Wed 12/16 10:11 AM, manual pasted board | Stopped after writing inputs; no manifest; never recorded |
| 20261216T161154Z | Wed 12/16 10:11 AM, manual pasted board (retry) | CERTIFIED (manual, not a scheduled slot) |
| — | Thu 12/17 7:30 AM (ran 12:17 PM; PC asleep) | **FAILED, no sheet**: stale CDN (Age 99,016 s; newest event update 2026-12-16 14:52 UTC). Correct refusal |
| 20261218T001606Z | Thu 12/17 6:15 PM pre-kickoff (W15) | CERTIFIED |

Both failures are the capture refusing stale prices, not a scorer or archive defect. Fix proposed in PR #84 (one extra request with a run-specific `eventsLimit` when every board URL is stale; freshness rule unchanged). Separate operational item: scheduled tasks should wake the PC.

Sealed record hashes (`run_archive.json` / `betsheet_v1.csv` SHA-256) are in `docs/research/nfl/2026-12-17-nfl-watch-week-receipt.json`.

### C5: Week 15 slates

Slates: 20261215T133110Z (Bovada capture), 20261216T161154Z (pasted board), 20261218T001606Z (Bovada capture). 384 rows each, identical row keys. Pairwise:

- Main-model (REV2-CAL) probabilities are identical whenever the line is unchanged.
- Every probability change at an unchanged line (22 pairwise cases) is a W8 full-slope release, whose probability is price-dependent, and the price changed in every case.
- The pasted board left one game (6 rows × 4 releases) `UNSCORED: KICKOFF_NOT_INDEPENDENTLY_VERIFIED` because the paste had no book start time — fail-closed as designed.
- Other status changes (e.g. PASS → PRODUCTION_QUALIFIED for LAC ML +330 on 12/17) follow price movement across thresholds.

No unexplained material difference.

## Decision requested (owner)

Approve the NFL consolidation cutover now, with C17 (ChatGPT parity) and ChatGPT's re-verification of PR #79 recorded as open follow-ups rather than gates; or wait for them. Either way, merge PR #79 (merge commit) to put the C15 linker and weekly report on `main`.
