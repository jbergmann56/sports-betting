# Plan B — NBA Model Research and Calibration

Recorded November 29, 2026 from the user's plan. This is a separate, non-blocking research workstream. Plan A retains operational daily scoring and betsheets. Pending research does not block an already approved operational release.

GitHub records the plan, decisions and implementation handoffs. Use the existing `gambling/modeldata` store for research data. Start at [the NBA authority index](README.md).

## 1. External baseline calibration

| ID | Research task | Status |
| --- | --- | --- |
| EXT-01 | Dunks & Threes historical projection collection | Pending |
| EXT-02 | D&T moneyline probability calibration | Pending |
| EXT-03 | D&T margin residual distribution analysis | Pending |
| EXT-04 | D&T spread probability calibration | Pending |
| EXT-05 | D&T total residual distribution analysis | Pending |
| EXT-06 | D&T totals probability calibration | Pending |
| EXT-07 | D&T integer-line push probability estimation | Pending |
| EXT-08 | D&T out-of-sample validation | Pending |
| EXT-09 | Hoops probability calibration | Pending |
| EXT-10 | Historical external baseline performance comparison | Pending |

## 2. Champion and challenger research

| ID | Research task | Status |
| --- | --- | --- |
| MOD-01 | R3 versus R4 comparative backtesting | In progress — 158 unique retrospective captures (65 + 89 + 4, unpooled), separate 2,632 historical pairs; zero certified untouched. Original execution and prospective validation open |
| MOD-02 | V3 broad-market profitability analysis | Partial — 89-game diagnostics plus separate Dec28 four-game fixed-rule paper endpoint; one selected underlying contract. Independent profitability open |
| MOD-03 | Spread segment profitability research | Partial — Spread B grades and fixed-risk paper returns. Independent profitability open |
| MOD-04 | Moneyline segment profitability research | Partial — Moneyline B+ grades and fixed-risk paper returns. Independent profitability open |
| MOD-05 | Over/Under segment profitability research | Partial — V3 total coverage, no original totals signals in this extract. Profitability open |
| MOD-06 | Positive-EV threshold optimization | Pending |
| MOD-07 | Probability calibration diagnostics | Partial — two historical seasons and 89 new graded captures. Independent validation open |
| MOD-08 | Seasonal and market regime stability | Partial — season and early-stage comparisons. Market regimes open |
| MOD-09 | Challenger promotion evaluation | Pending |

## 3. Feature engineering and early-season models

| ID | Research task | Status |
| --- | --- | --- |
| FEAT-01 | Exact original V27 feature parity certification | Partially established |
| FEAT-02 | Early-season 0-day model validation | Pending |
| FEAT-03 | First 10 games versus regular-season model | Pending |
| FEAT-04 | Prior-season versus current-season SRS transition | Pending |
| FEAT-05 | SRS slope research | Pending |
| FEAT-06 | Elo and rolling-margin research | Pending |
| FEAT-07 | Back-to-back fatigue effects | Pending |
| FEAT-08 | Three games in four days effects | Pending |
| FEAT-09 | Four games in six days effects | Pending |
| FEAT-10 | Offensive and defensive form analysis | Pending |
| FEAT-11 | Playoff-specific model segmentation | Pending |

## 4. Adjusted Kelly and portfolio research

| ID | Research task | Status |
| --- | --- | --- |
| SIZE-01 | Adjusted Kelly methodology certification | Pending |
| SIZE-02 | Historical sizing performance | Pending |
| SIZE-03 | Probability uncertainty adjustments | Pending |
| SIZE-04 | Same-game exposure dependence | Pending |
| SIZE-05 | Cross-game correlation research | Pending |
| SIZE-06 | Existing wager exposure optimization | Pending |
| SIZE-07 | Fractional Kelly evaluation | Pending |
| SIZE-08 | Portfolio drawdown analysis | Pending |
| SIZE-09 | Out-of-sample sizing validation | Pending |

## Scope of established feature evidence

FEAT-01 includes a research replay of all 28 features on the 8,909-game corrected prior-day training reference, including missing masks, within 1e-10. Frozen reduced-spread and ten-game totals forecasts reproduce within numerical tolerance. Original V27 executable identity, current live feature parity, chronology provenance and out-of-sample calibration remain uncertified. See [the scoped decision](../decisions/2026-11-29-nba-feature-compatibility.md).

## MOD-01 checkpoint status

The first frozen R3/R4 comparison is now recorded under
[checkpoint 1](checkpoint-1/README.md). It is a retrospective structural
diagnostic on identical historical outcomes, not an out-of-sample backtest:
R3 has lower retrospective margin MAE and moneyline loss in this cohort, while
total MAE is indistinguishable at the reported precision. The result does not
authorize a promotion, profitability claim, calibration refit or production
change. Chronological out-of-sample scoring with authentic price cohorts and
pre-registered decision rules remains open.

## Research governance

- Preserve frozen R4, R3 and V3 releases.
- Conduct research independently of operational scoring.
- Use authoritative modeldata with chronological, out-of-sample validation.
- Preserve historical evidence and reproducibility.
- Keep proposed model changes separate from production.
- Never automatically promote a challenger.
- Return validated research artifacts to Plan A only when ready for integration.

Fractional Kelly is a research comparison, not permission to change frozen sizing or apply a second uncertainty haircut. R3 and R4 alternative portfolios remain separate. Actual P&L always means reconciled cash winnings/losses from the separate accounts store. Label simulated returns separately.

## Execution and handoff

Begin with source reconciliation and FEAT-01 evidence, collect contemporaneous external projections, compare internal models on identical authoritative chronology and authentic price cohorts, then evaluate sizing with its own uncertainty/exposure evidence. Threshold selection stays within chronological development; previously examined periods are not untouched holdouts.

Each completed task records exact versions/hashes, exclusions, code commit, chronological fit/test boundaries, uncertainty and decision under `docs/research/decisions/`. Operational integration follows [the research-to-development protocol](../../handoff/RESEARCH_TO_DEVELOPMENT.md), with regression evidence, review and a separate authority decision. No production probability, tier, calibration or sizing change is authorized by this plan.


## Original paired-input recovery — December 15, 2026

The [source recovery checkpoint](SOURCE_RECOVERY_20261215.md) and [safe inventory](SOURCE_RECOVERY_20261215.json) supersede the broad missing-file description in earlier run reports. Original frozen R3/R4 forecasts, features, histories and quote evidence were recovered from saved archives and the Google Drive model-data backup. The inspected groups contain 56 distinct candidate games across November 22–23 and December 8, 10–14; this is an inventory count, not an admitted OOS sample. All 34 V4.14 release pins, 125 selected modeldata pins and six December 14 model/input hashes passed integrity checks.

Next MOD-01 gate: admit a private model-only cohort with predetermined capture selection, release/feature/history/quote chronology and explicit exclusions; begin with the 28 paired games in December 8–13 modeldata pins. Training/selection provenance and authenticity/availability checks remain open. Do not reuse the 2019–2025 checkpoint as untouched holdout, treat repeated captures as independent games or relabel V3 Broad probabilities as pure frozen structural outputs. No user file-location action is currently needed. No release or Plan A change is authorized. All other formal task statuses above remain unchanged.

## December 28, 2026 • Champion and challenger follow-up

The [manual review](manual-20261228/CHAMPION_REVIEW.md) updates the dated checkpoints above. The 2,632 historical replay pairs are separate from the 65 previously reviewed capture games and 89 additional December 15–27 finals. No untouched games are certified. Four December 28 outcomes remain pending in the audited backup. The [aggregate evidence](manual-20261228/CHAMPION_RESULTS.json) includes conditional V3 diagnostics, calibration, grouped stage results and attribution. The next MOD-01 task is reconciling the first December 15 manifest completion time with immutable source evidence before any prospective admission decision. No change to release roles or operational scoring.

## December 28 • Source gate and paper-return review

[All 93 December pairs](manual-20261228/ALL_CAPTURE_REVIEW.md) passed original content and recorded pregame ordering. [Dated R3/R4 content](manual-20261228/SELECTION_REVIEW.md) matches November repository versions exactly. Original fitting execution is still reconstructed, and previously reviewed cohorts remain retrospective. The [fixed-rule paper return review](manual-20261228/PAPER_RETURN_REVIEW.md) uses hypothetical $100 equal risk, no actual cash and no threshold tuning. All descriptive uncertainty intervals span zero. The [prospective protocol](manual-20261228/PROSPECTIVE_PROTOCOL.md) fixes December 29–January 25 slates before outcomes, with no automatic promotion. Next implement its research-only admission manifest using existing archive sources and tested checks. No operational change.


## December 29 manual continuation after midnight — current handoff

The [nested population checkpoint](manual-20261228/NESTED_POPULATION_REVIEW.md) supersedes the next actions in the dated source-recovery notes above. All 8,439 original V3 ledger game/market rows match the original 8,909-game V27 master on key/date/season/holdout. Candidate chronological nested counts match 1,523 spread and 1,502 under observations exactly, after excluding pushes and the initial priced season. This is population consistency, with original executed folds and probabilities still unverified. Ledger coverage is 2,498/6,276 development-evaluation games (39.80%) and 356/1,321 reserved-season games (26.95%); there are no priced 2023/24 records. About 84% of candidate nested tests come from 2021/22. Seven rejection controls and the GitHub-source parsed-result repeat pass. No new fits or model evaluations.

Next inspect the latest connected NBA backup metadata for a newer source, then authenticate any Dec29–Jan25 candidates and their pregame feature/quote evidence and lock private admissions before target outcomes. Original source-chat access remains unavailable in this session; original builder/execution records and nested probabilities would resolve that separate gate. Do not rerun the six-member package inventory, 93-pair source verification, historical attribution, existing paper grades or this population arithmetic without new evidence. The saved prospective admission suite passed 47 groups after executor recovery. Preserve 2,632 historical pairs, 154 graded retrospective captures, four pending Dec28 finals and zero certified untouched pairs separately. All formal task statuses are unchanged. No promotion or operational change. Night20261228 continues through the Dec29 6 AM close, and this manual entry adds no scheduled slot.


## December 29 source refresh — next independent validation step

The [source coverage checkpoint](manual-20261228/PROSPECTIVE_SOURCE_COVERAGE_REVIEW.md) refreshed connected metadata at 00:18:53 Central. Sixteen scoped backup folders returned, with no newer export than Dec28T160646Z; NBA daily run folders still end Dec28. A separate filtered capture-folder search found no newer candidates. The pinned snapshot's 57 LIVE manifests and zero target records are carried forward, not reevaluated. At the report clock, one target slate date is current and27 future; all28 lie beyond the snapshot's Central date. Twenty-five new calendar/coverage test groups pass, including all28 dates, with a matching GitHub-source repeat. These are source/reporting tests, not new game admissions, performance results or failed-capture counts.

Next independent task is an outcome-join and paired-metric research evaluator that requires immutable admission decisions and unique official finals. Preregister its synthetic tests before implementation; do not query real target finals until admissions are locked. Preserve the fixed Dec29–Jan25 endpoint, error/calibration and week/date uncertainty protocol. Continue scoped newer-source checks in scheduled slots without repeating completed cohorts. All formal statuses, frozen releases and zero untouched-pair count remain unchanged. No operational change.


## December29 evaluator checkpoint — executor repeat pending

The [conditional evaluator review](manual-20261228/PROSPECTIVE_EVALUATION_REVIEW.md) records55 passed synthetic groups on four fictional games, with exact metric oracles, immutable per-game decision receipts, unique-final joins and fixed-window gates. No real admissions or outcome queries. It preserves the [descriptive MOD-01 decision](manual-20261229/MOD01_DECISION.md) and in-progress status. The executor disconnected before the expanded61-group command could start; six new controls and two guards were not published as verified code, and no GitHub-source execution repeat is claimed. The saved original55-group implementation and tests are read back exactly. Next recheck connection, repeat the saved suite, implement the six specified controls/two guards, run and save verified successors, then repeat from GitHub. Keep target finals unread until real private admissions are locked. Source, nested/training execution and prospective gates remain open; all39-task formal statuses unchanged. No scoring, role, registry, tier, sizing or PlanA change.


## December29 MOD-01 decision trace — links repaired, interpretation unchanged

The [source trace audit](manual-20261228/DECISION_SOURCE_AUDIT_REVIEW.md) found three Git file blob IDs used as commit refs in the newer MOD-01 decision's evidence URLs. All three returned404. They are repaired to verified actual commits with identical intended source bytes. Eight comparison rows/40 numeric cells match TIMING_RESULTS.json at six-decimal precision, with2,632 historical pairs unchanged. Thirteen JavaScript audit groups and an exact saved-source repeat pass. No game cohorts or target outcomes were rerun/read; no new performance evidence.

The executor recovery probe failed with409 environment_offline. The55-group Python evaluator remains the latest executed suite; six additions/two guards and its saved-source execution repeat are still pending. Next recheck availability and finish that exact recovery task. Keep the [MOD-01 descriptive decision](manual-20261229/MOD01_DECISION.md) in progress prospectively, no promotion. All39 task statuses, frozen releases and PlanA unchanged. Preserve manual/scheduled distinction and the current night plan.


## December29 recovered evaluator — synthetic substep complete

The [recovery checkpoint](manual-20261228/EVALUATOR_RECOVERY_REVIEW.md) verifies the saved55-group Python repeat, six added controls/two guards, and the complete saved61-group repeat after executor recovery. The original failed-to-start attempts remain historical failures. An independent exhaustive unequal-week reference enumerated256 resamples and passed11 groups plus saved-source repeat: correct game weighting gives point−0.6 and interval[−2,4/3], versus−0.5 and[−2,1] for the deliberately incorrect equal-week means. These are fictional-loss controls with zero real admissions or model-performance credit.

N28-04 synthetic evaluator validation is complete as a substep; MOD-01 remains in progress and no promotion is authorized. Next inspect newer target-window model sources, authenticate bytes/feature/quote chronology, and normalize predictions/segment metadata before candidate hash/selection lock and before target finals. If no candidates, advance the research-only normalization/schema tests using verified schemas or synthetic fixtures. Do not repeat completed61/11/13/25 tests or reviewed cohorts without changed inputs. Source, original fit/selection and nested execution gaps remain open. All39 formal statuses and frozenR3/R4/V3/PlanA unchanged.


## December29 1AM — normalized structural source mapping verified

The [1AM checkpoint](night-20261228/CHECKPOINT_0100.md) refreshed scoped source metadata:16 backup folders,23 NBA run-date folders still ending Dec28,zero newer capture-folder candidates. No new actual target source was identified. Four pinned CSV headers were inspected, no values scored or outcomes read. The research normalizer passed57 synthetic controls and exact saved-source repeat. It uses Structural_Home_Win_P,Model_Home_Margin,Predicted_Total with deterministic market anchors, exact source hashes/schemas and blank Result fields before selection hash.

The frozen f_season_stage is only the average of team game counts. Individual counts must be independently pinned and consistent or stage remains UNAVAILABLE;20/20 and19/21 have the same average but different fixed groups. B2B provenance must agree across paired sources. Normalization does not authenticate or admit a game. Next source check and source-authentication report binding contract/tests, with actual normalization and private selection locks before target finals when new records exist. All formal statuses and zero untouched pairs unchanged. No frozen release,role,PlanA or operational change.


## December29 manual report binding — exact context verified, source truth still external

The [audit binding checkpoint](manual-20261228/AUDIT_BINDING_REVIEW.md) adds six per-candidate report-body checks tied to72 artifact references,26 named assertions and10 clock/date witnesses. Sixty synthetic groups and an exact saved-source repeat pass. Seven stale/foreign-context fixtures retaining valid-looking PASS/digest references were accepted by the standalone conditional assembler but all rejected by required report-body binding. This checks linkage only; self-consistent reports can still be false, so actual raw-source verification and clock evidence remain mandatory external prerequisites. No new real data or prospective credit.

The prior93-game source audit is aggregate/run-level and cannot be relabeled as these candidate reports. Next produce private per-candidate audit bodies from actual source checks when new target inputs exist, then normalize/bind/lock before finals. If no inputs, test the source-verification report-production interface on synthetic evidence using existing verified conditions. Keep all formal task statuses,zero untouched pairs,original fit/selection/nested gaps and frozenR3/R4/V3/PlanA unchanged. Latest scheduled checkpoint remains1AM; this is a separate manual continuation.


## December29 provider-content producer — one typed category verified synthetically

The [provider report checkpoint](manual-20261228/PROVIDER_REPORT_REVIEW.md) adds the first report producer after actual in-memory content checks, with81 synthetic groups and exact saved-source repeat. One fictional game supplies six contracts,ten compared receipt fields andthree pinned byte sources. Only provider_contracts is produced; the other five audit bodies remain external/fictional in integration. Projected receipt-row origin,original archive existence,clock authenticity and reused-input provenance remain separate real prerequisites. Provider capture-run and model scoring-run identities stay distinct; multiple attempts are deferred rather than assigned one shared clock.

