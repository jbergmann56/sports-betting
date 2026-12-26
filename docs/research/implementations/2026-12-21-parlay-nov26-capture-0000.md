# Parlay validation — 2026-12-21 00:00 CT

Research night 2026-12-20; unchanged D1–D5 plan. Incoming PR #95 open draft at 516355f0ef7b4244ea41d04fe1ec2f03d24442cb, 40 commits/42 changed paths. Previous report retrieved; previous CI successful (50732390109 repository contracts; 50732390217 path guard). No new production changes.

## D2 / V4.2b / V4.3 — original Nov26 capture audit

Hypothesis: original Nov26 archive provides better internal chronology than Dec5 retrospective replay. Primary private Drive archive search by name returned no result this slot; recovered the standalone original NCAABB_CAPTURE_20261126_USER_PRICES.zip from authorized Library instead. 16,927,567 bytes, SHA256 matches independently recorded earlier B/C checkpoint (4f13961698b75b741698977ae643e334c61f7af68774d5913eb0112c7575b767). 54 unique members, CRC passed, no absolute/traversal names. No original bytes, raw prediction rows, private links or account fields committed. Read-only local Python 3.13.5 analysis of canonical import, referenced source hashes, archived V4 input and V5 prediction CSV clocks and scoreboard manifest. No outcome or cash fields used; no models rerun.

| Metric | Result |
|---|---:|
| Physical games | 21 |
| Physical side quotes | 126 |
| Internal score rows (V4 126, V5 126) | 252 |
| Unique IDs and exact score/quote identity, side, line, price and recorded observation clock | 252/252 |
| Source manifest hash matches | 4/4 |
| Quote source hash matches | 126/126 |
| Score source hash matches | 252/252 |
| Recorded quote <= score < scheduled tip | 252/252 |
| Score rows missing explicit probability-as-of clock | 252/252 |
| Quotes labeled contemporaneously corroborated | 114/126 |
| Quotes labeled not current | 12/126 |
| Corresponding score rows with corroborated quote label | 228/252 |
| Scoreboard manifest recorded retrieval no later than observation | 26/26 |
| Independently authenticated predictions | 0 |
| Independently authenticated combined offers | 0 |

Recorded quote observation 2026-11-26T13:48:17.659915Z; canonical score completion 13:49:09.676009Z, lag 52.016094s; scheduled tip lead 130.839–880.839 minutes. Original bookmaker issuance explicitly UNKNOWN. V5 raw 63 market rows share quote clock above and scored/data cutoff 13:48:31.724697Z (14.064782s after observation, 37.951312s before canonical completion). V4 rating as-of Oct31 2026 and max contributing rating-result date Apr7 2026 across all 21 games; recorded scoreboard retrieval times are not independent availability receipts. V4_THROUGH2025 has 63 selected-side rows sourced from V4_scored_markets.csv and 63 other rows sourced from V5_opportunities.csv; V5_PROSPECTIVE_SHADOW all 126 from V5_opportunities.csv. Preserve that distinction; hashes establish file linkage not independent row-level probability reproduction or authentication. Corroboration status is archived label, not fresh independent bookmaker price verification. Multiple models and sides share games/quotes; not 252 independent samples.

Baseline Dec5 V5 replay: 303/306 recorded scores at/after tip, 3 missing tip. Nov26 internal chronology is stronger but still not prospective-certified; missing external timestamp anchor, explicit probability-as-of field, original bookmaker issuance and genuine combined offers. No empirical calibration, dependence, portfolio-return or actual cash P&L result. V3 independence and matched-exposure singles remain comparison baselines. Public rules checked Dec21: https://www.bovada.lv/help/sports-faq/parlay-betting standard pushes/no-action reduce legs; live same-game product differs. Public promotional listings not qualifying standard combined quotes.

Reproduce: python scripts/research/parlay/nov26_capture_audit_20261221.py <authorized-local-original-zip>. Executed locally, source committed d0b78c3440a3e2fe87d3f401636d0c793106103f, exact local/remote Git blob 60eeb37444ac1a09158f6c53d9ac9bafa44f3418. Archive-specific diagnostic not a general authenticator. No new synthetic regression assertions. D1 cumulative independent replay 158/158, single unified execution 15/158, separate 9 orchestration tests unchanged; no duplicate execution this slot.

D1 partial; D2 advanced original source linkage and internal chronology; D3 blocked; D4 awaiting qualified evidence; D5 pending. Full plan remains 6/16 complete, 7 partial, 2 blocked, 1 pending. Next: inspect earlier independently dated Library/Drive revisions or external timestamp receipts that bind exact Nov26 prediction bytes before tip; if missing, move to independently frozen newer cohort candidates, not further counting overlapping archive copies. D1 full-tree unified execution remains outstanding. No wagers, promotion, production scoring modifications or private account publication.
