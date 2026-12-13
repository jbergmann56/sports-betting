# R13 byte lineage and Week14 native-ledger candidates — 2026-12-13

## Objective and hypothesis

Recover/authenticate the native Week14 ledger declared by R47 SHA-256 `8fb519760acbe3a471fca99bc4c465b60a99e77475fd4da9be13337b036fcf40`,and inspect its R13 writer/runtime/input evidence. Hypothesis: saved source packages and native outputs can establish the byte chain before any new multiweek performance admission.

**Outcome:** R13 packages,its exact R12 parent,writer contract and two native-named candidates are recovered. Package checksums and code ancestry pass. The requested90-row ledger is still not recovered:the current all.csv is a different100-row revision,and the recovered run receipt describes a different November28 output. No substitute ledger is reconstructed.

Read VERIFICATION_LEDGER_EVALUATOR.md and latest PLAN_B.md first at branch head `2c2a9dac458d60dff8a31318d58eb99bebde157e`. Completed finals verification,ledger integration,earlier model/band scoring and prior source inventories were not re-run.

## Exact sources and scope

Six saved sources were recovered by filename/metadata search,not reconstructed from Git. Current file bytes were read directly. Source hashes/IDs/sizes are recorded in [evidence.json](evidence/20261213_r13_source_lineage/evidence.json).

| Source | Saved ID | SHA-256 |
|---|---|---|
| NCAAFB_RESEARCH_AUTHORITY_R13.zip | libfile_d47bc04203d88191b521455ffa796894 | 5f93116453d6a00c736a375c593bb85c03256424ba68908ab8b51b5f1be9437e |
| NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip | libfile_480e9b6317b48191bbeefbd85cc4f172 | 01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247 |
| import_ncaafb_r13.py | libfile_1fb987e4a5108191932ceeaff130d182 | 0f7f6e21edd914352591c50edc5c4f85a5b6b002538ea766db2326c98f3d1fce |
| NCAAFB_BETSHEET_AUTHORITY_V1_RECOVERY_CANDIDATE_R12.zip | libfile_6037a8e0e698819195295ae7d0725e7e | 9891caaa09e5b20964fa19f0e7ff47d1f97e4e7e04efa68828029c2c1276b437 |
| all.csv,current version17 | libfile_6fbc6808d4c08191ba7801c5effdb078 | d20acb97da50c62afd39ed55f02d887533eda307e93d42e847ae4320bc35e507 |
| run_receipt.json,version1 | libfile_86717dd04af88191b91d02caf7b751f1 | cf4f1b3df74cfabe8125c034ea7ad95471a33636435428c842366347d532aefd |

Include package manifests,static writer code,release declarations and allowlisted native-output provenance. Exclude cash/account/stake/exposure/P&L values from published evidence. Raw packages/CSV are not copied to Git. No importer,scorer,bundled test or archived runtime entrypoint is executed. Source-owned instructions are read as evidence,not treated as authorization to stage imports or switch branches.

## Byte-chain findings

| Check | Examined | Result |
|---|---:|---|
| Full R13 manifest | 150 entries | All match;complete coverage |
| Model-only import manifest | 55 entries | All match;complete coverage |
| R12 parent manifest | 147 entries | All match;complete coverage |
| R13 declared parent versus recovered R12 ZIP | 1 outer hash | Exact match |
| Top-level Python paths R12 versus R13 | 39 files each | Same paths;zero byte differences |
| Importer EXPECTED versus model-only ZIP | 1 outer hash | Exact match |
| Shared full/model-only members | 53 | 50 identical;3 intentionally different data/archive members |
| Recursive native-ledger hash scan | 1216 member instances in22 ZIP-compatible containers | No requested8fb519… match |

The352 manifest comparisons establish consistency of the reviewed package bytes. Recursive scanning includes nested ZIP/XLSX containers through depth3 and105915751 uncompressed bytes;counts include repeated representations,not unique games. This is broader than the prior member-name search,but still not a global search of all saved artifacts or revisions.

