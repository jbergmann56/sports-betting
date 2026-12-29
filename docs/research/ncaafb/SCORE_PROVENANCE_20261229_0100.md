# 01:00 checkpoint · night beginning December 28, 2026

December29 2026, 01:00 America/Chicago. Work began00:56. Resume verified HEAD af5d21b83f510966ce608aef40c2232c5721da9c. Required evaluator, latest PLAN_B final pending task, probability contract and reporting instructions read first. PR26 remains closed/unmerged. Opening plan retained across midnight, with N28-2c preanalysis recorded before analysis in evidence/score_provenance_preanalysis_20261229_0100.md.

## Priorities, objective and decision rule

1. N28-2c trace final-master score-repair origin and the211remaining forecasts through original repair/audit artifacts. Hypothesis is that the52midnight score additions came from a distinct postseason repair and a saved fixture overlay can supply explicit row/fixture/score lineage for some remaining cases.
2. N28-3a remains open for the Dec27 receipt/ESPN snapshot. Prior retrieval failed through exact search/full-text/children/folder reads; no new pointer warranted repeating it here.
3. N28-4 test new code, publish aggregate evidence and refresh the existing Page. Close remains due06:00.

Baseline1728/1939distinct historical forecast records covered by source scores at midnight,206missing-score and5conflicting-score records. Acceptance requires original source hash, exact original row identity and line binding, complete mapping for every matching source row, and one event ID/score pair. No row-order choice between conflicting finals. Expected deliverables are reproducible provenance code, aggregate JSON, focused tests, report and current Page.

## Original source recovery and provenance

Listed all61saved Gambling items created Sep11UTC, no next cursor. Recovered10selected original repair/master/status artifacts and3targeted fixture/calibration references through supported Library transfer; all succeeded. Kept football-only analysis. Also searched original NCAAFB Model/Data Clean historical material by exact final-master filename/date. Retrieved dated discussion stated182unique2024weeks13–15FBS-v-FBS games still lacked scores at the time. That statement is historical context, not the count of this run’s selected forecasts. Exact originating chat titles remain unconfirmed.

Source-version inspection showed the earlier complete-master variants and2023SRSrepair versions still have258missing/5conflicting selected records. The separate NCAAFB_DB_POSTSEASON_REPAIRED_BASE.csv, saved Sep11 04:50:50UTC, contains unique scores matching all52midnight additions. NCAAFB_POSTSEASON_MODEL_DATA_REPAIRED.csv was saved04:50:48UTC; final audited master05:33:22UTC. Metadata order plus identical row-level values supports a source-consistency link, without proving execution lineage or original external score retrieval.

New required source pins are:
- NCAAFB_DB_POSTSEASON_REPAIRED_BASE.csv SHA256 f83f4064befbb026ce63a0f1e4cbcd144ac5df27687b2f41c4802cdbc5f4cc2e.
- NCAAFB_HISTORICAL_FIXTURE_RECONCILIATION_20261118.zip SHA256 285871d69b705dfeabc0e49779844887e36d520ae55084f5752a3c5c8cf1972e.
- Its original inputs/02-NCAAFB_DB_CLEAN-3-.csv matches previously verified271b7290340747a5501a18728620de9485873a2922579852f944ecdef7272d23.

The aggregate JSON records six complete file hashes, including the original early/late forecast exports, score-updated master and final audited master. No private account data or source records are published.

The Nov18overlay was previously researched for fixture recovery. This run does a new exact join to the excluded August forecast records; prior finals verification itself was not repeated or counted as new work. SOURCE_ROW_FINAL_SCORE_CROSSWALK.csv supplies original row number, source labels, event ID, published date/type/week, original/verified scores, orientation and source URL. Verified749overlay row identities and4572original-to-score-updated key/line positions. Source-row numbering is the original script’s enumerate(raw,2), explicitly checked.

## Archive gap and scope

Initial strict manifest verification stopped because sources/sdv2024_release.parquet is absent. Diagnosed the archive:27listed source members are present and all27hashes match; one Parquet member is missing. Recorded the gap in JSON. The available pinned sdv2024.csv and ESPN score JSON members remain present. Used the stored crosswalk and exact input binding for retrospective linkage only. No claim that the entire source manifest is complete, that absent Parquet bytes were recovered, or that independent pregame possession is verified. No original archive code was executed.

Also recovered NCAAFB_LATE_SEASON_CALIBRATION_RECONCILIATION_20261023.zip as a next lead. Its documented source-score table is a candidate for the remaining cases. No rows from that candidate were admitted in this run.

## Method and new results

Use the same early2022/2024 and late2021/2022/2024 exports. Keep prior early2025 out of counts and retain archived postseason week90–92. Collapse exact key/side/line/probability/return repetitions. Reproduce the prior263excluded records, attribute the52already repaired records without rescoring them as new, and apply the stored overlay only to the211still unresolved at midnight.

For each forecast, all source rows with exact season/week/away/home and away line must have a crosswalk record. Require one event ID and one finite score pair. A partial or ambiguous mapping stays unresolved. Selected-side margin uses away−home+awayline and reverses sign for home selections. Zero is PUSH. Compare return signs only, without cash calculations or generating probabilities.

