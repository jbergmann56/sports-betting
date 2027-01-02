# 05:00 checkpoint — night beginning December21, 2026

Recorded December22 at04:59 America/Chicago for the05:00 slot. NightID20261221; PLAN unchanged. Resumed verifiede63e4f548d8ab344925959581f4b4b816c794774. Both previous-head CI checks passed. N21-04 inventory protocol committed before coverage computation atbf44124b145af72c26d5c268f1755b6640daf96a. Existing draftPR60/research/nba-oos-metadata-20261208.

## Objective, hypothesis and scope

Inventory actual saved forecast candidates in the retained consolidated archive for zero-day and first10regimes. Hypothesis is that this archive may contain real forecasts with either team having fewer than10strict-prior current-season games. Baseline is previously known17November22–23games; earlier synthetic tests and training-reference parity do not establish real early-season forecast coverage.

Bounded population includes every platform/live_platform/runs/*/PREDICTIONS.csv and associated HISTORY_ASOF.csv in the pinned archive, plus platform/FROZEN_NATIVE_CAPTURE as a separately identified mirror. Unit is physical game date/away/home, deduplicated across primary runs. Repeated model/market rows and mirror copies never become new games. No current modeldata catalog rows were added to this computed population.

## Exact sources and inclusion rules

Original NBA_V414_CONSOLIDATED_OFFLINE.zip, Librarylibfile_1419ee17373481919b416e7261e861d7 version1,27164314bytes,SHA25652ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65. Hash checked before computation. No raw/private/archive bytes published.

Five primary run folders:
0507e090db46448dbee606da,
2c672c43826fa7e50390ad82,
4e93ba51cc63cc58e60e35d2,
7f8f7630258e0bca2f842b72,
e50793d0f367aaaebc88a28c.
Exact12 prediction/history member fingerprints, per-run counts and opaque candidate identities are in EARLY_SEASON_INVENTORY_0500.json.

All443saved prediction rows included for physical-game inventory, regardless model/market/EV/outcome. Five primary runs contain36game captures and17unique games after19repeats. FROZEN_NATIVE_CAPTURE adds122prediction rows and10game captures, all verified mirrors of primary candidates with identical count/season;0new identities. Forecast date countsNov22=7,Nov23=10.

November22 run histories10466rows each, spanning2018-10-16–2026-11-21. November23 history10473rows, through2026-11-22; mirror same coverage. All histories strictly prior to their forecast date. Duplicate history keys, same-day team collisions, ambiguous latest season, same-day/future history and inconsistent repeated candidate counts fail validation. No outcome joins or score fields used to evaluate performance.

## Methods, represented season and model cutoffs

For each saved forecast count the two teams' exact-name appearances in the season represented by the latest strictly prior history date. All observed inventory histories identify2026/2027. The procedure follows retained history state and does not introduce a calendar-triggered model season reset. An absent team in that represented season counts0, while a forecast date alone does not advance the represented season. Count-boundary synthetic checks verify those semantics; they are not real early-season evidence.

Protected NBA_R3_20261029,NBA_R4_V27_20261030,NBA_V3_FULL_MARKET_20261122 unchanged. Inventory covers saved prediction records from the existing archive, not a newly scored R3/R4/V3 candidate. Exact per-market release/quote/score timestamps are not re-audited here and do not become certified by this coverage count. Previous frozen reconstruction/source checks remain separate. No quote fetch or new historical forecast is generated.

Bins are team counts0,1–9,exactly10,11+; pair binsboth0,either0,either<10,both>=10. Team observations mean team-game appearances;34observations are not34distinct teams.

## New numerical findings

| Prior current-season games | Team-game observations |
|---|---|
|0|0|
|1–9|0|
|exactly10|0|
|11+|34|

Observed detailed prior-game counts14=1,15=8,16=11,17=12,18=2. Minimum14,maximum18.
All17unique pairs have both teams>=10prior games.0pairs either<10,0pairs either0,0pairs both0. No candidates at the20or25prior-game transition boundaries in this archive. Date coverage is onlyNov22–23; it cannot validate season opening, first10,20/25transition or playoffs.

This confirms no real zero-day/first10candidate in this exact source. It does not prove global absence across other saved sources. Historical training rows were not relabelled as saved forecasts;0training-reference rows used as forecast evidence.0new evaluated games and0certifiedOOSadmissions. Existing17November,28earlierDecember and11December14cohorts remain56distinct retrospective identities,3136reproduced feature values and336reproduced forecast values.

## Limitations and interpretation

The source-level coverage gap remains. Representative real saved early-season forecasts require a separate original snapshot with its own point-in-time history, release/feature identity, quote/scoring receipt and strict chronology. Recomputing forecasts retrospectively could support a separately declared historical experiment but cannot manufacture original saved pregame evidence.

No MAE/RMSE/Brier/logloss/calibration/return/portfolio/Kelly/cash metric computed for these bins because eligible early-season forecast sample size is0. Earlier regular-season metrics unchanged, not new results:
December14 n11R3/R4marginMAE10.745265535/10.856089238,RMSE13.748373590/13.871781465,Brier0.196603472/0.224207528,logloss0.577353494/0.634897834. Its margin deletion ranking reverses3/11MAE and2/11RMSE; MLlossranking survives11/11. Those are retrospective diagnostics. CertifieduntouchedOOS0; no prospective or actual cash evidence.

## Tests, artifacts and reproduction

Script scripts/research/nba_early_season_inventory.py SHA256e603eba4dd59b9f6d71447323fa2e7c310c1e8d3a0707c7338996e16e3fea502, commit7db9f78984fd01fcfc9c9fb3ac9306012b0df791.
Aggregate EARLY_SEASON_INVENTORY_0500.json SHA256ce9d18810cc2d2f0dff47e0014c0ae5a87e0387c07f7e575dfabdab7cec2fc13, commitdeee813ae8e7250426748162e2108bec66d63124.

Deterministic repeat passed. Four analytical count/bin checks and6negative guards passed. Guards cover altered archive, duplicate history keys, same-day and future history, mixed latest-date seasons and same-day team collision. Primary duplicate candidate count/season equality and mirror equality enforced. Source hash and exact five-primary-folder assertions passed.

Reproduce by calling validate(archive_raw) from scripts.research.nba_early_season_inventory with the exact original archive bytes; JSON serialize sort_keys=True,indent=2,final newline. Only reads archive members and returns research aggregates. No new CLI, database write, fitting, scoring or account access. Public artifact readback/path comparison/new-headCI checked after publication separately.

## Full plan, blockers and next task

N21-01 bounded original-source admission complete; fullOOS pending.
N21-02 December14feature/forecast reconstruction complete.
N21-03 December14finals,retrospective comparison and sensitivity complete.
N21-04 bridge and realearly-season archive coverage audits complete as bounded checks. Bridge and first10conditions remain unresolved. Additional source discovery is still eligible.
N21-05 next06:00 closing reconciliation: verify the opening plan against all nine slots22:00–06:00, CI/artifact/source consistency and decisions; count unique games once, record carry-forward and missing/unverifiedruns if any. After close, next research-source task is inspect saved modeldata run/input metadata for earlier forecast dates and recover qualifying histories/receipts if present, without importing account or training rows as forecast evidence.

Verified slots sofar22:00,23:00,00:00,01:00,02:00,03:00,04:00,05:00; no missing slot identified. Planunchanged.
Formal39task PlanB remains MOD-01inprogress;FEAT-01partial;EXT-01–10,MOD-02–09,FEAT-02–11,SIZE-01–09pending.
Exact blockers remain final-fit/selection provenance,33bridge exact-key gaps plus original provider receipts missing for47inspected bridge rows,historical input/clock authentication and real zero-day/first10coverage. Current archive has0eligibleearly-seasonforecastgames. No user input required now; nextsource discovery is independently executable.

Researchonly decision; no promotion/merge,PlanAscoring,frozenR3/R4/V3,role,tier,sizing or originalauthority change. Public writes onlydocs/research andscripts/research. Private/raw/accountbytes stay outsideGit. Detailed reporting remains canonical in docs/engineering-policy.md.
