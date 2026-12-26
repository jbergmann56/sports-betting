# Week11 source and cohort reconciliation — N25-3c

Night beginning December25, December26 05:00 Central checkpoint. Baseline eef182e95c1a0abbd145a9aa0502b6446cd931bd;branch research/ncaafb-plan-b-20261129. PR26 closed/unmerged,historical only.

## Objective and hypothesis
Recover original Week11 outcomes and explain the201-row November8 export's unresolved status before further forecast evaluation. Hypothesis: a saved complete package or finalized-history source can bind this export to a producer/quote cohort. This run is source/status validation with0new performance evaluations;existing completed comparisons remain closed.

## Exact recovered sources
Library title search recovered five files;complete IDs,sizes andSHA256 are in evidence/20261226_week11_sources/result.json.
- Sports-Betting/NCAAFB_WEEK11_ALL_67_GAMES_DUAL_SCORE.csv:libfile_e531b25033708191b89274e283cd6b81,123399bytes,SHAfbe0b2650108bad70777d93d7b6f2c291ecb6792ca2eeea2fd7871641a0ab2f3.
- NCAAFB_week11_complete_dual_score.zip:libfile_b3c1caa636248191ad282b38546fa4cd.
- NCAAFB_WEEK11_COMPLETE_DUAL_SCORE_20261108.zip:libfile_ecdbcfbb84ec8191931ac1d03ea68096.
- NCAAFB_WEEK11_MODEL_COMPARISON.md:libfile_79b150a4ca008191bd61031ecb51d426.
- NCAAFB_WEEK11_LINES_20261108_2131CT.csv:libfile_6c1ca39258e88191bc6e4491b0aab868.

The two ZIPs are byte-identical,1606444bytes,SHA d69c731fe77421e122f95f854298c64cbe2417d3bd0e9fd25b017136ca958fdb,44members each. All44members also exist in prior migration copy;43matchbytes,results/week10_result_provenance.csv differs. The standalone201-rowexport exactly matches prior inspected bytes;no status-corrected variant recovered. The standalone67-rowlines file exactly preserves all its original fields in inputs/quoted_lines.csv;the latter addsCapturedUTC.

Phase7 original Drive source folder1EjKIbX-TRLDBKiAIejngjzfRWLUuugLE contains week11_receipt.json1bciV0jm8xqrnBkmsNGfWRxXdnRe__MVp and week11.json1pHET4wlktf1_EviuZWG4xeLCKAqW3DyO. Recovered1087208-byte body exactly matches receipt SHA5c210586eea4c2883e9b9c380df9f2743c7670a95e65b0fbbd38368491f8358d. Receipt observation2026-12-20T04:43:13.776573Z refers to ESPN college-football scoreboard dates2026,seasontype2,week11,groups80,limit500. This is a later observation,not pregame possession.

## Coverage, method and findings
Join unique numericGameIDs to archived completed events;validate both participants against explicit homeAway labels using prior documented aliases. Compare timezone-aware original listed starts against later source timestamps without replacing either. Preserve201originalUnscoredstates andblankprobabilities. This is an identity/source screen,not a live final re-verification or certified forward result.

| Check | Result |
|---|---:|
| Original target games / market rows | 67 / 201 |
| Receipt-matched scoreboard events / finals | 67 / 67 |
| Target IDs and both participant identities matched | 67 / 67 |
| Listed starts unchanged | 57 |
| Listed starts changed | 10 |
| Changed starts with different local date | 1 |
| Changed-start games with populated probability rows | 2 |
| Rows retaining Unscored—Week11featuresrequireupdate | 201 |
| Original producer execution receipt recovered | 0 |

The date-changing event is401856887. Populated rows affected by start changes are401856858(Baylor–BYU ML) and401862826(FloridaAtlantic–Tulsa total). Preserve these timestamp differences;no hindsight certification. No probability recomputed orstatusrepaired.

