# NBA mixed-history composition — implementation specification and acceptance matrix

Manual connected review,December29,2026,night20261228;latest scheduled3AM,2AMunverified. This is a specification,not an executed producer or new test pass. Resume MIXED_HISTORY_REVIEW.md atd4ef353de7a298c3b18aad9ef86522fd05f03b3c andtransport notea67274f26b37e45c44668ef6c2dbc357a7826c18. Plan MIXED_COMPOSITION_PLAN.md at7e1b834d787f5e455e8f16044b15466b5211c492 recorded before review.

## Evidence and exact scope

Read current history producer,partition helper/tests,binder,source/seal andregistration producers,combined flow,base lineage andextension content checker from GitHub at plan successor7e1b834d787f5e455e8f16044b15466b5211c492. No actual rows/provider bodies/target finals/source inventories ormodel calculations. No implementation code changed.

Inspected verify.yml both on research head andrefs/pull/60/merge,plus successful contract job162397992291 fromrun52493704256(head a67274f26b37e45c44668ef6c2dbc357a7826c18). Merge workflow/log explicitly runs python -m unittest discover -s tests -v andthe other registered repository jobs;no explicit invocation of scripts/research/test_nba_history_source_partition.py is present. This is not evidence that the new research suite ran. Earlier46-group exact-source passes remain separately verified local results. No workflow changes are authorized or made.

Executor remains last reportedoffline. A new read-only pwd probe after a brief wait returned no result within ten seconds;no local command output,analysis orretry result is claimed. Connected GitHub review is the only new work.

## Three contract findings that control implementation

1. **Full-history pin cannot be replaced by a subset.** Current history producer verifies the exact selected md_run_inputs path/hash against candidate.evidence.history. To reuse scoreboard logic for only ESPN rows,extract an internal source-check helper taking already parsed rows andthe original full-history metadata contract. Never call the current full producer on a rewritten ESPN-only CSV with an invented history hash. The final checked union must cover exactly the original full history.
2. **New dependencies need version binding.** Current flow versions() lists14executed modules. New mixed producer,source partition,identity helper,base-lineage checker andextension-receipt checker are outside that manifest until integration adds them. Any newly executed module orsource policy must affect the expected verifier version. Otherwise changed source-check logic could retain an old expected verifier token.
3. **Positive routing fixtures are not positive eligibility fixtures.** The existing three-row partition test has a fictionalDecember27base score with recorded availabilityNovember12(**45calendar days before its game date**) andaDecember28extension score with recorded availabilityDecember21(**7days before**). Its46tests legitimately establish partition consistency andexplicitly emit no audit/admission. Reusing this fixture as a full source-availability PASS would be invalid. Add negative composition cases for impossible source chronology andreplace positive source-eligibility fixture clocks with consistent post-game/pre-scoring records. This is a necessary consistency guard,not an independent trusted-time requirement,anddoes not invalidate the earlier limited-scope passes.

Those date gaps were calculated from the existing fictional fixture dates in the connected JavaScript orchestration;they are not new Python suite executions orNBA evidence.

## Proposed raw payload and sequence

Keep the existing exact ten source blobs andsource snapshot authority intact. Introduce an explicitly typed additional history-reference payload at the research flow API;do not accept caller audit reports/PASS flags. Validate every raw byte pin andapproved policy before deriving candidate context. Derive andreserve a history_reference_policy_sha256 field (or equivalent context-bound object) before b.context/normalization-report binding. Bind actual descriptor/archive/receipt/cutoff evidence inside the history proof as well.

