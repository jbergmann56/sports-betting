# Night20270101 — January 2, 2027, 4 AM Central checkpoint

Same N01-01–05 across midnight; no amendment. Scheduled 04:00 America/Chicago, night identified by January 1 22:00 start. Run began 04:03:08 Central; static verification completed by **04:08:07 Central**, approved-root metadata completed by **04:06:23 Central**. Latest verified 3 AM checkpoint c954edff21b61993db53673671a235b661e1f888 / PLAN_B 5ec9c07e32217192a1156291dc65e024371048a4 and live Page (183 blocks, no Agent Instructions) read before work. [Plan recorded before analysis](https://github.com/jbergmann56/sports-betting/blob/630684f3192df26a84b11de8f9cd93b3bcb97c36/docs/research/nba/night-20270101/PLAN_0400.md).

1. N01-01 approved-root availability / new Jan1 qualification separate.
2. N01-02 prioritize MOD-01–09 and original execution/chronological R3/R4 gates.
3. N01-03 locate declared frozen 3-in-4/4-in-6 window rules and current common stage/fatigue contract, highest unfinished safe substep.
4. N01-04 one bounded static definition audit and targeted controls; completed once.
5. N01-05 safe reports/PR/Page/readback; 6 AM close pending.

Scientific objective/hypothesis unchanged: frozen R3 improves paired chronological OOS loss against frozen R4, with calibration and stability separate. This prerequisite tests whether explicit source rules support independent date-only metadata. Baseline: 8 signed differences across 5 Dec31 games were row-bound at 3 AM, but common metadata remained uncertified. Decision criterion: report only authenticated static definitions, derive no game metadata until supported; never turn static agreement into original execution, availability or admission proof.

## Sources, scope, methods and chronology

All audited source objects are authoritative GitHub at **630684f3192df26a84b11de8f9cd93b3bcb97c36** (plan commit; research source unchanged from verified head). Ten source objects:
- legacy_models/nba_r3/RELEASE_HASHES.json, nba.py, scoring_core.py.
- legacy_models/nba_r4/RELEASE_HASHES.json, nba.py, scoring_core.py.
- scripts/research/nba_prospective_normalization.py, nba_prospective_evaluation.py, nba_feature_parity_report.py, nba_verified_admission_flow.py.

[Exact checker](https://github.com/jbergmann56/sports-betting/blob/e6e108931449ae3a6a811e89bbabf6c012dcce58/scripts/research/nba_fatigue_window_contract.py), SHA256 **f5d835fd580b110c8e98f7e91cf5b2f640c6b1e5a351e6caff5052f2c40b6018**. Published/read back and executed once, exit 0. AST parse and source-hash comparison only; operational modules never imported/executed. The audit targeted snapshot window keywords, date retention/ordering and entry history cutoff, plus exact current normalizer/evaluator/count-flow expressions. It did not repeat signed-orientation validation. All ten file SHA256 identities are in [RESULT_0400.json](https://github.com/jbergmann56/sports-betting/blob/22620bffbbfdc3f56bc64df95f6311fa78f2ff65/docs/research/nba/night-20270101/RESULT_0400.json).

Population: **10 source objects, 4 frozen executable-source pins checked, 0 actual game metadata values derived**. Four new negative controls reject changed frozen bytes, missing three4, changed inclusive window boundary and changed common stage threshold. Missing-definition/window controls use deliberately updated fixture pins to ensure semantic checks also fail; they never modify actual manifests or releases. No model snapshot/cache read/download/restore, source BLOB, history score, forecast Result, final, account/context query or model/scorer execution. No raw/private data written to Git.

Frozen identities preserved: **R3 NBA_AUTHORITATIVE_R3_20261029**, baseline **R4 NBA_PREVIOUS_PRODUCTION_R4_20261030**, separate **V3 NBA_V3_FULL_MARKET_20261122**, Plan A unchanged. Static frozen core hashes: R3 d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e; R4 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864. New entry-file pin checks: R3 d11df93868d1cc664d0d32f26f6a8442340cc52d0b86c46b6223cc6bfc71d238; R4 763ae48e734e5272a040466a3f09ab7fb63d75222351e8affe18c6466959be44. Integrity is a prerequisite, not original invocation proof.

Fixed target window Dec29–Jan25/criteria/no-refit unchanged. Carried Dec31 input/quote cutoff **13:03:40 UTC**, requested **13:04:25.265653**, receipt **13:04:25.916936**, model start **13:04:27.863233**, R4/R3 registration **13:04:45.477256 / 13:04:45.478430**, index insertion **13:04:45.512740**. Recorded clocks only; independent archival timing, actual local execution and freeze chronology remain open. This source audit adds no new game-time observation.

## New findings and decision

| Static rule / contract | Verified definition | Exact source location |
|---|---|---|
| R3 and R4 three4 | At least 2 prior games with day lag <=3 | R3 core line15; R4 core line14 |
| R3 and R4 four6 | At least 3 prior games with day lag <=5 | R3 core line15; R4 core line14 |
| Date retention | Retain dates within 5 days of latest processed game | R3 core line51; R4 line49 |
| Entry history boundary | Reject max history date >= forecast date | Both nba.py line25 |
| Common normalized metadata | home_b2b, away_b2b, games_home, games_away | normalizer line103 |
| Stage groups | Both counts <20 / both >=20 / mixed; invalid counts unavailable | evaluator lines82–84 |
| Fatigue groups | Equal B2B / unequal B2B, only with boolean flags | evaluator lines85–87 |
| Season/count evidence | August boundary; individual current-season games; >=10 per team supported | feature report lines30–50 |
| Checked flow | Derives team counts before normalization | flow lines64–65 |

For strictly prior history, the inclusive 3-day rule means prior dates d−3 through d−1, with the target game as the third game in four calendar days. The inclusive 5-day rule means d−5 through d−1, with the target as fourth in six days. The snapshot expressions themselves contain only upper day-lag bounds; the entry's strict historical cutoff is an essential precondition. No availability or time-of-day proof follows from calendar membership.

**Key distinction:** current common evaluation fatigue segments use **B2B equality only**, not 3-in-4/4-in-6 or model-specific signed diagnostics. Three4/four6 are frozen raw feature diagnostics that can be independently checked descriptively. No new fatigue segment is added. Stage uses each team's current-season count; the average f_season_stage alone cannot distinguish 19/21 from 20/20. Normalizer line110 checks supplied count average against frozen feature average; source availability stays EXTERNAL_REQUIRED.

| Measure versus 3 AM baseline | Before | This run |
|---|---:|---:|
| Explicit window/common-contract audit | Pending | Verified static scope |
| Frozen source pins tested within this audit | 0 | 4/4 |
| New targeted negative controls | 0 | 4/4 rejected |
| Actual independent game metadata derived | 0 | 0 |
| New admitted / graded / certified untouched pairs | 0 / 0 / 0 | 0 / 0 / 0 |
| New performance, calibration or return metrics | Unavailable | Unavailable |

The definitions are now concrete enough for the next date-only derivation. This closes only this static prerequisite; independent metadata values, full feature truth, original execution and formal MOD gates remain open. No winner, profitability, promotion or operational decision is supported.

Fresh three complete approved-root listings/no cursors by **04:06:23 Central**: **15 backup folders (17 root children)** / latest db_backup_20270101T130505Z; **27 NBA date folders**, latest2027-01-01; **140 capture folders /137 date-named**, latest20270101T130427Z_a3b9a6. Unchanged versus 3 AM. New Jan1 model metadata/body qualification pending. Non-model/non-date bodies unopened; no global absence, deletion or capture-failure claim. Prior Dec31 actual feature/history/row results carried, not replayed.

## Carried model comparisons — no new performance evaluation

| Separate prior population | N | R3 margin MAE | R4 margin MAE | R3−R4 |
|---|---:|---:|---:|---:|
| 2024/25 historical reconstruction | 1,319 | 11.066108 | 11.315867 | −0.249760 |
| 2025/26 historical reconstruction | 1,313 | 11.409894 | 11.562710 | −0.152816 |
| Dec15–27 retrospective snapshot | 89 | 11.36755 | 11.42438 | −0.05683 |
| Dec28 feed supplement | 4 | 6.316422 | 7.332196 | −1.015774 |

These values are carried from the verified closing evidence, not recomputed. The 2,632 historical reconstructed pairs remain separate from **158 unique retrospective captures = 65 earlier + 89 snapshot + 4 supplement**, three UNPOOLED cohorts. No new metrics for the earlier65. The original Dec28 snapshot still has89 grades/four final bodies absent; the four supplementary games already counted once receive no new credit. Original ESPN final bodies/event IDs remain unavailable.

N89 carried week interval for margin MAE difference **[−0.535,+0.487] includes zero**. R3/R4 Brier **0.233087/0.233746**, log loss **0.655734/0.656434**, ECE **10.74/8.69 percentage points**; total MAE **13.45257 both**. N4 Brier **0.135244/0.167641**, log loss **0.441989/0.516976**, ECE **34.23/16.22pp**, total MAE **16.527105** and RMSE **18.031392 both**. One date/week supports no reliable clustered interval or winner.

Historical/reconstructed and retrospective diagnostics do not certify untouched OOS/prospective membership. New MAE, RMSE, calibration, intervals, ROI, portfolio/Kelly and actual cash P&L are **unavailable**: zero fully eligible untouched outcomes evaluated. Prior paper three portfolio views share ONE spread contract/ONE game; hypothetical100-risk views returned95.24 each, not cash and never summed. No profitability, winner or promotion conclusion is supported.

## Full plan status, limitations, blockers and exact next action

| Plan item | Current status |
|---|---|
| N01-01 | Source roots refreshed; new Jan1 model qualification pending |
| N01-02 | Original fit/selection/nested/execution gate OPEN |
| N01-03 | Static window/common-contract prerequisite verified; actual independent metadata and broad eligibility partial |
| N01-04 | One new bounded audit complete; four targeted controls rejected |
| N01-05 | This slot GitHub/PR/Page upkeep complete; saved Page readback verified; 6 AM reconciliation pending |

All 39 formal statuses unchanged: **0 complete /1 in progress /7 partial /31 pending**. MOD-01 in progress; MOD-02–05/MOD-07–08/FEAT-01 partial; MOD-06/MOD-09/FEAT-02–11/EXT-01–10/SIZE-01–09 pending. REC-01 technical completion is not MOD-06 completion.

**Exact next safe task:** Independently derive Dec31 per-team current-season game counts and raw 3-in-4/4-in-6 flags from pinned history date/season/team identity only, using the now-declared inclusive windows and August season boundary; compare counts to each frozen f_season_stage average and raw flags to the two feature files. Do not repeat B2B, finiteness, history coverage or signed-orientation checks. Keep descriptive derivation separate from availability and admission. First check private cache existence/fresh restored SHA; recover only pinned Dec31 model if absent.
Use history SHA **04c56ac8ed39ff67276edf25fdce1aac11a9648a026fca9e3d9764bf413250a8**, R3 features **1ce7f6cbcf5acbaf53d240b9e031daeab477afca1e78fa9fa7bfd520e001db19**, R4 features **73ce2eb31a39a375ccd4d99040ca2fd2f67dd4d1698098969df77d1f1305cebc**. Pinned Dec31 restored snapshot **1af66bb0a74570638db30c907be16a52a5fc1fabfbaf7ef9fd37f63798570a56**, 557,715,456 bytes; compressed **e52b844c5087840b1417ec2c947280b8fe644f608b4fd0c1011b92efc5493b2e**, 74,227,212 bytes. Recovery is not new science; never assume private cache survives. Do not call the score-validating full history producer simply to obtain date-only counts in this outcome-blind iteration.

Original execution/fit/selection/nested/local bytes/freeze chronology/historical feature and quote availability/full feature truth/independent common metadata/full capture earliest ordering/current full-flow identities including changed normalizer/six checked reports/binding/PRIVATE fully eligible pre-outcome lock BEFORE unique admitted finals remain open. Historical checks on past bytes cannot backdate a private lock or certify untouched membership.

Preserve BOTH Clippers@Pacers and Clippers@Cavaliers blocks, early Dec30 capture/history gaps, earliest failures, old decisions/receipt clocks and append semantics. No later fallback, backdating, new trusted-time rule, permanent failure lock for technical missing inputs or blocked-count reset. Runtime interruptions propagate. Last G15 signed-out state carried; no browser/auth/Personal Context probe; unread chats are not absence. No user input needed for next safe step.

22/23/00/01/02/03 and this 04 research checkpoint count once each when verified; 05–06 unverified/future. Last completed night20261231 remains 9/9; older night20261228 2 AM gap remains. Manual notes fill no scheduled slot.

Standing nine-part per-run reporting is already persisted in authoritative PLAN_B.md and remains unchanged, including blocked/failed/unchanged reports. Writes limited to docs/research/ and scripts/research/; draft PR #60 unmerged; raw/private outside Git; frozen R3/R4/V3/Plan A/no refit/no promotion and all operational restrictions preserved. Repository checks are not model validation. Overall incomplete; independent eligible work available; nightly schedule unchanged/enabled.


Page save/readback verified: both top headings, latest January2 4AM/night20270101 entry, all39 task rows, all179 protected original blocks, manual follow-ups/user edits and last completed night20261231 (9/9), plus older20261228 2AM gap preserved. One 4AM checklist entry; no manual changes observed or extra analysis credit. [Same Page](https://chatgpt.com/space/page_ce91f1a00c408191a83dc87ab29c9f25).
