# NFL recovery checkpoint — 2026-11-28
Status: PROVISIONAL_NOT_CERTIFIED. No production or wager authorization change.

## Executed
The ChatGPT-side parameterized replay executed the 11-game, 66-contract November 28 user board: 132 model-contract records, 39 original-rule records, 11 calibrated records, 4 positive research-proxy records. The integrated run generated CSV, Excel and Markdown; all 132 ledger rows matched the preceding replay exactly. Excel ZIP integrity passed. No refitting or tier changes. This does not replace the repository's Nov 10 frozen golden fixture.

## Transfer archive
`NFL_BETSHEET_RECOVERY_CANDIDATE_20261128.zip` — 12,498,741 bytes; SHA-256 `9b63067602a3b3524d8c66200546c9624d01b737a6e21796eb197d819808619a`. Contains 21 hashed source/input/expected-summary files, manifest and run instructions. Archive integrity and all included hashes checked in ChatGPT workspace. Archive bytes are an external transfer dependency, not currently tracked in Git; the exact archive was uploaded successfully to the existing shared migration folder (Analytics/Gambling/migration_files). Obtain it through your authorized Drive access and verify SHA-256 before extracting. No public sharing permissions were changed. No personal account exports or account SQLite. Do not rename as NFL_BETSHEET_AUTHORITY_V1.zip until certified.

Source SHA-256:
- nfl_run_betsheet.py: a37392b16d6cfeeea328dd200e395092738d047a6b63b915c5f5414dd7c2bf10
- nfl_full_market_output.py: 00b8a5f438b02d07bf0f3edefa98b5ffbede390b7c6e0fb720012319078c4622
- nfl_checkpoint_export.py: 7f996251a11fb394b4c07248bcfbb6a00695dce8dade831a16b0bfbbee564936
- nfl_benchmark_checkpoint.py: 3e74907d74400bdaf4c90fdf0aeb9d70b9fbacbc5eb9ecc7a92dffba6867f9dd
- original November 17 runner: 51fea6193dd17adbd1c6dbc5d29610ad2c8e774b2974020e10c4141d431c3f27
- staged history: 2c91c7f767d4cd594c13c60383db85bf65f863806aeabfae89262d587317e156
- frozen slope configurations: 326e78b15462bcd00c38182356a86eb659bea7a8a374510abe5e63a1675dc8bc
- normalized pasted board: fd1a88a42e946594bc735646f6b5321d40759b9b0aaad3c64eec3aec7844dc99

## Reproduction
From the extracted candidate root, with pandas, numpy, scipy and artifact_tool installed:
```sh
python nfl_run_betsheet.py --quotes inputs/quotes.csv --history inputs/history.csv --runner frozen/nfl_score_week11.py --models inputs/models.json --output output --season 2026 --week 12 --push-proxy inputs/research_push_proxy.csv --segment-archive inputs/segment_archive.zip
```
Expected counts in expected/summary.json. Check complete ledger, not just positives.

## Remaining integration
Use existing gambling/models/nfl/rev2_legacy.py and gambling/betsheets/nfl package; integrate candidate through shared scoring contracts and gambling/modeldata, not a competing database or duplicated authority. The candidate uses staged history, source-string parameterization and a research push proxy. Missing probability values remain missing. Current nfelo forecasts, adjusted Kelly inputs, exact cash segment attribution and live feature freshness are not certified. User-pasted odds lack verified quote timestamps. Independent second-slate validation, repo test suite and CI remain pending. Keep this work draft; no model promotion. Real accounts stay external to Git.

## Clean extraction verification (November 28)

- Archive SHA-256 matched the recorded digest; ZIP integrity passed; all 21 manifest-listed files matched SHA-256 and byte length.
- Executed the documented command from a newly extracted candidate directory. The output summary matched expected/summary.json exactly: 11 games, 66 contracts, 132 model records, 39 rule records, 11 calibrated records, four positive proxy records.
- Compared all 132 CSV records to the prior integrated replay: all fields matched except `quote_source` and `feature_scope`, which reflect the relocated input filenames. Thus scoring-value parity passed; byte-for-byte CSV parity did not.
- `python -m unittest test_nfl_checkpoint_export -v` in the local checkpoint workspace: four synthetic exporter tests passed. The GitHub repository-wide test suite, CI and independent second-slate replay remain unverified.

## Second-slate execution and R2 candidate

The November 22 morning archived board (source `NFL_WEEK11_ALL_MARKETS_20261122_MORNING_CT.csv`, SHA-256 `cbded32efc4e549a80006461a9155138dd68c8a189cb3e35c81db8208c68fba2`) exposed numeric event IDs being inferred as integers by pandas, while the CSV join expected strings. The original candidate failed closed with "Unmatched rule record". Fix: read quotes with `pd.read_csv(p.quotes, dtype={'event_id':str})`. No changes to the frozen models, calibration or output arithmetic.

