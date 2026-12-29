# NBA mixed-history composition — specification and acceptance matrix

Manual connected review, December 29, 2026; night **20261228**. Latest verified scheduled slot: 3 AM. The 2 AM slot remains unverified. This is a specification, **not an executed producer or new test pass**.

Resume MIXED_HISTORY_REVIEW.md at d4ef353de7a298c3b18aad9ef86522fd05f03b3c and transport note a67274f26b37e45c44668ef6c2dbc357a7826c18. The plan was recorded before review at 7e1b834d787f5e455e8f16044b15466b5211c492.

## Evidence and scope

Read the current history producer, partition helper/tests, binder, source/seal and registration producers, combined flow, base-lineage checker and extension-content checker from GitHub. No actual rows, provider bodies, target finals, source inventories or model calculations were read. No implementation code changed.

Inspected verify.yml on the research head and PR merge ref, plus contract-job 162397992291 from run 52493704256, head a67274f26b37e45c44668ef6c2dbc357a7826c18. The merge workflow/log explicitly runs python -m unittest discover -s tests -v and the other registered jobs. No explicit invocation of scripts/research/test_nba_history_source_partition.py is present. Repository CI is not evidence that the new research suite ran; its earlier 46-group exact-source pass remains separate local evidence. No workflow changes were authorized or made.

The executor was last reported offline. A read-only pwd probe after a brief wait returned no result within ten seconds. No local command, analysis or retry result is claimed.

## Findings that control implementation

**Preserve the full-history pin.** The existing producer verifies the exact selected md_run_inputs path/hash against candidate.evidence.history. Extract internal scoreboard checks that take parsed rows and the original full-history metadata contract. Never call the full producer on a rewritten ESPN-only CSV with an invented history hash. Checked route unions must cover the original full input exactly.

**Bind transitive code and policy.** Current flow versions() lists 14 executed modules. The proposed mixed producer and its partition, identity, base-lineage and extension-receipt dependencies must participate in the version manifest. Approved reference policy must also be bound to context/proof. Changed checking code or source authority must not retain an old expected verifier token.

**Keep routing fixtures separate from eligibility fixtures.** The existing positive routing fixture uses a fictional December 27 base score with declared availability November 12, **45 calendar days before its game date**. Its extension score is December 28 with availability December 21, **7 days before**. The earlier 46 tests establish non-authenticating routing and emit no audit/admission; their passes remain valid. Full-source composition must reject impossible chronology and use consistent post-game, pre-scoring clocks in positive eligibility fixtures.

These gaps were calculated from existing fictional dates in connected JavaScript orchestration. They are not new Python tests or NBA evidence. The guard is temporal consistency, not a new independent timestamp/signature requirement.

## Reference authority

Use the reviewed immutable policy, not arbitrary caller metadata.

| Reference | Approved identity |
|---|---|
| Frozen R4 base | jbergmann56/sports-betting; legacy_models/nba_r4/data/history.csv; commit 39a8f89f2b7d33ab10f39145db87638083c866cd; blob cd90e3464ee8403f9eb35ffbfd9ea44decd87551 |
| Base bytes | 1,615,763 bytes; SHA-256 a603842931998dfcbbfad3dd22bf9705de6f2770a14a8158ef1b29c190dbf607; recorded November 12, 22:07:32 UTC |
| Extension archive | NBA_V414_CONSOLIDATED_OFFLINE.zip; Library libfile_1419ee17373481919b416e7261e861d7, version 1; SHA-256 52ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65 |
| Original history member | platform/live_platform/runs/0507e090db46448dbee606da/HISTORY_ASOF.csv; SHA-256 0c5b835a89fe104aef3271e366863f11d96c01ec790487809ff838997d3f443e |
| Recorded archive pin | Commit 8ceb700acdf2add2c035c233ca45ed2bebc58752; December 21, 06:05:11 UTC |
| Current/extension selection reference | SHA-256 6142d46b3330aea92e23794d8a15277ca4031d30c105cbbd83b540550328fa61; selection/reference artifact, not standalone provider authentication |

Recorded metadata is not independent original wall-time attestation. Preserve evidence classes and external authenticity limits. A source pin cannot retroactively certify earlier availability or original fitting membership.

## Payload and sequence

Keep the existing exact ten source blobs and snapshot authority intact. Add an explicitly typed history-reference payload at the research flow API. Accept approved raw evidence, not caller audit bodies or PASS flags.

Validate raw pins and approved policy before deriving candidate context. Derive and reserve a history_reference_policy_sha256 field, or an equivalent context-bound object, before b.context/report binding. Bind actual descriptor, archive, receipt and cutoff evidence inside the history proof as well.

1. Validate source versions, payload schemas and approved reference authority. Preserve the original whole-history SHA/path and common schema, prior-date and recency checks.
2. Open the snapshot immutable/read-only/query-only. Check fingerprint, selected run and input metadata before raw capture reads.
3. Partition rows. For the frozen route, authenticate approved base bytes/descriptor and execute only the documented content/serialization comparison. Record frozen-reference evidence; do not call it provider authentication or fitting membership.
4. For the extension route, execute archive/member/metadata/body/event/score verification on the required reviewed identities. Keep content, recorded availability and independent first-source time distinct.
5. For scoreboard rows, execute original body, parsed-observation and conflict checks using the actual full-history source context. Do not create a subset artifact.
6. Prove the checked route union equals the full input exactly. Include per-route evidence classes, source pins, clocks and limitations. Only then emit the existing typed history_availability report, five assertions and history_last witness.
7. Integrate the report into the six-report flow. Derive code/policy context before binding; lock only after actual source checks. Unsupported or unavailable execution blocks without locks. Genuine earliest-content failures cannot be replaced; append preserves prior receipts.