Next source check at the scheduled slot,then source-byte/sealed-index report production and receipt-extraction/reuse proof tests if no target inputs. No reviewed93-game audit or other completed suites rerun. No real reports/admissions/results or performance metrics added. All39 formal statuses,zero untouched pairs and frozenR3/R4/V3/PlanA unchanged;latest scheduled checkpoint1AM,manual continuation counted separately.


## December29 receipt origin — direct pinned-snapshot metadata query verified

The [receipt-origin checkpoint](manual-20261228/RECEIPT_ORIGIN_REVIEW.md) adds a read-only immutable SQLite extractor and provider wrapper. Twenty-one query-contract groups and exact saved-source repeat pass. One actual metadata-only interoperability check projected ten NBA receipt fields from unchanged snapshotcc5c0384...165a2056(505,602,048 bytes); no forecasts,prices,game cohort or results read. Opaque mocked fixtures created no SQLite files/writes. Snapshot hashes match before/after query,duplicates/missing rows fail closed,and failed/NULL values stay explicit.

Real provider reports must use the pinned-snapshot wrapper rather than a supplied row dictionary; its private proof digest binds extraction provenance. Original archive/clock authenticity and other source/audit producers remain external. No real report/admission or predictive metrics added;zero certified untouched pairs. Next newer-source check,then source-byte/sealed-index and registration/reuse proof production/tests if still no targets. All39 formal statuses and frozenR3/R4/V3/PlanA unchanged;manual continuation separate from1AM scheduled checkpoint.


## December29 source bytes and core seal — three producer categories tested

The [source/seal checkpoint](manual-20261228/SOURCE_SEAL_REVIEW.md) adds source_bytes and seal report production after snapshot reconstruction, original-copy comparison, core index and recorded provenance checks. Fifty-three synthetic groups and exact GitHub-source repeat pass: eight artifacts, sixteen chunks, seven core index entries and three supplied original copies. Reused feature/history/quote inputs need a matching earlier or sibling origin; foreign forecasts/index/manifest fail. Wrapper finish is not an independent completion witness. Together with provider_contracts, three of six producer categories are tested synthetically, not six real audits.

No actual source cohort or target results read, no real reports/admissions/evaluations, zero certified untouched pairs. Latest verified source inventory and scheduled checkpoint remain1AM; this is manual continuation. Next scheduled newer-source check; if absent, implement/test first_registration from recorded origin/timing evidence, then history_availability and feature_parity. Independent archival/clock truth, original fitting/selection and nested execution remain open. Preserve all39 task statuses,2,632 historical pairs,154 retrospective captures and four pending Dec28 finals separately. No frozen release or PlanA change.


## December29 recorded registrations — fourth synthetic report producer

The [registration checkpoint](manual-20261228/REGISTRATION_REVIEW.md) adds direct immutable/query-only extraction of eight source registration/origin records,pinned before candidate hashing and compared byte-for-byte by the report producer. Fifty-three registration-specific synthetic groups and exact fourteen-module GitHub-source repeat pass. Selected origin membership is mandatory,first-source provenance must trace to a selected/earlier/sibling origin,and core registrations precede index/run insertion/tip. Source/seal verification executes as a dependency. Independent archival existence/wall time remain external;wrapper finish is not independent evidence. Four of six producer categories now tested synthetically,no real report/admission/evaluation.

Fresh scoped metadata after02:02:32Central still shows16backup folders/latestDec28T160646Z,23NBA date folders/latestDec28,zero newer capture folders/no cursors. Prior snapshot57LIVE/zero targets carried forward,not rescanned. This is manual continuation,not a verified2AM scheduled slot;latest scheduled checkpoint1AM. Next history_availability producer from verified schemas/synthetic records,then feature_parity if no new targets. Authenticate/normalize/bind/lock actual candidates before finals. Preserve39-task statuses,2,632historical/154retrospective/fourpending/zerountouched separately,frozenR3/R4/V3 andPlanA.


## December29 history availability — ESPN-only adapter, base provenance open

The [history checkpoint](manual-20261228/HISTORY_AVAILABILITY_REVIEW.md) adds a checked ESPN_SCOREBOARD history producer. Eighty-one history-specific synthetic groups and exact thirteen-module saved-source repeat pass on three fictional prior rows/two original captures. Exact history schema/date/uniqueness,selected source pin,raw capture metadata/body hashes,retrieval by scoring start,unique raw finals/parsed observations and known-conflict metadata are checked. Late capture metadata fails before body reads. Future conflicts do not change original proof. No stricter quote-input clock or external time-signature rule added.

Five of six categories now have tested producer paths,but this history adapter requires every row be ESPN-supported. Mixed/non-ESPN base provenance explicitly fails closed;recent subset matches cannot certify full history. Actual full-base availability remains open. One existing CSV header read,zero actual history rows or real reports/admissions/results. No new source refresh here;after02:02:32metadata stilllatestDec28. Manual continuation separate from scheduled1AM;no2AM completed slot claimed. Next feature_parity producer from frozen code/parameters and independent reconstruction,then base provenance adapters when evidence permits. Keep39tasks,cohorts,zero untouched,frozenR3/R4/V3 andPlanA unchanged.


## December29 frozen feature parity — six individual synthetic producer paths

The [feature-parity checkpoint](manual-20261228/FEATURE_PARITY_REVIEW.md) verifies all56 paired features and24saved structural fields(six distinct outputs) on one fictionalDec29 board with21prior synthetic rows. Seventy-eight new groups and exact15-module GitHub-source repeat pass;maximum feature difference0,structural difference8.881784197001252e-16. Oracle uses restricted feature/state/predict AST from exact pinned frozen cores,excluding quote/write/tier code. Four frozen references/three reconstruction-code pins checked;8,909correction entries used only as frozen dependency,not a new cohort evaluation. R3overlay and pre-lock individual team-count proof are required where applicable.

Six of six categories now have individually tested synthetic paths,not a verified combined pipeline or real audits. History remainsESPN-only;feature reconstruction requires>=10current-season games per team;actual base provenance and prospective gates remain open. Next N28-04 substep refinement:outcome-blind six-producer integration with count/normalization evidence before report binding and private lock,then base-source provenance where evidence permits. No new source refresh this iteration(lastafter02:02:32unchanged),actual admissions/results or performance metrics. Latest verified scheduled1AM,2AMunverified;manual separate. All39formal statuses,cohorts,zero untouched andfrozenR3/R4/V3/PlanA unchanged.


## December29 combined checked admission — synthetic integration complete

The [combined flow checkpoint](manual-20261228/VERIFIED_FLOW_REVIEW.md) verifies all6generated reports/proofs against one normalized context before binding/admission locks. Forty-seven new integration groups/exact22-module GitHub-source repeat pass on one fictional target/21synthetic prior rows,withno prebuilt audit bodies or surviving placeholders. Registration exposes already checked source/seal reports to avoid a second reconstruction;its changedAPI alone warranted an existing53-group repeat,not new model credit. Five readonly mock connections reconstruct8artifacts once;synthetic1admitted/1pending/0graded,metrics unavailable.

Preselection preserves earliest-capture ordering and genuine failures,never substitutes later passing data;append preserves original decisions/receipt times. Unsupported base/early-feature/multiple-attempt scope or unavailable snapshot/payload blocks the run with no lock;runtime interruptions propagate. Internal context scaffolding is not returned or used for admission. Code-version manifest/proof/context/lock hashes checked;no actual reports/admissions/evaluations/results.

N28-04 synthetic combined substep complete;actual mixed/base provenance and prospective gates remain open. Next bounded source-reference inspection of unresolved non-ESPN base labels/original artifact lineage,then adapter only with verified evidence. Refresh newer metadata at next scheduled slot;lastafter02:02:32unchanged. Latest verified scheduled1AM,2AMunverified;manual separate. All39statuses,2,632historical/154retrospective/fourpending/zerountouched,frozenR3/R4/V3 andPlanA unchanged.


## December29 manual base lineage — delayed handoff reconciled at3AM

The [manual base checkpoint](manual-20261228/BASE_LINEAGE_REVIEW.md) atfc967a50a614fae51b861d327e320c7cca7a87f0 passed32new controls/source repeat before executor interruption. ImmutableR4historybase39a8f89/.../history.csv accounts for10,295of10,394non-ESPN rows in one10,620-rowDec17input at model-value level:1,386exact eleven-field rows and8,909score-format-only differences.99Oct30–Nov11keys not covered;226ESPNrows not re-audited. This is input lineage,no games evaluated or fit membership certified. Executor recovered02:58:48;known history cache restored to exact original hash. Manual work remains separate from scheduled slots;2AMunverified.

## December29 3AM — extension identities recovered, content/receipts open

The [3AM checkpoint](night-20261228/CHECKPOINT_0300.md) refreshed16backups/23NBAdatefolders stilllatestDec28,zero newer captures/no cursors. DatedR3historycovers0/99extensionkeys. Exact original NBA_V414version1 archive52ed64... and recorded member0c5b835... cover94exactkeys plus5unique documentedClippers aliases:99/99date/season/team identities,zero ambiguity.23new metadata controls and exact two-module saved-source repeat passed. All99have observed/provenance/eventID/receipt references across24distinct receipt hashes;source_sha fields/source labels empty. No scores compared or receipt bodies authenticated,no new actual admissions/evaluations.

Next authenticate24original receipts andcompare99scorepairs under documented aliases before a mixed-history report adapter. Preserve recorded clock limits,originalfit/selection/nested gaps and actual prospective data gate. Technical blocks create no permanent rejection. Latest scheduledcheckpoint3AM,2AMunverified;prior manual results countedonce. All39statuses,2,632historical/154retrospective/fourpending/zerountouched,frozenR3/R4/V3 andPlanA unchanged.


## December 29 manual extension content — 99 score pairs and 24 receipt bodies verified

The [extension-content review](manual-20261228/EXTENSION_CONTENT_REVIEW.md) at 026e9dd1be69be36e62a4399edd20038d0eca8a0 closes the bounded source-content substep after scheduled 3 AM. Twenty-four original ESPN team-schedule bodies (22,270,360 bytes) match their recorded full SHA256 digests. All 99 selected October 30–November 11 game score pairs / 198 score fields match the pinned history and current input: zero differences, 94 exact keys and 5 documented Clippers aliases, 95 other finals / 4 overtime finals. Current source-label groups 52/31/10/6 all have byte-bound archived ESPN support. This adds no model evaluations, admissions or untouched pairs.

New research checker passed 56 synthetic groups and exact three-module GitHub-source repeat, reproducing the actual aggregate/pins exactly. Prototype filename-format rejection was corrected and regression-tested before the saved-source pass. HTTP Date and provider quote creation time are absent in all 24 metadata records. Recorded November 22 observations precede the associated recorded run; the archive pin is recorded December 21 before the prospective window, not independent proof of original November 22 wall time or pre-December 17 availability. Status CONTENT_MATCHED_RECORDED_CLOCKS_ONLY; no full-history PASS or fitting-membership claim.

Next read the existing history producer/report contract and map supported mixed-source verification: dated frozen R4 base reference plus these 99 extension / 24 receipt proofs, with content, recorded availability and independent archival limits explicit. Implement/test adapter only against verified contract/schema; do not silently pass unsupported rows or replay old cohorts. Next scheduled slot refresh newer target metadata, then authenticate/normalize/bind/private-lock candidates before admitted unique finals if any exist. No new source inventory here; last actual refresh remains 3 AM. Manual continuation does not verify 2 AM or create a 4 AM run.

All 39 statuses remain 0 complete / 1 in progress / 7 partial / 31 pending. Preserve 2,632 historical pairs, 154 graded retrospective captures (65+89 unpooled), four pending Dec 28 finals, zero certified untouched. Original fit/selection execution, nested forecasts and historical availability remain open. Frozen R3/R4/V3 and Plan A unchanged.


## December 29 manual mixed-history partition — source routes explicit, no audit promotion

The [mixed-history contract/helper review](manual-20261228/MIXED_HISTORY_REVIEW.md) at d4ef353de7a298c3b18aad9ef86522fd05f03b3c adds a partition-only helper with 46 new synthetic controls and an exact three-module GitHub-source repeat. Three fictional prior rows map once each to frozen-reference content, extension-reference content and ESPN capture-required routes. Pins, canonical identities, score/flag/claim parity, recorded availability, recency and context/cutoff binding are checked. Unknown/overlapping/missing routes fail closed.

The result is PARTITION_MAPPED_NOT_AUTHENTICATED, full_history_report_eligible=False. It creates no history audit, checks=True body, source authentication, actual report, admission or model evaluation. The existing producer/binder/combined-flow contracts are unchanged; mixed sources still block before locks. No actual source rows or receipt bodies were rechecked, and no new metadata inventory or target result was read. Prior 10,295 base matches / 99 extension score pairs / 24 digest-bound receipts remain carried evidence, counted once.

Next compose the checked mixed-history producer with the existing selected-run/snapshot/history pin contract and route-specific checks: dated frozen-base lineage with explicit reference semantics, original extension/archive receipts and ESPN raw/parsed/conflict evidence. Every supplied row must be covered before a history report is emitted. Partition completeness alone is insufficient; preserve recorded-clock and external archival limits without a new trusted-time requirement. Test composition with synthetic raw inputs first; keep UnsupportedHistory until integration is verified.

Latest scheduled 3 AM / night20261228; 2 AM unverified; this is manual continuation. All39 task statuses and 2,632historical /154retrospective(65+89unpooled)/fourpending/zerountouched unchanged. Original fitting/selection and nested execution remain open. Frozen R3/R4/V3 and Plan A preserved.


## December 29 connected composition review — acceptance registered, not executed

The [composition review](manual-20261228/MIXED_COMPOSITION_REVIEW.md) at e912cfd0a0dc67e8e0404125524247dc30244eaf defines the next mixed-history implementation and 28 acceptance cases, all NOT_RUN. It identifies three integration requirements: retain the original whole-history snapshot pin when checking an ESPN subset; bind newly executed helper modules and reference policy to verifier/context; and keep positive routing fixtures separate from full source-eligibility fixtures. The current fictional base/extension availability dates precede their game dates by 45/7 calendar days. Earlier 46 routing passes remain valid because no authentication/report/admission is emitted.

Nine code modules/scripts plus PR-merge CI workflow/logs were reviewed. No Python tests, actual rows, provider bodies, inventories or target outcomes were executed/read. Standard CI's tests-directory discovery is not a substitute for direct research-suite execution. No workflow or implementation code changed.

Executor remains last reported offline; a brief read-only probe returned no result. Next recheck connection, implement the composer and MC-01–MC-28, then run relevant changed-code history/flow regressions and exact GitHub-source repeat. Preserve UnsupportedHistory until execution is verified. No user input needed on recovery; connected contract review remains eligible meanwhile.

Same night20261228, latest scheduled3AM,2AMunverified; manual review is not4AM. All39 formal statuses, 2,632 historical /154 retrospective(65+89unpooled)/fourpending/zerountouched unchanged. Prior 10,295 base matches /99 score pairs /24 bodies remain verified once. Original fit/selection/nested and actual prospective gates stay open. Frozen releases and Plan A unchanged.


## December 29 scheduled 4 AM — shared scoreboard checks retain the whole-history pin

The [4 AM checkpoint](night-20261228/CHECKPOINT_0400.md) at 5f03afb7eee63206699cc29a0c48d3e76bab6bb9 refreshed scoped metadata: 16 backup folders/latest Dec28T160646Z, 23 NBA run-date folders/latest Dec28, and zero newer date-named capture folders. Latest model-backup file metadata is unchanged on December28; no snapshot or target finals read. Prior57LIVE/zero target records remain carried evidence.

The recovered executor verified a bounded mixed-producer prerequisite: common history parsing plus selected-scoreboard source checks remain bound to the original whole-history path/SHA and exact selected-row membership. The public producer still rejects mixed history before database access; the helper emits no history report. Three fictional history rows/two selected ESPN rows/one original capture are checked without substituting a subset artifact.

24 new subset groups and one pinned-baseline public report/proof byte-equality check passed. Relevant changed-code repeats passed81history/47flow; exact22-module GitHub-source repeat plusone immutable baseline reference matched. Four frozen reference hashes unchanged. These are synthetic engineering results,not new actual admissions/model evidence. MC-01/MC-08 are FOUNDATION_VERIFIED_COMPOSITION_PENDING;zero full28-case composition passes claimed.

Next implement approved-reference per-route composition using the new helper, bind source policy and newly executed dependencies to context/verifier versions, add consistent positive fixture clocks and MC-14 impossible-chronology negative, prove full-row coverage andexecute MC-01–MC-28/relevant regressions. Keep UnsupportedHistory until integration verified. No stronger timestamp rule orchanged PlanA cutoff.

