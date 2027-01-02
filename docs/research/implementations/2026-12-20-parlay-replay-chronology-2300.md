# Parlay validation — 2026-12-20 23:00 CT

Research night 2026-12-20; unchanged D1–D5 opening plan. Incoming PR #95 open draft at 817adf739366877d403a728aea53ee7367d4acd9, 38 commits/40 changed paths, all under research; PR #31 closed/unmerged. Opening report retrieved, opening CI verified successful (50725265661 path guard, 50725265772 repository contracts).

## D2 / V4.2b, V4.3 — retrospective archive chronology
Hypothesis: December archive may supply original pregame prediction timestamps beyond the Dec18 candidate. Library search found the private NCAABB B/C archive checkpoint and supplementary replay archive. Drive metadata for both archives matched earlier reported SHA-256 and sizes (27,030,867 and 948,335 bytes); creation times Dec19 03:47:58 and 03:49:46 UTC, respectively, not pregame anchors for Dec5. Supplement actually downloaded to local runtime; outer SHA256 matched provider metadata, CRC passed, 26/26 manifest payload hashes matched, 27 unique members. Primary archive not downloaded this run. Private source links, archive bytes, row records and account/cash fields not published.

Actual local Python 3.13.5 audit of Dec5 replay V4, V5 prediction and opportunity CSVs and reference CSV; no outcome or financial fields used in calculations. Model recorded V4_PRODUCTION_CANDIDATE trained through 2025, NCAABB_V5_PROSPECTIVE_FREEZE_2026. Recovery report says historical results through Nov28, inferred week5, prior ratings; original quote timing unknown. The recorded data cutoff is replay completion, not verified feature availability. No combined-price receipt inspected.

| Metric | Result |
|---|---:|
| Replay V4 predictions | 306 (300 quote timing unverified, 6 unpriced) |
| Replay V5 market predictions | 306 |
| Replay V5 side opportunities | 600 |
| Distinct internal games | 102 |
| Unique V5 game/market keys | 306 |
| Unique V5 game/market/side keys | 600 |
| Reference-game overlap | 102/102 |
| Reference games missing external ESPN ID | 102/102 |
| V5 predictions without quote timestamp | 306/306 |
| V5 rows labeled Pregame frozen | 306/306 |
| V5 rows with recorded tip | 303/306 |
| Score and cutoff at or after recorded tip | 303/303 |
| Missing tip | 3 |
| Recorded scoring lag hours min/mean/max | 23.4955 / 31.1391 / 34.9955 |
| Independently authenticated eligible predictions | 0 |

All rows share 2026-12-07T03:59:43.947305+00:00 score/cutoff. This is a known retrospective replay, not evidence of actual post-tip wagering or proof of leakage into the original model. The pregame label cannot qualify replay timestamps; all rows are excluded from prospective evaluation. Count V4/V5/side views separately, not as independent samples. No new calibration, dependence, actual cash P&L, or empirical return estimate.

New aggregate-only diagnostic committed 40701aee9d003fbc378932e20d2d4a47a7c86c24, locally executed with exact Git blob match 3e1d4c96e43ef2615d39847840f8cab7d0e7e4f0. Reproduce: python scripts/research/parlay/dec05_replay_chronology_audit_20261220.py <authorized-local-supplement-zip>. No new regression assertions; actual archive integrity and chronology analysis executed. Script is specific to this archive layout, not general authentication or a full regression runner.

Public context checked Dec20: https://www.bovada.lv/help/sports-faq/parlay-betting standard push/no action reduces active legs; zero remaining refunds; live SGP differs. No original combined offer recovered. D1 cumulative replay 158/158, single unified run 15/158 unchanged; not attempted again this slot. D2 advanced custody and exclusion, D3 blocked, D4 awaiting eligible data, D5 pending. Full plan still 6/16 complete, 7 partial, 2 blocked, 1 pending.

Next: audit original Nov26 capture from primary archive (prior B/C report records 252 matching internal scores and recorded quote <= score < tip, original bookmaker timestamp unknown). Verify bytes, provenance and independent timestamp anchors; do not elevate report-only counts or retrospective replays. Complete unified regression when all pinned sources can be staged together. No production changes, wager authorization, private rows or model promotion.