- Week 11: 12 games, 72 quotes, 144 unique model-contract rows, 36 original rules, seven calibrated records, two positive no-push proxy records. No push-proxy file used. Excel ZIP integrity passed.
- Week 12: 132/132 ledger rows exactly equal to pre-fix execution; counts unchanged; Excel ZIP integrity passed.
- R2 archive: `NFL_BETSHEET_RECOVERY_CANDIDATE_R2_20261128.zip`, 12,500,729 bytes, SHA-256 `170f1b5da2e7b17438a34967c71a07c0acb1282ae40e3b8a64b71a877c32c40d`. All 23 manifest entries verified. Stored in the existing shared Drive migration folder, original archive retained. R2 runner SHA-256 `5ef57ce83c0db987bb3360d34d4900941b9176bb3999dbb851b3ff1fe49d88c8`.
- R2 includes normalized Week 11 quote fixture (SHA-256 `032d4b91c6ac8f38d17278235465b12a3fb226179e40c11986926f816e406524`) and expected summary. Clean extraction rerun matched the independent Week 11 replay except relocated quote-source path. Follow the R2 README to reproduce.
- This is a cross-slate execution test, not independent historical model-score parity or live input certification. Both slates are provisional; repository-wide tests and modeldata integration remain open. No change to production authority.

## R3 weekly-feature correction — standalone betsheet workstream

The user deferred SQLite integration and all-sport synchronization to a separate plan. The standalone R3 command retains target-week schedule rows with scores masked, avoiding the frozen feature builder's Oct 27 fallback. The original model files and input bytes are unchanged from R2. The integration patch is `gambling/models/nfl/r2_to_r3_runner.patch`.

