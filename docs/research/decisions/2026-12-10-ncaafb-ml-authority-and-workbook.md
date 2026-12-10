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

**Implementation (scorer built 2026-12-10; sheet integration pending).** The frozen R13 archive is immutable and keeps withholding. The operational sheet must take the moneyline probability from the original rule:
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

### D1 implementation status (2026-12-10)

Built: `gambling/betsheets/ncaafb/ml_rule.py` (`python -m gambling ncaafb ml --board BOARD.csv --srs-receipt SRS.csv --output OUT.json`).
- Release row `NCAAFB_ML_W8PLUS_RULE`, shared component, `production: NO`. R13 and the frozen archive are untouched.
- Eligibility +250..+400 underdog and total 45..55; `expit(logit(anchor)+0.10)` and tier "A existing" when the favorite's published SRS < 10; anchor and "B descriptive", Full Kelly 0, at SRS >= 10.
- The favorite's SRS comes only from a receipt CSV (team, srs, source_url, timezone-aware observed_utc). A team with no receipt row is `UNSCORED_SRS_GATE`; nothing is substituted, and a labelled conditional EV is shown separately. Adjusted Kelly is `UNAVAILABLE`, not zero.
- Tests (`tests/test_ncaafb_ml_rule.py`): 960-case grid agreeing with an independent copy of the `score_both.py` arithmetic and with `r13_ml_recovery.replay` to 12 places; gate boundaries; missing-SRS and missing-price states; receipt validation; board scoring; write-once CLI.

Not done, and not claimed:
- The archived Week 11/12 ML rows are not in the repository, so parity against those rows themselves is not re-run here. S04 recorded that comparison locally (7 populated rows, 14 role comparisons, max error 5.6e-17); the grid test is the in-repo substitute.
- The scorer is not yet connected to the daily ledger, in-chat view or workbook. Until it is, the `ml` output is a separate file.
- No current published SRS has been collected. Receipts must be supplied by the operator from a primary source with its observation time.

### Internal-SRS diagnostic (2026-12-10)

Berg's position: the engine's own point-in-time SRS should be preferred over an external source; ChatGPT's note (Oct 22 / Nov 25 artifacts) closes SRS reconciliation but reports only 0.913 correlation and 3.86-point RMSE against published SRS, and warns against casual substitution. The 10-point gate was set on the published scale, so the published receipt stays the scored default and `ncaafb ml --internal-srs INTERNAL.csv` adds `internal_favorite_srs`, `internal_tier`, `internal_p`, `internal_ev`, `gate_disagreement` (published scored and tiers differ) and `published_srs_missing_internal_available`. A missing published SRS is never filled from the internal value.

Nov 2 archived ML rows (golden fixture, engine SRS as of Week 9): 7 eligible rows; 5 same tier; Arkansas +325 at Auburn flips (published 9.04 A existing, internal 13.10 B descriptive); Charlotte at UAB has no published SRS (internal -11.43 would be A existing). Weeks 8-13 beyond this slate are not in the repository, so the comparison is one slate and no outcomes were evaluated. Decision on the default gate remains with Berg after more slates are compared.

Update, two slates (2026-12-10): adding the Week 11 slate (archive `NCAAFB_week11_complete_dual_score`, engine SRS as of Week 10; UL Lafayette is `louisiana` in the engine). All 11 eligible moneyline rows have the same tier under both SRS values; TCU is the closest to the cutoff (published 6.37, internal 9.33, both below 10). Across Nov 2 and Week 11: 18 eligible rows, 17 with a published SRS, 16 of 17 same tier (Arkansas at Auburn is the one flip), 1 row (Charlotte at UAB) unscorable on published but scoreable on internal. Internal SRS ran higher than published for 15 of the 17 rows, by 0.9 to 8 points. Weeks 12 and 13 are not covered: their published-SRS gate files were in an earlier archive prefix that is not in the staged migration files. Outcomes were not evaluated.
