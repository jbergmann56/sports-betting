# NCAAFB operational cutover to Claude — Phases 1–3 and chronology refresh (2026-12-10)

Base: `main` at `553eb9c` (PR #68). Work branch: `feature/ncaafb-chronology-20261210`.
No model, calibration, tier, eligibility, sizing, recorded score, wagering authorization or real P&L changed.

## Phase 1 — repository and authority reconciliation

| Item | Result |
|---|---|
| PR #52 (R13 operational bridge, replaces #29) | In `main` as `9ecc3fa` |
| PR #53 (NCAAFB research import from #26) | In `main` as `4a4ac13` |
| R13 archive `NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip` | SHA-256 `01d61849…7fe247` matches `r13_bridge.ARCHIVE_SHA`; 56 members verified; `production: NO` |
| v14 workbook checksum in the 2026-12-10 handoff | `389007e8…15aef2c7…8838`. It is 59 hex characters, a corrupted copy. Canonical value (S25): `389007e897ce5701196da887f2e0ba101df0b15aef2c734993d8e8c994eb9838` |
| 52-task Plan A register | Only task IDs and one-line workstream summaries are in the repo (S24/S25). The original task text with acceptance criteria was not found. Status stays 27/52 from S25. Nothing is credited without its criteria. |

Model roles verified against `docs/sports/ncaafb.md`, `legacy_models/ncaafb/authority.json` and the R13 `RELEASE_AUTHORITY.json`:

| Component | Release | Role recorded in the repo |
|---|---|---|
| Spread | `NCAAFB_SPREAD_PP_V2_20261028` | Champion (frozen W8+ adapter: authorized, provisional, Health Watch) |
| Spread | `NCAAFB_SPREAD_CONTINUOUS_V1_20261023` | Challenger, not wager-authorized |
| Spread research | Shadow V3 `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119` | Research only |
| Moneyline | `NCAAFB_ML_W8PLUS_RULE` (shared) | Frozen adapter: authorized. R13: probabilities withheld |
| Totals | `NCAAFB_OU_RESEARCH` (shared) | Research, zero allocation |
| Postseason Champion (model weeks 90/91/92) | not recovered | Deferred. The regular-season Champion is the postseason *Challenger* (`ncaafb-postseason-recovery.md`) |
| Adjusted Kelly | joint expected-log optimizer | Not recovered (S25 E2). The 14,401-row `posterior_quadrature.csv` belongs to the continuous challenger |

### Open authority conflict (for the user)

On 2026-12-01 the user decided, in the Claude NCAAFB chat, to keep the Oct 28 user-approved authority: V2/V1 spread tiers and the ML Tier A rule with its probability. ChatGPT's Week 13 certification restriction was not adopted. That decision was never recorded in this repository.

The R13 runtime in `main` enforces the opposite:
- `ncaafb_daily.render_ledger` rejects any row with `production != "NO"`;
- R13 `score_all.py` emits no ML probability ("Week 13 probability authority withheld");
- S02 (2026-12-04) states that the R13 restriction is not lifted.

On the Dec 5 board this mattered for one row. Buffalo +265 vs Toledo passed the original ML gate (total 49.5, Toledo published SRS 2.55 < 10). Under the Oct 28 authority it would carry an A existing probability; R13 emitted none.

Nothing was changed here. Recording or reversing the Dec 1 decision is the user's call (see the PR).

## Phase 3 — frozen replay certification (pinned model environment)

Environment: Python 3.13, numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, scikit-learn 1.8.0 (`requirements-models.txt`).

| Check | Result |
|---|---|
| `python -m tests.golden.replay --fixture NCAAFB_20261102 --require-execution` | PASSED. 9/9 artifacts IDENTICAL; max abs diff 1.5e-13 (`weekly_ratings.csv`) |
| Nov 2 regression sheet `NCAAFB_20261102_betsheet.csv` | 496 rows, 62 games. 12 SCORED + 8 CONDITIONAL_SCORED = 20 priced. 12 QUALIFIED (6 PRODUCTION_QUALIFIED + 6 continuous V1). 2 LEAN. 1 UNSCORED (UAB SRS gate, not Pass) |
| R13 `tests/replay_week11.py` (untouched) | PASS. 67 games, 201 market records, tiers exact, max abs error 9.9e-17 |
| R13 internal suite (`PYTHONPATH=src python -m unittest discover -s tests`) | 51 tests OK, 0 skips |
| Shadow V3 frozen replay (`ncaafb_shadow.replay`) | Week 12: 61 games, 305 numeric cells, max error 3.9e-16. Week 13: 126 rows, 630 cells, 4.2e-16. Reports four Week 13 matchups without features (resolved below) |
| Full repository discovery `python -m unittest discover -s tests` | 1,312 tests OK, 69 skipped. All skips need private or external inputs: 36 NFL frozen export, 12 external capture fixture, 10 V1 replay directory, 6 pinned V1 archive, 2 `GOLDEN_EXTERNAL_DIR`, 1 pyarrow, 1 NBA runtime package, 1 feature-source repro |

The handoff's "759 OK / 69 skips" was the PR #52-era count.

## Chronology refresh (new code)

### Gap

The R13 feature refresh (`cfb_features.compute`) needs every week before the slate complete. The R13 base schedule (`data/feature_audit/cfb_retrospective_schedule.csv`, SHA-256 `70bf24aa…`) ends with:
- Week 13 incomplete;
- four flex-scheduled Week 13 games held as `LOCAL_REVIEW:` placeholders;
- no Week 14 (conference championships).

R13's own tools fill finals only for event IDs already in the schedule, and append only future-dated rows. So no strict-mode refresh was possible after Week 12.

### `gambling/betsheets/ncaafb/chronology.py`

`python -m gambling ncaafb chronology` builds a new R13-schema schedule (never edits the base) from either:
- raw ESPN NCAAFB scoreboards recorded by `python -m gambling results fetch` (evidence `ESPN_RAW_CAPTURE`); or
- a browser-observation TSV (evidence `BROWSER_OBSERVATION_TEXT`).

It fills finals, applies provider kickoff corrections, and resolves a placeholder only on an exact match of season, week, team IDs (from the base's own 138-team map) and kickoff. It appends regular-season FBS events.

It skips:
- FCS opponents (`TEAM_NOT_IN_FBS_BASE`);
- postseason (`POSTSEASON_NOT_IN_REGULAR_CHRONOLOGY`);
- possible duplicates (`POSSIBLE_DUPLICATE_UNRESOLVED_IDENTITY`).

Any conflicting final, tie, or team/week mismatch stops the build with nothing written. Output is labelled `PROVISIONAL_SOURCE_DECLARED_NOT_AUTHENTICATED`.

### Run of 2026-12-10

**Input.** ESPN scoreboards read through the built-in browser at 2026-12-10T17:50:50Z, 80 events. Each row carries the SHA-256 of the scoreboard text it came from. File SHA-256 `f195ad8a…6fb5f840`, committed as `tests/fixtures/ncaafb/espn_browser_obs_w13_w15_20261210.tsv`. These are browser text observations, not raw provider bytes.

**Output.** 775 rows, SHA-256 `7449aa865530951c5530d66dc065fb7b81f4b52a1fff826205cabe7880a022e9`.

| Category | Count | Detail |
|---|---:|---|
| Finals applied | 69 | All Week 13 games |
| Placeholders resolved | 4 | 401860926 Boise State @ Colorado State, 401860929 San Diego State @ Washington State, 401860928 Texas State @ Utah State, 401860927 Oregon State @ Fresno State. Closes the "four separate missing provider-ID crosswalks" left open by `WEEK13_OFFICIAL_SCHEDULE_20261206.md` |
| Kickoff corrections | 44 | Mostly R13's `05:00Z` time-TBD placeholders. Includes 401864546 Air Force @ New Mexico (Nov 28 → Nov 27 21:30Z) and 401866475 UMass @ Bowling Green (17:00 → 20:30Z), both already corroborated by the Dec 6 official-schedule review |
| Championships appended | 10 | Neutral: MAC, Big 12, SEC, Big Ten, ACC. Campus-hosted: C-USA, Sun Belt, American, Mountain West, Pac-12. ESPN flags match the recovered postseason HFA convention, including the Pac-12 game at Albertsons Stadium (home) |
| Conflicts | 0 | |

**Feature check.** R13's own `cfb_features.compute(week=15, cutoff 2026-12-10T18:00Z, observed 17:50:50Z)` accepts the schedule in strict, non-retrospective mode: 387 rows, Weeks 8–15. An independent port of the frozen formula agrees on all 387: |ΔSlope| 0, |ΔZ| 4.4e-16, |ΔPFPA| 0.

With the complete 69-game Week 13 population, LSU @ Arkansas Z = −1.77504. This matches R3 and the Nov 24 certification. The −1.767782 value came from the 65-game archive population.

## Army–Navy readiness (Week 15, ESPN 401862844)

Sat 2026-12-12, 2:00 PM CT, MetLife Stadium (neutral; Army home). Regular season, so inside the Week 8+ scope.

| Feature | Value | Consequence |
|---|---|---|
| Z | +0.0444 | No V2/V1 spread signal (gate is |Z| ≥ 1.243) |
| PFPA total | 56.5 | PFPA Under Lean only if Bovada total ≥ 61.5 |
| ML regime | — | Needs a +250..+400 dog with total 45–55 |

Shadow V3 will emit its own spread probabilities from the pasted board. Bovada prices are needed. The cloud workspace and the device VM cannot reach Bovada.

Command on the user's machine:

```
python -m gambling results fetch --sport NCAAFB --date 2026-11-24 --through 2026-12-06
python -m gambling ncaafb chronology --base <R13 base schedule> --through <now UTC> --output <run>/schedule.csv
python -m gambling ncaafb score --archive <R13 zip> --date 2026-12-12 --paste board.txt --week 15 \
    --schedule <run>/schedule.csv --cutoff <UTC before kickoff> --source-observed <UTC> --output <run>/out --xlsx
```

## Next

1. User decision on the authority conflict above.
2. Run the raw-capture chronology on the user's machine and compare it with the browser run (expected identical rows).
3. Score Army–Navy from the pasted board.
4. Bowls/CFP (model weeks 91/92) remain research comparisons only.
5. Plan A F9 (authenticated daily repeatability) and the eight-sheet workbook from the 2026-12-10 handoff remain open.