Recovery candidate R3 (not production authority): [private shared Drive archive](https://drive.google.com/file/d/1BMOwBhDbstpXWn66ySNZW2xm6bN38iPq/view). 12,505,405 bytes; SHA-256 `3d1cf270fef1ae5aede43562768391fedc6070bdbda20bf6761199465986b311`; 27 manifest entries checked. Runner SHA-256 `f93a87e7c6af1de89a0c2bdf8e090546811be68b9e521bcfaa8fbab648c4ae4b`; packaged cutoff module SHA-256 `0a139a7e7121fdcc6d81fd5cb1561ee14003b813d1be0ab4c23e7bf1368f3a07`. The packaged module is the exact executed local version; use it rather than assuming byte identity with the earlier repository audit module.

Executed both R3 commands on verified R2 inputs. Week 11: 144 ledger records, 39 rule records, 8 calibrated, 0 positive proxy/no-push records (1 positive conditional without push input). Week 12: 132 ledger records, 40 rules, 9 calibrated, 2 positive proxy/no-push records. Compared all 276 rows via exact contract/role/price keys; no probability, conditional EV, or Full Kelly changes above 1e-12 on jointly calibrated rows, but calibrated coverage and rule selections changed. Both XLSX ZIP integrity tests passed. R2 archived outputs remain evidence, not current correct-feature forecasts. Expected summaries, cutoff audits and full comparison metrics in R3 archive. Remaining: verify schedule timestamps, final availability and week completeness; current live chronology, benchmark and sizing inputs remain uncertified. No retraining or promotion. Database work deferred.

## Standalone chronology checkpoint (2026-11-28)

SQLite synchronization remains deferred per user direction. Independent NFL official flex announcements (https://www.nfl.com/news/week-11-schedule-change and https://www.nfl.com/news/week-12-schedule-change) resolve all five kickoff discrepancies in R3; the archived quotes match the revised schedule. The nflverse dictionary (https://nflreadr.nflverse.com/articles/dictionary_schedules.html) confirms Eastern gametime. NFL weekly schedule/results pages (https://www.nfl.com/schedules/2026/by-week/week-11 and https://www.nfl.com/schedules/2026/by-week/week-12) independently confirm all 13 Week 11 stored finals and five additional Week 12 completed results. All 29 Week 11–12 schedule IDs match the history; 23/23 quoted game kickoffs match revised schedule. No original history or quote files modified.

Standalone checkpoint archive: [shared Drive](https://drive.google.com/file/d/1MOfI3lmLRrE0b__c0wfmF7l0iADlR-9p/view), 8,197 bytes, SHA-256 `942e2389c3a49fd42a253e906e3e6399f38c9e9ee7a574c6505f8373d96ff0a2`. Seven manifest entries verified. Contains independent reference CSV (SHA-256 `cad3dc4ae8e4d26036a95bd7f5efec7e48dd8896c6f79f3ba42f55b1230700ba`), standalone gate (SHA-256 `c2e52a58b2d1cb8a516acad3e4354bc12d1975ce1bee590dd20bc6b6823b011e`), nine passing synthetic regression tests, both strict-mode reports, README and manifest. The executable gate is in the external archive, not yet integrated into the R3 runner. Both real R3 boards correctly return exit 2: missing exact quote timestamps and run cutoff, independent Week 1–10 schedule/final coverage incomplete, and no point-in-time final availability evidence. Five newly observed finals are staged in the reference only; no inferred historical timestamps or production authorization. Next: integrate the gate and verified schedule overlay into the standalone scoring entrypoint, preserve a research-only replay path, and obtain time-safe chronology evidence for subsequent weeks. No database work or retraining.

## R4 standalone chronology-gated command

SQLite integration is deferred. R4 integrates the previous standalone chronology audit into the scorer itself. The default strict path writes chronology_report.json and returns exit 2 before scoring on both archived boards. Explicit --research-replay permits only five enumerated missing-provenance blockers; factual conflicts, duplicate/missing markets and post-start or future quotes remain blocked. A passing gate never implies production authorization. The command refuses existing output directories. The schedule overlay copies only verified dates/times and derived weekday for weeks up to the scoring week; original history and all frozen model/input bytes remain unchanged. No scores or timestamps are filled.

R4 archive: [private shared Drive](https://drive.google.com/file/d/1b4uI09sAMYnRlJKktKjmGzVEGP9kAVlR/view), 12,516,546 bytes, SHA-256 `6221ec0964e53d91c50d381380bffe3b18426f9aeb9c9eb3caaee03e42d93d92`; 36 manifest entries verified. Integrated runner SHA-256 `e82e3f300177467e314cbc465100ffa4fd47aaca202b3faf7b3b37be46f1ccfa`; integration module `d66bcb3a48ea859fa971e06c7de633bf89f98ecdc8b0de33f74b1a37743b7c17`. Executed 15/15 chronology and integration unit tests, both real strict-mode exits (reports only), and both explicit research replays. Week 11 144/144, Week 12 132/132 ledger rows exactly equal to R3, team feature JSON and summaries byte identical, Excel ZIP integrity OK. Two and five cumulative schedule corrections applied, zero kickoff discrepancies. New source hashes and all blockers in chronology_report.json; validation evidence under expected/. Archive contains full executable command, not just a design. Current blockers: prior Week 1–10 independent coverage, exact run cutoff, quote timestamps and point-in-time final observations; input gate does not authenticate supplied evidence or certify live freshness. Next: independently reconcile Weeks 1–10 and recover exact observation timestamps, then benchmark/sizing coverage. No production promotion, database work or model refit.

## Weeks 1–10 chronology and archived observation reconciliation

Compared all 150 staged 2026 regular-season games in Weeks 1–10 against transcribed official NFL weekly final-result pages (https://www.nfl.com/schedules/2026/by-week/week-1 through week-10): 150/150 identity/date/final scores matched, no extras or conflicts. Combined with the prior Week 11 audit, 163/163 prior final values match for Week 12. Exact kickoff times of Weeks 1–10 were not verified by this pass. No original R4 files were modified. From the preserved rolling archive's exports/official_game_results.csv and exports/settlements.csv, matched 14 Week 9 final observation records by date, team names, scores, ESPN result link and identical observation/settlement time; all are before the next weekly boundary. Raw named settlement sources are absent in the archive; these are archived recorded timestamps, not authenticated raw receipt evidence. 136/150 prior observations remain missing for Week 11, 149/163 for Week 12. The rolling archive explicitly labels all 72 saved Week 11 quote records NOT_RECORDED_SAVED_2026-11-22_MORNING_CT; all 66 user-pasted Week 12 quotes lack exact timestamps. No other capture's timestamp can be substituted. Run cutoffs still unknown. 

Evidence package [private shared Drive](https://drive.google.com/file/d/1poHq_uHqIcB_8waZBICpvq1AIxpv6m8u/view), SHA-256 `a5cd037519b52ff82d7a2618bd49cd4194fb6aacd2c04a2a6a6c91f59aa536b6`, 10,259 bytes, 6/6 manifest hashes verified; contains exact comparison rows, source URLs, archive member hashes, two executed scripts and reports. This does not clear R4 strict mode. Next: incorporate independent final evidence without upgrading unverified kickoff times or timestamp provenance, then use a separately identified timestamped archived capture for prospective gate testing and continue nfelo/segment evidence. SQLite deferred; no refit or promotion.
