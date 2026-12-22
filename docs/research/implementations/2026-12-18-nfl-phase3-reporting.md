# NFL Phase 3 · December 18, 2026

**Local implementation candidate for application owner review.** No merge, deployment, certification, model promotion or account change. The check tests whether the same frozen market selections can be reported with correct tie semantics, snapshot provenance and priced-side counts. Earlier runs remain immutable.

## Scope and lineage

- Fetched main `895bb76ae4a3e09e01b4620641457542437c1560`. The fetched sport/nfl head `f293ceab3688a335104f11dea59763e3c1327269` was an ancestor of main. Started from the local [Phase 1 timing corrections](2026-12-18-nfl-week15-timing.md) at `72cc60536c45dba2eb834067dca4395026718c60`. The separate Phase 2 decision is commit `8d0c2efeaf52705c375e4c96ec981be098793297` on `codex/nfl-phase2-20261218`. No changes were made in the unrelated active worktree.
- Local SQLite schema migration 15. The registry still assigns champion and scoring/wager flags to `NFL_REV2_CAL_SLATE_20261208` only. `NFL_W8_FULL_SLOPE_SLATE_20261208` remains the challenger. `NFL_REV2_CAL_20261024` and `NFL_W8_FULL_SLOPE_20261026` remain shadows. No migration or refit. Phase 2 confirmed the 28 registry links. Unchanged REV2 config SHA-256 `eba7e74904c17f0695f31afdc8965bf4d7de90b81f74e68def87332a46c05506`, W8 coefficient SHA-256 `326e78b15462bcd00c38182356a86eb659bea7a8a374510abe5e63a1675dc8bc`.
- Used sealed local `data/daily/NFL/2026-W14` and `2026-W15` runs from Dec 9 at 20:24:23 through Dec 18 at 13:31:08 UTC. Latest games snapshot SHA-256 `54e7eba80afbbc157ad1e987bdbafe8b737be17698ae18909d189d7d860e4dc5`. Every board retained its own saved timeline. The two manual processing timestamps were used solely as receipt times. No live fetch, inferred settlement, replacement odds, account join or nfelo refresh.

## Results

The original replay and candidate checks answer different questions. All 17 original seals and historical model replays passed on 5,136 rows. The v4 trial started from each original board and schedule using original run times in separate temporary directories. It preserved the [Phase 1](2026-12-18-nfl-week15-timing.md) restrictions.

| Test | Result |
|---|---|
| Two manual pastes | All 31 games blocked for missing pregame receipts. The 744 original model rows are historical evidence only. No candidate scores. |
| 15 recorded feeds | All 15 v4 sheets sealed and reproduced. 4,392 model rows across 1,098 priced-side observations. All contract ID comparisons identical. |
| Scoring parity | 219 priced rows. No change to numeric model probability, EV, original action, price, tier or Full Kelly. Release Adjusted Kelly remained unavailable. |
| Unknown NFL ties | 18 priced moneylines and their 18 complements became conditional. Nine champion rows lost production qualification for this reporting basis. The other three moneylines from Phase 2, including one originally qualified, belonged to blocked pastes. |
| Cutoff reporting | 1,020 slate input records reflect actual Week 13 or 14 latest snapshots. 1,020 shadow inputs retain the distinct latest rating snapshot through Week 7. The 180 other slate inputs in Phase 2 came from the blocked boards. |
| Positive view | 38 model rows and 29 distinct positive contracts summed within the 15 captures. Repeated observations across times are counted again. |
| Dec 17 evening Central | Five positive model rows across three contracts. All five were conditional. The shadow filter yielded three rows and the challenger filter one. Injecting a removed row left the current counts unchanged. |

The adapter preserves the frozen action while new weekly sheets withhold qualification on moneylines with no tie estimate. Numeric EV is per decisive outcome. No unconditional EV or tie rate is inferred. The [NFL-B05 evidence requirement](../decisions/2026-12-04-nfl-moneyline-tie-boundary.md) remains open. The mandatory quarter-Kelly fallback stays labeled as uncalibrated and separate from release values. The interactive summary separates conditional and unconditional means. This deterministic comparison has no outcome holdout, performance estimate or profit inference. Counts are clustered by game and recurring capture. No significance tests or multiple comparisons were performed.

## Verification

- The new reporting tests initially reproduced the incorrect qualification, missing identity and missing cutoff. The final tests also check legacy replay, cross-sport isolation and rejection of changed contract IDs and EV basis.
- `python -m gambling audit` reported integrity OK with no foreign-key errors. `python -m gambling replay --date 2026-11-11` returned 41 games.
- Project Python 3.12.7. Unittest discovery from `tests` split by module across ten workers passed 1,346 tests with 23 skips in 354 seconds. The preliminary parallel launcher had import errors until the tests directory was added to the import path. All ten corrected groups succeeded. Five of the skips passed separately with the pinned V1 archive. The remaining optional checks require the historical workbook dependency, external capture and golden fixtures, pyarrow, or an exported NBA runtime.
- The final targeted rerun covered 41 NFL and shared scoring/contract modules, including the added archive tamper case. Of 314 tests, 296 passed and 18 optional cases skipped in 178 seconds. These overlap the discovery run. All six offline HTML filter assertions passed.
- For the private replay use the project Python from the candidate root with the root on PYTHONPATH. Run `check.py <unused-output-name>` from the private Phase 3 evidence folder, then `node view_check.js <output>/audit_view.html`. The HTML check exercised the exported JavaScript with simulated filter controls. No browser rendering claim. The final matched check ran 20:56:14–20:58:16 UTC. Private `NFL_2026_W15_phase3/final_review/verification.json` contains source and implementation hashes and run-level results, SHA-256 `0322dfc6bef57f0cdc6db0199378444d638cad92af89871c6f09254519b2800d`.

## Integration boundary

This branch includes the local Phase 1 work. Apply it as one review stack. V4 handles new weekly runs, while versions 1–3 retain their original driver and probability basis for replay. Keep all sealed versioned outputs during rollback. Reverting the candidate restores v3 generation but requires the v4 checkout for v4 replay. The historical V1 workbook parity gap from Phase 2 is separate. The next step is application owner review and integration. Release approval and prospective validation remain independent.
