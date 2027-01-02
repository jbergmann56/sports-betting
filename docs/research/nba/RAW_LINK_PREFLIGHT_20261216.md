# Raw quote linkage preflight — December 16, 2026

Objective/hypothesis: determine whether selected pinned quotes link to raw response bytes in modeldata or the known Drive capture archive. Baseline ae02453647bbe31995313bd81b25d376231e3cef; prior chronology and completion provenance reports. Read-only, no outcomes or accounts queried. No model or runtime code changed.

Sources: private Dec14 modeldata SHA256 15c4ef5a8140896148eeddf22aa146b50d8799dbe834639fed63e806e2c7568d; SHA-verified inputs/capture_quotes.csv for the five selected runs that retain it; fetch_attempts and md_source_files metadata. Population remains 59 paired observations / 28 unique games Dec8,10–13 after 31 repeated observations removed using earliest recorded capture, without outcomes/prices. Five capture CSVs cover 26 selected games; these contain four unique source_attempt_ids because two selected slates share a capture. Entire pinned CSV boards were inspected, including nonselected game rows; four is an attempt count, not a game count.

| Attempt | Received UTC | Snapshot UTC | CDN age seconds | Body bytes | md_source_files matching hash |
| --- | --- | --- | ---: | ---: | ---: |
| Dec09 18:13:08 :0003 | 18:13:09.722876 | 18:10:48 | 141 | 364667 | 0 |
| Dec10 04:31:42 :0003 | 04:31:44.303742 | 04:30:52 | 53 | 745460 | 0 |
| Dec12 13:02:52 :0003 | 13:02:54.101200 | 12:56:48 | 364 | 2437872 | 0 |
| Dec13 13:02:57 :0004 | 13:02:59.489073 | 13:02:22 | 36 | 1383597 | 0 |

Full IDs respectively 20261209T181308Z_48c162:0003, 20261210T043142Z_e8266f:0003, 20261212T130252Z_599cd3:0003, 20261213T130257Z_a9dbed:0004. Source hashes respectively e92a98e885585a5c6efdb59261f305af2498258074aac74240d019d53412585c, b940cc50c797a78a1386d5773890b5a8904181841694d4a683bf3aaaf9ff79de, 147ac797f15aa36e8854f24added263e90c3327d00b38c8e7348d69385ede74b, e364f47b1f43b2dac9237e22ab887323b9ae65b460dac38da508d74adf82c46b.

No matching md_source_files entries does not prove missing originals. source_files is a metadata table; no raw/body-named tables found. Thus the next recovery source is original Drive captures, not another modeldata forecast replay.

New recovery: fresh complete listing of known Dec8 capture folder 20261208T155507Z_11d83c (Drive folder 1WGHpTpNd6TjuBYziTWm9Dj0rIgL6u7zz) finds 11 items, no continuation: quotes.csv 3171 bytes (1pshW1bBmr59QYKw8VsuImAHe9t0H3yca), manifest.json 1194, board.json 7087, four body/meta pairs. Relevant league body 1078224 bytes and prematch league body 1080570 bytes. This is located evidence, not a downloaded/hash-verified or admitted capture. Do not claim the two Dec8 games recovered until matching original bytes and provenance.

Validation: Python stdlib read-only query exited 0; five pinned CSV hashes verified; four unique attempts resolve. No fitting, operational tests, raw download or source authenticity validation this iteration. Frozen NBA_R3_20261029, NBA_R4_V27_20261030 and NBA_V3_FULL_MARKET_20261122 unchanged. Wrappers remain uncertified. Prior 26 pregame forecast games and 21 manifest completion inconsistencies unchanged; clock propagation cause already explained. Zero newly admitted OOS games. MAE/Brier/log loss/calibration/EV/return/Kelly/actual cash metrics unavailable, not computed. No prospective performance evidence; checkpoint1 remains retrospective.

Next exact task: download Dec8 quotes/manifest/meta/body model-only files privately, verify hashes and match two selected games; retrieve the four other attempt bodies from known capture folders and compare against hashes above. Then certify feature availability and training/selection cutoffs before outcome evaluation. No user file-location action needed. Public Git contains only this safe report.

Full Plan B: MOD-01 in progress (admission/profitability pending); FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11, SIZE-01–09 pending. Exact open gates: raw bytes/authenticity, Dec8 game linkage, independent scoring cutoff and training/selection provenance. Reporting standard already persisted. PR60 remains draft; no promotion or Plan A/scoring/roles/tiers/sizing change.
