# 04:00 checkpoint — night beginning December21, 2026

Recorded December22 at04:03 America/Chicago. NightID20261221; PLAN unchanged. Resume verifiedd557aa9cd48b8dc4a1ad78ebacf9bd7e9c9195e7. Both previous-head CI checks passed. N21-04 bridge protocol committed before reconciliation at811e3b2e0336cfbce19b23bb7bf81c29d382b303. Existing draftPR60/research/nba-oos-metadata-20261208.

## Objective, hypothesis, scope and baseline

Test whether the newer December15 model snapshot or retained source archive resolves the33previously unmatched Nov6–11 historical bridge keys. Prior December19 checkpoint01:00 reported14exact key/score matches and33missing against the December14 snapshot, with raw receipt provenance still open. This run distinguishes metadata agreement from independently retained provider responses. No new model performance evaluation or outcome-based selection.

Population is all47immutable bridge games across six dates. Exact key=date/away/home; compare home/away scores only for bridge validation. Require a unique FINAL row, valid scores, event/team IDs, source link and observed time for full normalized provenance; require retained raw provider body/hash and reconciliation for provider verification. Name variants are diagnostic only. No historical alias repair or new exception admission.

## Sources and chronology

GitHub source tests/golden/fixtures/NBA_R4_20261112/inputs/nov6_to_nov11_results_bridge.csv at priorhead. Original SHA2564a72884d528e0d13796c7da543abfb1a60157823511e58551bb12807d5ba96c9.47rows and47unique game keys. Source labels31FROZEN_NOV11_SCRIPT_MANUAL_FINALS,6ARCHIVED_ESPN_20261110_FINALS,10CROSS_VERIFIED_KP_SPORTS_AND_WHYNBA. The labels do not themselves supply receipts. Original CSV columns contain no provider event IDs, URLs or as-of timestamps.

Private December15 model snapshot SHA2560e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f,250294272bytes, already pinned from Drive gambling.sqlite.xz ID1dLBO7tecsyMvcvbOZM8fcxBTW3_z-1aP. Read-only/query_only access to named fields in official_game_results,espn_result_captures,official_result_captures. Checked source_files schema/official source labels during discovery; no account/transaction records or files opened.

Normalized matching observations range2026-11-09T14:50:52.832877Z–2026-11-10T13:27:10.612547Z, before December candidate forecasts. These are recorded metadata times, not independent provider/clock certification. All six dates have0raw ESPN captures and0other official capture rows in this snapshot.

The bridge is input history to frozen NBA_R3_20261029/NBA_R4_V27_20261030; NBA_V3_FULL_MARKET_20261122 remains protected. Independent physical-game verification was explicitly required by Decision5, docs/research/decisions/2026-11-24-claude-replay-six-questions.md. PR4 merge did not remove that condition. Original bridge/history/model bytes unchanged.

## New quantitative reconciliation

| Date | Bridge rows | Exact metadata matches | Exact keys missing | Retained raw captures |
|---|---|---|---|---|
| Nov6 |9|0|9|0|
| Nov7 |7|0|7|0|
| Nov8 |7|6|1|0|
| Nov9 |8|8|0|0|
| Nov10 |6|0|6|0|
| Nov11 |10|0|10|0|
| Total |47|14|33|0|

All14matched scores agree,0score conflicts,0ambiguous exact matches. Exact metadata coverage14/47=29.79%, unchanged; unresolved exact keys33/47=70.21%. All14matching rows lack provider away/home team IDs. They have event IDs and FINAL status but0/14meet the full normalized provenance check. The database contains15final rows across these dates, all15with missing team IDs.

New source-lineage finding: the6exact Nov8matches cite NOV08_SETTLEMENTS_CANONICAL.json and8Nov9matches cite NOV09_SETTLEMENTS_CANONICAL.json. They are normalized result metadata in the model database. Those filenames are not raw ESPN capture links. No account file was opened. Provider-receipt verification is0/47in this inspected snapshot. This sharpens the earlier14match description without retracting their exact key/score agreement.

One missing key has a unique same-date/opponent name candidate: November8 NewOrleansPelicans atLosAngelesClippers, recorded homeLAClippers, event401909950. Opaque bridge keyc777e2a5399653a5d762bd54b55b76873e47a55e0cbdbcbb4ff207b97a536a69. Provider team IDs absent, canonical source label only, original raw receipt absent. Not admitted, no team-name/history/model change. The33missing exact-key count remains33.

## Bounded discovery and exact blocker

