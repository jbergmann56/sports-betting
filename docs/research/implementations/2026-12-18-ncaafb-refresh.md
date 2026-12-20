# NCAAFB postseason refresh handoff, December 18, 2026

Base `895bb76ae4a3e09e01b4620641457542437c1560`, branch
`feature/ncaafb-bowl-automation-20261218`. This is user-requested
application work. No promotion, migration or change to production records.
See the [sport specification](../../sports/ncaafb.md) and
[validation decision](../decisions/2026-12-18-ncaafb-bowls.md).

## Installation and operation

The Windows host must be in Central time and have a working project
environment at `.venv`, the pinned R13 archive and the December 15
reference board. Run the installer from a reviewed commit. It creates a
dedicated copy of the committed application inside the ignored local archive
and uses the repository's existing private data root. A later branch switch
does not change this copy. Installing a newer commit changes the registered
action. No streaming bets, wagers, logins or account imports run automatically.

```powershell
.\scripts\install_ncaafb_refresh.ps1
Start-ScheduledTask -TaskName 'Gambling NCAAFB morning'
Get-ScheduledTaskInfo -TaskName 'Gambling NCAAFB morning'
```

The task uses an interactive, limited user token, daily 07:00 local time,
missed-start recovery and no overlapping instances. It ends January 27, 2027.
The user must be logged in and the PC must meet Windows power conditions.
Logs are under `data/logs/ncaafb-*.log`. Each run writes an independent
archive under `data/daily/NCAAFB/YYYY-MM-DD`. Inspect `run_receipt.json`,
`analysis_report.md`, `tracking.json` and `account_summary.json`. Blocked
captures do not create a successful priced run. Offline replay reads the
original side reports and raw sources. It does not query today's cash ledger.

## Account and model evidence

The latest passing cleansing run supplies settled, non-live NCAAFB singles
from the raw lifecycle. Unique ticket and transaction identities, USD, complete
windows, source digests, fund breakdown and total reconciliation are required.
Missing or invalid evidence leaves an explicit account status. Cash is the sum
of locked and unlocked wallet changes, including settlement credits. Bonuses
are reported separately. An import after the last successful reconciliation
requires reconciliation before use. Reimport the latest authenticated export
through the ordinary account workflow to extend the window.

If the optional private `data/accounts/ncaafb_reviewed_links.json` is supplied,
it is a list with one reviewed decision per ticket. Each record contains
`bovada_reference`, `run` (prior refresh directory name), `quote_id`,
`model_version`, `ledger_sha256`, `reviewed` (true), `reviewer`,
`reviewed_utc` and `evidence_reference`. Only record a decision after
confirming the historical evidence. Exact event ID, price, line, market,
side, pre-bet quote and score chronology, structural segment and ledger hash
are independently checked. Invalid decisions block the model rollup. No
links are inferred from names or results.

## Verification before deployment

- `python -m unittest discover -s tests -p "test_ncaafb*.py"` passed 247 tests.
- `python -m tests.golden.replay --fixture NCAAFB_20261102 --require-execution` passed.
- `python -m gambling ncaafb-refresh` and `--replay` of the archived run
  `20261218T200049Z_e77ffa13` reproduced the frozen output. The board had 35
  confirmed games and seven pending listings. Thirty-one matched the published
  forecast workbook. No date correction was forced on the remaining four.
  Six market sides moved relative to the previous capture, with no new positives.
- Synthetic semifinal and championship smoke tests passed the real frozen
  scorer for 30 research records while preserving the original feature digest.
- The separate candidate evaluation and verification reproduced all 119
  held-out outcomes. Details and digests are in the decision record.
- The earlier full-suite run reported three SQLite cleanup errors and three
  parlay fixture line-ending failures. No archived evidence was rewritten.
