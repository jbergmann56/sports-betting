# NFL bet-sheet migration plan

Written 2026-12-08 for a fresh session. It covers moving the NFL bet sheet from ChatGPT to the repo pipeline, modelled on the NBA migration (N3–N8, complete and approved 2026-12-08). Read the "Hand-off context" section first, because it covers what a new session would otherwise have to rediscover.

## 1. Hand-off context

### Ownership and standing rules
- **Ownership.** Claude owns the operational work: bet sheets, ingestion, database maintenance and account reconciliation. ChatGPT owns research.
- **Standing rules.** Read the project doc `claude/GAMBLING_PROJECT_STANDING_RULES.md` before starting. In short:
  - No model refits or promotions without Berg's dated approval.
  - Never fabricate prices, start times or probabilities.
  - Bovada prices only. All times in Central.
  - Migrate one sport at a time.
  - Account exports, browser sessions and account data stay out of the public repo. Account data stays in its own database.
  - The Odds API key is quarantined. Do not use it.
  - Do not publish private recovery archives to GitHub.

### Repository
- **Repo.** `jbergmann56/sports-betting`. Berg's local checkout is `C:\Github\Sports-Betting`.
- **Delivering code.** Sessions cannot push to GitHub. Write a git bundle to `data/handoff_patches/` and give Berg the `git fetch <bundle> <branch>:<branch>` and push commands.

### Environments

| | Device VM (`device_bash`) | Cloud container (`Bash`) |
|---|---|---|
| Python | 3.10. Cannot parse nanosecond or `Z` timestamps, so run the accounts code in the container. | 3.13. Runs the full test suite. |
| Network | Reaches GitHub raw, which is how the nflverse `games.csv` download works. | Cannot download nflverse (403). |
| Restrictions | Cannot delete files in connected folders. Git leaves lock files behind, so move a stale `.git/maintenance.lock` aside rather than deleting it. | Can `git fetch`. Cannot push. |

### ChatGPT assets
These are in `G:\My Drive\Analytics\Gambling\backup_files`:
- **`NFL_BETSHEET_AUTHORITY_V1.zip`**: ChatGPT's current NFL sheet. It contains:
  - the runner `nfl_run_betsheet.py`, with the run commands in `run_r8.sh`;
  - `frozen/nfl_score_week11.py`, `nfl_feature_cutoff.py`, `nfl_chronology_gate.py` and the nfelo files;
  - inputs for the Week 11 and Week 12 boards and the Nov 17 and Nov 18 boards;
  - `authority_validation/output_hashes.json`.
  - The runner writes everything except the xlsx without `artifact_tool`. On 2026-12-08 its re-run `ledger.csv` files matched the shipped hashes.
- **`NFL_PLAN_A_CP64_HANDOFF.zip`** (Dec 4, research): `gambling/betsheets/nfl/*`. This is `manual_run`, `capture_v1`, `nfelo_*`, `wager_attribution` and `scoring_archive`, from commit `ca5ebc6` on `origin/sport/nfl-checkpoint-20261128`, which is PR #19.

### State on 2026-12-08
**Bundle `data/handoff_patches/nba-n8-nfl-slate-20261208.bundle`** holds two branches:
- `nba-n8-approval` (`8c4cfff`): the NBA approval and receipt.
- `nfl-migration` (`025a8dc`): the NFL champion fix. It includes `nba-n8-approval`.

**The champion fix** (decision record `docs/research/decisions/2026-12-08-nfl-rev2-cal-slate-cutoff.md`, approved by Berg 2026-12-08):
- **New champion.** `NFL_REV2_CAL_SLATE_20261208`. Same frozen REV2-CAL files and no refit. The features now use all games before the target week's first game day, where the old script stopped at 2026-10-27.
- **Old champion.** `NFL_REV2_CAL_20261024` becomes a SHADOW comparison column.
- **Challenger.** `NFL_W8_FULL_SLOPE_20261026` is unchanged and still uses the frozen features.
- **Parity with ChatGPT Authority V1.** 141 of 141 champion markets and 16 of 16 challenger selections match exactly.
- **Code.**
  - `gambling/models/nfl/live.py`: `feature_cutoff`, `CUTOFF_SLATE` and `CUTOFF_FROZEN`.
  - `gambling/models/nfl/rev2_legacy.py`: `adapt_dual_sheet(mapping=...)`.
  - `gambling/pipeline/nfl.py`: `nfl/2` runs both cutoffs.
  - Migration `0013`.
  - Tests in `tests/test_nfl_slate_cutoff.py`, with the fixture in `tests/fixtures/chatgpt_nfl_authority_v1/`.

