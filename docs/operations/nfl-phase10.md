# NFL Phase 10 operational review · December 19, 2026 Central

**Open for operational acceptance.** The user authorized the Phase 10 work. Only the previously
approved v4 revision runs in production. The application owner retains integration and rollback
authority. No model, wager, exposure, settlement or schedule change. The monitor uses read-only
data access. It cannot issue a certificate or grant acceptance.

## Identities and boundaries

- Main base b58ff155ae4d4834d7fa13e7b4c01884acfe3a9e includes the reviewed
  [research grader](https://github.com/jbergmann56/sports-betting/pull/98) and
  [cross-sport presentation](https://github.com/jbergmann56/sports-betting/pull/101).
  These changes are outside the scheduled scoring runtime.
- Approved [PR 85](https://github.com/jbergmann56/sports-betting/pull/85) revision
  f9bbae63f316dcbd18da350eb43ac4fdc8c466e9. NFL_REV2_CAL_SLATE_20261208 is champion,
  NFL_W8_FULL_SLOPE_SLATE_20261208 is challenger. NFL_REV2_CAL_20261024 and
  NFL_W8_FULL_SLOPE_20261026 remain shadows. Preserve conditional moneylines, all missing
  states, original tiers, permissions and Kelly restrictions. No substitution of research outputs.
- Private evidence root NFL_phase10_20261219. Keep raw inputs, account-bearing context,
  manifests and report files outside Git. The deployment receipt remains in
  NFL_2026_W15_phase5/deploy_20261218T184004. The [Phase 6 record](../research/nfl/2026-12-19-phase6.md)
  supplies the independent locked outcome protocol.

## Monitoring and cadence

Use the project environment with a clean checkout of the reviewed monitoring revision.
Run after the final Central slot for each date from Dec 19 through the Jan 11 registration end.
Create a new private output filename on every attempt. Backfill missed dates in order.
The day selects scheduled evidence. Performance reflects the receipt inventory at report time.

```
python -m scripts.research.nfl_phase10 --data DATA --phase6 PRIVATE_PHASE6_FOLDER --day YYYY-MM-DD --out NEW_PRIVATE_JSON
```

1. Verify the live task XML action, working directory, settings, triggers, principal, deployed SHA
   and clean status separately against after.xml. Check all log slots, exit codes, capture hashes,
   900-second freshness, release roles, authority, ledger, input pins, replay and interactive rows.
   Count already-started exclusions separately. Never include ad hoc runs as scheduled evidence.
2. Compare predictions across adjacent scheduled boards, including the previous day's final board.
   Match event, market, side, line, odds, release and probability basis. Flag absolute changes above
   1e-9 for review. Changes can reflect legitimate inputs. Report entries, exits and empty intersections.
   Do not treat repeated board observations as independent games.
3. Consume the Phase 6 locked research receipts offline. Report Brier score and log loss on decisive
   original forecasts by role, market and tier when available. Keep refunds, blocked games and
   pending counts separate. Check joint support, tie and integer push calibration separately.
   Alert on disputed or unsupported outcomes and missing finals after 12 hours. Elapsed time never
   supplies a result. Preserve the Phase 9 independent holdout. This monitor cannot evaluate new
   releases without an approved lock. This is forecast performance only. Phase 8 owns reconciled cash.
4. Review daily. On errors preserve the report and inputs, retry transient failures separately and
   escalate persistent integrity or authority failures to the owner. Suspend any acceptance decision.
   No automatic deployment, schedule changes, model fitting or wagering.
5. Proposed operating cadence for owner sign-off is rolling seven-day verification after each complete
   day and formal recertification every 28 days while scheduled, before a new season, and immediately
   after any runtime, model, authority, capture, schema, scheduler or recovery change. Require a new
   clean seven-day window after material changes. Repeat the isolated recovery drill at each formal
   review. No automatic extension past the registered season.

## Recovery rehearsal

Tested against the sealed 20261218T001606Z input. Its captured board SHA-256 was
`7d9fc61062d50b39c294bd0f738555265d7d60e8695b2c8b2494db687a96ff84`.
The private drill-closed.py accepts a new report path, expected clean checkout SHA and pipeline
version, in that order. It copies both SQLite sources into a disposable directory via read-only
connections. Run first in v3 checkout 895bb76ae4a3e09e01b4620641457542437c1560 and then in
the approved v4 checkout. Synthetic times offset by 13 and 14 seconds avoid key collisions.
Each scored 16 games, 96 sides and 384 rows across four releases, recorded seven input pins,
verified archive integrity and reproduced its own ledger. Cross-version byte equality is not expected.
Neither run counts toward certification.

The initial rehearsal completed replay but failed Windows cleanup because a SQLite handle remained
open. Explicitly closing the handle fixed cleanup. Removed the abandoned temporary database and
repeated both drills successfully. A cloned task definition accepted the before.xml action and then
the after.xml action. The restored clone matched the original. A fresh live export also matched.
No task was registered or launched by the drill.

For an authorized incident rollback, preserve logs, exports, inputs and databases. Verify the exact
fallback checkout first. The old action points at a mutable working copy, so never blindly reinstall
that XML. The owner must review the target revision, paths and environment before switching only
the action. Verify unchanged triggers and principal, replay the sealed sample and independently
validate the next real scheduled run. Restore the approved v4 action only after owner release review.

## Initial evidence

December 19 Central, all three scheduled launches. Each had 15 games, 90 sides, 360 rows, seven
pins and two research positives. No production-qualified rows. The final run excluded 24 rows
belonging to one started event. Across adjacent snapshots 12 and 17 model probabilities respectively
matched on unchanged contracts. None moved above tolerance. One day cannot establish stability.

| Run UTC | Maximum quote age at start | Duration | Added / removed forecasts |
|---|---:|---:|---:|
| 20261219T133107Z | 169.80 s | 5.75 s | Initial |
| 20261219T210106Z | 62.86 s | 10.81 s | 10 / 10 |
| 20261220T001606Z | 174.37 s | 5.69 s | 5 / 5 |

At the initial check one of 15 joint trial outcomes was provisional. Paired and mixed negative
log losses were 1.333966 and 1.336516. All 11 original forecasts in the remaining subset were
pending. No interval, model ranking, cash estimate or holdout conclusion is supported.

| Private file | SHA-256 |
|---|---|
| monitor-20261220T040326Z.json | b2d2026620d1ba6a8f159a6b26321f433d8409240378a546e30060c6e8d0f5dd |
| monitor-20261220T040504Z.json | b434ed95588a5b116255de9dca2b0058df61aa441333f5a6cf952be2fda026aa |
| fallback.json | 2d291f06a4f1e6129aa346a855f240a8322c0b308fb47157c68524323b035fb5 |
| restore.json | 80ec50d4c58b5628cc1427f45104bf9f410c0425e53145d31fc7ff7983cf2695 |
| task-roundtrip.json | 5ba78f9de2e82d557296944b7c2626c039b3618ecba157122bd64e0b8449d895 |

`python -m unittest tests.test_nfl_phase10 tests.test_nfl_phase5 tests.test_nfl_phase6_grades tests.test_nfl_phase6 tests.test_nfl_phase7 tests.test_nfl_phase8 tests.test_nfl_kelly_guard tests.test_nfl_inline_layout`
passed 52 tests. The private JSON includes each manifest, schedule, capture, result receipt, ledger,
replay, role count and view identity.
Independent review identified missing scored probabilities and omitted locked games as
potential silent failures. Added rejection checks and regression assertions for both.
The second report passed all three scheduled boards with the strengthened checks.

## Acceptance handoff

### Independent review follow-up · December 19

The Phase 10 monitor opts into strict scheduled verification. Reproduction alone is insufficient.
Require semantic certification, exact model-only and core records, conserved views and a verified
predecessor when one is recorded. Check the seven deployed input paths and each file digest
against SQLite. A missing nfelo pin triggers review under this deployment profile.
Derive the active week from the archived schedule and Central day. Require each upcoming
game and all six offered sides. Already-started events can be absent or retained for audit.
Use the earlier of the scheduled and captured starts for the scoring cutoff. A missing market
or scheduling exception requires review, never a fabricated quote. Performance remains scoped
to the frozen Week 15 trial even while later weeks receive operational checks.

The same test command above passed 55 tests, including negative cases for incomplete pins,
changed bytes, semantic failures, schedule coverage, wrong week and cutoff differences.
All three December 19 runs passed the strict replay. Private report
`monitor-20261220T041542Z.json` SHA-256
`fa8e196fc0db209e908965e844f4de948e9745b13ca32c000365f79d8661c674`.

### Owner decision

Application owner to verify the approved runtime, automation and rollback evidence, record the
Phase 5 certificate, document the agreed recertification interval and integration receipt for any
approved changes, and explicitly record operational acceptance with release, data and review
identities. Record any unresolved Phase 6–9 restrictions without granting implicit approval.
Neither passing CI nor a successful rehearsal constitutes owner acceptance.

## December 22, 2026: nfl/5 runtime deploy

`scripts/deploy_nfl_runtime.ps1 -Commit <sha>` creates a locked, detached worktree `nfl-v5-runtime-20261222` at the reviewed commit. It confirms where the runtime writes data (`GAMBLING_DATA_DIR`, or a data link in the old runtime) and stops if it can't tell. It shares the old runtime's `.venv` (v5 adds no dependencies), checks the pipeline is `gambling.pipeline.nfl/5`, runs smoke tests, saves the current task XML under `data\backups\`, and re-registers "Gambling NFL" from the new worktree. Settings are unchanged. The triggers come from the updated `register_nfl_task.ps1`, which adds Saturday 12/26 at 2:30 and 6:00 PM for the 3:30 and 7:00 PM games. Rollback: `scripts\deploy_nfl_runtime.ps1 -Rollback` re-registers from `nfl-v4-runtime-20261218` (`f9bbae6`). Week 18 kickoffs are still placeholders; recheck triggers around 2027-01-04. The deploy is a runtime change, so the seven-day clean window restarts after it.

## Seven-day proof across redeploys (decision 2026-12-26)

Several sessions now redeploy the shared scheduled runtime, sometimes more than once a day. Under the original rule (one deployed commit for all seven days), every redeploy restarted the window, so it could never complete. From 2026-12-26 the daily check runs `verify_nfl_schedule --commit MAIN`. Each scheduled run may come from its own commit if that commit is a full SHA, clean (no uncommitted changes) and in the runtime's history or on `origin/main`. Every run must still pass `verify_nfl_run`: seal, SQLite rows, model-only pins against the rebuilt view, and `reproduce` from its own sealed inputs. The report lists the commits used. Passing an explicit SHA keeps the old single-commit rule.

## Redo a missed pin

When a scheduled run logs `PIN NOT WRITTEN` (for example, disk full on 2026-12-28), its sheet, record and seal already exist. Free the cause, then run `python -m gambling.modeldata nfl-pin data\daily\NFL\<week>\<run>` from the runtime. Pins are written in one transaction and the command is idempotent, so running it again changes nothing. The run's exit code in `morning_nfl.log` stays 1. The seven-day proof reads that log, so a day with exit 1 still counts as an incident to review at sign-off.