| Prior unresolved cell | Forecast records | New overlay links / keys | Still incomplete |
|---|---:|---:|---:|
| Early2022 | 1 | 1 /1 | 0 |
| Early2024 | 4 | 4 /4 | 0 |
| Late2024 | 206 | 63 /50 | 143 |
| Total | 211 | 68 /55 | 143 |

All five source-score conflicts now have stored event/score crosswalk links. Their archived grades agree with those linked scores. The late2024links reveal32win/loss reversals and4pushes. Some forecast records share game keys. Do not add55to a previous unique-game total.

| Newly linked cell | Archived W–L–P records | Overlay W–L–P records | Reversals | Push additions |
|---|---:|---:|---:|---:|
| Early2022 | 1–0–0 | 1–0–0 | 0 | 0 |
| Early2024 | 2–2–0 | 2–2–0 | 0 | 0 |
| Late2024 | 38–25–0 | 37–22–4 | 32 | 4 |
| Total | 41–27–0 | 40–24–4 | 32 | 4 |

Of32reversals,15wins become losses and17losses become wins. Three wins and one loss become pushes. Remaining32newly linked grades agree. Overall retrospective score/link coverage1728→1796of1939,89.12%→92.63%, +3.51percentage points.143forecast records remain unmapped completely. All52midnight additions match the earlier postseason base. No new December outcomes or probabilities were added.

## Decision, uncertainty and fixed baseline

Original archived labels still require explicit verification before historical benchmarking. These links improve retrospective provenance but do not certify original training membership, untouched held-out status, feature availability or forecast timing. No sampling interval is attached to finite-file linkage counts. Selection/missingness and multiple records per game prevent interpreting record-level counts as independent performance. New Brier/log-loss, calibration, predictive superiority, portfolio return and actual cash P&L remain unavailable.

Frozen December cohort34games/204contracts, Dec21 2026–Jan3 2027,10admitted/23pending/1quarantined, change0. P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1;P7 NCAAFB_P7_JOINT_TILT_20261219_V1. Declared feature cutoff Dec15 22:18:26UTC, manual quote Dec20 03:41:49UTC, P7score04:48:28.347240/seal04:48:29.002828. Active NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 has separate quote13:45:26/freeze17:56:59.454892. Independent clocks remain unverified.

Prior n10decisive Brier P6/P7/market all unchanged:ML0.240552/0.241449/0.180895,spread0.338015/0.342881/0.246815,total0.225356/0.231722/0.248936. Prior P7−market spread+0.096066 nominal95% interval[+0.006843,+0.195727]. All prior P7−P6 intervals include0. No promotion supported.

## Tests and checkpoint

Five new unit tests passed, zero skips, covering changed row order/identity, duplicate overlay row, partial matching-row coverage, ambiguous event ID and bound score extraction. Real-data checks pass27source hashes,749overlay row identities,4572input key/line positions and52postseason-base comparisons. Those are integrity/consistency checks, not new games or independent finals. Prior14nightlyunit tests and interactive6were not rerun. Distinct nightly unit-test count is19.

Reproduce using PYTHONPATH=. python scripts/research/ncaafb_score_provenance.py . with original files in the relative paths recorded in that script. Run python -m unittest discover -s tests -p test_ncaafb_score_provenance.py -v. Aggregate JSON is evidence/score_provenance_20261229_0100.json. Original sources remain immutable.

| Plan item | Status / remaining work |
|---|---|
| N28-1 | Original audit inspected; BYU board alias open |
| N28-2c | Bounded provenance/overlay join complete;143forecasts and one archive member remain unresolved |
| N28-2 | Original fit/runtime/quote/chronology evidence open |
| N28-3a /N28-3 | Dec27receipt/source unavailable; new-only final validation pending eligible originals |
| N28-4 | 01:00checkpoint recorded;06:00close pending |
| B1 segmentation | Partial, stage/identity work open |
| B2 spread | Partial, label provenance advanced; tier validation open |
| B3 moneyline | Partial, price/coherence/tier work open |
| B4 totals | Partial, range/side/calibration open |
| B5 validation | Partial, exact training membership and independent timing open |
| B6 portfolio/sizing | Pending |
| B7 promotion/release | Pending |
| B8 probability/eligibility | Partial, supported-source coverage open |

Blockers include143unmapped forecasts, missingmanifestParquet, original postseason external-source/fit receipt, Dec27snapshot/receipt, manual quote writer/digest, threeP6runtime identities, ordered415P7tuples, Activefit, independentchronology, fourNov2variants, Week11finalbundle, Texas–Wake/BYUcrosswalks, quarantined01:30/01:40UTCstart and latereligiblefinals. No user input needed. No model changes, promotions, wagers, operational tiers/eligibility/sizing changes, private account disclosures or modeldata import claims.

NEXT N28-2d inspect the recovered October23late-season score-source table and its original audit code for exact identity/line binding to the143remaining forecasts. Require explicit source/fixture attribution; keep partial or ambiguous joins excluded. Independently pursue new receipt-bound December evidence when a new pointer appears. Preserve the December28night and previous completed-night summary.