**Current pipeline.** `run_nfl_daily(slate, quotes_csv, ...)` scores one game date from a `gambling fetch` capture. It writes the legacy `betsheet.csv`, not `betsheet_run_v1`.

**Schedule.**
- The nflverse `games.csv` is at `data/nfl/nflverse_games.csv`; refresh it with `python -m gambling nfl-schedule` on the device.
- Week 13 is final.
- Week 14 has 15 games, Dec 10–14. The first game is Thursday, Dec 10.

**Accounts.** The ledger covers Sep 20 – Dec 8. NFL: 92 settled tickets, $2,577.33 staked, −$642.82. No NFL bets Dec 1–7.

### NBA patterns to reuse

| Pattern | NBA file |
|---|---|
| Board paste and capture intake with freshness labels | `gambling/pipeline/nba_board.py` |
| `betsheet_run_v1` writer with cash, retro and exposure columns | `gambling/pipeline/nba_v1.py` |
| v1 contract (54 core columns plus additions) | `gambling/betsheets/contract.py` |
| Retrospective attribution | `gambling/performance/retro_nba.py` |
| Dual run against ChatGPT outputs | `gambling/pipeline/nba_dualrun.py` |
| Cutover decision and receipt | `docs/research/decisions/2026-12-08-nba-operational-cutover.md`, `sync receipt` |

## 2. Phases

Each phase ends with tests passing on 3.13 (`python -m unittest discover -s tests -p "test_*.py"`), a commit, and a bundle.

### F0: Land the champion fix (Berg, then one session step)
1. Berg pushes both branches from the bundle and merges `nfl-migration` into `main`. It includes the NBA approval.
2. **Back up the live database.** Copy `data/gambling.sqlite` to `data/backups/<stamp>/`.
3. Add migration 0014 for the W8 challenger (section 3, decision 1). Then apply migrations to the live database (0011–0014).
4. Run `sync preflight` and `sync receipt` for `NFL_REV2_CAL_SLATE_20261208` (and record the W8 slate release), with the decision record as `approval_ref`, the implementation commit on `main`, and EXACT parity.
5. Run `sync reconcile`.

**Done when:** reconcile shows the NFL champion as `APPROVED_DEPLOYED` and no issues.

### F1: Week 14 sheet on the current pipeline (urgent: before Thu Dec 10)
This does not wait for F2–F6.
1. Refresh `games.csv` on the device and confirm Week 13 is 16 of 16 final.
2. Get the board, using one of:
   - `python -m gambling fetch --sports NFL` on the device;
   - a board Berg pastes. That needs F2's paste parser, so prefer fetch for this week.
3. Run `python -m gambling daily --sport NFL --slate 2026-12-10`, and again for 12-13 and 12-14 as the boards firm up.
4. Hand Berg the champion rows, plus the stale comparison and challenger columns for context.

**Done when:** a Week 14 sheet exists with every price traceable to a Bovada capture.

