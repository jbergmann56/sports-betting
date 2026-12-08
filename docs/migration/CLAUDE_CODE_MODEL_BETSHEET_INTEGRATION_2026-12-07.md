# Claude Code application migration — model and bet-sheet integration plan
**Revision:** 2026-12-07 (America/Chicago)  
**Status:** PROPOSED INTEGRATION PLAN; documentation only, no release promotion or authorization  
**Reference:** GitHub `main` at `734d44c7dd7b53d16e43cccc682628e4361a6f34` and inspected development/research PRs through #43 on 2026-12-07. Branch claims are not merged-main functionality.

## 1. Decision and desired operating model

**One application, one canonical operational scoring runtime, multiple research contributors.** Claude Code develops and runs the program; ChatGPT performs independent statistical model evaluation, challenger research, betsheets during transition, and release-readiness reviews. Research produces versioned specifications or scored evidence, not competing production scoring engines.

- An existing ChatGPT betsheet is **a provisional presentation/research artifact**, not a replacement for the application’s reproducible model run. During migration, continue serving manual user-pasted Bovada lines in chat as needed, but label which results were scored in the authoritative frozen runtime versus estimates/incomplete evidence.
- The Claude application **must ingest the same book quotes and invoke the exact versioned champion/challenger scorers**, then produce identical model P, EV basis, original tier, Full and Adjusted Kelly (or reason), action status and all-rows export. The app becomes the operational betsheet source **only after certification**, not by documentation.
- Research analyses and challenger packages enter `docs/research/decisions/` and `docs/research/implementations/` plus verified `gambling/modeldata` versions with model/fixture hashes. Approval to implement research is not permission to promote to production or authorize wagering.
- Cloud **hosting/deployment** is not the same as the migration into Claude Code. The current authoritative working databases remain local SQLite, backed up to OneDrive using consistent snapshots. Cloud hosting is a separate future gate (`11`).

## 2. Verified status as of December 7

| Layer | On `main` | Newer development evidence | Migration consequence |
|---|---|---|---|
| Documentation, CLI audit, quote capture, registry | Implemented on `main` | Nov24/25 reorganization merged | Preserve as immutable baseline |
| Five-sport golden fixtures and Model Adapter v2 | Not merged | PR #5, #6, #7 open, stacked; five historical cohort replays | **Merge/test core before adopting downstream betsheet code** |
| Frozen sport adapters and all-row sheets | Mostly placeholders on `main` | #8 NFL, #10 NHL, #11 NCAAFB, #12 NBA, #13 NCAABB open | Certified frozen replays are **not** certification of fresh slates |
| Versioned model inputs | Not merged | #9 SQLite migration 0006, append-only `md_*`, NCAABB growing master | Use **SQLite** (existing user's decision); no parallel MySQL authority |
| ESPN finals and saved-score reconciliation | Not merged | #14, #15 open; later pipeline branches report local run evidence | Need immutable chronology, source names, and cutoff validation |
| Bovada account processing | Placeholder on `main` | #16 open; DQ01–DQ14 private processing documented | Separate `data/accounts/accounts.sqlite`, not `gambling.sqlite` |
| Daily launchers | Not merged | #18 NBA/NHL/NFL wrappers and pipeline-run ledger, still `UNVALIDATED_GENERALIZED_WRAPPER` | Dual-run before operational cutover |
| NBA R3 / V3 full-market | R3 registered as missing on `main` | #24 draft: recovered pinned R3, shadow V3, append-only 0010, 265 tests (3 external skips) | R3 now **recoverable challenger**, not automatically production |
| NHL V11 manual daily betsheets | Not on `main` | #23 merged into `sport/nhl` Dec3; PuckCast/official NHL capture evidence; #21/#22 runtime/modeldata integration open | Integrate exact V11 standalone intake/export with sport app; distinct from Day-0 and Plan A research |
| NCAABB operational parser and research | Not on `main` | #33/#34 merged into `sport/ncaabb`; #40 V4/V5 Nov10 frozen replay research; #42 cash exporter draft | Apply fail-closed input gates, retain V5 as shadow, avoid stale cash P&L |
| NCAAFB operational bridge | Not on `main` | #29 draft R13 bridge; #26 separate research | Preserve PP-V2/ML/totals authority and conditional push distinctions |
| Research workstreams | Not production | NFL #28, NBA #27/#41, NHL #30/#39, NCAAFB #26, NCAABB #40/#42; detailed reporting #43 | Scientific conclusions become candidate releases only after separate gates |
| Streamlit | No new app | `ui/streamlit` reserved | View-only presentation on shared APIs after CLI acceptance |

