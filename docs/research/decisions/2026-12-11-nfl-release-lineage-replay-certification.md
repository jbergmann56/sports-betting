# NFL consolidation — release lineage and replay certification gate

2026-12-11 CT. Independent research checkpoint, continuation of PR #73. Reviewed main commit 37a0b0e2711afef62c0558334eb418408b00a370. PR #73 remains draft/open; strict attribution implementation is unchanged. No operational edits or new approval.

## 1. Authority lineage verified

Read both dated user-approval decisions and the actual registry migrations. Effective 2026-12-08 18:00 UTC:
- NFL_REV2_CAL_SLATE_20261208: CHAMPION, scoring authority 1, wagering authority 1.
- NFL_W8_FULL_SLOPE_SLATE_20261208: CHALLENGER, scoring authority 0, wagering authority 0.
- NFL_REV2_CAL_20261024 and NFL_W8_FULL_SLOPE_20261026: SHADOW, both flags 0.

Migrations 0013 and 0014 copy artifact identities from the earlier releases and append status events; no refit. The approved change is the feature boundary, not the coefficients or tier rules. Original historical roles remain as of quote time. This closes the research review of the ASOF decision; live SQLite application and implementation receipt are not independently verified here. Prior documented parity is 141/141 champion markets plus 16/16 challenger selections, not fresh prospective certification.

## 2. Executed fixture-based comparison coverage audit

Read actual frozen fixture tests/fixtures/betsheets/NFL_20261110_072712CST_betsheet.csv (144 data rows, seven CONDITIONAL_SCORED rows, one with positive EV). Extracted SHEET_VALUES directly from gambling/pipeline/nfl_archive.py. Its _keyed projection compares only quote_id, model_release_id, original_tier, p_win, ev and full_kelly.

Used the positive-EV conditional Spread A fixture row, P(win|decisive)=0.5253069614137176 and conditional EV=0.002858744517097167. Made 13 independent, in-memory field mutations and compared the resulting six-field projection with the original. This is a fixture-derived projection test, not an execution of the full Python reproducer.

| Mutated field | Detected by the sheet projection |
|---|---|
| p_win_given_decisive (+0.01) | No |
| probability_basis | No |
| push_probability_status | No |
| release_wager_authorized | No |
| release_role | No |
| action_class | No |
| status | No |
| ev_basis | No |
| adjusted_kelly | No |
| american_odds | No |
| line | No |
| p_push | No |
| ev (+0.01) | Yes |

12/13 mutations escape the sheet projection. Several mutations intentionally violate row semantics; a certification gate should detect them, not assume they are valid. The archive hash check detects an ordinary post-seal edit; the counterexample concerns semantic output parity and a newly sealed or backfilled artifact. Stored frozen scorer sheets and feature files are compared separately, which is valuable, but that does not prove the final adapter/export fields agree. The current reproduce_nfl_run separately reports archive status and can report REPRODUCED even if archive status is MODIFIED when the checked numerical fields match. Do not confuse reproduction of the scorer with certification of the complete exported contract. No claim that any real archived run contains such a mutation.

## 3. Acceptance for Claude's implementation

Keep the current scorer and input replay. Extend semantic comparison of the full canonical contract, including event/market/side/line/price, source and timestamps, original release/role/authorization at quote time, probability basis, all conditional/unconditional probabilities, push state, EV and Kelly basis/null reasons, tier, eligibility and action/status. Reconstruct original registry decisions from archived context, not today's authority (the current reassembly passes authority=None). Compare presentation-only and cash fields against their separately pinned historical context, not fresh account data. Check CSV/JSON/XLSX row conservation and correct role labels; do not recompute a separate positive-EV view. Distinguish exact string/categorical agreement from documented numeric tolerances. Run each mutation on a copy of a real fixture: both intactness and semantic parity must be required for certification, with backfill identified separately. Missing original evidence remains blocked. Do not overwrite a historical run or alter frozen parameters.

## 4. Feature chronology acceptance

The week_inputs guard proves prior-week scores are nonblank in the supplied schedule and gameday precedes the target week's first gameday, not when those finals became available. The live runner snapshots a supplied schedule, sets score_time to run start, and excludes started games by quote time. An old captured board can be replayed with a subsequently completed schedule; that is valid research if labeled, but does not prove an original pre-bet forecast existed at the older quote time. Test quote <= score < kickoff and score <= placement for strict attribution; require feature evidence available by the actual score cutoff and identify old quote freshness. Do not conflate a valid historical quote with a live score. Test mixed-date/week boards, late previous-week finals, target-week score mutation invariance, and archived current-vs-stale features. Do not change the approved week-boundary rules. Certification still requires the actual clean scheduled runs and source-time receipts.

## Evidence and limits

Git blob identities from pinned main:
- docs/research/decisions/2026-12-08-nfl-rev2-cal-slate-cutoff.md 9bc5a639246dcf4c2bc32855780b448948336da9
- docs/research/decisions/2026-12-08-nfl-w8-slate-cutoff.md 9156c62d0df0c05dcc60b3d98e3c951e8a855eb4
- gambling/db/migrations/0013_nfl_rev2_cal_slate_cutoff.sql aa1f344aefd1d4a6ca5ae97f0045ba7438f8d975
- gambling/db/migrations/0014_nfl_w8_slate_cutoff.sql 8efad2a2543151915849f247a2a1ce0499c6ec9b
- tests/fixtures/betsheets/NFL_20261110_072712CST_betsheet.csv 648ddc746b6a130722d6f7a5f3aa0b6c3cedb8aa
- gambling/pipeline/nfl_archive.py 9ce0f2643649a51a6620fbf11d91e2b042373b2d
- tests/test_nfl_archive.py 2dcfcad90d88c672e2245d7b99e3a963bb989ff2
- gambling/models/nfl/live.py befdd32d1e015bed5d1d320cd64b7baf4136722d
- gambling/pipeline/nfl.py cbcafd1cf365238638cf7b84960f432cbb69c650
- gambling/pipeline/nfl_board.py 5c34f35473446219bb56b16802ea4ca8c9b56d32

No real account data, private SQLite, frozen score or operational code changed. Full scorer/test suite not rerun. The prior seal and reporting findings remain pending implementation; avoid repeating source audits absent new evidence. Next substantive gate: Claude implementation receipt and sealed real-run / weekly package verification.