### F2: Week-based board intake
NFL boards are a week, Thursday to Monday, not a single date.
1. Add `gambling/pipeline/nfl_board.py`, modelled on `nba_board.py`:
   - It loads a capture CSV or a pasted pipe table (Berg's ChatGPT-style paste).
   - It maps team names to nflverse codes, reusing `live.TEAMS`.
   - It joins start times from the schedule, using the nflverse `gameday` and `gametime`, which are Eastern. The Week 12 audit found board/schedule start-time conflicts, so record `start_time_source` and flag the conflicts. Never overwrite a Bovada start time silently.
   - It labels freshness `CAPTURE_TIMESTAMPED`, `USER_ASSERTED_PREGAME` or `HISTORICAL_OR_UNVERIFIED`.
2. Add `run_nfl_week(week, board, ...)`. It scores the whole week in one scorer call (the driver is week-based anyway) and keeps per-game freshness. The per-date `run_nfl_daily` stays as a thin wrapper.
3. Exclude games already started at quote time and mark them UNSCORED with a reason, as NBA does.

**Tests:** paste-parser round-trips; the Week 11 and Week 12 boards from the fixture load to the same `board.json` the parity test uses.

### F3: `betsheet_run_v1` writer for NFL
1. Generalize `nba_v1.write_v1` into a sport-neutral core and add an NFL extension (`nfl_*` columns):
   - `nfl_week`
   - `nfl_feature_cutoff` (SLATE or FROZEN)
   - `nfl_slate_boundary`
   - `nfl_comparison_selection`, `nfl_comparison_tier` and `nfl_comparison_p` (the stale column)
   - `nfl_challenger_*`
2. Cash columns come from the accounts database, counting only tickets settled before the quote time (as `nba_v1._cash` does). Exposure covers open NFL tickets.
3. Outputs are `betsheet_v1.csv`, `.json` and `.xlsx`, plus `betsheet_v1_positive_ev.csv`.

**Tests:** contract validation (`contract.py`) passes; column order is stable; no prices are invented for UNSCORED games.

### F4: Retrospective attribution (Berg asked for this for NBA; do the same here)
1. Add `gambling/performance/retro_nfl.py`, modelled on `retro_nba.py`, with class `RETROSPECTIVE_CURRENT_AUTHORITY`.
2. Re-score each settled NFL ticket's game and market under the slate champion. Use the week's features as of that week's slate boundary and the ticket's own price.
3. Report by tier, market and week, and compare with the stale champion's attribution.
4. Write the report to `data/accounts/reports/retro-nfl-<date>/`, never to the repo.

Covers the 92 tickets.

### F5: Dual run against ChatGPT
1. Add `gambling/pipeline/nfl_dualrun.py`, modelled on `nba_dualrun.py`. It runs our week pipeline on ChatGPT's inputs (Authority V1 boards, and CP64 if it has different boards) and compares at the contract level. The key is week, away, home, market and side.
2. The expected result is exact for selection, tier and probability; F0 already shows this at the model level. Every difference in non-model columns gets a written classification: ChatGPT research-only, presentation, or bug.
3. ChatGPT columns that are research and are **not** ported unless Berg asks:
   - push proxy
   - segment archive / paper P&L
   - joint scenarios
   - `historical_policy_tier`

### F6: nfelo baseline (approved by Berg 2026-12-08: include it)
1. Port nfelo as a pinned external baseline input, as the NBA Dunks and Hoops probabilities work: hash-recorded, labelled `EXTERNAL_BASELINE`, never used for authority or sizing.
2. Start from CP64 `gambling/betsheets/nfl/nfelo_*` and Authority V1's nfelo files (`inputs/nov18_nfelo.csv`) to find where ChatGPT got the numbers and in what format.
3. If the source is a public page, record its URL, retrieval time and hash on every run. If it can only be obtained by Berg pasting or exporting it, build the intake for that and ask him for the Week 14 file.
4. A week without nfelo still produces a sheet, with the columns set to `NOT_SUPPLIED`.

### F7: Retire the ChatGPT NFL sheet and PR #19
1. Decide with Berg how to handle PR #19 and CP64: fold the useful parts (the capture and wager-attribution ideas) into F2 and F4, then close the PR as superseded. Don't merge it wholesale; it duplicates the pipeline.
2. Write a cutover decision record, `docs/research/decisions/<date>-nfl-operational-cutover.md`, listing the evidence from F1–F5. Berg approves it with a date.
3. Record the receipt, run reconcile, and update the project doc and `IMPLEMENTATION_PLAN.md`.

## 3. Decisions

Berg decided these on 2026-12-08:
1. **W8 challenger moves to slate features.** Register a new release, `NFL_W8_FULL_SLOPE_SLATE_20261208`, in a new migration (`0014`). Its role is CHALLENGER, with no scoring authority and no wagering, and its artifact rows are copied from `NFL_W8_FULL_SLOPE_20261026`. The old W8 release becomes SHADOW. Mapping changes in `gambling/pipeline/nfl.py` `RUN_MAPPINGS`:
   - the slate run maps both `champion` and `challenger` columns to the slate releases;
   - the frozen run maps both to the SHADOW comparison releases.

   Parity is already shown: 16 of 16 challenger selections exact on slate features. Add the decision record `docs/research/decisions/2026-12-08-nfl-w8-slate-cutoff.md`, citing Berg's approval of 2026-12-08, and extend `tests/test_nfl_slate_cutoff.py` (registry roles and challenger parity through the pipeline). Do this in F0, before the Week 14 run.
2. **nfelo is included.** See F6.
3. **NFL bet sizing stays as it was.** The same Kelly fraction and caps the REV2-CAL champion carried. Do not change sizing code or parameters.

Still open:
- **PR #19.** Close it as superseded after F7 (recommended), or keep it as a research branch. Ask Berg at F7.

## 4. Order and estimates
- F1 first, because of the Thursday deadline. It needs only F0's push.
- Then F0 steps 2–5, F2, F3, F5, F4, F6, F7.
- F2–F5 is about two working sessions. Bundle after each phase so Berg can push incrementally.