Manual connected review/interruptions before4AM remain separate; executor recovery03:57:54 is not retroactive pass credit. Latest scheduled4AM,2AMunverified,night20261228 unchanged. All39formal statuses and2632historical/154retrospective(65+89unpooled)/fourpending/zerountouched unchanged. No actual source cohort audit,grade orhistorical attribution repeated. FrozenR3/R4/V3 andPlanA preserved.


## December 29 manual mixed producer — synthetic composition verified

The [complete producer review](manual-20261228/MIXED_PRODUCER_REVIEW.md) at fcc4487c1ac9a19fa40496752a10dd24d97960cc verifies the approved frozen-reference, archived-extension and scoreboard source routes in one full-history audit. 34 new unit groups and16 mixed-flow groups passed; MC-01–MC-28 now have synthetic evidence, with47 changed-flow regressions andone public byte-parity check. Exact30-module GitHub-source repeat plusone immutable baseline matched. The version manifest binds19code modules andone approved reference-policy digest.

The21-row integration fixture checks1frozen-reference/1extension/19scoreboard rows,creates6reports/proofs inone context through5readonly connections,andkeeps1fictional admission pending/ungraded. Caller policy markers/PASS bodies are forbidden. Full-history/snapshot pins,reference authority,raw source checks,impossible chronology andexact row union are enforced. Missing scope blocks without locks;genuine earliest-source rejections/receipt clocks survive append. No actual history reports,admissions,evaluations orcertification.

The optional approved raw history-reference payload now enables mixed-source research verification;the default/unapproved path stillblocks. Frozen-reference content isnot provider truth ororiginal fitting proof;recorded time isnot independent original archival authentication. No new trusted-time requirement oroperational change.

Latest scheduled slot remains4AM,2AMunverified;manual verification at04:29:44 isnot5AM. No newsource inventory after4AM. Nextscheduledslot refresh targetmetadata;with genuine candidates execute all required raw/source/history/feature andeligibility checks,bind/private-lock before any admitted unique finals. Do not certify untouched orcloseMOD-01 fromsourcePASS alone;originalfit/selection/nested provenance remains open. Ifno targets,advance a bounded original execution-record reference check,not repeated inventories/cohorts.

All39statuses remain0complete/1inprogress/7partial/31pending. Preserve2632historical/154retrospective(65+89unpooled)/fourpendingDec28/zerountouched separately. Source evidence10295base/99extension/24bodies remainscounted once. FrozenR3/R4/V3 andPlanA unchanged.


## December 29 manual original execution references — two freeze targets resolved

The [bounded execution-reference review](manual-20261228/EXECUTION_REFERENCE_REVIEW.md) at 465448a0bb0e47bfa52272088a92bc668a75986b resolves chronology_sha256 and prior_replay_sha256 from the October24 freeze. Four private artifacts match exact SHA-256 pins; AST-only producer inspection binds both references to their original filenames. Chronology is 10,252 unique historical-result rows, 2018-10-16–2026-10-23, with 1,321 declared holdouts. Replay is 48 market rows/eight game labels: 24 rebuilt-frozen V27 and24 research-expanding-fit rows. Neither is an original per-fold fit/selection execution ledger. The replay is not R3/R4 prospective evaluation and is not pooled with any existing cohort.

Five negative controls reject altered/missing source bytes. Exact GitHub-source repeat matches complete safe results. Archived producer code was never executed; no scoring/refitting/accuracy/return calculation or target-final query. Freeze retains original-feature-parity=false and quotes-untimestamped=true. CONFIG's market-selection rule fields are not model-selection execution clocks. Original execution/nested folds/historical availability remain open; zero new untouched pairs.

Named Gambling chats were not inspected: prior-context tool unavailable and live interface signed out. This is an access limit, not proof original records do not exist. The concrete Library reference lookup succeeded; the two resolved references must not be repeated without changed evidence/failure.

Manual04:45Central,night20261228;latest verified scheduled4AM,2AMunverified,no5AMcredit. Source inventory unchanged sinceactual4AM refresh,not rescanned here. Nextscheduledslot refresh targetmetadata;genuine candidates require all source/registration/history/features/eligibility/binding/private locks before admitted unique finals. Ifunchanged,follow one accessible original execution-record reference oradvance independent eligible gate,not inventories/cohorts.

All39statuses remain0complete/1inprogress/7partial/31pending. N28-02originalexecution andactualN28-04prospectivegatesopen;syntheticcompositioncomplete;N28-05due6AM. Preserve2632historical/154retrospective(65+89unpooled)/fourpendingDec28/zerountouched,allfrozenreleases andPlanA. No promotion oroperationalchanges.


## December29 manual synthetic admission-to-evaluation interface

The [new bridge review](manual-20261228/EVALUATION_BRIDGE_REVIEW.md) at 5c9c05104bd4847d922df897e3ac90f6b468d5f9 verifies an actual synthetic raw-source flow output wired directly into the conditional final-score evaluator without rewriting normalized sources,private decisions orreceipts.24newcontrol groups passed;exactGitHub-source repeat matches completeJSON.31retrieved source files/29importedmodules;no priorunchangedsuites/cohorts rerun.

OnefictionalDecember29game uses21fictionalhistoryrows/3routes/6generatedreports/5readonlymocks. Thefictional105–100final followslock;normalizedfrozenfixture predictions give marginMAE1.298864vs2.463925,Brier0.170702vs0.100956. These are arithmeticfixtures,notNBAperformance. Allendpointdeltas retained;incrementaldecision descriptiveonly,fictionalend-window decision insufficientclusters. Rejectedrawsource cannotacceptafinal;changedforecast/report/receipt andprematureaccessreject;duplicatescountonce/conflictsungraded. Fourfrozenreferences unchanged. No production/researchimplementation changed,onlynewtest/evidence.

Manual04:53Central,night20261228;not5AM. Next5AMmetadata refresh,actualauthentication/eligibility/private-lock beforeadmittedfinals. Actualoriginalfit/selection/nested/historicaltime andprospectiveinputgates remainopen. Same39statuses and2632historical/154retrospective(65+89unpooled)/fourpending/zerountouched;noactualmetrics/promotions/operationalchanges. Lastsourceinventory4AMunchanged,2AMunverified. Preservepriornight/manualnotes andall39tasks onPage.


## December 29 scheduled 5 AM — source boundary unchanged

The [5 AM checkpoint](night-20261228/CHECKPOINT_0500.md) at 747bf5dcffd792ed2eea1e9ef45887c5b6b2dd82 records fresh metadata observed at 04:57:40 Central. Same night20261228 and nightly plan. There are still 16 backup folders/latest Dec28T160646Z,23 NBA date folders/latest Dec28,and120 capture folders/117 date-named with zero newer date-named captures and no cursors. Latest model backup remains70,823,064bytes,modified Dec28T16:07:09.451Z. No database or target finals queried; prior57LIVE/zero target records are carried,not rescanned.

Manual04:45reference trace and04:53synthetic24-group bridge are reconciled separately,not new5AMtests or model games. Bridge exactGitHubrepeat verified31retrieved files/29imported modules;one fictional grade and zero actual grades. A later source-read failed to start after executor disconnect;5AM connection probe recovered,with no replayed suite or retroactive pass.

N28-02 original execution and actualN28-04 prospective admission remain open. At6AM refresh scoped metadata and reconcile the entire night against the same plan;2AM remains unverified. Preserve all39 formal statuses,2,632 historical pairs,154 retrospective captures(65+89unpooled),four pending Dec28 finals and zero certified untouched pairs. Page retains both headings,dated manual notes and previous-night summary until close. No release,PlanA or operational change.


## December 29 manual original-fit lookup — gate unchanged

The [bounded lookup review](manual-20261228/FIT_SOURCE_LOOKUP_REVIEW.md) at f541768de98b000d4549bc7ecbbc8938da69b0c7 records two successful ranked batches of20snippets each (2 and4distinct files),zero new qualifying original execution records,andunexamined continuation pages. No source bodies/workbook/package inventories/cohorts orcompleted suites were reread/run. One file-type-filter request failed at argument binding and supplied no results; retry without it succeeded.

The initial UTC creation cutoff excluded a known workbook uploadedOct8 03:19UTC,which isOct7 22:19Central. Unfiltered retry corrected scope. Library upload metadata isnotoriginal fit/selection timing;nonexhaustive search isnotabsence proof. Known workbook/secondary catalog/later betsheet/unrelated code didnotadvanceoriginal executed membership/selection,nested folds orhistoricaltiming. NamedGambling chats remain unaccessed.

Manual05:05Central,not6AM. Latestverifiedscheduled5AM;sourceinventory lastobserved04:57:40unchanged;2AMunverified. At6AMrefresh scoped sources and reconcile same night,allmanualwork countedonce. Preserve all39statuses,2632historical/154retrospective(65+89unpooled)/fourpending/zerountouched andallfrozenreleases/PlanA. No newactualmetrics,tests,promotion oroperationalchange.


## December29 manual fitting candidates — distinct research configuration

The [05:12 candidate qualification](manual-20261228/DRIVE_FIT_LOOKUP_REVIEW.md) at 7f48f0dfb00a23009ed3794d3af6e809223870aa follows two empty connected Drive metadata queries with one new20-snippet Library continuation page (five files). Two concrete code sources,ablation.py v3 and reduced.py v1,were privately pinned and AST-audited without import/execution. Both specify logisticC0.1/ridgealpha100 versus frozenV27 C10/margin-alpha10/total-alpha1000. They read corrected_prior_day_features.csv and run feature variants;they do not establish original authoritative executed fit/selection records.

ExactGitHub-source static-auditor repeat matches complete safe results. This is two source-file qualifications,not a new model cohort or synthetic test suite. No datasets/forecasts/generated ledgers/outcomes read;no fits,old inventories/cohort/audit/grade reruns. Raw private source code stays outside publicGit. Remaining Librarycursor is unexamined;no exhaustive absence claim.

Originalexecution/nested/historicalavailability/prospective gates stayopen. Latestverifiedscheduled5AM;manual05:12not6AM. At6AMrefresh sources and reconcile same night,allmanualwork once,2AMunverified. All39statuses and2632historical/154retrospective(65+89unpooled)/fourpending/zerountouched unchanged. Preserve frozenreleases andPlanA;no operational,promotion,tier orsizingchange.


## December29 manual recovered-fold label — placeholder source verified

The [05:20 source trace](manual-20261228/FIT_CONTINUATION_REVIEW.md) at 11d62ebceb7716d7f97f8d82b0abd1f6af47f845 inspected60new Library snippets across40distinct files throughthree continuation pages;remainingcursorunexamined. Two exact private sources were pinned:Oct24 independent-execution manifest and recovery-audit producer. StaticJSON/AST trace confirmsOriginal_Fold_ID header atline12,column3 isfilled byliteralNOT_IN_MASTER atline15. Originalledger-unrecovered flags areliteraldeclarations inunexecutedsource,notnewabsencefindings. Manifest saysRESEARCH_NOT_CERTIFIED anddeclares6folds/7597games/1321holdouts;no originalexecutedmembership supplied.

ExactGitHub-source tracer repeat matched. Recovery script,itsfilesysteminventory andgeneratedpopulation/ledgers were notexecuted/read. No data rows,modeltests/cohorts,actualfinals ormetrics added. Closeonlythislabelambiguity;originalfit/selection/nested/historicalavailability/prospectivegatesstayopen. No indiscriminateirrelevantpagination orrepeatofthistraceasnewevidence.

Manual05:20not6AM;latestverifiedscheduled5AM,2AMunverified. At6AMrefresh scoped sources andreconcile unchangednightplan/allmanualworkonce. All39statuses,2632historical/154retrospective(65+89unpooled)/fourpending/zerountouched,frozenreleases andPlanA unchanged.


## December29 manual four-game supplement —158 unique retrospective captures,unpooled

The [December28 supplemental review](manual-20261228/PENDING_DEC28_REVIEW.md) at d57bfba864efd80c60b3c8acfa39ef51ac11316d evaluates onlyfour previously selected pendingDecember28games using a newlyretrievedNBAresults-tool finalfeed. Outcome-blindselection/forecastpins were savedbefore newfinalqueries,and allfourdate/team/tipidentities matched. DirectESPNbodies wereunavailable;explicitNBA_RESULTS_TOOL_FEED_SUPPLEMENTsourceclass isseparatefromsnapshotofficial_game_results. Originalsnapshot89grades/fourmissingfinals remainhistoricalfacts.

Newfour-game results:R3/R4marginMAE6.316422/7.332196,delta−1.015774;Brier0.135244/0.167641,delta−0.032397;logloss0.441989/0.516976,delta−0.074987;totalMAE16.527105both;ECE34.23/16.22pp. N4/onedate/oneweek,no reliableclusterinterval/calibrationwinner/promotion. No65/89cohort,papergrade,93-pair sourceaudit orhistoricalattributionrerun. ExactGitHub-source builder/analysisrepeat matched;private normalizedselection reconstructsfromoriginalpinnedCSVbytes. No private/raw/account rows inpublicGit.

Populationnow65+89+4=158unique retrospectivecapturegames,threeunpooledsource cohorts;2,632historicalpairsseparate;zero certifieduntouched. Thefourare resolvedforfeed-supplementalresearch;originalsnapshotstilllacks theirfinals. Futureprimarysourceconfirmation reconcileswithoutnewgamecredit. No actualcash/ROI/Kellyanalysis.

Originalfit/selection/nested/historicaltiming andactualDec29–Jan25prospectivegates remainopen;all39formalstatuses unchanged. Latestverifiedscheduled5AM,manualsupplementnot6AM,2AMunverified. At6AMrefreshscopedmetadataandreconcileallmanualresults once,samePage/bothheadings/lastnight/all39tasks. FrozenR3/R4/V3andPlanA unchanged;no refit,promotion,registry/runtime/capture/tier/sizingchange.


## December 29 6 AM close — night20261228