R13 RELEASE_AUTHORITY.json explicitly states OFFLINE_RESEARCH_ONLY,production_authorized=false,database_integration=OUT_OF_SCOPE. Its parent hash matches R12 exactly,and all39 top-level Python source files are unchanged. This authenticates the stated code ancestry,not historical execution or market availability.

The model-only package is a sanitized migration artifact,not a byte-identical replacement for the full authority. Its import provenance correctly hashes the original and sanitized nested Week11 archives. Three shared members differ:the multisport quote fixture,normalized board and nested Week11 archive. The provenance note says scoring fields are retained while account/exposure fields are omitted;no new numerical parity replay is performed here.

Its source_authority_sha256 field is9e5e0678171b31fc595a72d8396aa5437259545b1ba044fb0446dddf36fb96bb,which differs from the recovered full R13 outer hash5f931164…. That outer provenance link is not silently resolved by assuming package equivalence. Package-specific hashes and scopes remain distinct.

The saved importer targets ncaafb-r6-recovery,not this research branch,and would run tests and optionally stage files. It is **not executed**. Its checksum constant is inspected independently as text. No import or modeldata receipt is claimed.

## Writer contract and actual receipt mismatch

Static inspection of R13 tools/daily.py shows:
- caller-provided date,week,board,schedule,cutoff,source-observed and output directory;
- declared board_sha256,schedule_sha256 and feature metadata;
- output all.csv and a final run_receipt.json recording output hashes;
- source_authentication explicitly NOT VERIFIED.

A matching native run receipt would strengthen byte/input lineage,but its declared clocks alone would not independently authenticate actual pregame availability.

| Candidate | Date/population | Expected or actual all.csv hash | Interpretation |
|---|---|---|---|
| R47 requested native ledger | Prior source export:9 matchups/90 model rows,Dec4–5 | 8fb519760acbe3a471fca99bc4c465b60a99e77475fd4da9be13337b036fcf40 | Required original,not recovered |
| Recovered all.csv v17 | 10 matchup tuples/100 rows,Dec4–5 | d20acb97da50c62afd39ed55f02d887533eda307e93d42e847ae4320bc35e507 | Different revision;not a replacement |
| Recovered run_receipt.json v1 | DeclaresNov28,420 model rows | 26d06ab6525b52f99b0ad494d21bf18a7f216861e58eaebe80308aa58f760073 | Neither requested ledger nor current CSV |

The receipt is semantically equal to archived daily_R10_execution.json and daily_R11_execution.json. R8/R10/R11/R12 receipt output hashes also identify that older26d06… CSV. Filename similarity does not make it a Week14 receipt.

The current all.csv has20 rows for each retained source label:Champion V2,Continuous V1,Shadow V3,EXISTING-W8PLUS-ML-UNCHANGED and EXISTING-OU-RESEARCH-UNCHANGED. This is source population inventory,not independent model validation. The original frozen identities are preserved;no new model release or probability is produced.

## Newer timing declarations,not certification

Current CSV fields add more precise declared metadata than the previously reviewed workbooks:
- feature_cutoff=2026-11-29T16:00:00Z on all100 rows;
- feature_source=RETROSPECTIVE_FEATURES_ONLY on all100;
- quote_source says user-pasted Bovada2026-12-04 07:49CT,**receipt time,not bookmaker quote time**;
- provider_week14/model_week90 on all100.

These are recovered source declarations. They do not supply an independently verified bookmaker observation clock,feature input receipt or proof of the declared cutoff's availability. The provider/model week mapping is not adopted as a new frozen model-domain rule.

The inherited data/feature_audit/cfb_rebuild_receipt.json separately declares376 rows,Week13,cutoff2026-11-24T00:00:00+00:00 and source_observed2026-11-27T03:50:00+00:00,retrospective=true. Its own scope says later capture,not a pregame freeze. This inherited receipt is not a Week14 feature-execution receipt or a new independent historical clock.

