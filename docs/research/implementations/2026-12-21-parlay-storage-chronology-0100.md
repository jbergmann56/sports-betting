# Parlay validation — 2026-12-21 01:00 CT

Research night 2026-12-20. D1–D5 plan unchanged. Incoming PR #95 open draft, HEAD 0a7855f236d9cde2340eddcea6db2c71416fc8bf, 42 commits, 44 changed files. Original PR #31 closed unmerged. Retrieved opening plan and midnight report; incoming CI both passed (50740050113 path guard, 50740050092 repository contracts).

## D2 / V4.2b / V4.3 — independent storage chronology investigation

Hypothesis: provider-recorded storage dates can corroborate the November 26 archive's internal pregame clocks. Baseline: 252/252 internally pregame, 0 independently authenticated, 21 games and 126 physical side quotes. Read-only Library metadata query for November 26 and local raw-byte materialization of original capture. SHA-256 matches prior pinned archive; 54 members, CRC passed. No outcomes, cash or account data used.

| Metric | Result |
|---|---:|
| Library creation before earliest scheduled tip (minutes) | 127.800 |
| Library last modification before earliest scheduled tip (minutes) | 127.595 |
| Latest scoring to Library modification (seconds) | 194.621342 |
| Scores with scheduled tip after Library modification | 252/252 |
| Games represented | 21 |
| Distinct score IDs | 252 |
| Explicit probability-as-of fields present | 0/252 |
| Independently authenticated predictions | 0 |
| Independently authenticated combined offers | 0 |

Recorded archive creation 2026-11-26 13:52:12 UTC, modification 13:52:24.297351 UTC; canonical score completion 13:49:09.676009 UTC; earliest recorded scheduled tip 16:00 UTC. Lead range using modification 127.595–877.595 minutes. V4_THROUGH2025 and V5_PROSPECTIVE_SHADOW each 126 scores; 114/126 archived quotes labeled corroborated, 12 not current; labels not independently verified. The archive is marked model-generated and no immutable version identifier or timestamp token was returned by Library. Current exact bytes match prior research fingerprint, but the current hash has not been bound to a provider-attested historical version. Therefore stronger storage-metadata corroboration only, not prospective certification. RFC3161 trusted timestamp proof of existence: https://www.rfc-editor.org/info/rfc3161/. GitHub author/committer dates can differ after history rewrite: https://docs.github.com/en/account-and-profile/how-tos/contribution-settings/viewing-commit-details-from-your-timeline.

Separate Drive file, all-sports November 26 feature-replay workbook: metadata creation 13:52:13.875 UTC, modification 13:52:14.114 UTC; one available revision with matching modification time and size 356099 bytes. Readable workbook explicitly uses W-L proxies for college basketball, bypasses the quote-time gate in an isolated scenario, and records unknown bookmaker tick time. Summary 108 games, 1289 model-side records, 21 NCAABB games, 378 NCAABB rows including 126 unscored. Not an exact-byte anchor for the original capture; no new distinct cohort counted. A separate timestamped CSV in Library was found but raw-byte materialization denied for that project file. Default-branch GitHub filename search returned no match. No original combined receipts or external timestamp tokens recovered.

Reproduction (local archive and private storage metadata): open ZIP, read canonical import JSON, map events by event_id to start_utc; compare each unique score_id's event start with Library modified_at; compute min/max of (start_utc - modified_at).total_seconds()/60 and (modified_at - scored_at_utc).total_seconds(); verify SHA256 and zip.testzip(). Executed locally; 252/252 comparisons passed. These are data audit checks, not new regression tests. No original files, raw rows, private IDs or links committed. V3 independence and matched-exposure singles remain baselines. No empirical calibration, dependence, portfolio P&L or cash conclusions.

D1 cumulative replay 158/158, last unified execution 15/158, 9 separate orchestration checks unchanged. D2 advanced metadata corroboration but no certification. D3 blocked, D4 awaiting eligible evidence, D5 pending. Full plan 6/16 complete, 7 partial, 2 blocked, 1 pending. Next D2: investigate independently stored original capture for November 25 (distinct date), or another original frozen sport cohort; require exact source bytes, provider-bound version evidence, known event chronology and feature cutoffs. Avoid re-counting November 26. D1 full-tree execution still pending. No production changes, model promotion, wagering, or private account publication.