[Whole-night close](https://github.com/jbergmann56/sports-betting/blob/1f11f18b12adb00a0d2583f70d52afbdc71177f3/docs/research/nba/night-20261228/CLOSE_0600.md) verifies **8 of 9 research checkpoints**, retaining the unverified2AM slot. The actual6AM runtime began12:01:03UTC; its saved research evidence is distinct from eventual runtime delivery. Fresh metadata06:03:47Central is unchanged:16backups/latestDec28T160646Z;23NBAdatefolders/latestDec28;120capturefolders/117date-named/latest20261228T130344Z_d2f4a2;zero newer/no cursors. Latest model backup70,823,064bytes,modifiedDec28T16:07:09.451Z,hash unchanged. No payload,oldcohort or target-final query in closing slot.

Opening65retrospective capture games increased **+93=89Dec15–27 snapshotgrades+4Dec28 feed-supplement** to158unique games,threeunpooledcohorts. Historical2,632pairs separate;certified untouched0. Four supplemental grades must not be counted again when later primary finals arrive. Original snapshot's four missing finals remain an image-specific fact, not four pending research grades. N4 R3/R4marginMAE6.316422/7.332196 (delta−1.015774),Brier0.135244/0.167641,logloss0.441989/0.516976;totalMAE16.527105both;ECE34.23/16.22pp. One date/week,no meaningful interval,winner orpromotion. Source classNBA_RESULTS_TOOL_FEED_SUPPLEMENT;originalESPN final bodies unavailable.

Manual cross-language validation matched19scalar endpoints and20calibration rows to existingPython metrics,maximumdifference8.881784197001252e-16,withno additionalgame credit. [Decision reconciliation](manual-20261228/DECISION_RECONCILIATION_REVIEW.md) and [current MOD-01 decision](manual-20261229/MOD01_DECISION.md) retain original historicaltable/citations and exact open gates. Original fit/selection execution,nestedfold forecasts,historical feature/quote availability and genuine prospective sample remainopen. Synthetic flow/source checks are engineering,notmodel validation.

N28-01discovery andN28-03syntheticcontract complete;N28-02originalexecution open;N28-04partial;N28-05nightlyclose complete. All39formalstatuses **0complete/1inprogress/7partial/31pending** unchanged. NextopeningDec29 22:00Central createsnight20261229plan fromthisclose:refreshscoped target sources,authenticate/normalize/bind/private-lock before admitted unique finals;otherwise advance one concrete originalexecution reference orindependenteligible gate. SamePagekeepsbothheadings,lastcompletednight20261228,datedmanualnotes andall39tasks. Goal/nightlyjobactive. FrozenR3/R4/V3,PlanA andoperations unchanged.


## December 29 post-close manual follow-up — MOD-06 design only

[Verified manual review](https://github.com/jbergmann56/sports-betting/blob/45b99d30342450f0054baa7f3e9ff9ff1fb052ba/docs/research/nba/manual-20261229/POST_CLOSE_GATE_REVIEW.md) follows the completed night20261228 close and adds no scheduled-slot credit. A new scoped request for the user-named Gambling chats NBA Model / NBA Data Clean again returned “Personal context is unavailable for this conversation.” Neither chat was inspected; no absence claim or newly recovered original execution record.

Independent MOD-06 work delivered a development-only [design protocol](manual-20261229/MOD06_DESIGN_PROTOCOL.md) and research validator, with **33 synthetic control groups** and exact GitHub-source repeat. It rejects contaminated selection designs but always reports structurally valid/not authenticated and actual search eligibility False. It does not authenticate source references, recover original OOF forecasts, select a threshold, read outcomes or change EV > 0. Empirical MOD-06 remains **Pending**. No previously completed suite or cohort was rerun.

Actual populations remain 158 unique retrospective captures (65 + 89 + 4, unpooled), 2,632 historical pairs separately and zero certified untouched pairs. No new accuracy, calibration, return/ROI/Kelly or cash metrics. Full tracker unchanged: 0 complete / 1 in progress / 7 partial / 31 pending. Original execution/selection/nested provenance, historical availability and actual prospective admission remain open. Latest source inventory remains the actual 6 AM check, not a fresh manual scan.

Next: changed target-source metadata and authenticated admissions before outcomes; for MOD-06, verified original OOF/quote schemas and bytes before an adapter or optimizer. Do not repeat the unavailable chat query without changed access/new references or retest unchanged design fixtures. Same Page retains current manual status, last completed night20261228, 2 AM gap, dated notes and all 39 tasks. Goal/job active; frozen R3/R4/V3 and Plan A unchanged.


## December 29 post-close supplemental paper endpoint — one dependent contract

[Verified review](https://github.com/jbergmann56/sports-betting/blob/daccfa14b64cb519a7b934e0291975a3cc3f07b1/docs/research/nba/manual-20261229/DEC28_PAPER_REVIEW.md) adds a previously uncomputed retrospective fixed-EV>0 paper-return endpoint for the existing four December28 supplemental games. The endpoint plan was recorded after outcomes were known. No new finals, game credit, structural model scoring, old65/89paper-grade rerun or threshold optimization.

All49archived model-market rows matched24offered pregame physical quote contracts and original pins. Three positive-EV portfolio entries represent **one identical underlying spread contract in one game**, not three independent wins. Separate hypothetical$100-risk views: R3BROAD_V3expectednet$0.18, R4BROAD_V3$3.88, R4originalSpreadB$6.14; each realizedpaper net$95.24/ROI95.24%. Never sum these overlapping portfolios. Broadmoneyline/totals had no qualifiers; absence is not0ROI. One date/week/selectedcontract supports no meaningful interval, profitability winner or promotion. Actualcash unavailable.

The source decision was saved before metrics at 0ee92339497b46ea9f00a258704412e8ae7e9d17; code 49f20df04cb85a50f3ac2abe7fd50af02dd1c290; results 54bfc94b22e053f01614ad1ada6a5ba0406b8024. Twenty-two new source rejection controls, three bound-input rejections, eight settlement regressions and three rational-arithmetic checks passed; exact final saved-source repeat matched. Test/repeat counts are not additional games. Fullmarket ScoredUTC reuses the start marker, not an independent completion clock; pre-tip registered bytes and prior source checks support only retrospective use. Provider and ESPN IDs are separate namespaces.

All39formalstatuses unchanged:0complete/1inprogress/7partial/31pending. MOD-02–05 remainpartial;MOD-06/09pending;MOD-01inprogress. Real populations158=65+89+4unpooled,2,632historicalseparate,0untouched. Originalfit/selection/nested/historicalavailability andgenuineprospectiveadmissionremainopen. Do not mine this tiny cohort further or rerun completed endpoints without changedinputs/newfailure. Next originalexecution/changedtargetsources andpre-outcomeadmissionlocks. Lastcompletednight20261228 stays8/9with2AMunverified;manualworkcreatesnoslot. SamePage/all39tasks/datednotes/handoffupdated;goal/jobactive. FrozenR3/R4/V3/PlanA unchanged.


## December 29 source-repeat byte correction and executor interruption

[Correction and recovery task](https://github.com/jbergmann56/sports-betting/blob/13168c651905536baddad6f3c0e4c22a36a9c9e5/docs/research/nba/manual-20261229/SOURCE_BYTE_TRANSPORT_CORRECTION.md) supersedes byte-exact repeat wording for the two new post-close scripts only. Their executed repeat caches contained one extra final LF. The recorded hashes belonged to those caches, not exact GitHub bytes. All other bytes and completed numerical/test results match; no byte-exact GitHub-file execution is claimed.

Actual GitHub hashes: paper endpoint fa351bac162f40dec5992a0e408e9887630ea61e617eaebe38c48c09edb75b62; MOD-06 design 0fbaaf82efcf0884d5dcaf8ceccdb5922819b6196e798b070aff198498ce95bb. Results/reviews now distinguish these from executed-cache hashes. The executor reported offline after the completed analysis/Page checks. A brief pwd probe returned no result; no new local analysis or repeat pass.

On recovery first inspect existing effects, restore exact fetched bytes and verify these hashes, then repeat only the newly affected 33 design controls and paper qualification/22source controls/8settlement regressions/results. This identified byte mismatch justifies a repeat; it creates no new test/game credit. Old65/89cohorts/93sourceaudits/structuralmetrics remain untouched. Numerical results,158capturegames/2632historical/0untouched andall39formalstatuses unchanged. Keepgoal/jobactive andsamePageclosednight/manualnotes;do not infer an unobserved recovery or pass.


## December 29 manual recovery attempt — no analysis executed

[Recovery checkpoint](https://github.com/jbergmann56/sports-betting/blob/b2044fe7e65d757eddc3c646e0edfaa8b37f0c82/docs/research/nba/manual-20261229/RECOVERY_CHECKPOINT_G01.md) records one read-only connection probe with no returned result; waiting cell752 was terminated. No cache repair, analysis or test started or passed. The two new scripts' byte-exact post-publication repeats remain unverified; completed prior cache results remain intact. Guarded exact-byte copy/hash/repeat instructions are saved for recovery. Do not treat documentation as model progress.

Connected MOD-01/PLAN_B/job reads found no independent eligible empirical step supported by the existing evidence. No fresh source inventory, private data or outcomes were read. Current158captures(65+89+4unpooled),2632historicalpairs separate,0untouched andall39formalstatuses unchanged. This is the first consecutive blocked goal turn after the successful supplemental paper work. Goal/job active;nextscheduledopeningDec29 22:00Central. SamePage retains closednight20261228's8/9ledger/2AMgap and datedmanualnotes. External executor recovery or new original evidence is needed;no newapproval requested.


## Manual recovery G02 — still no execution

[G02checkpoint](https://github.com/jbergmann56/sports-betting/blob/528b9d61ac4af7abbc87821a94b1950e3eb81b61/docs/research/nba/manual-20261229/RECOVERY_CHECKPOINT_G02.md) records a second consecutive goalturn without meaningful analysis progress. One read-only connection probe returned no result;cell758terminated. No repair/control/dataanalysis/repeat/newsourceinventory/outcomequery. Byte-exact repeat remainsunverified;prior verifiednumericresults remainunchanged. All39statuses and158unpooledcaptures/2632historical/0untouched unchanged. Goal/jobremainactive;nextREC-01guarded recoveryorneworiginalevidence. Preserveclosednight8/9with2AMgap/manual-scheduleddistinction;do notreplayfixtures/cohorts asprogress.


## Manual recovery G03 — external blocker, no new analysis

[Blocked handoff](https://github.com/jbergmann56/sports-betting/blob/1c12ad86bd0901bc55974eda342e9a03bbb47e82/docs/research/nba/manual-20261229/RECOVERY_CHECKPOINT_G03_BLOCKED.md) records the third consecutive goalturn without meaningful analysis progress:briefconnectionprobe764returnednoresult,waitingcellterminated. No repair,dataread,controls,repeat,newinventory oroutcomes. Currentautomaticworkrequires externalexecutor recovery orneweligibleevidence;do notcontinueblindprobes/replayedfixtures. No stop_goalcontrolisavailable,so programmaticgoalstopcouldnotbeissuedorconfirmed. This limitation is explicit;do notclaim a successfulpause. The separatelyauthorized nightlyjob staysenabled/unchanged,nextDec29 22:00Central.

Prior research remainsverifiedwithinitsrecordedscope;byte-exactpost-publicationrepeatsunverified. All39statuses,N158unpooled/2632historicalseparate/0untouched unchanged. Originalexecution/selection/nested/historicalavailability/prospectivegatesopen. Onrecovery useguardedexact-bytecopy/hash/repeatrecipebeforeclaimingpass; nooldcohort/audit/structuralmetricreplay. SamePage preservesbothheadings,closednight8/9with2AMgap,manualnotes/all39tasks. Frozenreleases/PlanAunchanged.


## December 29 exact-byte recovery — technical repeat gate verified

[Verified recovery](https://github.com/jbergmann56/sports-betting/blob/1b5425df67469fb6600b05f3ddb0ebd2d83cbb7b/docs/research/nba/manual-20261229/EXACT_BYTE_RECOVERY_REVIEW.md) follows an actual environment refresh after G03 was saved. Original working sources and old caches/results were inspected first. New caches copied exact hash-verified GitHub bytes directly; all four commands completed and full parsed outputs matched prior authorities:33designcontrols,paper49-rowqualification,22sourcecontrols/8settlementregressions,andpaperresults. Private normalizedSHA unchanged. **Byte-exact post-publication repeat now verified;REC-01 complete.** No new games/finals/control-group credit or model result. PriorG01–03/no-resultprobes and newline-cache hashes remain historical;notretroactivepasses.

Currentexecutorblocker cleared after externalrecovery;overallgoalactive,consecutiveno-progresscounterreset. No programmaticstopwasissuedorclaimed;nightlyjobunchanged. Originalfit/selection/nested/historicalavailability andactual prospectiveadmission remainopen. All39statuses0complete/1inprogress/7partial/31pending unchanged;MOD-06 empiricaltaskstillPending. Counts158unpooledcaptures/2632historicalpairsseparate/0untouched. Night20261228stays8/9with2AMunverified. Nextoriginalexecutionevidence/genuinelychangedtargetsources;no oldcohort/now-completedrepeatwithoutnewfailure. SamePagebothheadings/lastnight/manualnotes/all39tasksreadback;frozenR3/R4/V3/PlanAunchanged.


## December29 manual target-source refresh G04 — no eligible new input

[Freshsourcecheckpoint](https://github.com/jbergmann56/sports-betting/blob/258d99383245b8d0902ee0150ee32bb817db6cb3/docs/research/nba/manual-20261229/TARGET_SOURCE_REVIEW_G04.md) observedmetadata07:06:32Central/model-filemetadata07:07:44. Sixteenmodelbackupfolders,23NBAdatefolders/latestDec28,120capturefolders/117date-named/latest20261228T130344Z_d2f4a2,zero newer/no cursors. Backuproot18entries includes2excludednon-modelstagedfiles;not18modelbackups. Excludedfilesnotopened/namedinGit. Latestmodelbackup70823064bytes/Dec28T16:07:09.451Z/SHAe116ca07db0cf654c9f01aae53395a608403fdf9d76e374d831eca061badc66f unchanged. Prior57LIVE/zero targetcontentrecords carried,notrescanned.

No newcandidatepayload,admissiondecision/lock,finalquery,modelmetric oroldcohort/suite/recoveryrepeat. Actualcounts158unpooledcaptures/2632historicalseparate/0untouched/all39statusesunchanged. Currentinputblocker isneweligiblemodeldata/originalexecutionproof;executor/repeatgatealreadyrecovered. Thisisfirstinput-limitedturnsince recovery;goal/jobactive,no modelprogresscreditedtosourcerefresh. Nextchangedtargetsource/concreteneworiginalexecutionreference,beforeuniqueadmittedfinals. SamePagefreshhorizon/closednight8of9with2AMgap/manualnotes/all39tasks preserved. No refit/promotion/operationalchange.


## December29 original-chat browser fallback G05 — sign-in required

[Accesscheckpoint](https://github.com/jbergmann56/sports-betting/blob/6ffcb84c33bf92e5a63f8dd9a0aa3813d61ffcd6/docs/research/nba/manual-20261229/ORIGINAL_CHAT_BROWSER_REVIEW_G05.md) records liveChatGPT signed-out state andLog in/sign updialog after restoredbrowsercapability. The user-namedGambling/NBA Model/NBA Data Clean chats were notvisibleorinspected;zero newexecutionrecords,notabsenceproof. No credentials entered/sign-in submitted/accountcreated/messagesent/privatecontentexported. User authenticationtoexistingprojectaccount isneeded;preparedbrowserhandoff followsPage/report sync. Do notrepeatblindlogin/contextquerieswhilepending.

No newsourceinventory/cohort/metrics/tests/games/finals. Counts158unpooledcaptures/2632historical/0untouched/all39statusesunchanged. Executorandbyte-exactrecovery remainverified;currentaccessblockerisauthentication,notexecution. LastsourcehorizonG04at07:06–07:07Centralunchanged. Afterusersign-in,inspectonlynamedchat relevantsections andverifyoneconcreteoriginalartifactreference;chatrecollectionalonecannotcertifytraining/untouchedstatus. Nightlyjobunchanged,next22:00Central;samePagebothheadings/closednight8of9with2AMgap/manualnotes/all39tasks preserved. No refit/promotion/operationalchange.


## Original-chat auth follow-up G06 — same pending handoff

[Liveaccessfollow-up](https://github.com/jbergmann56/sports-betting/blob/ca324933f7db3431ea17ba8885a02a47c21baeca/docs/research/nba/manual-20261229/ORIGINAL_CHAT_AUTH_FOLLOWUP_G06.md) confirms the sameChatGPTlogin dialog. No newlogin/takeoverrequest,credentialentry,chatcontent/data/modeltest/newinventory/outcomequery. Existinghandoffpreserved;userauthenticationtoexistingGamblingaccountneeded. Zero namedchats/neworiginalrecords;notabsenceproof. Executor/exactrepeatstayrecovered. All39statuses/158unpooledcaptures/2632historical/0untouched unchanged. Secondauth-limitedcontinuation,notmodelprogress. Next boundednamedchatread/sourceverificationaftersign-in;do notretryblindlywhilepending. SamePagebothheadings/closednight8of9with2AMgap/datedmanualnotes/all39tasks andnightlyjobpreserved.


### Subsequent G06 transport state

[Latest G06 record](https://github.com/jbergmann56/sports-betting/blob/0cd14b6751cb7e41e63e33dabbf500aa6a7b7c27/docs/research/nba/manual-20261229/ORIGINAL_CHAT_AUTH_FOLLOWUP_G06.md) notes the environment subsequently went **offline** and browser-control tools became unavailable after the read-only pending-login observation. No additional login/browser/local command or model work. Current original-chat inspection requires connectivity and user authentication; completed exact-byte recovery remains verified and is not reopened. Page/handoff reflect this distinction;all39statuses/modelcounts/closednight unchanged.


## Original evidence access G07 — blocked pending access

[Blockedhandoff](https://github.com/jbergmann56/sports-betting/blob/d554d1b8bff7071b2be9043123e10a086e103666/docs/research/nba/manual-20261229/ORIGINAL_CHAT_ACCESS_BLOCKED_G07.md) records the third consecutive source-access-limitedcontinuation. LastliveG06state waslogin dialog;browsercontrolnowunavailable/environmentlastoffline,so no newstate wasobserved. No login/takeover/contextretry,sourceinventory,data,modeltest oroutcomequery. Originalchatsuninspected,notabsent. Restoreconnectivity/reuseexistinghandoff andcompleteusersign-inifstillneeded,thenboundedsourceverification.

No stop_goalcontrolisexposed;blocked-stopcouldnotbeissuedorconfirmed. Currentworkblocked/requestedstoprecordedwithoutclaimingprogrammaticpause. Separatelyauthorizednightlyjobremainsenabled/unchanged,nextDec29 22:00Central. All39statuses/158unpooledcaptures/2632historical/0untouched/lastnight8of9with2AMgapunchanged;completedexact-byte recovery remainsverified. No modelprogress/refit/promotion/operationalchange. SamePagebothheadings/lastnight/manualnotes/all39taskspreserved.


## Independent frozen-fit fingerprint search G08 — no new original proof

[Bounded discovery](https://github.com/jbergmann56/sports-betting/blob/4d0987ef66ad85932410e995e7e88fee8346b6d5/docs/research/nba/manual-20261229/FIT_FINGERPRINT_REVIEW_G08.md) made one Library-only parameter query under a pre-analysisplan:20snippets/10files,4NBA/modelnames,6otherfilesexcluded,no pagination/newbodyreads. StrongC10/alpha10/1000lead is the already reviewed independent V27.1 research engine;priorverifiedreproductionreport identified it,so itwasnotreread/refit. ablation/reduced alreadyqualified;otherresearch-onlylead notoriginal-proof. Matchingparameters didnotrecoveroriginalexecution. Noabsenceclaim;cursorunexamined.

No newmodels/cohorts/tests/metrics/outcomes/games. All39statuses/158unpooledcaptures/2632historical/0untouched unchanged. PlanstaysBlocked;no no-progresscounterreset. Browser/sourceaccessblocker remains;goal-stopcontrolnotexposed/systempauseunconfirmed. Nightlyjobenabled/unchanged;latestactualmodelsourcehorizonG04unchanged. Nextoriginalsourceaccess/concretenewexecutionreference,genuinelychangedtargetsourcesunderpre-outcomeadmissionrules;do notrepeatparameterquery/unchangedpagination. SamePagebothheadings/lastnight8of9with2AMgap/manualnotes/all39tasks preserved. Frozenreleases/PlanAunchanged.


## Source-origin lookup G09 — retriever unavailable

[Exact-referenceaccesscheck](https://github.com/jbergmann56/sports-betting/blob/ffd61b8e22561d96c0858e3401936071ead2f003/docs/research/nba/manual-20261229/SOURCE_ORIGIN_REVIEW_G09.md) used one concrete private originreference returnedinG08metadata foralreadyknownindependentwfsource. One PersonalContextrequest againreturned "Personal context is unavailable for this conversation",INVALID_ARGUMENT. No conversation/neworiginalrecord,otherthreadqueries,model/data/tests/outcomes/sourceinventory. PrivateoriginID/quotesnotpublished. Stopthisrouteuntilaccesschanges;do notcyclethroughotherIDs.

All39statuses/158unpooledcaptures/2632historical/0untouched unchanged;PlanstaysBlocked,no blockedcountreset. Originalsource/browseraccessrequired;goalstopcontrolnotexposed/systempauseunconfirmed,nightlyjobenabled. Existingexact-byte recoveryverified/lastmodelsourcehorizonG04unchanged. No absenceclaim,refit,promotion oroperationalchange. SamePagebothheadings/lastnight8of9with2AMgap/manualnotes/all39tasks preserved.


## G10 — Later freeze-source lead qualified

[Full static source review](https://github.com/jbergmann56/sports-betting/blob/cdb6c746fbbc76b742548612d49c812b2152680c/docs/research/nba/manual-20261229/FREEZE_SOURCE_REVIEW_G10.md), 12/29/2026, 08:06:19 Central, manual, closes only the remaining freeze.py lookup lead. Exact Library version 1 supplied all27 lines/3046reportedbytes: explicit RESEARCH_ONLY/production_authorized=False; spread_reduced(18features) and totals_form10(5), both Ridge alpha100, versus original frozen margin10/total1000. Inputs point to corrected features/V3 calibration/independent research predictions, not an original execution ledger. Runtime count/date/parity expressions were not executed and are not verified results. No referenced bodies/outcomes/modeltests/source inventory; no canonical raw-byte hash claim. Zero new original execution records/games. Access and original gates remain blocked/open, no blocked-count reset. Do not repeat this qualified lead without changed inputs/failure. All39 statuses,158unpooled/2632separatehistorical/0untouched,closednight8of9with2AMgap unchanged. Next actual access recovery or genuinely changed eligible target inputs under full private-lock-before-finals rules; no refit/promotion/PlanA change.


## G11 — Fresh target-source metadata horizon

[Manual metadata review](https://github.com/jbergmann56/sports-betting/blob/f57a76c174beac1c6e399e6e9010bc854fba1012/docs/research/nba/manual-20261229/TARGET_METADATA_REVIEW_G11.md) at 12/29/2026, 09:05:36 Central supersedes G04 source-check time only. Three complete200-entry direct-rootlistings/no cursors plus one known-model-filemetadatarequest:16backupfolders/latestDec28T160646Z,23NBAdatefolders/latestDec28,120capturefolders/117date-named/latest20261228T130344Z_d2f4a2,no newerdate-namedsources. Model70823064bytes/Dec28T16:07:09.451Z/providerSHAe116ca07db0cf654c9f01aae53395a608403fdf9d76e374d831eca061badc66f unchanged;no newdownload/rehash. Two excludednonmodelfiles unopened/notnamed;no sourcebody/final/modeltest/cohort. Prior57LIVE/0targetbodyrecords carried,notrescanned. No globalabsence/operationalfailureclaim. No actualnewadmission;originalexecution/access/prospective gatesopen,counts158unpooled/2632separate/0untouched/all39statusesunchanged. Manual,not9AMscheduledslot;night8of9/2AMgapunchanged. Next scheduledslotnewermetadata;actualcandidatesrequirefullauthentication/normalize/bind/private-lockbeforeuniquefinals. No blocked-countreset,refit,promotionorPlanAchange.


## G12 — Browser controls restored; sign-in required

[Recovery checkpoint](https://github.com/jbergmann56/sports-betting/blob/dd8f9ff2ef3e3c51cd5063e966910637e2e7aa6c/docs/research/nba/manual-20261229/BROWSER_RECOVERY_REVIEW_G12.md) is manual, not a scheduled slot. Explicit environment change restored browser controls. Old handoff tab gone; existing ChatGPT tab shows signed out; one Log in action opened empty-email/provider-choice dialog. No verified intended account identifier, credentials requested/entered/submitted, chats read/sent or original execution records recovered. Current-tab user authentication is required; prepared state is saved and final handoff delivery is reported in chat, not presumed. Personal Context limitation is separate.

Initial repository-tool runtime reset was reconciled: branch b3f4861f035b87fe85125fa13f5dde15beb1ab6a and plan404 verified before one checked write. No duplicate mutation or model retry. Labeled independent metadata amendment preceded fresh 12/29/2026, 11:11:25 Central read:16backups/23NBA dates/120captures(117date-named),latestDec28/no newer/no cursors;known70823064byte model/modification/providerSHA unchanged. No body/download/rehash/final/modeltest. This supersedes G11 metadata time only;57LIVE/zero target-body records remain carried. No global absence/capture-failure inference.

All39statuses/158unpooled/2632historical/0untouched unchanged;originalexecution/access/prospective gates open,Pageblocked,no blockedcountreset or scheduledslotcredit. Night8of9/2AMgap and completed work preserved. Next intended-account sign-in,verify account/project,bounded named-chat/original-artifact read;or new eligible inputs under full authentication/normalize/bind/private-lock-before-unique-finals. Goal-stop control unavailable/no programmaticpause;nightlyenabled/unchanged. No refit/promotion/PlanA change;no credentials/raw conversations/account data inGit.


## G12 transport follow-up — reconnecting

[Transport note](https://github.com/jbergmann56/sports-betting/blob/6c40a2b0dfccdf3299a27bef3925c3a1d3e9dbcf/docs/research/nba/manual-20261229/BROWSER_RECONNECT_NOTE_G12.md), 12/29/2026, 11:30:08 Central: new environment context explicitly reports reconnecting. No local/browser/auth/source command attempted in response; no connection/sign-in/analysis result claimed. Last live browser state was empty-email login form; preserve already requested current-tab authentication handoff and read actual live state after reconnecting before continuing. No duplicate takeover or assumption that sign-in survived. Latest source metadata horizon remains G12 at11:11:25Central,notrefreshed;all39statuses/158unpooled/2632historical/0untouched unchanged. Saved exact-byte recovery/results remainverified;manual interruption creates no scheduledslot/modelcredit. Lastnight8of9/2AMgap,Pageheadings/manualnotes/all39tasks preserved. Nightlyenabled/unchanged,nextDec29 22:00Central;goal-stopcontrolunavailable/no programmaticpause confirmed. Originalsource access/newinputs remainnext;no refit/promotion/PlanAchange.


**G12 latest connection status — 12/29/2026, 11:31:02 Central:** environment now explicitly offline and browser namespace withdrawn; [updated transport note](https://github.com/jbergmann56/sports-betting/blob/a70321071118be44504f7b8a2b99e98923fdb4ee/docs/research/nba/manual-20261229/BROWSER_RECONNECT_NOTE_G12.md). No local/browser retry or result claimed. Earlier reconnecting event stays historical. Preserve pending authentication handoff; after explicit recovery inspect actual session/tab before continuing, no duplicate takeover. G12 source horizon11:11:25Central/counts/all39statuses unchanged;no model or scheduled-slot credit. Nightlyjob remainsenabled/unchanged;no programmaticgoalpause confirmed.


## G13 — Afternoon source metadata horizon

[Manual checkpoint](https://github.com/jbergmann56/sports-betting/blob/7ed3bf1f9fa2a4e810ce932d0a2311f9c11d9ef3/docs/research/nba/manual-20261229/TARGET_METADATA_REVIEW_G13.md) at 12/29/2026, 13:35:49 Central: three complete200-child root listings/no cursors plus known-model metadata unchanged fromG12. 16backupfolders/latestDec28T160646Z,23NBAdatefolders/latestDec28,120captures/117date-named/latest20261228T130344Z_d2f4a2;zero newer date-named sources. Model70823064bytes/modifiedDec28T16:07:09.451Z/providerSHAe116ca07db0cf654c9f01aae53395a608403fdf9d76e374d831eca061badc66f unchanged;no body/download/rehash/final/modeltest/cohort. This supersedes G12 metadata time ONLY;57LIVE/zero target-body coverage carriedNOTrescanned. No global absence/capture-failure claim. No actual admissions/model metrics/games/task completion/blocked-count reset. All39statuses/158unpooled/2632historical/0untouched unchanged;night8of9/2AMgap and pending auth handoff preserved. Environment last explicitly offline/browser withdrawn;no new probe. Next scheduledslot newermetadata/full evidence/private lock before finals;or original account-source access after explicit recovery. Nightlyenabled/unchanged;goal-stopcontrolstillabsent/no programmaticpause. No refit/promotion/PlanAchange.


## G14 — Late-afternoon source horizon and next scheduled action

[Manual checkpoint](https://github.com/jbergmann56/sports-betting/blob/0fef600e3dd1491a50626e65120a11e7ce886db9/docs/research/nba/manual-20261229/TARGET_METADATA_REVIEW_G14.md) at 12/29/2026, 16:21:41 Central: three complete200-child root listings/no cursors plus known-modelmetadata unchanged fromG13. 16backupfolders/latestDec28T160646Z;23NBA dates/latestDec28;120captures/117date-named/latest20261228T130344Z_d2f4a2;zero newer. Model70823064bytes/modification/providerSHA unchanged;no download/rehash/bodies/finals/modeltests/cohort. G14 supersedes metadata time ONLY;57LIVE/zero target-body coverage carriedNOTrescanned. No global absence/capture-failure inference;all39statuses/158unpooled/2632historical/0untouched unchanged, no formal completion/blocked-count reset or scheduled-slot credit.

Manual-work clarification: after repeated unchanged scoped observations, next metadata refresh is the scheduled opening unless a concrete new-input/access-recovery signal arrives first. No more unscheduled polling of unchanged locations/body/cohort/test repetition. This does not change protocol or disable the nightly schedule. Environment last explicitly offline/browser withdrawn/pending account handoff unchanged;after explicit recovery inspect actual session/tab before resuming bounded original execution lookup. Original fit/selection/nested/historical availability gates still open. New candidates require complete authentication/normalization/binding/private admission lock BEFORE unique finals. Goal-stopcontrol unavailable/no programmaticpause;nightlyenabled/scheduleunchanged. Lastnight8of9/2AMgap and all39tasks/headings/manualnotes preserved. No refit/promotion/PlanAchange.


## G15 — Explicit control recovery; replacement account session signed out

[Access checkpoint](https://github.com/jbergmann56/sports-betting/blob/5ae31a15caf8c6068965f79802c520d825889669/docs/research/nba/manual-20261229/ACCESS_RECOVERY_REVIEW_G15.md) at 12/29/2026, 16:39:19 Central follows concrete browser-control redeclaration under G14. Old handoff tab gone; bounded enabled-browser inventory/current ChatGPT root rebind shows signed out. Current secure guidance read;one Log in action opened empty-email/provider-choice form. No verified intended identifier/method,credential request/entry/submission,chat read/send or original execution record. Current form preserved;actual takeover delivery reported in final chat after checkpoint verification,not assumed. Old missing-tab handoff cannotserve new session. Executor connectivity not independently certified;no local command.

No source metadata/body/outcome/modeltest/cohort work. Latest source horizon staysG14at16:21:41Central,57LIVE/zero target-body coverage carriedNOTrescanned;no extra unchanged polling before scheduled opening unless concrete new-input signal. Counts2632historical/158retrospective(65+89+4unpooled)/0untouched/all39statuses unchanged;no gate completion/blockedcountreset/slotcredit. Night8of9/2AMgap preserved. Next intended-account sign-in,verifyGambling,boundednamed-chat/originalartifactauthentication;new candidatesfullchecks/normalize/bind/private-lockbeforeuniquefinals. SamePagebothheadings/lastnight/manualnotes/all39tasks readbackrequired. Nightlyenabled/scheduleunchanged;goal-stopcontrolpreviouslyunavailable/no programmaticpause. Frozenreleases/PlanA preserved;no refit/promotion/operationalchange or rawprivatecredentials/conversations/accountdata inGit.


## Night20261229 opening — same plan across midnight

[Opening checkpoint](https://github.com/jbergmann56/sports-betting/blob/17f375759ea640e5b0dd6ca0c0af2bff423ca168/docs/research/nba/night-20261229/CHECKPOINT_2200.md); plan2873c3171270098da71ca345f7ae4530a4846983,manifest4b3ff92edebf8c14e171eed7471807e60aaf1218. N29-01 source metadata observedDec29 21:57:17Central ahead of nominal10PMslot:16backupfolders/23NBA dates/120captures(117date-named),latestDec28,no newer/no cursors;knownmodel70823064bytes/modification/providerSHA unchanged. No body/download/rehash/targetfinal/modeltest/cohort. Prior57LIVE/zero target-body finding carriedNOTrescanned. Counts2632historicalseparate/158retrospective(65+89+4unpooled)/0untouched unchanged;all39statuses0complete/1inprogress/7partial/31pending. N29-02 originalexecution/access blocked,N29-03 newcandidate admission blocked,N29-04 safe reporting repair,N29-05close pending. G15Pagefailure found;repair that datedmanualentry from GitHub while preserving bothheadings/lastclosednight8of9/2AMgap/all39tasks. No new sign-in/takeover request. New inputavailability remains unresolved;nightlyenabled,no scientificcriterion/runtime/PlanAchange. All neweligiblecandidates fullchecks/normalize/bind/private admission lock BEFORE unique finals.

Standing reporting requirement for all model work remains: every actual run, including blocked/unchanged/failed, directly report objective/hypothesis; exact sources/date/population/N/inclusion; release/feature/quote timing/provenance; methods/assumptions/baseline; numerical findings and comparisons labeled new/prior; uncertainty/calibration/limitations/missing evidence; interpretation/decision impact separating retrospective,synthetic,prospective and cash; tests/evidence/commits/PR links; full plan/status/exact blockers/next task. Explicitly mark unavailable metrics. Keep private/account data out ofGit;preserve unrelated requirements.


## Night20261229 — CLOSED December30 6 AM Central

[Close](https://github.com/jbergmann56/sports-betting/blob/15e5bb552d49607b0c259f61d9344892058bc3a8/docs/research/nba/night-20261229/CLOSE_0600.md);[nine-slotledger](https://github.com/jbergmann56/sports-betting/blob/d3e500d903adde59296b25e52578cba152e00d1f/docs/research/nba/night-20261229/CLOSE_INDEX.json);finalmanifestee1070fa43e0cdc9900a7649c8b32368f7c31d81. Sameopeningplan2873c3171270098da71ca345f7ae4530a4846983.9/9researchcheckpoints verified,eightearlierrecordedrunscompleted/closingdeliveryinprogresswheninspected;no9runtimecompletionclaim. Allslot sourcecheckscomplete/no newer date-namedsources;lastDec30 06:02:03Central:16backups/23NBA dates/120captures(117date-named),latestDec28/knownmodelmetadataunchanged. Prior57LIVE/zero targetbodyrecords CARRIED,NOTrescanned. Metadata/reporting only,no newsourcebody/modeltests/admissions/finals/games/formalcompletion. G15missedPageentryrepairedonceatopening;manualworkseparate. Counts2632historicalseparate/158retrospective(65+89+4unpooled)/0untouched/all39statuses0complete/1inprogress/7partial/31pendingunchanged. N29-01nightcyclecomplete,N29-02originalexecution/timing/accessblocked,N29-03candidateeligibilityblocked,N29-04no independentnewinput,N29-05closecomplete. LastcompletednightPagebecomesnight20261229;retainbothheadings/all39rows/manualnotes/useredits/readback. Previousnight20261228remains8/9with2AMunverified,noretroactivepass.

Carryforwardoriginalexecutedfit/selection/nested/historicalfeaturequoteavailability andactualprospectivegates. Namedchatsunread,lastG15signedout/no newauth/browser/executorprobe. Needintended-accountaccess/authenticatedoriginalrecords ornewtargetsourceinputs. NextDec30openingnewnight20261230/readthisclose/recordplanbeforeanalysis. Authenticateoriginal/source/index/provider/receipt/registration/history/features/normalizefixedmetadata/bind/privateeligiblelock BEFORE uniqueadmittedfinals. No sourcePASS/flags/staticcountsubstitution,oldcohort/suitereplays,refit,promotion,registry/runtime/capture/tier/sizing/threshold/PlanAchange. Overallresearchgoalincomplete;newsourceavailabilityunresolved. Standingfullper-runchatreportandPageupkeepcontinue.


## Night20261230 — December30 10 PM opening: new source bundle available

[Opening report](https://github.com/jbergmann56/sports-betting/blob/ab7215e4ad6b970fced3dd7437383b24a46ad379/docs/research/nba/night-20261230/CHECKPOINT_2200.md);planb6e2f04bbfe30fcada7610a33282df6023fd46e1;resultsa76620987be9c18dcb51309e4f1278279ff9924f;inspectore94bd38e4bfc1547d506981f6480ea287f0670f2. Plan saved before analysis;N30-01–05 unchanged across midnight. Source horizonDec30 22:04:34Central:15backupfolders/25NBA dates/129captures(126date-named),latestDec30,complete/no cursors. New datednames sincepriorhorizon3backups/2NBA dates/9captures;lower backupcount is not deletion/failure evidence. Newmodel72,986,524bytes,modifiedDec30T21:54:30.289Z/providerSHAb0dbd76669101a22706f3a4139b0bf006ace9691675789009de43b9c1f37b810;notdownloaded/independentlyrehashed. Oldmodelmetadataunchanged. Prior57LIVE/zero target-body records CARRIED_NOT_RESCANNED;no globalabsenceclaim.

One newbundle20261230T215232Z/capture20261230T215202Z_583790,slateDec30:6pairedgames,18forecastrows/model,6features/model/28featurecolumns,42quotes/7events.6/6originalbytepinsmatcharchiveindex;finite/paired3marketstructure/B2Bconsistent/maxfeature-forecastpredictiondifference0. ExactGitHub-source repeat pluschangedbyte/missingpincontrols2/2rejected.36Result=PENDING/0othernonblank rows conflict withcurrentnormalizerblank-onlypredicate;no fullnormalizer/admissionpassclaimed. Missing technical schema is not permanent source failure;retain originalbytes/nooverride/nofinals. QuotesrecordedDec30T21:51:50UTC;R4freeze21:52:40.447813/R3freeze21:52:48.060838;historydeclaredthroughDec29,notauthenticated. Latestbundleinspection isnotearliest-sourceadmissionselection.

NextreviewPENDINGcompatibilitywithtargetedcontrolswithoutweakeningactualoutcomerejection;authenticatepinnedsnapshot/original/source/index/provider/receipt/registration/fullhistory/features/fixedmetadata/binding/privatefullyeligiblepre-outcomelockbeforeuniqueadmittedfinals. Neverbackdate. No newtrusted-timerule. Initialchildselectorlistedonenondatehandofffoldermetadata,no bodyused,datefiltercorrected. Mixedprovenancemanifestaccountsummaryfieldsnotused/published;account/contextbodiesexcluded. Originalfit/selection/nested/historicalavailabilitystillopen;lastG15signedout/nofreshbrowserauthprobe;unreadchatsnotabsence.

Data/sourcepreparationadvanced;modelvalidation/admissions/grades/newgames0.2632historicalseparate/158retrospective65+89+4UNPOOLED/0untouched;all39statuses0complete/1inprogress/7partial/31pendingunchanged. N30-01refreshdone/qualificationopen,N30-02blocked,N30-03partialpreparation/blocked,N30-04newinputstructurecomplete,N30-05openingsync/closepending. SamePage saved/readback (sequence not returned),bothheadings/latestnight/all39taskrows/protecteduserblocks/manualnotes/lastcompletednight20261229(9/9)retained. No manualslotcredit. Previousnight20261228's2AMgapunchanged. DraftPR60unmerged;frozenR3/R4/V3/PlanA/no-refit/no-promotion/operationalrestrictionspreserved. Standingfullsubstantiveper-runchatreport requirementremainsunchanged.


## Night20261230 — December30 11PM sentinel compatibility subgate

[Checkpoint](https://github.com/jbergmann56/sports-betting/blob/e80064087f675af896bfe9cebda1211a7143f30e/docs/research/nba/night-20261230/CHECKPOINT_2300.md);[results](https://github.com/jbergmann56/sports-betting/blob/5cab44ea864b9fcfa482cbf7b5092057d506479e/docs/research/nba/night-20261230/RESULT_2300.json);iterationplan746aeca1bff69444253f6ed2333bab5fcbe876cc. SameN30-01–05openingplan. Freshscopedroots23:02:15Centralunchanged15backups/25NBAdates/129captures(126date-named),complete/nocursors;nochildbody/download/rehash/cohort/finalrescan. Modelmetadataand57LIVE/zerotargetbodyfindingsCARRIED_NOT_RESCANNED,noabsenceclaim.

Researchnormalizer exact PENDING compatibility repaired alongsideexistingblank support,withoutrewritingoriginalbytes orrelaxinghash/actualresult/timinggates. New36controlgroups including28unsupported/resulttokenrejections,plus57changed-normalizerregressiongroupspassedfromexactsix-moduleGitHubsource. ONEfictionalpairedgame,notnewactualvalidation. Code394507c30ec1abc977abc1d8d7eb9308d00b5703;testsdc3c0466435a3eed8c1f2b037e3ec7074c38adbe;normalizerSHAa0bb1100229fdcc873a086bb2cd9513d381a9334f46a56ea6ff69d4f61458c84. OriginalsixgamebundleNOTreplayed/normalized/admitted/graded. Futurecheckedflowmustderivecurrentversion-boundverifieridentities;nostalePASSoverride.

N30-03technicalschemaissueaddressed,fullactualsourceauthenticationremainsopen;N30-02originalexecutedfit/selection/nested/historicaltimingblocked;N30-04changedcodecontrolscomplete;N30-05hourlysync/6AMclosepending. Nextauthenticatepinnednewsnapshot/source/index/provider/receipt/registration/fullhistory/features/earliestsourceorderingwithoutoutcomes,normalizefixedmetadata/bind/privateeligiblepre-outcomelockbeforeadmitteduniquefinals;nobackdate/newtrustedtimerule/permanentlockfortechnicalmissinginputs. LastG15signedout/nofreshbrowserauthprobe;unreadchatsnotabsence.

Countsunchanged2632historicalseparate/158retrospective65+89+4UNPOOLED/0untouched/all39statuses0complete/1inprogress/7partial/31pending.No newmodelerror/calibration/return/cashmetrics orformalcompletion. PreserveLastcompletednight20261229(9/9),oldnight2AMgap/manualnotes/useredits/all39rows/bothPageheadings. Standingfullsubstantivereportingrequirementpreserved. FrozenR3/R4/V3/PlanA/no-refit/no-promotion/operationalrestrictionsunchanged,draftPR60unmerged.

11PM finalcontrolreadback: actualnewline rejection corrected/tested;36new+57regressiongroups remain single counts,not repeated credits. Latest results/test pins above supersede escaped-token trial;no actual model validation.


## Night20261230 — December31 midnight pinned new snapshot registration metadata

[Checkpoint](https://github.com/jbergmann56/sports-betting/blob/124ab1cfd657664271840a8cefd97938bd9b79ed/docs/research/nba/night-20261230/CHECKPOINT_0000.md);[results](https://github.com/jbergmann56/sports-betting/blob/8fbb724437ab1536c38b42d211d3b72c4c24c6b3/docs/research/nba/night-20261230/RESULT_0000.json);iterationplan7e364645d1401b78f40a6a71d324bfa2342e20a2;inspectorsource27fc054059579f8b3e30896056cdec43bb9e79dc. SameN30-01–05openingplanacrossmidnight. Root+newmodelmetadatafresh00:03:01Centralunchanged15backups/25NBAdates/129captures(126date-named),complete/nocursors. ONLYnewmodelbackupdownloaded72986524bytes/compressedSHAb0dbd76669101a22706f3a4139b0bf006ace9691675789009de43b9c1f37b810matchedprovider+backupmanifest. Restore541032448bytes/SHAea07be6a7256e109842d756dfa8c3d560c5edae1f238de93bf788d0fc46ab36cmatchedbackupmanifest;before/afterhash/read-onlyimmutablequery_onlyverified;wrongpinnegativecontrolrejectedbeforeDBopen. Privatecache/tmp/nba_n30_snapshot/gambling.sqlite outsideGit;reuseonlyafterfreshpin/existencecheck,neverassumesurvival. NoaccountDB/contextbody/outcomequeries.

ActualtargetNBA LIVE metadata4runs:Dec29T130617Z,Dec29T223010Z,Dec30T062741Z,Dec30T215232Z.31source references/31consistentchunkmetadata/27selectedfirstprovenance+4reusedreferences;no sourceBLOBsmaterialized orsourceSHAreconstructed.Latest6openingartifactpinsmatchDBregistration;latestinputcutoffDec30T21:51:50UTC/forecastregistration21:53:01.701622/indexregistration21:53:01.735619. EarlyDec30hasno requiredinputs/capture_quotes.csvregistration;earlythroughDec29historypathreusesDec29throughDec28SHA70ed43094aa6ef2cf5303a8d14832d11ac663a9070bf8920b26304423fbee84f,contentsunknown. Missingpathnotglobalabsenceorpermanentfailure;nosubstitutinglaterruns. Old57LIVE/zerotargetbodycoverageNOTfreshallruninventory;4targetrunmetadataexistsinnewimage,actualtargetbody/outcomecoveragenotqueried.

Nextreconstruct/hashoriginalsourcechunks,index/originalcopies/provider/receipt/registration/history/featuresandearliestgameorderingwithoutoutcomes;resolveearlycapturepath/historycoverage;derivecurrentversion-boundverifiersafter11PMnormalizerchange;fixedmetadata/binding/privatefullyeligiblepre-outcomelockbeforeuniqueadmittedfinals,nobackdate/newtrustedtimerule. Originalfit/selection/nested/historicalavailabilityopen;lastG15signedout/nofreshbrowserprobe/unreadchatsnotabsence. No oldsentinel/cohort/suitereplay.

N30-01refreshdone,N30-02open,N30-03snapshot/source-metadataprepadvanced/fullauthopen,N30-04boundednewinputiterationdone,N30-05midnightsync/6AMclosepending. 2632historicalseparate/158retrospective65+89+4UNPOOLED/0untouched/all39statuses0complete/1inprogress/7partial/31pendingunchanged.0newadmissions/grades/modelmetrics;notfullsourcePASS/untouchedcertification/formalcompletion. PreservePagebothheadings/all39rows/manualnotes/useredits/lastcompletednight20261229(9/9)/older2AMgap;opening/11PM/midnightcountonceeach. FrozenR3/R4/V3/PlanA/no-refit/no-promotion/operationalrestrictionsunchanged;researchpathsonly,draftPR60unmerged. Standingfullsubstantiveper-runchatreportrequirementpreserved.


## Night20261230 — December31 1AM reconstructed registered source bytes

[Checkpoint](https://github.com/jbergmann56/sports-betting/blob/ab42aeb049275c51811592ad50e2dca902f229ab/docs/research/nba/night-20261230/CHECKPOINT_0100.md);[results](https://github.com/jbergmann56/sports-betting/blob/471ac927d544512e41d7cfa67f19ce0a9cc16c5c/docs/research/nba/night-20261230/RESULT_0100.json);plan6b54fe5fc73f284bade6bd9e036cb890c27515f6;scriptff77fbb84cbbd4e351a000b7a615eb386249cb8d.SameN30-01–05plan.Freshroots01:01:57Centralunchanged15backups/25NBAdates/129captures126dated/no cursors.Cachecheckedabsent;runtimebeforewriteinterruptionreconciledunchangedhead/missingplan/nocachebeforecheckedretry,no duplicatecredit.Reacquiredsame72,986,524bytecompressedSHA b0dbd76669101a22706f3a4139b0bf006ace9691675789009de43b9c1f37b810/restored541,032,448byteSHA ea07be6a7256e109842d756dfa8c3d560c5edae1f238de93bf788d0fc46ab36c;restoreisrecoverynotnewscience.Privatecacheexistence/pinmustbecheckedbeforefutureuse.

NEW31registeredreferencesreconstructed/27uniquehashmatchedblobs/3,666,615bytes;27applicablearchive-indexpath/hash/lengthentriesmatch.ExactGitHubsource/immutablequery-only/snapshotbefore-afterpin/5controlgroups(4corruptionrejects)verified.Fourrunforecast-featureidentitysetspaired:8/8/4/6identities,14distinctacross4runs.EarliestobservedwithinONLYthese4runs8Dec29early/4Dec30early/2Dec30late,NOTfullcaptureuniverse/admissionselection.EarlyDec30capture_quotespathmissingregistrationANDindex;its10706historyrowsmin2018-10-16/maxDec28/0Dec29despiteDec29filename.Later10715historyrowsmaxDec29/adds9Dec29daterows,NOT9newgrades.Historyscorevaluesnotused;no outcome/account/contexttables/bodiesqueried. Do notlater-fallbackforearlier4identities/missingcapture/history.

Nextauthenticateoriginalcopies/providerreceipts/registrationprovenance/historyfeatureavailability/fullcaptureearliestorderingwithoutoutcomes;currentversion-boundverifiersafter11PMnormalizerchange/fixedmetadata/binding/privatefullyeligiblepre-outcomelockBEFOREadmitteduniquefinals,nobackdate/newtrustedtimerule/overwritingearliestfailure.Technicalmissinginputsblockwithoutpermanentlock.Originalfit/selection/nested/historicalavailabilityopen,lastG15signedout/no newbrowserprobe/unreadchatsnotabsence.

N30-01refreshdone,N30-02open,N30-03registeredbyte/index/identitydatecoverageadvanced/fullauthopen,N30-04boundednewinputdone,N30-05hourlysync/6AMclosepending.Counts2632historicalseparate/15865+89+4UNPOOLED/0untouched/all39statuses0complete/1inprogress/7partial/31pendingunchanged.0admissions/grades/newmodelmetrics/notfullsourcePASS/untouchedcertification/formalclosure.PreservePagebothheadings/all39rows/useredits/manualnotes/lastcompletednight20261229(9/9)/older2AMgap;opening/11PM/midnight/1AMcountonceeach.No refit,promotion/operational/PlanAchange;researchpathsonly/draftPR60unmerged;rawprivateoutsideGit/standingfullsubstantivereportingpreserved.


## Night20261230 — December31 2AM first-run original-copy equivalence

[Checkpoint](https://github.com/jbergmann56/sports-betting/blob/d4ba8e83006845127cfd839a689213108b1c00db/docs/research/nba/night-20261230/CHECKPOINT_0200.md);[results](https://github.com/jbergmann56/sports-betting/blob/8558aebc8b8369a018c0a88980353977ab29535e/docs/research/nba/night-20261230/RESULT_0200.json);plan89b905b18b29a3e6a6c6965040331d887e217201;script8e0815821db13584e7f11d7468cd654b8ef05df2.SameN30-01–05openingplan.Nominal2AMsourceobservations01:57:57Centralroots/01:58:17copyprovidermetadataexplicitlypre-slot.Completeapprovedrootsunchanged15backups/25NBAdates/129captures126dated/no cursors;noexcludedbodyread.

NEWdirectoriginalcopiesonlyfromNBA Dec29run20261229T130617Z/slates/Dec29:forecasts.csv12531bytes/SHA0e747cacde6a39eab04fddba571759059c02d274c858697af9576e95a200e5ad;forecasts_r3.csv12134bytes/SHAcb37084823a84f3c3ae4552dcedd11999db20d7d5f37580e47558ca677b394ff;run_archive.json7344bytes/SHA44f5617165221838651dc4af573b95d7397b562ac7047b14d6aaa33a27f6a0ca.All3matchregisteredDBpinsandfreshproviderchecksums/32009bytes.ExactGitHubcode+5newgroups(4negative)pass.ZeroCSVvalues/Result/indexmembersparsed,nogrades/admissions/untouched.Nosnapshotneeded/reacquired,no31reference/27blob/sentinel/cohortreplay.ProvidermodifiedUTCDec29R4 13:06:24.384/R3 13:06:30.621/index13:06:38.849;recordedmetadataonly,noindependentarchivalclockortrainingexclusion/fullsourcePASSclaim.

Nextfirst-runcapture/providerbody+receiptcontracts/eventidentity/snapshot/startclocks/pinnedsnapshotreceiptprojection;historicalfeatureavailability/fullcaptureearliestordering.PreserveearlyDec30missingcapture/historyissues,NOlaterfallback/overwritingearliestfailures.Currentverifierpinsafter11PMnormalizer/fixedmetadata/binding/privatefullyeligiblepre-outcomelockbeforeuniqueadmittedfinals,nobackdate/newtrustedtimerule/technicalpermanentlock.Originalfit/selection/nested/historicalavailabilityopen,lastG15signedout/nofreshbrowserprobe/unreadchatsnotabsence.

N30-01refreshdone,N30-02open,N30-03firstoriginalcopyequivalenceadvanced/fullauthopen,N30-04boundedcopyiterationdone,N30-05hourlysync/6AMclosepending.Counts2632historicalseparate/15865+89+4UNPOOLED/0untouched/all39statuses0complete/1inprogress/7partial/31pendingunchanged;0newmodelmetrics/formalclosure.PreservePagebothheadings/all39rows/useredits/manualnotes/lastcompletednight20261229(9/9)/older2AMgap;thisnightopening/11PM/midnight/1AM/2AMcountonceeach.No retroactivepassforoldernight.DraftPR60unmerged/researchpathsonly/rawprivateoutsideGit/frozenR3/R4/V3/PlanA/norefit/nopromotion/operationalrestrictions/standingfullsubstantivereportingunchanged.


## Night20261230 — December31 3AM first capture provider content

[Checkpoint](https://github.com/jbergmann56/sports-betting/blob/0bf66a9bf7dab01263674359a397c8c42d79ad38/docs/research/nba/night-20261230/CHECKPOINT_0300.md);[results](https://github.com/jbergmann56/sports-betting/blob/beff448f5de06a27ebc4d6b7754e42525f821542/docs/research/nba/night-20261230/RESULT_0300.json);plan7098bb00e0f4183a2ce7ca51cdd414845a7a9982;script77c490cdf632980951780c3c64f20a5ac6ae4e41.SameN30-01–05plan.Roots03:03:28Centralcomplete/nocursorsunchanged15backups/25NBAdates/129captures126dated.

PinnedfirstDec29slatemanifestSHA2757602250b66161b0674fb75e59f698310d955d9e029fc5ee7ac8c38a67089dexplicitlyderivedcapture20261229T130614Z_4b3b8d. Quotes13161bytes/SHAb2d2fdceb6dbbad7b2fba06e693565ff351fb78020e1be87bae2e00dac4246ebmatchesregisteredinput.All54rowsfromattempt20261229T130614Z_4b3b8d:0003;selected0003_NBA_v2_league.meta.json/.bodyonly. Providerbody2675584bytes/SHAd9ab7cae78d9907ef0778e627ad57d4a951bb3762d6d7a10de24ba3288e0c4efmatchesmetadata;metadataSHA9974fa01c1215c128349692597f127288502590982d86cef3702ffdc0d531973.

54/54contractsacross9physicalnonliveevents:uniqueevent/start/6contracts/openfullgame/market-side-outcome-priceIDs/prices/lines/snapshot/starttimestampsmatched.ExactGitHubcode+4negativecontrols(quote/bodycorruption,attemptidentity,receiptclock)passed.InitialinlinebodycommandrejectedBEFOREprocesscreationargumentlimit;correctedoncestagedfilereference,nofailedmodelpass/duplicatecredit.RequestedDec29T13:06:15.630986/received15.856084/snapshot13:05:23/modelstart17.043796UTC,tipsDec30T00:00–03:30UTC.RecordedclocksONLY;all10DBfetch_attemptsreceiptfieldsNOTcompared/existingproduceNOTcalled/fullproviderauditNOTproduced. Snapshotnotneeded/reacquired,oldcopies/sourcehashes/sentinel/cohortsnotreplayed.

ModelmanifestblockedLosAngelesClippers@IndianaPacers;9captureeventsNOT9eligiblemodelgames(prior8modelidentities).Nextall10receiptfieldsagainstfreshhash-pinnedsnapshotprojection;registration/historyfeatureavailability/fullcaptureearliestordering,currentverifierpins/fixedmetadata/binding/privatefullyeligiblepre-outcomelockbeforeuniqueadmittedfinals,nobackdate/newtrustedtimerule. Preserveblockedmodelidentity/earlyDec30missingcapturehistorywithoutlaterfallback/overwritingearliestfailures/technicalpermanentlocks. Originalfit/selection/nested/historicaltimingopen,lastG15signedout/nofreshbrowserprobe/unreadchatsnotabsence.

N30-01refreshdone,N30-02open,N30-03providercontentsubstepdone/fullauthopen,N30-04boundednewinputdone,N30-05hourlysync/6AMclosepending.Counts2632historicalseparate/15865+89+4UNPOOLED/0untouched/all39statuses0complete/1inprogress/7partial/31pendingunchanged;0admissions/grades/newmodelmetrics/formalclosure. PreservePagebothheadings/all39rows/useredits/manualnotes/lastcompletednight20261229(9/9)/older2AMgap;opening/11PM/midnight/1AM/2AM/3AMcountonceeach. Researchpathsonly/draftPR60unmerged/rawprivateoutsideGit/frozenR3/R4/V3/PlanA/norefit/nopromotion/operationalrestrictions/standingfullsubstantivereportingunchanged.


## Night20261230 — December31 4AM pinned database receipt equality

[Checkpoint](https://github.com/jbergmann56/sports-betting/blob/ac9e919d73a28545de474052f1599f5ab81f183c/docs/research/nba/night-20261230/CHECKPOINT_0400.md);[results](https://github.com/jbergmann56/sports-betting/blob/f0fb451bb1b88b7aa323172d345241868d9296d2/docs/research/nba/night-20261230/RESULT_0400.json);plan752af8f6c71adc3bc4d3a70f09666e6d8fc151bc;script76b99c40523b659cd59a7d38bbeb842b0a595036.SameN30-01–05plan.Roots04:05:49Centralcomplete/nocursorsunchanged15backups/25NBAdates/129captures126dated.CachecheckedabsentFIRST;reacquiredsame72986524bytecompressedSHAb0dbd76669101a22706f3a4139b0bf006ace9691675789009de43b9c1f37b810/restored541032448byteSHAea07be6a7256e109842d756dfa8c3d560c5edae1f238de93bf788d0fc46ab36c;recoveryNOTnewscience.Privatecacheexistence/pinmustrecheckbeforelateruse,nosurvivalassumption.

NEWexactattempt20261229T130614Z_4b3b8d:0003/sportNBA fetch_attempts1row/10fields matchesoriginalmetadataSHA9974fa01c1215c128349692597f127288502590982d86cef3702ffdc0d531973. Fieldsattempt_id/run_id/received/requested/snapshot/http_status/body_file/body_sha256/body_bytes/urlALLexacttype+valuematch,0mismatches. Immutablequery_only/snapshotbefore-afterSHA/exactGitHubsourceverified;10single-fieldmutationcontrols+wrongpinnegativecontrolreject. PrivateprojectionSHA64b99edbe866e91a5d74490ed7444cf6f424998f7699811c25bbda497deb8c95;rawURL/bodypathvalueskeptprivate. No providerbody54contract/copy/sourcehash/sentinel/cohortreplay/outcome/accountqueries/fullproviderproducer/reportbinding/admission/grade/untouchedcertification. Recordedreceiptequalitynotindependentarchivalclock/originaltrainingexclusion.

Nextfirst-runoriginal/source-registrationandoriginchecksusingcurrentversion-boundverifieridentities;historicalfeatureavailability/fullcaptureearliestordering. Preserveblockedmodelidentity/earlyDec30missingcapturehistorywithoutlaterfallback/overwritingearliestfailures. Fixedmetadata/binding/privatefullyeligiblepre-outcomelockBEFOREuniqueadmittedfinals,nobackdate/newtrustedtimerule/technicalpermanentfailurelock. Originalfit/selection/nested/historicaltimingopen,lastG15signedout/nofreshbrowserprobe/unreadchatsnotabsence.

N30-01refreshdone,N30-02open,N30-03DBreceiptsubstepdone/fullauthopen,N30-04boundednewinputdone,N30-05hourlysync/6AMclosepending.Counts2632historicalseparate/15865+89+4UNPOOLED/0untouched/all39statuses0complete/1inprogress/7partial/31pendingunchanged,0newmodelmetrics/formalclosure.PreservePagebothheadings/all39rows/useredits/manualnotes/lastcompletednight20261229(9/9)/older2AMgap;opening/11PM/midnight/1AM/2AM/3AM/4AMcountonceeach.Researchpathsonly/draftPR60unmerged/rawprivateoutsideGit/frozenR3/R4/V3/PlanA/norefit/nopromotion/operationalrestrictions/standingfullsubstantivereportingunchanged.


## Night20261230 — December31 5AM Central
SameN30-01–05plan. Plan 99fd02ad5f6d7e1faac78edafd3735e15f51b04d;result 91b48055d9553c17a3ede36e918097b267552e84;checkpoint 2c61ba8ccae5574e88417b3716de76fab5c24274;script ab06ffcf5f04a5e35eb6d10e7a8871d1a5362185.
Three complete/no-cursor approved roots completed by05:01:45Central unchanged15backupfolders/25NBAdates/129captures126dated,latestDec30. Cache checked absent first; exact72986524byte compressed/SHA b0dbd76669101a22706f3a4139b0bf006ace9691675789009de43b9c1f37b810 and541032448byte snapshot/SHA ea07be6a7256e109842d756dfa8c3d560c5edae1f238de93bf788d0fc46ab36c restored privately;recovery notnewscience.
NEW firstDec29run recorded source registration/origin trace:8/8sources/eight origin rows/8registered by index,2recorded forecast chains consistent;R3/R4freeze-to-registration10.700221/16.950818seconds,index-to-insertion0.001003seconds. Exact seven GitHub-module identities/checker pinned;onepositive/ninenegativecontrols pass;immutablebefore/afterpin. PrivateprojectionSHA81c04de194d4cb84ff49d023814384ef187732c57191de27f114601eb7a22cd5. No sourceBLOB/outcome reads/no completed receipt/content/copy/hash/cohort/suite replay/fullproducerPASS/binding/admission/untouched/modelcredit. Full-flow verifier identities including11PMnormalizer still require derivation before checkedflow.
Next first-run historical feature/history availability and release/fixedstagefatigue metadata;complete fullcapture earliestordering. PreserveblockedClippers@Pacers/earlyDec30missingcapture/historywithoutlaterfallback/overwritingearliestfailures. Fullsource/provider/registration reports,binding,PRIVATEfullyeligiblepre-outcomelock BEFORE admitteduniquefinals;nobackdate/newtrustedtimerule;technicalmissingblockswithoutpermanentlock. Originalfit/selection/nestedopen,lastG15signedoutcarried/nofreshbrowserprobe/unreadchatsnotabsence.
2632historicalseparate/158retrospective65+89+4UNPOOLED/0untouched/all39statuses0complete1inprogress7partial31pendingunchanged.0admissions/grades/newmodelmetrics. N30-01refreshcomplete/N30-02open/N30-03partialregistrationoriginsubstepverified/N30-04iterationcomplete/N30-05Page/reportupkeepcomplete+6AMclosepending. Thisnight22/23/00/01/02/03/04/05countonce;6AMpending;lastcompletednight20261229nineofnine/older2AMgap/manualnotesretained. SamePageupdated/readbackbothheadings/latest5AMslot/all39rows/157protectedblocks/useredits/manualnotes/lastcompletednight20261229preserved;nomanuallivechangessinceinitialread/one5AMentry. DraftPR60unmerged/researchpathsonly/rawprivateoutsideGit/frozenR3/R4/V3/PlanA/no-refit/no-promotion/operationalrestrictions/standingfullsubstantivereportingpreserved.


## Night20261230 CLOSED — December31 6AM Central
9/9verified research checkpoints;ledgerfd630b475c85087569eacd9479e667d58a1e40d4;closeaa2b011b6e9a6790b56da3404527054f4483f47d;result931584c770f3fb8e8179a6aacdce789f7db377e5;scriptacd7bcecddbc998899142ac5d7e1c14522d5b8c2;plane6430c096fcae66c8c05b8154d4354c288a36d23. Closing delivery inprogress when inspected;no failed/missing research slots,oldernight2AMgap/manualnotes unchanged. SameN30-01–05plan reconciled:01cyclecomplete/02originalexecutionopen/03partialsourceprep-noadmission/04boundednewworkcomplete/05closePage/reportupkeep.
Newclosing check firstDec29 featurefiles8rows/model36columns28features448finitecells;16/16date-onlyB2Bmatch/no unknownteams;13fatigue-stagecols104pairedcells102equal2different. Both f_three4_diff_home R3=-1/R4=+1. Frozen definition unresolved;no unilateralcorrection/fullmetadataPASS. No timing-named columns in scannedfeature/historyschema;notglobalabsenceproof.3negativecontrolsreject/exactGitHubsource/immutablebefore-afterSHA. Rootscompletedby06:02:33Central15backups25NBAdates129captures126dated/nocursorsunchanged. Cacheabsentcheckedfirst/samepinnedbackuprestored-recoveryonly. No oldsuite/cohortreplay/fullproducerPASS/binding/admission/grade/modelmetric/untouched.
Nextresolvef_three4_diff_home frozen convention/originalengine plus historicalfeatureavailability/fullcaptureearliestordering;preserveblockedClippers@Pacers/earlyDec30capture/history withoutlaterfallback. Fullcurrentflowidentitiesincludingchangednormalizer/reports/binding/PRIVATEfullyeligiblepre-outcomelockBEFOREuniqueadmittedfinals,nobackdate/newtrustedtimerule. Originalfitselectionnestedopen,lastG15signedoutcarried/noauthprobe/unreadchatsnotabsence. Counts2632historicalseparate158retrospective65+89+4UNPOOLED0untouched/all39formalstatusesunchanged0complete1inprogress7partial31pending. SamePageupdated/readbackbothheadings/all39rows/155protectedblocks/useredits/manualnotes/Lastcompletednight20261230verified. PR60draftunmerged/researchpathsonly/rawprivateoutsideGit/frozenR3R4V3PlanA/norefit/nopromotion/operationalrestrictions/fullsubstantivereportingpreserved.


## Night20261231 opening — December31 22:00Central
Planda5aaa05bf35d9089d1789f5a17c7772b2a9b908;checkpoint289f3b0f80081c1abc208473ae16b752df0e52df;resultb08c9f58f081c069737450953b3a028a5ad52a83;scriptd82ccfcae0a2ce04b9c2135f93b5eadc2f8bd384. New N31-01–05 plan recordedbeforeanalysis, unchanged scientificscope/window/criteria. Fresh complete roots by22:00:15Central15backups/26NBAdates/135captures132dated/latestDec31;no cursors. Newfilemodelmetadata notchecked/no download/body/outcomes/cacheabsentcheckedfirst. Targeted static source audit two scorers/twoactive descriptors/twomanifests atd029f9cd7c3940eb8deb6781f5c9676299e8bf57:both scoring hashes+bothactivehashesmatchreleasepins. R3makefeature line18home-away thenline19negatesb2b/three4/four6;R4line17home-away/no negate.4isolatedbinarypairschecked/2changedbytecontrolsrejected;0scorerexecution/modeltest. CarriedtwoR3=-1/R4=+1rowscompatiblewithdeclaredconventions,actualrowflag/sourceexecutionbindingNOTverified;do not forceequaldiagnostics/correctfrozenbytes. Nextactualrowhomeawayflags/originalrunbinding/independentlydeclaredcommonmetadata thenhistoryavailability/fullcaptureearliestordering/currentfullflowreports/binding/PRIVATEfullyeligiblepre-outcomelock BEFOREuniqueadmittedfinals. Preserveearliestfailures/blockedidentity/earlyDec30capturehistory,nolaterfallback/backdate/newtrustedtimerule. Sourcehashmatchnotoriginalfit/selection/nestedproof.
N31-01refreshdone/newqualificationopen;N31-02declaredconventioncomplete/executionopen;N31-03partial/noadmission;N31-04staticiterationcomplete;N31-05openingPage/reportcomplete+6AMpending. Counts2632historicalseparate/15865+89+4UNPOOLED/0untouched/all39statuses0complete1inprogress7partial31pendingunchanged. Lastcompletednight20261230nineofnine/older2AMgap/manualnotes/useredits/all39rows/bothheadings/160protectedblocks/useredits/manualnotesupdated/readbackverified. No newauthprobe/lastG15signedoutcarried/unreadchatsnotabsence. DraftPR60unmerged/researchpathsonly/rawprivateoutsideGit/frozenR3R4V3PlanA/norefit/nopromotion/operationalrestrictions/fullsubstantivereportingpreserved.


## Night20261231 — December31 23:00Central
Plan6dc37c6d06755933f484e15811d4687dbe20464c;checkpointd13afbb47afedb89d259dc927ab21d96bb6783a6;result2809cca9207bb416c822324bfe1ce6dda1e77d2a;scriptcb322cf3c43c29cfc1d18494d81f0829238b7948. SameN31-01–05plan. Rootsby23:04:44Central15backups26NBAdates135captures132dated/nocursorsunchanged/latestDec31,newDec31filemodelqualificationpending. CacheabsentcheckedFIRST/samepinned72986524bytecompressed b0dbd76669101a22706f3a4139b0bf006ace9691675789009de43b9c1f37b810 restored541032448snapshot ea07be6a7256e109842d756dfa8c3d560c5edae1f238de93bf788d0fc46ab36c privately,recoveryonly/nosurvivalassumption.
NEWfirstDec29actualrowmetadata:8pairedidentities/24R3away-home+24R4home-awayfatiguechecks48/48pass;48crossreleasehomeawayflagsmatch;2three4differencesbothhome1away0/R3-1/R4+1.3controlsrejectchangeddiagnostic/nonbinaryflag/wrongsnapshotactualfingerprint;immutablebeforeafterSHA/exactGitHubsource. OpeningstaticconventionsCARRIEDnotreplayed;0history/outcome/final/accountqueries/scorer/model execution/fulladmissionmetadata/authenticexecutionbinding/admissions/grades/untouched. Originalrowarithmeticsubstepverified,notoriginalfit/selection/nested/historyavailability. Nextactualrunexecution/source-releasebinding/independentcommonfixedmetadata/historyavailability/fullcaptureearliestordering andDec31earliestnewsourcequalification;currentfullflowidentitiesincludingchangednormalizer/reports/binding/PRIVATEeligiblepreoutcomelockBEFOREuniquefinals. Preserveearliestfailures/blockedClippers@Pacers/earlyDec30capturehistory,nolaterfallback/backdate/newtrustedtimerule/permanenttechnicalfailurelock. No unchanged48row/48flag/3control/static/cohort/suitereplay.
Counts2632historicalseparate158retrospective65+89+4UNPOOLED0untouched/all39formalstatusesunchanged0complete1inprogress7partial31pending. N31-01refreshdone/newqualificationpending;02rowarithmeticsubstepcomplete/executionopen;03partial/noadmission;04iterationcomplete;05report/Pagecomplete/6AMpending. SamePagebothheadings/all39rows/useredits/manualnotes/lastcompletednight20261230nineofnine/older2AMgap/164protectedblocksupdated/readbackverified;opening+11PMcountonce. No newauthprobe/lastG15signedoutcarried/unreadchatsnotabsence. DraftPR60unmerged/researchpathsonly/rawprivateoutsideGit/frozenR3R4V3PlanA/norefit/nopromotion/operationalrestrictions/fullsubstantivereportingpreserved.


## Night20261231 — January1 midnightCentral
Plan8fdc075277dd51bf0d6131be66ea085d28968ac5;checkpointd83efc2244a7bb0d130f952168325c5c43c7fd9e;result3df39b49fd21906ab7ea4666e5db723099987dfb;scriptcf3e4152ffa2f21a6c863a3c3ac56abf88cb1c82. SameN31-01–05acrossmidnight. Rootsby00:02:57Central15backups26NBAdates135captures132datedlatestDec31complete/nocursorsunchanged. CacheabsentcheckedFIRST/sameoldpinnedbackup72986524compressed b0dbd76669101a22706f3a4139b0bf006ace9691675789009de43b9c1f37b810 restored541032448snapshot ea07be6a7256e109842d756dfa8c3d560c5edae1f238de93bf788d0fc46ab36c privately,recoveryonly/futurecachepincheckfirst.
NEWselectedfirstDec29runmetadata1row/env5keys/scorer4keys recordscommit a49a4a255f3df1a775e8b55cc466081980d8decd,existsGitHub;bothscorerfilesatthiscommitmatchfrozenreleaseSHA d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e /774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864.0direct64hexscorerfiledigestleaves/0dirty-worktree-diffnamedfields inselectedscorerJSON only;notglobalabsence. Recordedproduction_authorityfalse ismetadataflagnotpolicychange.3controlsrejectwrongcommit/changedsource/wrongactualsnapshotpin;immutablebeforeafterSHA. Rawenv/pipelinevaluesprivate;projectionSHAb0d093fce714edd70ea3841e44ab32892e79349e2558914251395575e454fa59. Runtimequote-helperR4importnotfullscoringroutingproof. No originalexecution/localcleanworktree/originalfitselectionnested/historicalavailability/authenticatedcommonmetadata/fullproducerPASS/binding/admission/grade/modelmetric/untouched. No oldrow/static/cohort/suite replay. Nextregisteredpipeline/archivedexecutionreceipts/localfileidentities/workingtreeevidence;newDec31earliestcandidatequalification/historyfeaturesavailability/fullcaptureearliestordering/currentflowreports/privatepreoutcomelock. Preserveearliestfailures/blockedidentity/earlyDec30capturehistory/no laterfallback/backdate/newtrustedtimerule/permanenttechnicalfailurelock.
N31-01refreshdone/qualificationpending;02recordedcommitlinkverified/executionopen;03partialnoadmission;04iterationcomplete;05reportPagecomplete/6AMpending. Counts2632historicalseparate158retrospective65+89+4UNPOOLED0untouched/all39statuses0complete1inprogress7partial31pendingunchanged. Pagebothheadings/all39rows/useredits/manualnotes/lastclosednight20261230nineofnine/older2AMgap/165protectedblocksupdated/readbackverified;22/23/00countonce. No newauthprobe/lastG15signedoutcarried/unreadchatsnotabsence. DraftPR60unmerged/researchpathsonly/rawprivateoutsideGit/frozenR3R4V3PlanA/norefit/nopromotion/operationalrestrictions/fullsubstantivereportingpreserved.


## Night20261231 — January1 1AMCentral
Plan6ee261a782da767271fcc0c95ac067fc32cf3e98;checkpointcddb0b895c833f61740ed53488158d9aec00bdf2;resultd2bdbe2a16ead80bf677ea2b20d1f820b4fbdfd7;scriptb2c9f6984424f4dacb7c46efbca1595800331f71. SameN31-01–05. Roots01:03:23Central15backups26NBAdates135captures132datedlatestDec31complete/nocursorsunchanged,newfilequalificationpending;no DB/cache/bodydownload/query/scorer execution.
NEWstaticdeclaredrouteatrecordedcommit a49a4a255f3df1a775e8b55cc466081980d8decd:sixfiles,2defaultadapters->sharedfullmarket.run_frozen;verify_release(line78)before subprocess(line83),pinnedmanifest+alllistedfileschecks.2optionalscorercallbackpoints(testhooks),actualuseunknown. Fullpipeline manifestwritescode_uncommitted_changes=git_dirty lines475–476;common.git_dirtytrackedgambling/legacy_models only/excludesuntracked/unknownNone. CompactDBabsenceNOTglobalarchiveabsence. Feature snapshots separatelyreplayed,comparedon3predictionfields,errorsnonblocking.2negativecontrolsrejectmissingdirtyfield/missingverificationcall. Staticpathnotactualreceipt/cleanworkingtree/executedbytes/authentication. No priorrow/staticconvention/cohort/suite replay/admission/grade/untouched/modelmetrics/formalclosure.
NEXT pinnedfirstDec29manifest SHA2757602250b66161b0674fb75e59f698310d955d9e029fc5ee7ac8c38a67089d whitelistcode_commit/code_uncommitted_changes/r3_evidence/model_inputs/run_validation;onlyconcretereferencedexecutionreceipts/localfileidentities. Keepmixedaccountsummarysectionsprivate/unaccessedforresearchoutputs. Actualvalues/defaultlauncherproofneeded;independentnewDec31earliestcandidatequalification/historyavailability/commonmetadata/fullcaptureordering/currentreports/binding/PRIVATEeligiblepreoutcomelockBEFOREuniquefinals. Preserveearliestfailures/blockedidentity/earlyDec30capturehistory;no laterfallback/backdate/newtrustedtimerule/permanenttechnicalfailurelock. Originalfitselectionnestedopen,lastG15signedoutcarried/noauthprobe/unreadchatsnotabsence.
N31-01refreshdone/qualificationpending;02declaredrouteverified/actualexecutionopen;03partialnoadmission;04iterationcomplete;05reportPagecomplete/6AMpending.2632historicalseparate158retrospective65+89+4UNPOOLED0untouched/all39statuses0complete1inprogress7partial31pendingunchanged. SamePagebothheadings/all39rows/useredits/manualnotes/lastclosednight20261230nineofnine/older2AMgap/166protectedblocksupdated/readbackverified;22/23/00/01countonce. DraftPR60unmerged/researchpathsonly/rawprivateoutsideGit/frozenR3R4V3PlanA/norefit/nopromotion/operationalrestrictions/fullsubstantivereportingpreserved.


## Night20261231 — January1 2AM Central
Plan4fe66245f4860bffc428a48896454db3d15850ef;checkpoint19974519c3e1aecd9a3a0dd49bd5c2405813fbae;result12b30aabbc7cc227e1b70e98044f1236e593699c;scriptff4927618cbfb4d15c8d8ca659d81530692e8c1d/SHA25686ec863d002d76425b741ff0bdbc221de4be038ec74358ed54e0a436319e762d. SameN31-01–05acrossmidnight. Roots02:03:41Central15backups26NBAdates135captures132datedlatestDec31complete/nocursorsunchanged;newDec31modelmetadata/bodyqualificationpending. CacheabsentcheckedFIRST/sameoldpinned72986524compressed b0dbd76669101a22706f3a4139b0bf006ace9691675789009de43b9c1f37b810 restored541032448snapshot ea07be6a7256e109842d756dfa8c3d560c5edae1f238de93bf788d0fc46ab36c privately,recoveryonly/futureexistencefreshpincheckfirst.
NEW actualfirstDec29manifest8980bytes/SHA2757602250b66161b0674fb75e59f698310d955d9e029fc5ee7ac8c38a67089d five-fieldwhitelist:recordedcommita49a4a255f3df1a775e8b55cc466081980d8decd,code_uncommitted_changesemptylist/0trackedpaths,R3SCORED_UNCERTIFIED/wagering_authorizedfalse;twofeatureentriesMATCHES_SCORER8games28features0.0predictiondiff. Sourceproducerline523writesVERIFIED_BY_SCORERasaliteral,notspecificinvocationreceipt. Emptydirtylistcoversscopedtrackedfiles/excludesuntracked/notexecutiontimeattestation;featureentriesseparatereplay/3predictionchecksnotoriginalallfeaturetruth.1actualpositive/7negativecontrols,exactGitHubchecker/immutablebefore-afterSHA. PrivatewhitelistprojectionSHA7ac7ba0743e4c90887ae6263d58f897328a44ecddc0a9f3f7a6c0f827a399d80;localreleasepaths/mixedaccountsectionsnotused/emittedinresearchoutputs.0model/scorerexecution/outcomequeries/admissions/grades/untouched/modelmetrics/formalclosures. No globalreceiptabsence/callbackuseclaim/fullproducerPASS/binding.
NEXT independenteligiblework:newDec31modelfilemetadata/earliestsourcequalificationwithoutoutcomes. Actualexecutiongate needsconcreteoriginalinvocation/default-versus-callback/localfileidentityevidence;onlyfollownewconcretereferences,no unchangedmanifest/staticpath/row/cohort/suitereplay. Originalfitselectionnested/historicalavailability/commonfixedmetadata/fullcaptureearliestordering/currentfullflowidentitiesincludingchangednormalizer/reports/binding/PRIVATEeligiblepreoutcomelockBEFOREuniquefinalsremainopen. Preserveearliestfailures/receiptclocks/appendsemantics/blockedClippers@Pacers/earlyDec30capturehistory;no laterfallback/backdate/newtrustedtimerule/permanenttechnicalfailurelock/blockedcountreset.
N31-01refreshdone/qualificationpending;02actualmanifestread/executionauthenticationopen;03partialnoadmission;04manifestiterationcomplete;05report/Pageupkeepcomplete/6AMpending.2632historicalseparate158retrospective65+89+4UNPOOLED0untouched/all39statuses0complete1inprogress7partial31pendingunchanged. SamePageupdated/readbackbothheadings/latest2AM/all39rows/167protectedoriginalblocks/useredits/manualnotes/lastclosednight20261230nineofnine/older2AMgappreserved.22/23/00/01/02countonce/futureslots6AMpending,nomanualslotcredit. LastG15signedoutcarried/noauthprobe/unreadchatsnotabsence. DraftPR60unmerged/researchpathsonly/rawprivateoutsideGit/frozenR3R4V3PlanA/norefit/nopromotion/operationalrestrictions/standingnine-partfullsubstantivereportingpreserved.


## Night20261231 — January1 3AM Central
Plana04784d826c848e4c009abf9cbdc859e80664aba;checkpointd6c5395fc27e4b3808eb95cc57a72814070fab84;result8013c67622a8029dfcef130b5c1f9d403190aa8a;script5f9238412bc7958131025e1aef15b3c60207799c/SHA79423fd67d4648444ab83aacb27b318542a8551122de3a4fcea80bb53721e228. SameN31-01–05. NEW Gambling/db_backups/db_backup_20261231T130504Z/gambling.sqlite.xz providerID1YltkYCnHEO5GW7MXSLf8HIJTTOhrrsLH:74,227,212bytes (+1,240,688old),modifiedDec31T13:05:17.528Z/providerSHA e52b844c5087840b1417ec2c947280b8fe644f608b4fd0c1011b92efc5493b2e matchesmodel-onlyBACKUP_MANIFEST entry. Manifest1219bytes/SHA b2f8ba34886b83df2d23db3628767c2be6ddc5dd93ce2393301686873770e210; declaredrestored557,715,456bytes (+16,683,008)/SHA1af66bb0a74570638db30c907be16a52a5fc1fabfbaf7ef9fd37f63798570a56 UNVERIFIEDlocally. ProducerOK/integrity_checkok declarationsnotlocaltest. Onepositive/fournegativecontrols rejectsize/hash/nonmodel/status,exactGitHubsource. No modeldatabase download/rehash/restore/DBquery/outcome/accountbody/scorerexecution/admissions/grades/untouched/modelmetrics/formalclosure/blockedcountreset. Accountentry/privatepathnotused/emittedinsafeoutputs. Metadata agreement only.
Roots03:05:37Central15backups26NBAdates135captures132dated/latestDec31complete/nocursorsunchanged. Next newprivatecacheexistence/freshpinfirst,model-onlydownloadifabsent/verifycompressed+restoredpins,then scoped targetNBA source-registrationmetadataoutcomeblind. Do notreplaycompletedmetadata4controls/manifest/staticpath/row/cohorts/suites unchanged. Originalexecutionneedsconcreteinvocation/defaultcallback/localfileevidence;historyavailability/commonfixedmetadata/fullcaptureearliestordering/currentfullflowidentitiesincludingchangednormalizer/reports/binding/PRIVATEeligiblepreoutcomelockBEFOREuniquefinalsopen. Preserveearliestfailures/Clippers@Pacers/earlyDec30capturehistory/oldreceiptclocks/appendsemantics;no laterfallback/backdate/newtrustedtimerule/permanenttechnicalfailurelock.
N31-01newmetadatadone/bytespending;02executionblocked;03partialsourceprep/noadmission;04iterationcomplete;05Page/reportupkeepdone/6AMpending.2632historicalseparate158retrospective65+89+4UNPOOLED0untouched/all39statuses0complete1inprogress7partial31pendingunchanged. SamePageupdated/readbackbothheadings/all39rows/168protectedoriginalblocks/useredits/manualnotes/lastclosednight20261230nineofnine/older2AMgappreserved.22/23/00/01/02/03countonce/04–06pending. LastG15signedoutcarried/noauthprobe/unreadchatsnotabsence. DraftPR60unmerged/researchpathsonly/rawprivateoutsideGit/frozenR3R4V3PlanA/norefit/nopromotion/operationalrestrictions/standingninepartreportingpreserved. Overallresearchincomplete/independentworkavailable/nightlyenabled.
