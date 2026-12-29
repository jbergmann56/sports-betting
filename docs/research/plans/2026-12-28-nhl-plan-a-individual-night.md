# Tonight’s analysis plan

`nhl-plan-a-individual|2026-12-28|PR99|22-CT` · December 28–29 · Individual NHL games only

## Starting evidence

PR #99 at 6d42474650650521f8ca32657932deb9246283c1 is 36 commits ahead of be3b064c4c928f353aa5e68e3e071edb9c23ed8f. The last verified record is [05 CT](../results/2026-12-28-nhl-plan-a-individual-05ct.json), SHA-256 9afe3d90c5b82c127c10267b2c6becb0a2f43bf2aaccb336579603fc298fdfb6. The December 28 06 CT individual receipt is missing. Do not backfill. December 21 IDs 2026020588 and 2026020589 are resolved. Seven early December 28 ML pairs await official joins. Read [#80 watch](https://github.com/jbergmann56/sports-betting/blob/182be042bb6214dadbcb2aa93610855778a125d0/docs/research/decisions/2026-12-29-nhl-prospective-watch.md) before testing. [#94 status only](https://github.com/jbergmann56/sports-betting/commit/4e6c225be10467384cee338bab8fbcef28724c8d).

## Open priorities

1. A3.11 — Reconcile all seven December 28 early home-win forecasts and #80 snapshots by NHL ID, teams, UTC start, ML, no handicap, release and exact edition. Test whether MomentumNHL improves equal-game Brier and natural log loss against PuckCast and 50%. Keep the #99 early pair primary. Distinguish later snapshots as paired sensitivity only. Require observation before scheduled and actual start, verified NHL final including OT/SO and consistent winner. Report incomplete coverage and sensitivity to missing outcomes. Verify December 29 availability separately. No pooling overlapping games.
2. A3.12 — Check new original pregame evidence. Week 8 Structural leads regular-season Week 8+ research, Day-0 compares, V15 only for totals. Preserve historical labels. Match exact lines and separate push from conditional direction. Keep Jan 17 and Feb 14 endpoints sealed.
3. A4 — Seek original approval, exposure state, market timing and independent validation evidence. Research replay alone cannot establish parity.
4. A5 — Require dated v0.1 rules and dispatch order, original quotes and timely issuance before replay. Holdout sealed.

Deliver a dated receipt with source hashes, checks, coverage, loss differences where admissible and next action. Verify PR readback and report CI separately. Small samples are descriptive and cannot justify a release change.