Inspected relevant GitHub prior checkpoints, Decision5 limitation and bridge source. Targeted filename scan of existing private NBA_V414_CONSOLIDATED_OFFLINE.zip found0paths containing WHYNBA,KP_SPORTS,NOV08_SETTLEMENTS,NOV09_SETTLEMENTS,results_bridge,ESPN_202611 or espn/2026-11. This is a filename-only search; it does not prove the archive lacks all relevant content.
Drive exact name-filter search for WHYNBA,KP_SPORTS,ESPN_20261110,NOV08_SETTLEMENTS_CANONICAL,NOV09_SETTLEMENTS_CANONICAL returned0results. Earlier date-name search returned bookmaker/capture/run folders; those filenames do not establish independent final receipts. No unrelated folder expansion or account data read.

Exact blocker: independently retained physical-game result receipts for the47bridge rows remain unlocated in these checked sources.33keys additionally lack exact normalized matches, including one unadmitted Clippers variant. Needed evidence is original provider response or other independently attributable final record, event/team/date/score identity, source URL/hash and availability timestamp; preserve all frozen bridge bytes. A current score lookup would not establish historical availability.

## Tests, artifacts and reproduction

Script scripts/research/nba_bridge_evidence_recheck.py SHA25697f414375ee1d8a3b4fa7a3a391fe23a721b2427c619505023db1deb90b08a98, commit1b2a6e2c46578302e2abadcc7495708178f2ee2a.
Aggregate BRIDGE_RECHECK_0400.json SHA2566be5349a7762bc0bd2241ea67d7ece7b3f5e4025d20d2fc9374087e76132c75e, commit32ca54eb2efd15388734981c9dae75e5a3d490e1. Includes opaque keys, dates, coverage/source classifications and unadmitted variant; no raw scores or private account rows.

Deterministic repeat passed;1positive and9negative normalized-final classifier checks passed; changed bridge rejected; snapshot unchanged before/after. Initial local CSV materialization changed line endings and failed the pinned-source guard. Restored exact original GitHub content bytes, confirmed4a72884d...hash, then ran successful final validation. Original Git source was never modified.

Reproduce via validate(database_path,bridge_raw) in scripts.research.nba_bridge_evidence_recheck using the two exact private/public pinned bytes. JSON serialize sort_keys=True,indent=2,final newline. Function returns passed=True for completed audit execution, not bridge admission. No CLI, ingestion, account input, scorer or DB write. Exact public readback/research path diff/new-head CI checked after publication separately.

## Model evidence unchanged and decision

No bridge games newly corroborated, no new evaluated games, no certifiedOOS admissions. Across prior separate model cohorts56retrospective identities,3136features and336forecasts remain unchanged. The bridge47are historical input rows, not additional forecast evaluation games.

December14 n11R3/R4marginMAE10.745265535/10.856089238,RMSE13.748373590/13.871781465,Brier0.196603472/0.224207528,logloss0.577353494/0.634897834 unchanged. Prior03:00 deletion results remainMAErank flips3/11,RMSEflips2/11,MLlossrank survives11/11; no rerun or new primary metrics. Totals identical. EarlierNovember17/December28remain separate and unpooled.

This run is descriptive source/coverage analysis, not prospective/OOS/cash evidence. Calibration,error/return/portfolio/Kelly metrics for the bridge are unavailable and were not calculated. CertifieduntouchedOOS0. No fitted change, promotion, merge or change toPlanA/frozenR3/R4/V3,roles,tiers,sizing or original authority.

## Full current plan and next action

N21-01 bounded source admission complete; fullOOS pending.
N21-02 December14 feature/forecast reconstruction complete.
N21-03 December14finals,retrospective comparison and sensitivity complete.
N21-04 bridge recheck complete as a bounded audit; provenance condition remains blocked. Next independently eligible task is inventory real early-season forecast candidates from retained model archives for zero-day/first10coverage, with cutoff/source requirements recorded before any analysis. Future bridge follow-up should search saved original result-source artifacts by the explicit labels above and require raw evidence before any identity exception.
N21-05 close06:00December22, counting verified slots22:00,23:00,00:00,01:00,02:00,03:00,04:00once; no missing slot identified. Opening plan unchanged.

Formal39-task PlanB remains MOD-01 in progress;FEAT-01 partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09 pending. Blockers remain final-fit/selection provenance,33exact bridge key gaps plus absent independent provider receipts for47inspected bridge rows,historical input/clock authentication and real zero-day/first10coverage. No user action required now; independent eligible early-season work remains. Canonical all-run reporting persists in docs/engineering-policy.md. All public changes restricted todocs/research andscripts/research; private/raw/account data excluded.