Saved-file metadata identifies all.csv as current version17,modifiedDecember4. Search/materialization supplied that current backing version,not prior-version backing references. No historical version was restored or current source overwritten. Read-only access to the matching older revision,or a separately saved original,is needed before the target hash can be closed. This run does not establish that a prior revision necessarily contains it.

## Method,limitations and decision impact

This is a source/identity audit:hash exact reviewed bytes,validate manifest coverage,compare code byte-for-byte,inspect writer code as text,recursively search package members for the target digest,and compare receipt output hashes against candidate files. There is no comparison baseline for predictive performance;the reference is the exact requested native hash and the recorded parent/import checksum declarations.

The positive result is authenticated package/code ancestry and precise provenance rejection of two misleading native filenames. The outstanding result is the unresolved original ledger/input/execution chain. Hash consistency is not an independent timestamp,causal feature audit,probability calibration or production certification.

No new Brier/log loss,accuracy,reliability,ROI,EV,Kelly,drawdown or actual cash P&L is computed. No new outcomes,performance games or prospective games are admitted. Archived tests/replay receipts are historical declarations,not tests executed this run. Conditional-only estimates and unsupported model/market states remain governed by PROBABILITY_OUTPUT_CONTRACT.md;no margin conversion,p=.5 replacement or eligibility change.

To close the ledger gate,obtain the original matching CSV or a **read-only export** of the matching older version,its matching run receipt,and the receipt-bound board/schedule/features bytes. Then inspect independent quote/feature timing. Do not restore a current file or reconstruct CSV bytes from workbook displays as a substitute.

## Verification and persistence

Read-only assertions passed for all352 manifest rows,complete coverage,parent hash,39-file code equality,import pin,nested archive provenance,receipt/candidate mismatches and source schemas. An independent second complete audit is byte-identical. No repository/application code changed;no new unit/full regression pass is claimed. No bundled source code was executed. Raw financial fields were not exported.

[Allowlisted evidence](evidence/20261213_r13_source_lineage/evidence.json),SHA-256 `1dc34d35a5fda6f21471ee25279ee8b18ffa17b55cab4a468db942e5b3d5eb19`. GitHub readback/checks are inspected after synchronization;no CI pass is presumed.

## Full Plan B status and next unblocked task

| Area | Current status | Remaining scope |
|---|---|---|
| B1 | All6 Partial | championship,bowl,CFP,neutral,early/established,FBS/FCS source-qualified comparisons |
| B2 | Six Partial;tiers Pending | independent comparisons,calibration,pooling,key/SRS/line segmentation,tier optimization |
| B3 | Evaluation,SRS calibration,favorite/underdog Partial;three Pending | independent subgroup validation;odds optimization,coherence,tiers |
| B4 | PFPA evaluation Partial;five Pending | offense/defense,over/under,total calibration,line ranges,tiers |
| B5 | All10 Partial | backtests,walk-forward,OOS calibration,scores,coefficients,uncertainty,stability,prospective,SP+,historical returns need independent breadth/chronology |
| B6 | All5 Pending | adjustedKelly,jointportfolio,correlation,probability uncertainty,drawdown |
| B7 | Pending | independent validation,Champion comparison,prospective evidence,criteria,explicit approval |
| B8 | All8 Partial | broad probability/eligibility separation,Challenger1/2,Shadow,ML,totals,selective policies,common populations;Challenger2 identity unresolved |

The exact Week14 ledger gate remains blocked;R13 package/writer recovery is complete. Historical independent observation/execution receipts,Week13 native timing and newer SP+ snapshot identity remain open. No source substitution,model promotion,bet,operational change or modeldata import occurred.

Next **unblocked** task:independent B4 PFPA offense/defense feature and release-domain inventory using recovered R13 tools/score_all.py,src/sports_platform/models/cfb_features.py,the original nested PFPA rule and retained feature tables. Read source definitions/coverage only;no scorer execution,fitting or authority expansion. Preserve the blocked native-ledger item separately rather than repeating its completed searches. Standing detailed reporting instructions remain intact.
