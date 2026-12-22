# Active producer and training lineage — December 22, 01:00 Central

This checkpoint continues the night beginning December 21. The analysis started at 00:55 Central and completed after 01:00. Parent commit 8c8fa28c6272ff38d514131310d38618cc5cf649. The four required research documents were read first. The opening plan remains [NIGHT_20261221.md](NIGHT_20261221.md). N21-2e was its existing final pending task. No plan expansion occurred. PR26 remains closed and unmerged, historical context only.

## Objective, hypothesis and baseline

Determine whether the active packet's exact producer and parent receipts resolve its declared training population and feature construction. The hypothesis was that connected development branches and saved original parent packages could identify the actual source and input populations. Accept exact hashes and explicit representation correspondence. Preserve original bytes and distinguish current audit fingerprints from original runtime receipts.

The previous checkpoint authenticated seven active payloads and the selected native quote response. It retained a declaration of 274 training rows with unresolved producer/history/R1 parents. Existing 119-game and eight-game paired performance analyses remain closed. This run inspects construction and membership without rerunning those comparisons.

## Exact sources and inclusion

The connected branch codex/ncaafb-postseason-challenger-20261220 resolves to immutable commit 2760d8762897afcd1b4c1a14a3cbdf052f8e3bc2. Its complete Git tree identified scripts/research/ncaafb_postseason.py and bowl_candidates.py. The producer text matches active receipt code hash bf5f8972dde480ac1429242c4f2e622bdeb19c4baac09243b174faafdcb2efd2 directly. Candidate text matches pin 289944665c6a16503258bcecc512d8897a0de269278e13210222acfc1fe09e55 under explicit CRLF representation. Retrieved LF bytes remain preserved.

Recovered three exact saved parents:

| Parent | SHA256 |
|---|---|
| History receipt | 5d1f6df9ed21e282c7f95b28acfe560adb426ad3a2d1936c471e60a8e26fff03 |
| Input-run receipt | 3924ef94ae5edc0b343542230dde0f45694ee2dd83a607c327f79f701d9f417e |
| R1 parameters | c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e |

The history parent binds the 12 previously recovered input files, consisting of training.csv, holdout.csv and ten season schedules. Reusing these originals establishes a new active-study parent link. It adds no new games or previously completed probability replay. Exact Drive IDs, source paths and refs are in [source_manifest.json](evidence/20261222_producer_lineage/source_manifest.json). Personal account fields from the input-run receipt are excluded.

Include all 274 training and 119 evaluation rows. Omit 2020 as the original source does. Preserve the 31-game forward population and four exclusions established previously. Schedule targets have week16 and masked outcomes. Prior games have earlier weeks and completed states. Dates and states are archived records rather than independently authenticated past observations.

## New results

| Season | Training targets | Evaluation targets |
|---|---:|---:|
| 2015 | 40 | — |
| 2016 | 40 | — |
| 2017 | 39 | — |
| 2018 | 38 | — |
| 2019 | 39 | — |
| 2021 | 37 | — |
| 2022 | 41 | — |
| 2023 | — | 41 |
| 2024 | — | 39 |
| 2025 | — | 39 |
| Total | **274** | **119** |

All cohort IDs match their respective schedule target sets. All393 targets have completed=False and blank target score fields. All7,373 prior schedule rows have completed states and recorded starts before their cohort cutoff. All393 target starts follow those cutoffs. Train/evaluation ID overlap is zero.

All119 active historical IDs match the original R1 evaluation input population. Six serialized numerical fields per row—SRS, slope, Z, PFPA, total and margin—agree exactly, totaling714 matching cells. The238 recorded away/home last-four-played-week sequences agree with the original schedules. This checks week selection and inherited values, without recalculating cumulative SRS ratings or active slopes.

R1 margin/win parameter arrays equal the active packet's stored R1 arrays exactly. Ordered ID and original R1 input-tuple audit fingerprints are recorded in [result.json](evidence/20261222_producer_lineage/result.json). They are newly derived fingerprints. They are not original active-fit tuple receipts.

## Construction, model identity and chronology

The source identifies NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 with production NO, based on NCAAFB_BOWLS_SRS_PFPA_20261218_R1. It declares separate no-intercept margin least-squares and ridge-logistic win equations. The trend weights are [-0.3,-0.1,0.1,0.3]. R1 uses calendar-week trend values. The active variant uses the last four played weekly rating observations from weeks4–15. A strength-only variant sets the trend signal to zero. This inspection does not execute or refit any equation.

The producer independently checks historical SRS/calendar slope, then preserves the exact serialized R1 doubles before constructing the active training features in memory. It does not archive that full active training-feature ledger. Consequently, the original R1 input membership is now mapped, while the exact original active fit matrix remains unverified.

The historical generator explicitly invokes retrospective feature computation. It chooses a cutoff midway between the final prior start and first target start. Source metadata records completion on December18,2026 at20:04:39.236744UTC, after the historical seasons. Neither masked outcomes nor those synthetic cutoffs establish historical pregame possession.

The current feature cutoff remains December15 22:18:26UTC. Original active quote snapshot remains December20 13:45:26UTC, received13:50:38.607544UTC. Active freeze/seal remain17:56:59.454892/17:56:59.870634UTC. Historical evaluation cutoffs remain December13,2023 06:00UTC, December11,2024 13:30UTC and December10,2025 13:00UTC. Scheduled starts are never used as capture times.

## Validation, interpretation and limitations

Six focused tests pass, including duplicate membership, target-score leakage, prior timing, played-week mismatch and parent/source corruption rejection. Two source syntax parses and a byte-identical deterministic replay pass. No source module was imported. No model fit, probability replay, new outcome verification or paired performance experiment occurred. Broad initial Drive name search returned unrelated metadata, which was excluded. Exact-name searches and branch tree enumeration supplied the actual relevant parents and sources.

Run with the external original layout:
```sh
python -m unittest test_producer_lineage_audit -v
python producer_lineage_audit.py --output replay_fresh.json
cmp result.json replay_fresh.json
```

This is retrospective lineage and synthetic fault-test evidence. It strengthens construction transparency and population identity. It does not establish untouched held-out validation, prospective possession, predictive superiority or authorization. New Brier/log-loss, calibration, confidence intervals, ROI and actual cash P&L are unavailable. Original Champion, Challenger, Shadow, tiers, eligibility, sizing and operational betsheet authority remain unchanged. No modeldata import is claimed.

## Full plan and next task

N21-1 manual writer/normalizer and distinct original P7-linked P6 runtime/full-tuple recovery remain open. N21-2a scoreboard,2b context,2c saved revisions and2d active packet/selected native audit remain complete. N21-2e producer/parent recovery and membership mapping are complete within the limits above. Later authenticated target observations remain open. N21-3 supported incremental evaluation is conditional. N21-4 tests/sync and6AM reconciliation continue.

Broad B1 segmentation,B2 spread,B3 ML,B4 totals,B5 validation andB8 probability/eligibility remain Partial. B6 portfolio/sizing andB7 promotion remain Pending. Independent feature/training/forecast timing andthe Texas–Wake Forest provider crosswalk remain unresolved.

NEXT N21-2f recover exact input-run model_input.csv and features.csv using the newly matched input receipt. Audit the31 forward games' last-four-played-week identities and declared feature cutoff against that original masked panel. If complete inputs permit, perform an isolated fixed-coefficient stored prediction replay with no fitting or model changes. Keep actual active training-matrix reconstruction separate from original execution certification. Continue checking for later saved scoreboard observations independently. No user decision is required for this source work.