Keep the recorded scoring-start cutoff. Add no stronger quote-input cutoff, external time-signature rule, fitting or operational changes. Source/report binding remains separate from untouched out-of-sample certification.

## Acceptance matrix — proposed, not executed

| ID | Case | Required observation |
|---|---|---|
| MC-01 | All-ESPN compatibility | Refactored producer reproduces the existing history proof/assertion semantics on unchanged supported synthetic input; relevant 81-group regression passes after implementation changes. |
| MC-02 | Complete mixed history | Frozen-base, extension and ESPN rows all execute their proper source checks; exact full-row coverage; one typed history report, not three partial passes. |
| MC-03 | Original builder flags | Frozen-reference True/False flags remain byte/content-bound; ESPN builder still requires False/False; no coercion. |
| MC-04 | Score serialization | Only documented exact numeric-equivalent score formatting is tolerated; altered numeric scores or other reference fields fail. |
| MC-05 | Documented identities | Established Clippers alias is allowed only with unique identity; unsupported aliases/self-matchups/ambiguity fail. |
| MC-06 | Unsupported route | Unknown non-ESPN source blocks scope without a permanent candidate-rejection lock. |
| MC-07 | Coverage conservation | Every input identity appears exactly once in the checked union; missing, duplicate or overlapping row evidence prevents report emission. |
| MC-08 | Original history pin | Full mixed-history SHA/path must match selected snapshot input; an ESPN-only subset with a recomputed hash cannot masquerade as the original artifact. |
| MC-09 | Selected source/run | Wrong run ID, input path, snapshot fingerprint or run-clock binding fails before source authentication/report emission. |
| MC-10 | Base descriptor authority | Raw base bytes match approved repository/path/commit/blob/size/SHA policy; a caller-generated internally consistent descriptor cannot introduce a new authority. |
| MC-11 | Reference-policy version | Different reference policy, archive/member pin or provenance record changes bound candidate context and proof; unapproved references block scope. |
| MC-12 | Transitive code versions | Changes to mixed producer, partition, identity, base-lineage or extension-receipt code alter verifier manifest/digests; old expected versions fail. |
| MC-13 | Recorded availability cutoff | Reference/receipt recorded availability after scoring start blocks; no new independent timestamp/signature requirement. |
| MC-14 | Impossible reference chronology | Score-containing reference cannot claim availability before its own game dates; reject the current fictional pre-game reference-date pattern as full-source eligibility. |
| MC-15 | Prior slate and recency | Same/later slate rows, wrong history_last or age outside one to seven days fail while the existing boundary remains supported. |
| MC-16 | Extension original bytes | Altered archive, member, receipt metadata/body hash, source URL, selected event or score prevents the extension route from checking complete. |
| MC-17 | Extension scope | New non-ESPN rows outside the reviewed extension identities cannot borrow old 99-row evidence; no blanket label-based authentication. |
| MC-18 | Scoreboard execution | An identified capture prefix alone is insufficient: original body, parsed observation and matching pre-start metadata must actually be checked. |
| MC-19 | Known source conflicts | Applicable scoreboard conflict known by scoring start fails; later conflict metadata does not rewrite original eligibility/proof. |
| MC-20 | Candidate-context binding | Foreign candidate context, artifact links, history dates or reference-policy context cannot bind a valid report from another candidate. |
| MC-21 | Exact report semantics | Only after all row checks execute may the five existing history assertions be True with the correct history_last witness and proof digest. |
| MC-22 | No caller PASS reports | Payload accepts approved raw reference evidence, not supplied audit bodies or asserted route completion flags. |
| MC-23 | Unavailable evidence | Missing snapshot/reference/body or unsupported verifier scope blocks without lock; genuine source-content mismatch remains with the earliest capture. |
| MC-24 | Runtime interruption | Transport/SQLite/I/O interruptions propagate; no fabricated failure/pass, partial report or permanent decision. |
| MC-25 | Earliest capture and append | Changed flow payload/context API retains earliest-source selection, no later substitution, and immutable prior decisions/receipt clocks. |
| MC-26 | Outcome blindness | Fixtures/candidate payloads do not query target finals; only prior history sources are checked before private admission lock. |
| MC-27 | Combined-flow completeness | Integration produces all six reports/proofs for one shared context with no surviving placeholders; no real validation credit from fictional records. |
| MC-28 | Research-only boundary | No frozen release, Plan A, registry, runtime, capture, tier or sizing changes; required repository/path checks pass. |

**28 cases specified; 0 executed here.** After implementation changes, run relevant 81-group history and 47-group flow regressions, new composition tests and an exact GitHub-source repeat. Do not repeat unrelated reviewed cohorts or completed standalone suites without changed code, inputs or a new failure.

## Decision and next action

Close only this implementation-contract review. No new producer, history report, admission, actual source verification or model metric is claimed. Partition status remains PARTITION_MAPPED_NOT_AUTHENTICATED; the mixed-history technical block remains.

Recheck the executor, implement the composer and acceptance cases, then verify execution. Connected source-contract work can continue if the executor stays offline. Repository CI is necessary and is not a substitute for research-suite execution.

All 39 formal statuses and cohorts remain unchanged: 0 complete / 1 in progress / 7 partial / 31 pending; 2,632 historical pairs; 154 retrospective captures (65 plus 89, unpooled); four pending December 28 finals; zero certified untouched pairs. Preserve R3/R4/V3 and Plan A. Keep night20261228, manual/scheduled separation, both Page headings, last completed night, manual notes, all 39 tasks and the active handoff.
