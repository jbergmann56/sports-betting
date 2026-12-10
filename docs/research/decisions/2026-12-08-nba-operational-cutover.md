# NBA operational cutover to `python -m gambling daily NBA` (migration N7/N8)

**Status:** APPROVED 2026-12-08 by the user (N8). Prepared 2026-12-08 by Claude Code (operational owner).
**Scope:** which code produces the NBA bet sheet. **No model change:** R4 `NBA_R4_V27_20261030` stays CHAMPION, R3
`NBA_R3_20261029` CHALLENGER (never wager-authorized), V3 `NBA_V3_FULL_MARKET_20261122` SHADOW (registry 0005/0010).

## What cuts over

| Before | After |
|---|---|
| ChatGPT chat bet sheets / V4.14 live platform; `nba_runtime` workbook; `NBA_SCORING_RUNTIME.zip` | `python -m gambling daily NBA --date D --board FILE --as-of UTC` (pasted) or `--capture` (Bovada capture) |

After cutover the ChatGPT NBA sheet is research comparison only; the app's `betsheet_v1` is the operational sheet.
`nba_runtime score` stays one release as a deprecated alias; the portable package exporter is retired.

## N7 evidence: dual run against ChatGPT's own recorded runs

Inputs: ChatGPT V4.14 live-platform run folders (exact Bovada board with receipt hash, the history ChatGPT used, every
prediction it recorded). Tool: `python -m gambling.pipeline.nba_dualrun`. Two variants per board:
(a) ChatGPT's own history -> tests the scoring code; (b) the repo's history (frozen base + recorded ESPN finals) ->
tests the operational chronology.

| ChatGPT batch | Board (UTC) | Rows | (a) same history | (b) repo history |
|---|---|---:|---|---|
| `0507e090…` | Nov 22 19:48 | 86 | 86/86 exact (max diff 0.0); tiers 0 diffs; +EV sets equal | tiers equal; +EV sets equal; max diff 8.6e-5 (broad P only) |
| `4e93ba51…` | Nov 22 23:06 (same-day refresh) | 61 | 61/61 exact | tiers equal; +EV sets equal; max diff 8.4e-5 |
| `e50793d0…` | Nov 23 13:45 | 122 | 122/122 exact | +EV sets equal after fix below; Clippers game blocked; Phoenix @ New Orleans broad P differs by 1.4e-4 |
| Nov 28 handoff | Nov 28 (user lines) | 4 tier rows + broad | tiers, Full Kelly exact; EV equal within ChatGPT's rounding (Nov 28 reconciliation) | — |

Totals: **269 of 269 ChatGPT prediction rows reproduced exactly** on identical inputs (R4 and R3; original-tier and
broad bases; P(win/push/loss), EV, Full Kelly, tier). Regression tests: `tests/test_nba_n7_dualrun.py`
(Nov 22 and Nov 23 batches as fixtures).

### Differences found and resolved

1. **Clippers split identity (material, fixed).** The repo history spells the Clippers two ways, so the frozen scorer
   rated "Los Angeles Clippers" on games through Nov 8 only. On Nov 23 this produced an app-only Spread B (R4 and R3)
   on LAC +12.5 that ChatGPT (merged history) did not have. Fix: `daily NBA` now blocks Clippers games for captures
   too (pasted boards already did) while the history holds both spellings; they stay on the sheet as UNSCORED with
   reason `BLOCKED_SPLIT_TEAM_IDENTITY`. Resolves divergence D5. Residual: teams that recently played the Clippers
   carry a small rating difference (largest seen 1.4e-4 in broad P, no tier effect). Full resolution = the Clippers
   history decision (ChatGPT research).
2. **Other repo-history differences** are broad-probability differences up to 8.6e-5 from the two history sources
   (ESPN vs ChatGPT's official-source extension); no tier or +EV change on any board.

## Remaining known limits at cutover

- Dunks & Threes: no live capture; column UNAVAILABLE unless a documented probability file is supplied.
- Adjusted Kelly: shadow only (native frozen optimizer), not certified.
- Clippers games unscored until the history decision.

## Approval

Cutover takes effect when the user records approval (date and wording) below; Claude then records receipt
`APPROVED_DEPLOYED` for `NBA_R4_V27_20261030` pinned to the merged commit, and `sync reconcile` must be clean.
Rollback: previous commit plus the deprecated `nba_runtime` alias.

- User approval: **approved 2026-12-08 10:3x CT** ("Approve NBA cutover", in the Claude session that ran the N7 dual run). Effective once `migration/nba-n3-n5` (through `35fea4f`) is merged into `main`.
