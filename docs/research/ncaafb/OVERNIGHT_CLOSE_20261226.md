# Overnight close for December 25–26, 2026

The night produced two new diagnostic cohorts and stronger source lineage. It did not establish a model promotion or independently certified prospective improvement.

The plan was recorded on December 25 at 10:08:16 PM Central in commit e6e846612051d119961d862065fe78593d68aa49, before analysis. The opening baseline was5994bdae8fbf8242ac0f6cfcbac463f2ded296a6. The preclose branch HEAD was fa87607182f0f1fc2aa7d400eb600a373fc52afb. PR26 is closed and unmerged, retained as historical context.

## Opening plan reconciled

| Priority | Verified work | Remaining |
|---|---|---|
| N25-1. Recover saved originals | Research-package inventory, archive comparisons, historical feature arithmetic and quote parity | Original writer/runtime/training receipts and several source variants |
| N25-2. New observations and chronology | Eight postseason finals admitted, four snapshots checked, start-change window bracketed | 25 pending games, one quarantine and independent historical timing |
| N25-3. Supported validation | Eight-game postseason diagnostic and separate November2 retrospective evaluation | Broader validation and Week11 producer/status binding |
| N25-4. Tests, evidence and close | Eight earlier research checkpoints verified,52 distinct focused tests passed, closing reconciliation published | Research carries forward under N26-1 |

The hypothesis was that saved originals could resolve provenance gaps and later observations could permit evaluation of unchanged forecasts. Work remained within source recovery and research diagnostics. The61Week12 finals, ledger integration, completed111-game and119-game studies and original31-game replay were not repeated.

## Sources, coverage and chronology

The postseason source is the original ESPN body from run20261224T133003Z_7b39a7cf, observed December24 at13:30:04.056071UTC. Its SHA256 is cbd0e5cab38ba14747de9ca2f3d54c22688b8878cbbc4095def9cc72255f2f04. Of47source events,18were final. On the frozen34-game roster,8matched identity and start,25remained pending and ArizonaState–Washington401874411 remained quarantined for a start change. Nine other finals were outside the roster. The24canonical market rows and48sides represent8games. Active and P7 share these games and must not be added as separate samples.

P7 is NCAAFB_P7_JOINT_TILT_20261219_V1, based on NCAAFB_JOINT_ANALOG_P6_20261219_V1. Their declared feature cutoff is December15 at22:18:26UTC and manual quote time December20 at03:41:49UTC. P7 score/seal times are04:48:28.347240/04:48:29.002828UTC. Active is NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220, compared with NCAAFB_BOWLS_SRS_PFPA_20261218_R1. It uses the same feature cutoff and a separate13:45:26UTC quote, frozen at17:56:59.454892UTC. Independent historical possession remains unresolved.

Historical sources came from the saved migration ZIP, SHA256 dcb419a078af9848d80fb7da23146e410cfc8186fb1ee207d52b3697e23e2968, and its nested feature package, SHA25677d7637777806501e8bf47b62003e7d48864d85bf0a4cd63ee5e23287f2ac46a. The November2 slate has62games and186market rows, with declared quote time15:13:19.962243UTC and features through Week9/October31. Original forecast and quote files match their pins. Only14paired probability rows across13games are available. Missing rows remain56spread,56ML and60total.

The historical spread releases are NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028 and FROZEN-CONTINUOUS-v1-20261023. ML and totals are shared components. Four derived feature/rating/provenance files differ from the November2 manifest.

The November8 export has67games and201rows, declaring a November9 quote at03:31:31UTC and features through Week10/November7. Its later ESPN source body matches the receipt observed December20 at04:43:13.776573UTC, SHA2565c210586eea4c2883e9b9c380df9f2743c7670a95e65b0fbbd38368491f8358d. All67final identities match. Ten listed starts differ, including one local-date change. All201Unscored statuses remain. The existing finalized7ML/3total report uses a different quote cohort, so its performance was not adopted or repeated.

Exact source IDs, hashes and row evidence are retained in the dated reports and nine result JSONs indexed in evidence/20261226_close/result.json. Private account data and raw personal exports remain outside Git.

## Numerical results counted once

Comparisons use original stored probabilities and quotes, with win/push/loss settlements. Market probabilities remove vig using both quoted sides. Decisive scores exclude observed pushes. Three-category scores are retained where original vectors exist. No forecast was refitted or missing probability filled.