**Important:** PR #23/#33/#34/#35–#38 merged into **sport workstream branches**, not `main`. Each open PR may depend on another unmerged PR, so a green CI check alone does not establish the final deployable integration. Record exact commit SHA and base for every handoff.

## 3. Target architecture and source of truth

```text
                         ChatGPT statistical research
                              | dated decision / proposal
                              v
   GitHub: research specs, authority, immutable model artifacts, hashes, golden fixtures
                              |
           Claude Code: deterministic import + frozen scoring + tests
                              |
                  +-----------+-------------------+
                  |                               |
        data/gambling.sqlite           data/accounts/accounts.sqlite
        quote/history/feature          actual tickets, wallet transactions,
        md_* model input store         balances, settlements, DQ audit,
        releases, run manifests        realized CASH P&L and bonuses
                  |                               |
                  +-------------------+-----------+
                                      |
                              deterministic joins
                              (IDs, evidence only)
                                      |
                 all-rows betsheets / research analytics / Streamlit
                                      |
              verified CSV + XLSX + JSON + manifest to ChatGPT for review
```

- **Canonical read/write store**: the working `data/gambling.sqlite` on local disk with migrations `0001–0009` where applied; `md_*` in 0006 retains immutable model-source bytes, dataset versions, release/run pins and cutoff-aware retrieval. Use consistent local SQLite backups copied to OneDrive, not a live database in a sync directory. No duplicated independent registry and no MySQL migration in this workstream.
- **Actual wager store**: a *separate* local `data/accounts/accounts.sqlite`, transaction-source JSONL/pages and DQ audit, with reproducible account-only backup. Never copy this database into the public GitHub repo or the scoring database.
- **Private scientific inputs**: large/model-internal/raw datasets and live account contents outside public Git; record source SHA-256, source-file identity and approved sensitivity. `ncaabb/master` is versioned FULL + APPEND keyed by game ID, not an overwrite of historical rows.
- **Read-only exchange**: ChatGPT can evaluate verified run exports/snapshots actually supplied to it. GitHub access alone **does not** provide access to Claude's uncommitted local database or staging files. No invisible sync or assumed direct server access.
- **Single model-release authority**: historical release status + append-only promotion decisions. An import, research PR, past positive P&L segment, shadow probability, high EV or merged adapter does not promote or authorize anything.

## 4. Required common run contract between bet sheets and application

### Input package: `betsheet_input_v1`

Every pasted board or feed capture must produce a versioned immutable input envelope with:
- `run_id`, sport, market, sportsbook (Bovada), source kind `USER_PASTED`/`PUBLIC_FEED_CAPTURE`/`ARCHIVED_CAPTURE`, raw payload hash, parsed payload hash, source/capture time **or explicit UNKNOWN**, ingest time, scheduled start UTC and America/Chicago, event/market/side/contract IDs, period and exact American odds/line.
- Main markets: spread/ML/total, both sides when offered; missing, suspended, unknown timestamp and incomplete games must be retained. Mark no-live-timestamp quotes `HISTORICAL_OR_UNVERIFIED` rather than pretending an available current book line.
- NHL Grand Salami: separate aggregate market with exact pasted/observed aggregate price, book-specific official-time rules, schedule coverage and all included games; absent/invalid rules = BLOCKED. Do not derive bookmaker odds from summed individual totals.
- `quote_id` stable for observed bookmaker quotes or a deterministic ingest identity for pasted rows; do not fabricate native sportsbook quote IDs. Store raw pasted text and parsing errors privately.
- The app must accept **manual pasted Bovada lines** as an operational input. Do not make automated Bovada retrieval a prerequisite for ChatGPT chat workflows.

### Model execution: `model_run_v1`

