# NCAAFB betsheet reconciliation · December 26, 2026

## Shared entry point

The operational base is `f7a5e377af756f093e94e207b3ee84bef5f303b0`.
The prior installation was `ddbf8d230a1bea60cb4f6eb300d3f31f46293054`.
The consensus change came from `5cc9e598d4194591e62134030f780bfb32797baf`.
Use the installed action for either assistant. The active checkout can be
on an unrelated branch. Read the latest verified sheet without refreshing
unless a new board is requested.

```powershell
$task = Get-ScheduledTask -TaskName 'Gambling NCAAFB morning'
$runtime = $task.Actions.WorkingDirectory
$repository = 'C:\Github\Sports-Betting'
$published = Get-Content "$repository/data/daily/NCAAFB/NCAAFB_current.json" -Raw | ConvertFrom-Json
$run = Split-Path -Parent $published.run_dir
$published.files
Push-Location -LiteralPath $runtime
try {
    & "$repository/.venv/Scripts/python.exe" -B -s -m gambling archive verify $run
} finally { Pop-Location }
```

Check the run date, capture and publication status. A locked copy may be stale.
Use the verified run directory for display. For a **fresh** board, run
`& "$runtime/scripts/morning_ncaafb.ps1" -Repository $repository` once.
The scheduled task uses this same runner at 7:30 a.m. Central.
A manual invocation does not certify a scheduled run.

1. The runner refreshes results and invokes `ncaafb-refresh --include-phases`.
   The default fresh command follows the same path. Preserve the Bovada
   capture, quote timestamps, original R13 receipt and original-only replay.
2. `publish_daily` adds the frozen Phase 6, Phase 7 and W8 rows once.
   The master, eight-column HTML and workbook share the projected ticket
   and signal evidence. Model comparison, SP+, 4W and tracked YTD coverage,
   paper history and the account tables remain distinct. Use the tracked
   September 19 floor and first verified September 20 date for 2026.
3. `consensus_indices` requires three matching positive releases for one
   full-game pregame moneyline offer. No blend, new probability or new
   authorization results. An empty selection produces headers and a count
   of zero. The ordinary positive view remains the default.
4. `publish_primary` verifies the source hashes, positive subset and exact
   consensus membership before publication. The archive seal and current
   copies follow, then line-history ingest. The master and consensus CSVs
   join the original three fixed paths. The two 8 a.m. validations keep
   their own sealed inputs, schedule and revisions.

For a coordinated update follow the [morning routine](../operations/morning-routine.md)
and use the reviewed main revision. Check the task's working directory and previous
task XML, verify the installed replay, and compare schedule and validation
hashes. To roll back, restore the previous task definition saved in the
versioned runtime. Leave historical run folders and validators intact.

## Verification

Private run `20261226T040923Z_45cea561`, capture `20261226T040928Z_bb9b8f`,
selected 04:09:30 UTC on December 26. R13 scored at 04:09:34 UTC and the
combined score clock was 04:09:37 UTC. The replay used a private copy of
the parent receipt and its listed files in a separate directory. The
historical clock was used only in the offline replay.

| Input | SHA-256 |
| --- | --- |
| R13 archive | `01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247` |
| Quotes | `457487c5e519b5c800690ce7aee3d750bf14670d10a5ddd99023594978e38b10` |
| Parent receipt | `9e7d5c6df06bb57f8f8cd89516be42769d63356834846a268dd1c8a0a46424a8` |
| Daily receipt | `4e865779599f5e8bc1fb7d3511a7b782bfcc51cf983bfe80ab46333a16e20ba3` |
| NCAAFB_JOINT_ANALOG_P6_20261219_V1 | `916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461` |
| NCAAFB_P7_JOINT_TILT_20261219_V1 calibration | `a3b8ad757f73fd8412a58d61a0f6799bc7c2d4625e791ef8e9c083a1f6ce8a76` |
| NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 | `ffd560d67c42378ec1385fa12b986bf9d4cac4a43991d72458812ee35f6f2577` |

- `python -m gambling reproduce <run> --r13-archive <archive>` reproduced
  240 original rows within 1e-9. Replaying the combined publication matched
  all four archived CSV hashes for all rows, positives, coverage and W8
  outlooks. The 24 games yielded 576 rows, 131 positive rows, 61 distinct
  positive sides and 15 consensus selections. An independent grouping by
  offer agreed with all 45 consensus rows. All prior workbook tabs remained.
- The earlier `20261222T051819Z_de87e139` ledger yielded the same 66 rows
  as its separate December 21 consensus export. Neither replay published
  to the live current paths.
- With `NCAAFB_DATA` and `NCAAFB_RUN_DIR` set, `python -B -s -m unittest
  discover -s tests -p "test_ncaafb*.py" -v` passed 328 tests. The six
  current-copy tests, `node tests/inline_boards.cjs`, `python -m gambling audit`,
  `python -m gambling replay --date 2026-11-11` and `python -m tests.golden.replay
  --fixture NCAAFB_20261102 --require-execution` passed.
- A temporary merge with the separate role change at `d8136de` passed 58
  override, publication and account-link tests. This compatibility check
  applied no migration and granted no change in authority.

## Deployment and handoff

The version 16 installation at `6856d1e769fc299aec15acae5c41adb95475351f`
uses the same migration set, runner and model inputs as the previous runtime.
The NCAAFB installer saved the old task definition. The existing 07:30 CT
trigger, settings, principal, frozen input hashes and 08:00 automation
and validation revisions matched all 26 checks. The installed offline
replay returned INTACT for all 63 files. The next fresh combined publication
will populate the two additional current paths. No old publication was replaced.

While reconciling, PR #184 merged to `8d233f1d47fdd56c363ceb1bd0ed67f11169b1c7`.
The integrated version 17 build uses its effective role resolver for the
master, combined workbook, HTML and consensus, including unavailable W8
Adjusted Kelly after 05:19 UTC on December 26. An effective-time fixture
exercises the three model rows through both HTML files and all four workbook
views, while retaining the original zero in the sealed diagnostic field.
The pre-decision replay matched all six CSVs between builds, including
the master and consensus files. All 345 NCAAFB tests passed on the integrated
build. The 38 current-copy, shared layout, college basketball delivery and
postseason override tests passed together.

The full offline Python 3.13 discovery on the version 16 worktree ran
2,027 tests with 257 skips and five unrelated failures. Three Windows
file-lock errors in modeldata delta and the NFL local-path mismatch
reproduced on the unmodified base. The NBA exporter failed to resolve
Git HEAD during discovery and passed in a separate 17-test run.
The basketball blocked-board template regression found during integration
was fixed before the final offline discovery.

For the next release, include this branch in the reviewed main build
before running `scripts/apply_betsheet_update.ps1`. Coordinate all consumers
of the shared scoring database. Installing only the version 17 NCAAFB
runner would let its ingest apply migration 0017 while older jobs still
expect version 16. Verify all runtime commit IDs and the first fresh primary
receipt after the update. Confirm both validation jobs remain unchanged.
