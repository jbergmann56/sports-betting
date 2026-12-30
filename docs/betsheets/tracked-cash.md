# P&L tracking start for all sports

Effective December 21, 2026, use September 19, 2026 at midnight America/Chicago as the earliest reporting date for every sport. The owner has no prior Bovada exports. Do not request older exports, use earlier activity or infer zero activity. Preserve historical evidence.

Label 2026 as **Tracked YTD**. Use September 19 when verified. The first complete export currently starts September 20 at midnight Central. Use that exact opening boundary when September 19 is unavailable, display the actual verified start and cutoff, and treat the missing day as unknown. This is the only opening exception. Keep gaps inside the period blocked. Later years start January 1 Central. Use reconciled original pre-bet links and distinct settled tickets. Keep four-week reporting independent and require the entire period within tracked history.

This setting applies to all sports and formats. Keep unlinked segments blank. A verified zero requires a settled ticket. Calendar completeness and tracked-period coverage are distinct. The NBA status `VERIFIED_TRACKED` records the latter. Opening-day coverage can move back to September 19 only if supported by complete, reconciled source evidence.

The December 21 5 PM NBA replay reproduced the original 120 model rows, including probability, EV, Kelly and authorization. Independent settlement SQL agreed with the local CSV, workbook, JSON and HTML outputs. Existing sealed deliveries and account databases were left unchanged.

## Cash-history freshness and reconciliation (2026-12-28)

Every sheet run checks its cash history before filling cash columns (`gambling/accounts/freshness.py`). The check reads three sources, read-only:

1. **The operational accounts database** (`data/accounts/accounts.sqlite`). It is authoritative. The check reads the latest import and latest passed import, the coverage windows and any gaps since 2026-09-20, the latest settlement, and the latest link run, including whether that run belongs to the latest passed import. It also runs `quick_check`.
2. **The newest valid backup** (`db_backups/db_backup_<UTC>/`). A backup counts only when its `BACKUP_MANIFEST.json` lists an OK accounts snapshot and both the `.xz` and the decompressed SHA-256 match. Its passed import and coverage are read from the snapshot itself, never from folder names or file dates. The facts are cached by hash in `data/accounts/freshness_backup_cache.json`, so each backup is decompressed once.
3. **The newest valid weekly P&L export** (`pnl_weekly/<date>/`). A folder counts only when all six files are present, every listed checksum matches and the manifest is balanced. An incomplete newer folder is listed and skipped. The export date is kept separate from its coverage end.

The export is reconciled ticket by ticket, in integer cents, over the export's own coverage. Compared fields are reference, sport, single vs multi-leg, settlement time, status, result, stake and net P&L. The check also counts duplicates and tickets missing on either side.

| Status | Meaning | Cash columns |
| --- | --- | --- |
| `CURRENT` | The database is at least as new as the backup and export and matches the export | Verified values with coverage |
| `CURRENT_DATABASE_EXPORT_LAG` | The database is newer than the latest export; it matches over the export's coverage | Verified values with coverage |
| `STALE_DATABASE` | A backup or export holds a newer import or coverage than the database | Unavailable, with this status |
| `STALE_ATTRIBUTION` | The latest link run is for an older import (shown by `signal_links` as `RELINK_REQUIRED`) | Unavailable |
| `RECONCILIATION_MISMATCH` | The database and export disagree on any ticket or cent | Unavailable, with this status |
| `SOURCE_UNAVAILABLE` | The accounts database is missing, unreadable or fails its integrity check, or the check itself failed (fail closed since 2026-12-29) | Withheld with this status; scoring continues |
| `INCOMPLETE_COVERAGE`, `NO_SETTLED_TICKETS`, `UNSUPPORTED` | Per-sport window results; `UNSUPPORTED` covers MLB (no pipeline) and NHL Grand Salami (no strict links) | Blank with reason |

Nothing is imported, relinked, restored or merged automatically. A stale database is reported for the owner's normal Tuesday import, and a cash problem never stops scoring. An unreachable backup or export only adds a warning, because the database stays authoritative. A coverage end more than eight days old warns that a weekly export may be missing.

**Receipts.** Each NBA, NFL, NHL, NCAAFB and NCAABB sheet run writes `data/reports/cash_receipts/<SPORT>/<slate>/<run_id>.json` and `<SPORT>/latest.json`. Receipts sit outside the sealed run folders, so they never change a run's archive hash, enter the model store or reach an exchange snapshot. They hold no ticket references or account paths. Each records the import, link run, coverage, backup and export facts, statuses, mismatch counts in cents, and account cash for both week bases. To run the check by hand: `python -m gambling.accounts.freshness [--sport NHL]`.

**Canonical reporting calendar (all sports, all views).** Implementation: `gambling/accounts/weekly_report.report_week` and `gambling/accounts/freshness.four_week_end` (basis `MONDAY_SUNDAY`).

- **Settlement cutoff:** the end of the latest passed import's complete coverage (`max(coverage_windows.to_utc)` with `covers=1`, `status='COMPLETE'`), capped at the quote time for sheet rows.
- **Reporting week:** Monday 00:00 through Sunday 23:59:59 America/Chicago, by ticket settlement time. Each boundary is converted to UTC separately, so DST days are 23 or 25 hours.
- **Last complete week:** the Monday–Sunday week before the week that contains the cutoff. That containing week, and any partial import, count only toward YTD ("to date").
- **Four weeks:** the four complete weeks ending on that Sunday (28 days). The window must lie entirely inside continuous complete coverage, otherwise it shows `INCOMPLETE_COVERAGE`.
- **YTD:** 2026 is Tracked YTD from 2026-09-19 CT, using the first verified export day (2026-09-20) when the 19th is not covered, and that missing day is disclosed. From 2027, January 1 CT. YTD runs through the cutoff.
- **Counting:** a period with no settled ticket is blank, never $0. Voids and pushes count as settled bets at $0.

For the 2026-12-22 import, the four weeks are 2026-11-23 to 2026-12-20.

**Account cash view.** The receipt's account cash counts every settled single ticket of the sport once, whether attributed or not; open and multi-leg tickets are excluded but counted. It uses the canonical calendar. As a **research comparison only**, the receipt also carries `LAST_COMPLETE_DAY`: four 7-day blocks ending on the last complete day before the cutoff, which are Tuesday–Monday for Tuesday exports. For the 2026-12-22 import that is 2026-11-24 to 2026-12-21. The owner's NHL benchmark used that window and reproduces exactly on it. The two windows differ by one day at each end: the canonical window includes Monday 11/23 and excludes Monday 12/21.

Real cash figures and the comparison by sport are private. They are in each run's receipt (`data/reports/cash_receipts/`) and the owner's project notes, never in this repository. The attributed sheet columns (`cash_windows.windows`, original pre-bet links only) already use the canonical calendar.

**Corrections of 2026-12-29 (Codex review of `a49a4a2`).**

- A failed assessment now withholds cash as `SOURCE_UNAVAILABLE`, the same status the receipt records; before, it fell back to showing cash. Unreachable optional backups or exports still only warn.
- Real Drive backups, exports and publication folders are used by default only for the operational data folder on the scheduler machine (`gambling.ops.operational`). Tests and replays in temporary folders never read or write them unless `GAMBLING_DB_BACKUPS`, `GAMBLING_PNL_WEEKLY`, `GAMBLING_DRIVE_DAILY` or `GAMBLING_OPERATIONAL_STATUS` is set deliberately.
- Import and link run IDs are not hardcoded anywhere. Link run 9 (accounts run 8) superseded link run 8 on 2026-12-29; only directory references changed.