Model run pins `model_release_id`, `model_role`, immutable scorer hash, calibration/feature bundle hashes, source dataset version IDs, `input_cutoff_utc`, `scored_at_utc`, quote cohort, code commit, execution environment, golden parity status and authorization **at original quote time**.

Frozen scoring MUST NOT silently switch to a newer research branch. Champion vs challenger or external model baseline comparison happens **at the same quoted contract**. Models that only select one side may retain valid, explicitly derived mathematical complements for display, but never infer an eligible edge or new tier from that complement. Treat integers with conditional-decisive probabilities explicitly; no forced `p_push=0` or made-up price. Missing feature/model/output = `UNSCORED`/`BLOCKED` with reason, not `PASS`.

### Output package: `betsheet_run_v1`

Write `betsheet.csv` (complete canonical rows), `betsheet.xlsx`, `betsheet.json` and `manifest.json` with SHA256 of every source, model and output. Keep version-specific old exports intact. A delivery/render failure must not invalidate accepted scoring; retry workbook generation without rescoring.

Required stable columns/semantics:
- sport, game key, event/start, side, exact line, American price, bookmaker and quote freshness;
- Champion/Challenger/release ID, original tier/segment, scorer status, bet eligibility and authorization; **separate** `action_status` from `model_status` and `book_quote_status`;
- P(win), P(loss), P(push) or `P(win | decisive)` with basis and missing reason;
- **EV, Full Kelly, Adjusted Kelly (and method/certification/missing reason)**, not invented zeros; research-only EV clearly labeled;
- original historical actual **cash** P&L, stake, ROI, settled bet count and P&L per bet only from reconciled account links, alongside *separate* paper/backtest P&L;
- optional sourced external-comparison columns (NBA Dunks & Threes EV / Hoops EV; NHL PuckCast EV; NCAABB T-Rank if sourced), with source/date/cutoff; never substitute for the champion or call an unavailable comparison zero;
- New/Existing/line changed/price changed/status changed from immutable previous run identity.

Master XLSX/CSV retains every positive, zero, negative, Pass, Lean, NOT_EVALUATED, BLOCKED and UNSCORED market-side row, sorted by tip/kickoff/faceoff Central Time. The **chat and mobile positive-EV-only view** is filtered presentation over the **same rows**, not a separately calculated bet list. No recommendation solely from positively priced research-only model.

**Exact acceptance**: for the same input/release/quote/feature snapshot, exported market-side probabilities, EV basis, tier, original authorization, Kelly and statuses are row-equivalent to the frozen scorer, with per-field tolerance documented; all-row conservation and no-double-counting prove complete. Changed probabilities require a **new** release and explicit scientific validation.

## 5. Sport-specific integration impacts

