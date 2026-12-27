# Producer receipt lineage — December26 night, midnight checkpoint

N26-2a resumes branch research/ncaafb-plan-b-20261129 at6584914da5135f45b9c44db78d60c733e2f2f804. Keep the December26 night identity across midnight. PR26 is closed/unmerged and historical only.

## Objective and hypothesis

Test whether newly saved primary, daily and archive receipts provide exact original-runtime or source pointers. The baseline already has10postseason finals,23pending games and one quarantine, plus13passed focused tests this night. Hypothesis: receipt links can clarify producer lineage without certifying an older execution from a current implementation. This run performs source research only, with no new probabilities or performance evaluation.

## Sources and scope

Read the required evaluator, latest PLAN_B, probability contract and reporting instructions first. Sources belong to saved run20261226T063139Z_8e552d69, folder1Yh02DA6zrZKPoN3yYnzbeC8G1aoUDxeb.

| Receipt | Drive ID | Bytes | SHA256 |
|---|---|---:|---|
| primary_receipt.json |1vcTS2nI7LqAMytPKS1LWrC8Egl_PJODK|2545|b94e15626e52497d2b4b05bc5f2242ff93c653d43e89273273b043e6c7e06da5|
| daily_betsheet/receipt.json |10lOAdOYbj7xQek0pcvtychheU7JIzaYB|5355|f92c28846326bdb0518fad53f6bbaf77eac5250583d38104f748e5f5393c2072|
| run_archive.json |1VLJkQFt-uBO2AwtvqLWP3SibirWGjOua|10192|9c7814cddf6e8a5dbd7d8b7a6043461cd39580edb672493d64b739c0a6de1a3e|
| run_receipt.json, recovered earlier |1j9L270vgFX1Wt7T9HQHNyzBn9F74Kl1W|4876|197e8e8e7ebd0105d4c7e1da61b2611ec533d4a321c2dc6c355bcdefb36e6ece|

Only selected receipt metadata, code fingerprints and source references are retained in Git. No account artifacts, quote payloads or operational output tables were retrieved for this audit. The archive lists63entries, but private account references are omitted from saved evidence.

Read-only Git comparisons used main atb08f6ca9811f500228a399fe3df498320abe4e81. Four paths were inspected:gambling/betsheets/ncaafb/morning_report.py,gambling/scoring/pricing.py,scripts/research/ncaafb_p6.py,and scripts/research/ncaafb_p6_report.py. Path-history queries were bounded to30entries per path and commits at/before2026-12-26T06:32:01UTC. They returned5/1/1/1versions, eight total. No operational branch changes were made.

## Method and results

Validate byte sizes and SHA256 for the selected receipt payloads against the archive index. Check primary-to-parent, daily-to-parent and primary-to-daily links. Compare the primary implementation pin with daily morning_report.py. Match each primary output reference at its explicit run-root or daily_betsheet path against the archive index. Output payloads themselves were not downloaded.

| Check | Result |
|---|---:|
| Selected primary/daily/parent payloads matching archive pins |3of3|
| Parent/daily/report-implementation links |All pass|
| Primary output references matching archive index |14of14|
| Current main files matching selected daily code pins |0of4|
| Pre-seal path-history versions matching selected daily code pins |0of8|
| Original historical P6/P6-report runtime pins recovered |0|
| New model or performance scores |0|

The initial output-reference lookup assumed every output was nested under daily_betsheet. analysis_report.md is recorded at the run root. The auditor was corrected to inspect the two explicit recorded scopes, without changing source bytes or inferring payload integrity from filenames. All14references then match.

The code comparisons hash fetched UTF-8 Git content. They identify differences in the inspected versions; they do not establish global source absence. The eight historical candidates also match neither the historical frozen P6 pin37fe1feb9b15569f01e3159ea5cfd0d3576f2b4ca903e5612d3eb741b590a34c nor frozen P6-report pin07c4412a51b04d796907192d6a6271199145493df2c769d4511214f0d3ba2020. Those historical pins are distinct from the daily receipt's own P6/P6-report pins.