Reference authority is the already reviewed immutable policy,not arbitrary caller metadata:
- Frozen R4base repositoryjbergmann56/sports-betting,pathlegacy_models/nba_r4/data/history.csv,commit39a8f89f2b7d33ab10f39145db87638083c866cd,blobcd90e3464ee8403f9eb35ffbfd9ea44decd87551,bytes1,615,763,SHA256a603842931998dfcbbfad3dd22bf9705de6f2770a14a8158ef1b29c190dbf607,recordedNovember12T22:07:32Z.
- Extension original archiveLibrarylibfile_1419ee17373481919b416e7261e861d7version1,SHA25652ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65,exacthistorymemberplatform/live_platform/runs/0507e090db46448dbee606da/HISTORY_ASOF.csv,SHA2560c5b835a89fe104aef3271e366863f11d96c01ec790487809ff838997d3f443e. Source-pin commit8ceb700acdf2add2c035c233ca45ed2bebc58752 recordedDecember21T06:05:11Z.
- Current/extension selection referenceSHA2566142d46b3330aea92e23794d8a15277ca4031d30c105cbbd83b540550328fa61. It is a reviewed selection/reference artifact,not standalone provider authentication.
- Recorded metadata is not independent original wall-time attestation. Preserve explicit evidence classes andexternal authenticity limits. A source pin cannot retroactively certify earlier unavailable data;do not infer original fitting membership.

Implementation sequence:
1. Validate original candidate/source versions andall source/reference payload schemas. Preserve original whole history SHA/path andcommon parser/schema/prior-date/recency checks.
2. Open immutable/query-only snapshot,verify fingerprint/run/input metadata before raw capture reads,as existing contract requires.
3. Partition rows. Frozen route authenticates approved original base bytes/descriptor andexecutes only documented content/serialization comparison. Record FROZEN_REFERENCE evidence class;do not call it provider-authenticated orfit membership.
4. Extension route executes original archive/member/metadata/body/event/score verification on only the required reviewed identities. Its successful content proof andrecorded availability remain separate fromindependent first-source time.
5. Scoreboard route executes existing original raw-body/parsed-observation/conflict checks on selected ESPN rows using the actual full-history source context. No altered subset artifact.
6. Prove checked per-route row unions equal full input exactly;include per-route evidence class,source pins,recorded clocks andlimitations. Only then emit the existing typed history_availability report/five assertions/history_last witness.
7. Integrate into one six-report flow,derive version/policy context before binding,andlock only after all actual source checks. Unsupported/unavailable execution blocks without locks;genuine earliest-content failures cannot be replaced;append preserves prior receipts.

The implementation must not add stronger quote-input cutoff,external time signatures,refitting oroperational changes. Recorded scoring-start cutoff stays the criterion. Full source/report binding is separate fromstatistical untouched-OOS certification.

## Acceptance matrix — proposed, not executed