| Sport / active branch | What Claude Code must integrate | What remains ChatGPT research / unresolved |
|---|---|---|
| **NBA**: `feature/daily-nba` + draft `feature/nba-r3-consolidated` (#24) | R4/V27 incumbent; recovered frozen R3 runs as unauthorized challenger with hash-verification; V3 full-market shadow and push-aware integer pricing; complete all-row sheet and daily features. Keep NBA daily outputs/Excel consistent with saved golden fixtures and model authority. | R3 retrospective advantage ≠ promotion; Plan B #27/#41 OOS and source-time evaluation. Team-name/chronology discrepancies and integer-line push validation. Dunks & Threes and Hoops comparisons source-aligned. |
| **NHL**: `sport/nhl` + #21/#22, #23 merged there | Frozen V11 manual pasted-board runner, strict/partial-slate coverage, saved scorer/Excel delivery, all-side EV/PuckCast EV and Grand Salami blocked/complete states, exact quote/official-time rules. Keep prior Day-0 research authorization distinct. | Plan A #30 and Grand Salami #39 research are separate. V15/PL/ML later evidence is not authority unless independently certified; current GS market-sum proxies are not quoted EV. |
| **NFL**: `sport/nfl`, `feature/daily-nba` pipeline branch, research #28 | Frozen REV2-CAL champion + W8 challenger; week-preceding feature cutoff, source schedule, side-complete betsheet; archived keys and push/tie refund semantics. | Joint/tail dependence and Adjusted Kelly research stays nonpromoted; solver identity bugs must not silently enter daily stakes. |
| **NCAAFB**: `sport/ncaafb`, #29 draft | Original Week8+ PP V2, continuous challenger, shared ML/OU as *shared* components; R13 operational bridge when validated; timestamps, SRS source and explicit decisive-outcome/unknown-push semantics. | Shadow V3 and broad-model research #26 are not production. Missing paired pregame quote/feature data and prior-week replay stay visibly blocked. |
| **NCAABB**: `sport/ncaabb`, #33/#34 merged there, #40/#42 | V4 frozen champion adapter + correctly versioned `ncaabb/master` and manual Bovada parser; preserve V5 shadow recovered Nov10 replay; fail-closed timestamps/feature inputs. Join historical cash from accounts only after validated ticket lineage and DQ freshness. | Plan A #40 V5/V4 parity is **limited to named Nov10 cohorts**, not full live approval; Plan B account-cash exporter is currently schema-blocked. Legacy evidence-scaled Adjusted Kelly is labeled as such, not silently treated as certified joint portfolio Kelly. |

**Do not collapse different release families based on similar names:** NHL V11 manual runner vs Day-0 scoring research, NBA R3 recovered vs previous R3 "missing" registry snapshot, NFL research R2 calibration vs REV2-CAL operational champion, NCAABB V5 shadow vs V4 incumbent, and NCAAFB R13 operational bridge vs PP V2 research regimes all need explicit verified lineage.

## 6. Ordered work plan and integration gates

| Step | Owner | Implementation | Completion gate |
|---|---|---|---|
| **C0 Inventory / security** | Claude Code | Fetch all branches/PRs and exact base SHAs; classify newer sport work; rotate exposed Odds API secret, then merge security fix (#17). Confirm current local snapshots and backups; reconcile recovered archive hashes. | No credential in working tree, documented rotation, conflict-free branch-dependency graph and backup verified |
| **C1 Shared base** | Claude Code | Merge/rebase validated stack `#5 → #6 → #7 → #8 → #10 → #11 → #12 → #9 → #13 → #14 → #15 → #16 → #18`, adapting to real current heads rather than blindly cherry-picking. Include #4 research decisions as reviewed documentation, not code promotion. | Integrated `main` runs all available tests, frozen audit, five golden fixtures; releases/source hashes/old scoring rows unchanged |
| **C2 Active sport reconciliation** | Claude Code | Merge sport-approved work (#23 into NHL, #33/#34 NCAABB), then reconcile separately versioned NBA #24, NHL #21/#22/#32, NCAAFB #29 and future sport work against C1 shared contracts. Research-only PRs (#26–#31, #39–#43) stay research until a specific implementation ticket is approved. | One runnable release per authority role, complete source/hash matrix, no duplicated scorers, correct blocked/shadow status |
| **C3 Data and accounts** | Claude Code | Use `md_*` pinned versions, import manifests and original-file checksums. Keep source ZIPs intact off Git; modeldata from user-approved input population. Import/reconcile actual transactions in separate account DB and DQ gates; no historical cash P&L without exact wager matches. | Five archived fixtures replay from versioned inputs; DB table preservation; private backup/restore test; account P&L reconciles to cent with unresolved cases explicit |
| **C4 Operational input/output convergence** | Claude Code, ChatGPT reviews | Add a single validated manual-board intake across sports plus optional feed capture. Ensure `betsheet_run_v1` outputs are the common engine results for CLI, workbook, future UI and ChatGPT presentation. | Same quoted board and release produce identical all-rows ledger, probabilities, status, EV, Full/Adjusted Kelly and external columns (or explicit unavailable) in every view |
| **C5 Prospective dual-run** | Claude Code, ChatGPT evaluates | Run Claude software and existing accepted manual/archived process in parallel on complete/partial slates. Compare by normalized quote ID, start cutoff, market, side, release, probabilities and segmentation; attach unambiguous mismatch explanations. | At least 3 complete, independently timestamped slates per operational sport with **zero unexplained material model/contract differences**, plus incomplete-board/whole-line-push regression; research-only rows remain research |
| **C6 Controlled cutover** | User authorization, Claude implements | Once each sport passes C5, mark Claude's app the operational betsheet producer for that sport. ChatGPT may still evaluate/review and show supplied exports; don't pretend chat and local app share files automatically. | Dated per-sport cutover decision, tested rollback, immutable original run outputs, app exports available to user |
| **C7 UX and optional cloud hosting** | Claude Code | Build Streamlit on top of existing run/result APIs and stable all-row schema; add private retrieval/sharing if later requested. Optional cloud worker/storage is a **separate** architecture review. | UI parity to CSV/XLSX, authentication/private data boundary, backup/restore, timestamp freshness and end-to-end daily run |

These gates are proposed acceptance criteria, not a claim that the user already approved specific slates or signed off on promotions. A sport may cut over independently; NCAAFB/NCAABB research gaps must not block already-certified NFL/NBA/NHL boards. An unavailable external baseline must not block otherwise valid native scoring.

## 7. Parallel research work remains nonblocking

- **NBA Plan B**: R3 vs R4 calibration, current feature parity, season weighting/rest, Dunks & Threes/Hoops external benchmarks; #27/#41 evidence. New candidate only after separate paired OOS tests.
- **NHL Plan A / Grand Salami**: frozen V11 operational manual betsheet separate from #30 research calibration and #39 GS work. Paired and exact GS book quotes/time coverage required.
- **NFL Plan B**: keyed portfolio Kelly, dependence and push/ML tie handling; keep live REV2-CAL frozen; #28.
- **NCAAFB Plan B**: gate-safe broader probabilities and Shadow research; no changed PP V2 tiers or conditional EV without new release; #26.
- **NCAABB Plan A/B/C**: V4/V5 parity/feature reconstruction, attribution to cash wagers, live input freshness and outside comparison; #40/#42. Preserve unresolved source-transaction-ID cases, don't substitute older schema assumptions.
- Require detailed reports of method, sources, sample, uncertainty, version/authority, tests, full plan status and blockers for each automated/overnight research run (draft #43). Scheduled research never changes production runtime.

A ChatGPT evaluation result becomes a development input via `docs/handoff/RESEARCH_CHANGE_REQUEST_TEMPLATE.md` with input SHA/version, model IDs, expected golden outputs, proposed changes, time windows, tests, and **explicit user approval status**. Claude implements that ticket on a new branch; after tests, it returns a machine-readable implementation/evaluation manifest to ChatGPT.

## 8. Cash and historical P&L on bet sheets

Actual cash P&L is always dollars, not "units." On a displayed model/tier/segment, only attribute cash P&L to a physical wager when source ticket ID, accepted contract/price/time, settlement and evidence-backed original model link reconcile. De-duplicate source versions; do not count one user wager twice because Champion and Challenger both produced forecasts.

Research scoring may compute hypothetical unit return **only in a separately labeled backtest column**, never presented as settled dollars. `historical_cash_pnl`, `cash_stake`, `n_bets`, `pnl_per_bet` and cash coverage flags must be present or null with reasons. In particular, NCAABB #42's candidate 278 settlement rows and related cash total are not certified model-tier attributions; the actual exporter must be made compatible with the real schema first.

Source freshness and coverage reports must be available to the UI; when no account DB or source lineage, show “Cash P&L unavailable,” not $0, and do not block the user's normal model score.

## 9. Cross-assistant handoff contract

When ChatGPT research sends a change to Claude:
1. **Research ticket**: date, sport, baseline release, proposed challenger/release ID, frozen feature/output hashes, source provenance, same-contract probability/EV/coverage results, uncertainty, proposed tier/authorization (if any, usually NONE), acceptance fixture and exact scope.
2. **Claude implementation PR**: code commit SHA, migrations, original release unchanged, fixture results, match counts, exact row-delta CSV, account-data access boundaries, reproducibility commands, and issues.
3. **Review**: ChatGPT reviews scientific validity using supplied manifests/outputs; user approves promotion explicitly if proposed. A merged PR alone does not authorize new probabilities/stakes.
4. **Application release**: model registry append-only release status, version pin, rollback and documented per-sport cutover if approved.

When users paste new Bovada lines **in ChatGPT**, record source type and time uncertainty, present a provisional view, and enable a dated input/score package that Claude's app can ingest or re-score from exact pinned inputs. ChatGPT cannot directly alter the user's local SQLite merely by answering in chat.

## 10. No-regression requirements

- Retain original quote timestamps, observed exact odds and line, all market-side rows and immutable historic predictions.
- Never classify missing line, price, feature, scorer, baseline, uncertain push or old model as a valid Pass/zero.
- Ties/pushes refunded according to each verified book contract; compare conditional vs unconditional EV as labeled.
- Never replace private actual cash P&L with backtest units, retrospective current-tier labels or unsupported modeled stake.
- Keep positive historical segment evidence visible and audited; do not silently turn previously eligible tiers to Pass.
- Do not auto-promote shadow/challenger/conditional aggregate market models or use private data in public Git.
- Do not rebuild lost frozen release files in place; publish a new version if required and preserve source-hash linkage.
- Keep one stable all-row contract for CLI, CSV, Excel, dashboard and chat review, with per-sport extensions behind provenance-aware optional fields.

## 11. Cloud hosting is a later, separate decision

No existing work requires deployment to a remote cloud server. Claude Code can build the software while the operational scorer and SQLite databases remain local. If later deploying to cloud:
- Move background scoring to an authenticated private worker with versioned model/container images and read-only pinned feature snapshots.
- Use approved secure private data storage or an intentionally designed replication layer; **do not run the active SQLite file in a synced OneDrive/Drive mount** or expose raw account data.
- Keep sportsbook secrets only in managed secret storage; restrict read/write scopes and log publication.
- Enforce as-of time, archival backup/restore and exact replay across local/cloud before any cutover.

## 12. Immediate instruction for Claude Code

> Treat this document as the cross-workstream integration plan, not model authorization. Inspect current branch heads and stacked PR dependencies, preserve separate frozen model/betsheet and statistical research paths, then make a concrete integration diff for Adapter v2, one manual-board input contract and one all-row output contract. Merge/rebase the validated baseline in dependency order; keep latest NBA R3 recovered challenger, NHL V11 manual, NCAABB V5 shadow and other active research explicit and nonpromoted. Report which functions are in `main`, only sport branches, only drafts or local private data. Return a matrix of missing contract fields and suggested merge order with test evidence.

**Primary success metric:** one deterministic software run of a user-pasted or validated captured board produces the same immutable quote+release-scored complete betsheet, fully traceable account P&L and derived views, whether accessed by CLI, workbook, UI or supplied to ChatGPT.

**Related:** `CLAUDE.md`, `docs/engineering-policy.md`, `docs/handoff/RESEARCH_TO_DEVELOPMENT.md`, `docs/betsheets/shared-contract.md`, `docs/model-authority.md`, `ROADMAP.md`.

## Ownership and synchronization amendment — 2026-12-07

**Decision direction:** consolidate all operational bet-sheet development and production in Claude Code's application. ChatGPT/Codex retains model research, calibration, evaluation, challenger implementation in research branches, reproducible experiments and model-transfer packages. This amendment is the proposed operating policy; it does not certify any sport for live cutover or promote a release. Once adopted, it supersedes the transitional routine ChatGPT bet-sheet production language in section 1 and related handoff guidance. Existing operational code, historic bet sheets and unresolved tasks must be preserved and transferred, not deleted.

### Responsibilities

| Activity | Owner |
|---|---|
| Daily pasted Bovada board, parsing, quote/feature refresh, runtime scoring, all-rows ledger, Excel/CSV/JSON, mobile/dashboard presentation and troubleshooting | Claude Code |
| Actual account import, settlement reconciliation, operational cash P&L joins | Claude Code |
| Statistical hypotheses, historical evaluation, calibration, model/segment research, challenger experiments, uncertainty and dependence | ChatGPT/Codex |
| Candidate executable scorer/parameters, data manifest, model specification and reproducible golden expectations | ChatGPT/Codex |
| Candidate integration, adapter parity, release registry, regression tests, operational deployment/rollback | Claude Code |
| Independent model-performance evaluation and promotion recommendation | ChatGPT/Codex |
| Production model promotion and sport cutover approval | User |

ChatGPT may execute historical or matched-board scoring for research, replay and independent verification. It must not maintain another routine daily bet-sheet engine. A research forecast is not an authorized operational score. Where Claude's sport runtime is not yet certified, report the gap rather than present a fresh unverified board as a production result.

### Minimum synchronization protocol

1. **Before work:** fetch current remote main and the relevant operational/research branch; record full base SHA, currently registered release IDs and roles, latest verified input snapshot identity, schema version and data cutoff. Inspect pending handoffs and relevant PR dependencies. Report divergence and conflicts; do not silently overwrite another branch's work.
2. **After a meaningful research result:** publish one dated decision record using the existing research decision/implementation convention. Include exact model ID and role, executable implementation or precise mathematical/feature specification, coefficient/artifact hashes, environment, source dataset IDs and cutoffs, uncertainty, evaluation and golden tests, exclusions, intended output-contract changes, and unresolved blockers. Keep private/large data outside the public repository in the established private store; supply verified manifests and retrieval instructions. No need to commit every intermediate experiment.
3. **Implementation receipt:** Claude acknowledges the decision with its GitHub issue/PR or decision-document reference, candidate release ID, source and local snapshot checksums, implementation SHA, parity report and remaining blockers. Integrate candidate releases first as research/shadow; preserve previous model versions and observed scores. Report work that cannot be reproduced.
4. **Approval and deployment:** compare old vs candidate on identical cohorts, evaluate prospectively where required, and obtain explicit user approval for role/authorization changes. Use the existing append-only model registry rather than a second source of authority. Record the actual installed operational SHA and model manifest hash; each operational run pins the approved release. Test rollback. An approved code merge is not itself permission to promote a model.
5. **Feedback:** Claude exports immutable predictions, quote provenance, outcomes and reconciled, privacy-safe cash P&L evidence to the existing research handoff path. ChatGPT evaluates them against the exact release and cohort. Do not equate cash P&L with hypothetical or backtest returns.
6. **Reconciliation:** after meaningful release changes and at least weekly during active integration, compare research candidate IDs, received/implemented versions, deployed champion/challenger IDs, Git SHAs, data snapshot hashes and cutoffs, unresolved blockers and golden-test results. Reuse existing decision records and PRs to record workflow states RESEARCH, READY_FOR_IMPLEMENTATION, IMPLEMENTED, VALIDATED, APPROVED/DEPLOYED or BLOCKED. These workflow states do not replace model authorization. Schedule automation only when explicitly configured and verified.

GitHub synchronizes versioned code, specifications, fixtures and manifests, not chat histories, uncommitted changes or local SQLite data. Keep the existing modeldata SQLite store and separate accounts SQLite store on local disk, transfer consistent checksummed backups or controlled extracts through the approved private storage, and verify restore/import integrity and source coverage. Do not commit sensitive data to Git. Do not create another database or registry just to support the handoff.

### Transition and acceptance

Claude must acknowledge and inventory the unfinished operational scope for NFL, NHL, NBA, NCAAFB and NCAABB, classify the open PRs by operational dependency versus scientific research, and reconcile the operational dependency stack on the actual current heads. Preserve all existing requirements (manual lines; exact source odds; all-row ledger; positive-EV filtered view; tiers; push/tie refunds; full/adjusted Kelly and method/status; external comparisons where available; chronological export and cash P&L with verified lineage). Missing inputs stay blocked, not zero or pass. Do not mass-merge research PRs, retire historical artifacts, or enable a new model by implication.

Retain C0–C7: common runtime/contract, golden replays, per-sport prospective comparisons, account lineage, user-approved cutover and rollback. Claude owns operational implementation even while a sport remains blocked. ChatGPT's matched-board checks are independent scientific acceptance evidence only. The research plans and their scheduled analyses remain separate, nonblocking and unchanged unless explicitly revised. Cloud hosting remains separate from the application handoff.

**Completion evidence:** per-sport acknowledgement, operational dependency reconciliation, verified installed release/data manifests, test and prospective parity report, dated approved cutover record, and a successful reproducible application run. This documentation alone does not establish synchronized runtime or data.

