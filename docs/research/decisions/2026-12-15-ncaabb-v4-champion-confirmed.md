# Decision: confirm NCAABB V4 as the production champion

- **Status:** APPROVED 2026-12-15 by Berg (Jeremy Bergmann), in chat, answering "Do you confirm NCAABB_V4_PROD_THROUGH2025 as the production champion (the registry currently marks the evidence INFERRED)?" with "Confirm as USER_CONFIRMED".
- **Registry:** migration `0016_ncaabb_v4_champion_confirmed.sql` (Q6 in `docs/handoff` and the 2026-11-24 transfer audit).
- **Tests:** `tests/test_ncaabb_v4_confirmation.py`.

## Decision

1. **One status row is appended** for `NCAABB_V4_PROD_THROUGH2025`: role CHAMPION, `scoring_authority = 1`, `wagering_authorized = 1`, evidence `USER_CONFIRMED`, effective 2026-12-16 00:39 UTC.
2. **History is preserved.** The original row (evidence `INFERRED`, effective 2026-10-06, taken from the model binary's timestamp) is untouched. Scores quoted before the new row still resolve to it, and the `model_scores_authority_check` trigger still sees a wagering-authorized champion at every earlier quote time. The confirmation is not back-dated.
3. **Scope is the champion role only.** This does not decide: whether a stake-eligible V4 "Lean" counts as a production qualifier; whether `adjusted_kelly_before_portfolio` (Full Kelly x evidence factor) is the approved Adjusted Kelly (Q2); the unrecovered V5.1 runtime; or the NCAABB bet-sheet intake path. No tier, eligibility, sizing, probability or Kelly rule changes.
4. **Other releases are untouched.** `NCAABB_V5_PROSPECTIVE_SHADOW` stays SHADOW and `NCAABB_V4_VALIDATION_FROZEN2024` stays RESEARCH.

## Same-day NCAABB decisions (recorded, not yet implemented)

- **Operational path:** fold the Dec 1 standalone `ncaabb_betsheet` V1 package (regression exact on Nov 16, Nov 17 and Nov 26) into `python -m gambling` as the single NCAABB path. Not compared line by line with `gambling/betsheets/ncaabb_operational`; that comparison and a byte-identical Nov 26 reproduction come first. Implementation is a later PR.
- **Master storage:** Google Drive, with the same hash recording as other model data.