|ID|Case|Required observation|
|---|---|---|
|MC-01|All-ESPN compatibility|Refactored producer reproduces the existing history proof/assertion semantics on unchanged supported synthetic input; relevant 81-group regression passes after implementation changes.|
|MC-02|Complete mixed history|Frozen-base, extension and ESPN rows all execute their proper source checks; exact full-row coverage; one typed history report, not three partial passes.|
|MC-03|Original builder flags|Frozen-reference True/False flags remain byte/content-bound; ESPN builder still requires False/False; no coercion.|
|MC-04|Score serialization|Only documented exact numeric-equivalent score formatting is tolerated; altered numeric scores or other reference fields fail.|
|MC-05|Documented identities|Established Clippers alias is allowed only with unique identity; unsupported aliases/self-matchups/ambiguity fail.|
|MC-06|Unsupported route|Unknown non-ESPN source blocks scope without a permanent candidate-rejection lock.|
|MC-07|Coverage conservation|Every input identity appears exactly once in the checked union; missing, duplicate or overlapping row evidence prevents report emission.|
|MC-08|Original history pin|Full mixed-history SHA/path must match selected snapshot input; an ESPN-only subset with a recomputed hash cannot masquerade as the original artifact.|
|MC-09|Selected source/run|Wrong run ID, input path, snapshot fingerprint or run-clock binding fails before source authentication/report emission.|
|MC-10|Base descriptor authority|Raw base bytes match approved repository/path/commit/blob/size/SHA policy; a caller-generated internally consistent descriptor cannot introduce a new authority.|
|MC-11|Reference-policy version|Different reference policy, archive/member pin or provenance record changes bound candidate context and proof; unapproved references block scope.|
|MC-12|Transitive code versions|Changes to mixed producer, partition, identity, base-lineage or extension-receipt code alter verifier manifest/digests; old expected versions fail.|
|MC-13|Recorded availability cutoff|Reference/receipt recorded availability after scoring start blocks; no new independent timestamp/signature requirement.|
|MC-14|Impossible reference chronology|Score-containing reference cannot claim availability before its own game dates; reject the current fictional pre-game reference-date pattern as full-source eligibility.|
|MC-15|Prior slate and recency|Same/later slate rows, wrong history_last or age outside one to seven days fail while the existing boundary remains supported.|
|MC-16|Extension original bytes|Altered archive, member, receipt metadata/body hash, source URL, selected event or score prevents the extension route from checking complete.|
|MC-17|Extension scope|New non-ESPN rows outside the reviewed extension identities cannot borrow old 99-row evidence; no blanket label-based authentication.|
|MC-18|Scoreboard execution|An identified capture prefix alone is insufficient: original body, parsed observation and matching pre-start metadata must actually be checked.|
|MC-19|Known source conflicts|Applicable scoreboard conflict known by scoring start fails; later conflict metadata does not rewrite original eligibility/proof.|
|MC-20|Candidate-context binding|Foreign candidate context, artifact links, history dates or reference-policy context cannot bind a valid report from another candidate.|
|MC-21|Exact report semantics|Only after all row checks execute may the five existing history assertions be True with the correct history_last witness and proof digest.|
|MC-22|No caller PASS reports|Payload accepts approved raw reference evidence, not supplied audit bodies or asserted route completion flags.|
|MC-23|Unavailable evidence|Missing snapshot/reference/body or unsupported verifier scope blocks without lock; genuine source-content mismatch remains with the earliest capture.|
|MC-24|Runtime interruption|Transport/SQLite/I/O interruptions propagate; no fabricated failure/pass, partial report or permanent decision.|
|MC-25|Earliest capture and append|Changed flow payload/context API retains earliest-source selection, no later substitution, and immutable prior decisions/receipt clocks.|
|MC-26|Outcome blindness|Fixtures/candidate payloads do not query target finals; only prior history sources are checked before private admission lock.|
|MC-27|Combined-flow completeness|Integration produces all six reports/proofs for one shared context with no surviving placeholders; no real validation credit from fictional records.|
|MC-28|Research-only boundary|No frozen release, Plan A, registry, runtime, capture, tier or sizing changes; required repository/path checks pass.|

**28acceptance cases specified;0executed here.** Some cases deliberately exercise new composition of prior controls,not new model cohorts. After code changes,repeat relevant81-group history and47-group flow regression suites plusnewcomposition tests andexact GitHub-source repeat. Do not repeat unrelated reviewed source cohorts,56receipt-content/23identity orother standalone suites unless their own code/input/failure changes warrant it.

## Decision and next action

Close only this connected implementation-contract review. No new producer,history report/admission,model metrics oractualsource verification. Existing partitionstatusPARTITION_MAPPED_NOT_AUTHENTICATED andmixed-history technical block remain unchanged.

Next,recheck executor andimplement the new composer withthis28-case matrix. If stilloffline,review exactdata structures/helper extraction orother independent source contracts;do not claim new Python passes. Required repositoryCI is necessary andnot a substitute for the research-suite execution.

All39formal tasks andcohorts unchanged:0complete/1inprogress/7partial/31pending;2632historicalpairs,154retrospectivecaptures(65+89unpooled),fourpendingDec28finals,zerocertifieduntouched. FrozenR3/R4/V3 andPlanAunchanged. Keep night20261228,manual/scheduled distinction,Pagebothheadings/lastcompletednight/all39tasks andactivehandoff.