The daily receipt references the known P6 parameter artifact916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461. That equality supports parameter-artifact identity only. It does not establish identical source code, caller construction, training tuples, original execution or pregame possession.

## Recorded chronology and identity

| Declared event | UTC |
|---|---|
| Source observed |Dec26 06:31:40.852680|
| Primary selection |Dec26 06:31:47.564119|
| Parent score |Dec26 06:31:51.592794|
| Daily score |Dec26 06:31:55.213437|
| Published |Dec26 06:31:59.345171|
| Archive sealed |Dec26 06:32:01.068378|

These clocks are internally ordered. Receipt statements are not independent attestations of file existence or runtime at those times. Scheduled starts were not used as observations.

The receipt declares feature cutoffDecember15 22:18:26UTC and references P6/P7 parameter hashes. No model release is promoted or changed. Frozen postseason releases remainNCAAFB_JOINT_ANALOG_P6_20261219_V1 andNCAAFB_P7_JOINT_TILT_20261219_V1, with original manual quotesDecember20 03:41:49UTC and P7seal04:48:29.002828UTC. ActiveNCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 retains its separate13:45:26UTC quote and17:56:59.454892UTC freeze. A later daily receipt cannot retrospectively certify these original executions.

## Decision impact and unchanged analysis

The new result is a validated receipt-dependency chain and an exact list of unresolved code fingerprints. Fourteen archive-index matches are reference checks, not fourteen verified output payloads. There is no new statistical calibration, held-out/prospective performance, return, sizing or actual cash evidence.

The10-game recorded-lock Brier baseline remainsP6/P7/market:ML0.240552/0.241449/0.180895,spread0.338015/0.342881/0.246815,total0.225356/0.231722/0.248936. Those results were not recomputed. P7spread-minus-market remains+0.096066 with nominal95% interval[+0.006843,+0.195727],subject to the existing small-sample/timing limits. The independent historical November2diagnostic remains separate and closed.

## Tests and full plan

python3 -m unittest test_n26_producer_audit -v passes5tests,0skips. Tests verify exact binding, hash and size corruption rejection, duplicate archive-path rejection and timezone-aware clocks. Separate assertions validate the3receipt links,14reference matches and0bounded code matches. This night now has18distinct focused test methods;earlier13were not rerun. No archived scorer/fitter/fetcher executed. No fullsuite/frozen-regression orCI-pass claim. Safe code/tests/evidence/docs are published,Gitreadback and available checks inspected afterward.

N26-1fixed-rule audit complete. N26-3a two-game incremental scoring complete. N26-2a bounded receipt/source-pointer audit complete,original-runtime/chronology recovery still open. N26-3further validation awaits new supported evidence. N26-4checkpoint/sync ongoing,December27close pending. BroadB1segmentation/B2spread/B3ML/B4totals/B5validation/B8probability-eligibility Partial;B6portfolio/sizing/B7promotion Pending.

Blockers remain original manual writer,P6 runtime/full ordered training tuples,Active fit identity,independent feature/quote/forecast possession,four historical manifest variants,Week11producer/status binding,Texas–Wake crosswalk and quarantine timing. The December26source folder still contains only the previously recovered run.

NEXT N26-2b inspect the current P6 input manifest and caller references at the pinned main commit,read-only. Follow exact original dataset/runtime/ordered-input pointers,with source hashes checked before any adoption. Keep current-source definitions separate from original frozen execution. Continue new-only saved-outcome screening independently. No user decision is required for this bounded recovery.


## Follow-up correction — December 26 night, 01:00

[Explicit serialization audit](INPUT_SERIALIZATION_AUDIT_20261227.md) explains the archived manifest's LF/CRLF difference and reproduces four daily implementation pins using CRLF candidates at exact inspected Git versions. The earlier 0/8 raw fetched-UTF8 comparison remains an accurate raw-byte result, but must not be interpreted as unresolved content identity for those four selected daily paths. Original evidence is retained. None of the three distinct historical P6 runtime pins or independent execution/possession evidence is recovered by this follow-up. No performance results changed.
