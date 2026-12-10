# NCAAFB moneyline authority and workbook format (user decisions)

**Status:** APPROVED by the user 2026-12-10 (Claude NCAAFB chat; confirms the user's 2026-12-01 decision in the same chat).
**Recorded by:** Claude Code (operational owner).
**Scope:** which recorded authority the operational NCAAFB bet sheet follows. Nothing is refit, recalibrated, re-tiered or promoted.

## D1 — moneyline rule: keep the Oct 28 authority

`NCAAFB_ML_W8PLUS_RULE` keeps its original authority as registered on 2026-10-28 and recorded in `legacy_models/ncaafb/authority.json`. The rule is unchanged:
- paired-price no-vig underdog anchor;
- underdog +250 to +400 and market total 45 to 55;
- favorite's published SRS below 10 gives `expit(logit(anchor) + 0.10)` and tier "A existing";
- favorite SRS 10 or above gives the anchor, "B descriptive", Full Kelly 0;
- a missing published SRS gives `Unscored: SRS gate`, with no stale substitute.

This reverses, for the operational sheet, the restriction carried by:
- ChatGPT's Week 13 certification (2026-11-24), which marked all rows "NO — RESEARCH ONLY";
- R13 `RELEASE_AUTHORITY.json`, which withholds moneyline probabilities;
- the statement in `docs/research/ncaafb-scoring-completeness-s02.md` that the restriction is not lifted.

Those records stay as historical evidence; they are not rewritten.

**Unchanged by D1:**
- `NCAAFB_SPREAD_PP_V2_20261028` champion (B/B+ provisional, Health Watch);
- `NCAAFB_SPREAD_CONTINUOUS_V1_20261023` challenger (not wager-authorized);
- `NCAAFB_OU_RESEARCH` (research Lean, zero allocation);
- Shadow V3 (research);
- the deferred postseason Champion. Model weeks 90/91/92 use the regular-season Champion only as a labelled postseason Challenger.

Adjusted Kelly stays unavailable: the joint optimizer is not recovered.

**Evidence of effect.** On the 2026-12-05 board, Buffalo +265 vs Toledo (total 49.5) passed the original gate, with Toledo's published SRS at 2.55 per S02. Under D1 that row carries an "A existing" probability. R13 emitted none.

**Implementation (not yet done).** The frozen R13 archive is immutable and keeps withholding. The operational sheet must take the moneyline probability from the original rule:
- the arithmetic in `legacy_models/ncaafb/score_both.py`, recovered in S02 with zero difference;
- with an explicit published-SRS receipt for the favorite;
- as a separately identified release row.

It must not patch R13. This needs a parity test against the archived Week 11/12 moneyline rows, which reproduce exactly (S02; Claude Week 11 272/272 and Week 12 268/268 decisions).

## D3 — workbook format: NBA standard plus NCAAFB extras

The NCAAFB workbook follows the bet-sheet standard the user approved for all sports on 2026-12-09 (`docs/betsheets/shared-contract.md`, "Bet-sheet standard"). The eight-sheet list in the 2026-12-10 handoff is not adopted as a separate NCAAFB format.

NCAAFB adds sport-specific sheets only where the standard has no place for them:
- **Model Comparison:** Champion / Challenger / Shadow V3 / shared ML / shared PFPA, with conditional EV labelled;
- **SP+ Benchmark:** published forecasts, availability status, and supported moneyline EV only.

Per the policy, migration to the standard follows the per-sport data gate.
