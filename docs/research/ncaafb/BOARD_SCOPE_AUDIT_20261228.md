# Saved board and cohort scope — December 28, 2026
Night beginningDecember27; N27-2d. Reads/analysisDecember28 04:56–04:58CST; baseline [a01af27](https://github.com/jbergmann56/sports-betting/commit/a01af27c4e50938ef94a2cac7c1ec8b49a78abaf). Original openingplan b53e0baa48a9183d8d52476576e7534a5d7c8ee0 unchanged. PR26closed/unmerged,historicalonly. Required evaluator,latestPLAN_B,probabilitycontract/reporting instructions read first.

## Objective, population and method
Hypothesis: saved05:30run board/cohort explain35vs34coverage and contain manualquote timing evidence. Baseline priorcheckpoint confirmed distinctR13receipt35games/350modelrows versus frozenP7 34games/204contracts, but board/provenance uninspected. Recover original2payloads fromconnectedDrive, compare exactreceiptSHA pins, joinboard/cohort byreference_id with exactaway@home strings, inspectESPNcoverage andevent/reference discrepancies, preserveexcluded/unresolvedstates and examine availabletiming/sourcefields. No freshbookmakerrequest, featuregeneration,fit,scoring,probabilityfill oroperationalchange.

Scope is archived2026postseasonboard35rows, cohort48candidate rows; frozenP7reference34physicalgames/204contracts December21,2026–January3,2027. Includealllistedconfirmedrowsforcoverage diagnostics;exclude9started/special and4unresolvedrowsfromlistedboardpopulation. Extraeventnotaddedtofrozenroster. A matchedID is presence,notindependentlyverifiedidentity orquoteavailability. Noaccountpayloadread.

## Exact sources and integrity
Savedfolder1WCcGdfuVYRAxDPZ8jq85zMY5LTTevc78, capture20261220T053024Z_ccbee9.
- board_input.json Drive1-NzDNavJ2p6KHKii4Eq1RMHinYh_QBJQ,17627bytes,SHAad5b1760ea0a0a3c12587b5314770343f9521b14ec70b0f96a74df9b593b9c4c.
- cohort.csv Drive1fcjH1lHw-616U3vQy7DcMt_DeJwa4Vot,3595bytes,SHA1bc4d982f95745799913ecbc7204a13df23fd7005224804f9b47b7c17d9e958f.
- Reusedrunreceipt4732bytes,SHA613e0d0b2abe427863593daaa0063e57c4aa0f282fb906feb456b308c81422a6,bindsbothrawfilepins.
- ReusedoriginalpackageSHA723d7bebefb36a530bff28aacda27a7eb09656ed65da8b26fcac863cd95173c5 andlockc469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b;forwardhashcheckedbeforefrozenIDcomparison.

## Numerical findings
| Population/check | Result |
|---|---:|
| Boardrows/unique references | 35/35 |
| Cohortcandidate rows | 48 |
| LISTED/CONFIRMED | 35 |
| NOT_LISTED/EXCLUDED_STARTED_OR_SPECIAL | 9 |
| NOT_LISTED/SCHEDULE_UNRESOLVED | 4 |
| Listedrowswith exactboardreference andname match | 35/35 |
| FrozenP7ESPNIDspresent/missing | 34/0 |
| AdditionalESPNIDs | 1 |
| ListedcohorteventIDequalsboardreference | 34/35 |
| Rowswith manualintake/quote-capturefields | 0/35 |
| Newly adoptedforecasts/eligibleoutcomes | 0/0 |

Extraevent401874299,MiamiFlorida(#7)@Utah(#2),reference34683635,scheduledDecember30 18:30CT. It explains35vs34coverage;scheduledtimeisnotquoteobservationtime. NoP7probabilityiscreatedforthisgame.

BYU(#8)@Georgia(#1),ESPN401874342,islistedwithreference34935995butevent_id35146798. Thisis anunresolvedcrosswalk inthissavedcohort,notproofthatfrozenP7forecasthaswrongidentity. NoIDrewrittenorforecastinvalidatedfromthisevidencealone.

All35boardrowsdeclarethesamearchivedBovadaAPIURL in source field. Nonecontains quote_as_of,observed,captured,received,manual-intake or equivalentcapturefield. Theendpointstringdoesnotestablishwhetherdatawaspastedmanuallyorcollectedautomatically. Manualprovenance remainsunverified; no liveendpointwascalled.

Receiptdeclaresfirst/lastquoteDecember20 05:27:39UTC,sourceobserved05:30:19.212298,score05:30:31.354565. Quote→source160.212298sec is aninternaldeclarationcomparison,notindependentpregameevidence. Receiptquotes_sha2567d075e52be9fb7fda7a95902e9ba031f6a20bf98c0f7e5841680a30134af8220 differsfromrawboardpin;noneof8explicitJSONserializations(sortkeys×compact/defaultseparators×trailingnewline)reproducesit. Exactquotesdigestinput/writerunknown;thisdoesnotestablishcorruption.

## Version, cutoffs and unchanged performance
P6 NCAAFB_JOINT_ANALOG_P6_20261219_V1;P7 NCAAFB_P7_JOINT_TILT_20261219_V1,frozen. DeclaredfeaturecutoffDecember15 22:18:26UTC,manualquoteDecember20 03:41:49UTC,P7score04:48:28.347240/seal04:48:29.002828UTC. InspectedreceiptR13_2026_BOWL_RESEARCH_V1 isseparatescope;its05:27quoteisnotadopted. ActiveNCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 retainsseparate13:45:26quote/17:56:59.454892freeze. Historicalfeature/training/quote/forecastavailabilityremainsunverified.

Freshsaved-source screen31dailyrootentries/latestDecember26/twoknownruns063139and133003,noDecember27/28datedchild ornextpagetokens.0newruns,0newadmissions;10admitted/23pending/1quarantined unchanged.401874411timingquarantineretained.

Earlier n10 decisiveBriers,reusednotrecomputed:
| Market | P6 | P7 | Same-quote market |
|---|---:|---:|---:|
| ML | 0.240552 | 0.241449 | 0.180895 |
| Spread | 0.338015 | 0.342881 | 0.246815 |
| Total | 0.225356 | 0.231722 | 0.248936 |

PriorP7minusmarketspread+0.096066,nominal95%[+0.006843,+0.195727];allP7minusP6Brierintervalsspan0. Newcalibration/error/returnmetricsunavailable;noprobabilityanalysisorneweligibleoutcome. Presentworkisretrospectivesource/scopeaudit,notheld-out/prospectivevalidation. Syntheticunitfixturesarenotmodel-performanceevidence. ActualcashP&Lnotanalyzed/inferred.

## Tests, changes and decision
Research-onlyauditorand4newfocusedmethods:scopewithouttimingcertification;extra/missingIDswithoutcohortexpansion;duplicate/missingboardreferences;name/missingIDrejectionandexplicitreferenceconflict. Final4/4pass,0skips;realdataauditpasseswithunresolvedmappingexposed. InitialrealdataexecutionrejectedassumingallreferenceIDsequal eventIDs;inspectionidentifiedBYU–Georgiadiscrepancy,thenauditorchangedtopreservetheconflictwithoutadoptingit. Fourmethodsrunbefore/aftercorrectioncountonce. Night31unique methods,prior27notrerun,previousnight43excluded.

Safecode/evidence/inventory/report/planupdatespublishedtobranch;exactsevenfilereadbacks,HEADandGitHubpush/PRworkflow/statusavailabilitycheckedafterpublication.ReportactualresultsratherthaninferCIpassingfromemptylists. Noexistingexperimentrescored. FrozenChampion/Challenger/Shadow,tiers,eligibility,sizing,operationalauthoritypreserved;probabilitysupportremainsseparatefromeligibility;nomodeldataimportclaimed.

Decision:35vs34differenceexplained;manualprovenance/quotedigestinputstillunresolved,andnewBYU–Georgiacrosswalkrequiresseparateevidence. Nooperationalorvalidationpopulationexpansion.

## Full plan and blockers
N27-1original415year2023P7tupleexport/trainingSHAunresolvedafterdocumentedboundedsearches;nofeaturereconstruction. N27-2partial:originalsnapshot/boardbindingscomplete,independenttiming/runtime/manualwriter/quotesdigestidentityopen. N27-3partial:new-onlyeligiblevalidationawaitsfreshinput. N27-4ongoing:checkpointspublished;December28 06:00closepending. Openingplanunchanged.
| Broad plan | Status |
|---|---|
| B1segmentation | Partial |
| B2spread | Partial;tieroptimizationpending |
| B3moneyline | Partial;odds-range/coherence/tierpending |
| B4totals | Partial;remainingsegmentation/calibrationpending |
| B5validation | Partial;independentmultiweek/prospectiveevidenceopen |
| B6portfolio/sizing | Pending |
| B7promotion/release | Pending |
| B8probability/eligibility | Partial;broadercoverage/backfillopen |

Carryblockers:originalmanualwriter/quotedigestinput;3historicalP6runtimeidentities;P7tuples-featureavailability;Activefitidentity;independentfeature/training/quote/forecasttiming;4November2manifestvariants;Week11producer/status/finalizedbundle;Texas–Wakecrosswalk;newBYU–Georgia savedcohortreferencecrosswalk;quarantine/latereligiblefinals. Original2851P6supportpayloadrecovered,notmissing. Unsupportedhistoricalrevisionmediaunchanged.

**Next N27-4 atDecember28 06:00:** freshnew-onlysaved-source screen,once-countedopening-planreconciliation,verifyeightanalysischeckpoint/testinventories andpublicationstatus,flagmissing/failed/unverifiedruns. No completedexperimentreplay. CarryN27-1tuples/N27-2chronology/manualwriter/BYU–Georgiacrosswalkforward. Ifnewinputspermit,advanceonlydistincteligiblework.No userinputcurrentlyrequired.