## Existing finalized analysis is a distinct quote cohort
The recovered comparison document describes a completed selected7ML/3total analysis and points to NCAAFB_WEEK11_FINALIZED_20261117/. Do not adopt its performance orrepeatit. Its ten selected opportunities were compared only to this export's original contracts:
| Contract screen | Count |
|---|---:|
| Prior report opportunities | 10 |
| Same stored line/price and nonmissing probability | 4 |
| Different price/line or missing probability | 6 |
| Prior report opportunities lacking probability in this export | 2 |

The last row overlaps the six discrepancies. The differences include KansasState ML+300versus+280,California+340versus+400,SanJoseState+370versus+350,andNorthTexas–UTSAUnder77/-112versusUnder76.5/-110. JacksonvilleState–WesternKentucky ML andTexasTech–OklahomaState total have no stored model probability in this export. No values copied from the finalized report to fill those gaps.

The report's original output bundle was not returned by exact-name Drive/Library searches,one broader Libraryretry orboundedmigrationmemberinventory. This does not establish global unavailability. The original execution receipt remains unrecovered. Its prose pregame claims are not substituted for independent receipts.

## Identity, chronology and limits
Historical spread NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028 and frozenchallenger FROZEN-CONTINUOUS-v1-20261023;ML/totals shared. Declared quote2026-11-09T03:31:31Z andfeaturecutoffcompletedWeek10/Nov7. This67-game slate is listed November9–15. Stored probability coverage remains0spread/11ML/2total perrole,all201statusesunchanged. Exact model-score execution,independent pregame feature/training/quote possession,andproducer/exportbinding remain unresolved. Four earlier November2derivedmanifestvariants also remain unresolved. CRC andcopyagreement do not resolve authority.

No new Brier/logloss/calibration/return/prospective oractualcash metrics. PreviousNovember2diagnostic14rows/13games remainsunchanged:Champion/Challenger/marketBrier spread0.237727/0.205415/0.251832(n6),ML0.060228/0.060228/0.053138(n6),total0.297521/0.297521/0.252174(n2). It is retrospective,sparse andnotrerun. Separatepostseason8admitted/25pending/1quarantinedunchanged.

## Validation and decision impact
python3 -m unittest test_n25h_source_audit -v passes5tests,0skips. Tests cover equivalentoffsets,datechangeflagging,naivetimerejection,original-fieldprojection andmissingfieldrejection. Source assertions confirm67identities,10startchanges,1datechange,2populatedaffectedgames and4exact priorreportopportunitymatches. Night52unique focusedmethods,earlier47notrerun. No original archived scorer/fetcher/fitter executed. No fullsuite/frozen-regression/CIpassclaim. Safe sources/code/docs committed andreadbackverified;availableGitHubchecks inspectedafterpublish.

No model/policy promotion follows. Quote/cohort differences explain why the finalized report cannot be applied to this source export. No modeldataimport,privateaccountdisclosure,wagers orcashinference. Freshdaily-root24entriesstillthroughDec24,no newpostseasonobservations.

## Full plan and carry-forward
N25-1savedarchives/chronology/quoteaudits completewithboundedlimitations. N25-3bNovember2diagnostic complete. N25-3c source/cohortscreen complete;67outcomesourced butproducer/status/timingconflictsunresolved,additionalperformanceevaluationheld. N25-2independenttiming/laterobservations open;N25-3multiweekvalidation incomplete;N25-4checkpoint/syncongoing,06:00closepending. B1segmentation/B2spread/B3ML/B4totals/B5validation/B8probability-eligibility Partial;B6portfolio/sizing/B7promotion Pending. Manualwriter/P6runtime/fullorderedtraining/Activefitidentity/Texas–Wake/start-changeblockerspersist.

NEXT N25-4 at06:00:screen only newly saved original timing/outcome evidence,then reconcile openingDecember25plan againstverifiedcommits/results/tests once. Flag missing/failed/unverifiedruns,countoverlappingcohorts separately,andcarryproducer/status/finalizedbundle/manifest/timingblockers forward. Do not rerun completed analyses. No user decision currently required for remaining read-only source research.