| Postseason Brier,8games per market | P6 | P7 | Market | P7 minus market |
|---|---:|---:|---:|---:|
| Moneyline | 0.241289 | 0.242665 | 0.175416 | +0.067248 |
| Spread | 0.352870 | 0.359249 | 0.246558 | +0.112691 |
| Total | 0.230153 | 0.229866 | 0.249209 | -0.019343 |

All three paired Brier intervals include zero. Active Brier is0.233235 versus R10.239260 and its own market0.174162. Active-minus-R1 is-0.006025, with nominal95% interval[-0.017225,+0.005477]. Active margin MAE is20.155678points versus R120.149737 and market17.25. This does not support a general improvement claim.

| November2 retrospective | Games / W–L | Champion Brier | Challenger Brier | Market Brier |
|---|---|---:|---:|---:|
| Spread | 6 / 5–1 | 0.237727 | 0.205415 | 0.251832 |
| Moneyline | 6 / 0–6 | 0.060228 | 0.060228 | 0.053138 |
| Total | 2 / 0–2 | 0.297521 | 0.297521 | 0.252174 |

No observed push occurred among the14rows. Spread Challenger-minus-Market Brier is-0.046417, with nominal95% interval[-0.078050,-0.004674]. Challenger-minus-Champion is-0.032313, with interval[-0.061084,+0.004443]. Every leave-one-game-out spread comparison remains favorable to Challenger versus market, ranging from-0.065915 to-0.035477.

These are sparse, selected retrospective results. Bootstrap intervals use10000paired game draws, with seeds20261225 for postseason and20261226 for historical evaluation. They omit selection, season, parameter and multiple-comparison uncertainty. Shared ML/total columns are not independent confirmation. No calibration fit, robust prospective validation, ROI, portfolio sizing or actual cash P&L was established.

Compared with the opening baseline, newly admitted postseason finals increased from0to8 and a separate13-game historical diagnostic was completed. These are new evidence cohorts, not before/after changes to a model. Week11's67source-only games do not enlarge the evaluated sample.

## Source and test findings

The37-member research ZIP matched21input hashes but bundled none of11runtime references. Three accessible December19 ZIP copies were identical, with18members and no NCAAFB-named members. The migration scan covered247outer members and367nested members, with no matches to the three missing P6 runtime pins.

Stored-rating slope/PFPA/Z arithmetic agreed within7.1055e-15 across174and241feature rows. This does not independently validate the SRS fit or original execution. Quote parity matched129events,772prices,516lines,258team names and129listed starts. Two absent BostonCollege–NotreDame moneylines stayed missing.

There were52distinct focused test methods, counted once:13opening,8snapshot,5export,5chronology,8quote,8retrospective and5Week11-source tests. CRC, hash, Decimal-oracle and source assertions are recorded separately. At close, no completed experiment or test suite was rerun. Nine committed result JSONs parsed, seven committed test files contained52methods, and all eight earlier research commits were retrieved successfully.

All eight earlier hourly records completed. No earlier December25-night slot was missing or failed. Older no-update records remain unverified and are excluded. Closing publication is checked separately, without prematurely claiming a terminal runtime status. No full-application-suite, frozen-regression or CI-pass claim is made.

## Closing screen, plan status and next action

A fresh screen found24direct daily-source entries, with dated folders still ending December24. Saved-file title searches forNCAAFB andfootball, restricted to changes after December26 at11:00UTC, returned no exact results. This is a bounded availability check. No additional eligible outcome evidence appeared at close.

B1segmentation, B2spread, B3moneyline, B4totals, B5validation and B8probability/eligibility remain Partial. B6portfolio/sizing and B7promotion remain Pending. N25-4night close is complete upon verified publication. N25-2and broader N25-3remain incomplete.

Blockers carry forward: independent feature/training/quote/forecast possession, original manual writer, distinct P6 runtime and ordered training tuples, Active fit identity, four November2 manifest variants, Week11 producer/status/finalized bundle, Texas–Wake provider crosswalk, ArizonaState–Washington pregame start-change evidence and later postseason finals.

NEXT N26-1 will verify only the13populated November8 ML/total values against original stored fixed-rule inputs and arithmetic. It will preserve all201Unscored statuses, missing values, source variants and eligibility. This is a diagnostic on existing values, with no new forecasts, probability fills, execution certification or repeated performance analysis. New original receipts and outcomes remain independent recovery work.

No user decision is currently needed for that read-only research. Frozen models, Champion/Challenger/Shadow roles, tiers, eligibility, sizing and operational authority remain unchanged. No modeldata import, wager or actual cash result is claimed.
