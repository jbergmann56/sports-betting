# NBA shared delivery and rollout · December 26, 2026

Claude and Codex use one NBA run. The first client obtains the run ID, ledger SHA-256 and renderer commit from the receipt. The second opens the same delivery or requests that exact ID and compares all three values. If they differ, stop and reconcile the inputs or runtime before displaying results. Do not fetch a second board for comparison.

## Operating procedure

Use the Windows host with access to the scheduled tasks. A client without host access can read an exported delivery with its receipt and archive seal. It must not substitute its own checkout. Examples below replay saved evidence.

```powershell
$shared = 'C:\Github\Sports-Betting\scripts\nba_shared.ps1'
& $shared -Date 2026-12-25 -RunId 20261225T130444Z
& $shared -Date 2026-12-20 -RunId 20261220T130321Z -CompareBoard data/manual/NBA/20261220T135156Z/2026-12-20.json -AsOf 2026-12-20T13:51:56Z
```

- For a current single slate, supply its Central `-Date` and omit `-RunId`. The current pointer must match the sealed source. Check the actual odds timestamp before claiming freshness. A date mismatch is blocked. Only use an undated read for explicitly selected multi-date runs or inspection. Verify every requested date and report any unscored dates.
- Only when a new score is requested, the host runs the normal daily pipeline once with `-Date` and either `-Capture` (verified Bovada capture folder) or `-Board` (normalized JSON or pipe table) plus `-AsOf` (actual UTC read timestamp for the paste). This can record a new run and update current files. Follow the normal capture process for fresh lines. Never substitute an earlier snapshot. Retain original paste evidence and separate pulls. Pasted-only runs remain provisional.
- `-CompareBoard` audits a paste against the selected public run without scoring or replacing quotes. Keep missing and ambiguous sides explicit. The comparison file preserves both read times and the public quote and event IDs.
- Use `data/reports/nba-shared/<run>/<digest>/nba_inline.html` and its exact embedded data in `inline.json`. Follow [NBA layout](nba-inline-layout.md) and [shared fields](all-sports-inline.md). Show active positive signals chronologically in eight columns with signed odds, role, EV, comparison availability, Kelly and cash evidence. Report zero active signals explicitly. Retain removed signals in the master exports. Use the source directory in `receipt.json` for all-row CSV, Excel, JSON and full original authorization. Never infer cash from model outcomes. Apply [tracked cash](tracked-cash.md) to all sports.
- Both clients use the scheduled morning, intraday and closing tasks' common checkout, Python and data junctions. Only the deployed pipeline scores, links cash and renders. Keep RC1 and calibrated Kelly research outside production. Do not run certification, closing observation or research jobs as side effects of reading a sheet.

## Evidence and remaining rollout

Local checkout f00744d, deployed ddbf8d230a1bea60cb4f6eb300d3f31f46293054, fetched main f7a5e377af756f093e94e207b3ee84bef5f303b0. Reviewed NBA_R4_V27_20261030 and NBA_R3_20261029. Each delivery records the original scoring commit separately from the rendering commit and hashes the ledger. Older archived HTML can differ when rendered by the newer template.

| Sealed run | Verified result |
| --- | --- |
| 20261220T130321Z | 60 pasted sides compared, 36 matched and 24 differed. |
| 20261220T135214Z | User-pasted source preserved with three active signals. |
| 20261221T151141Z | All five active ChatGPT signals matched by Bovada quote ID, signed price, EV, both Kelly values and signal status across a 120-row ledger. |
| 20261225T130444Z | Both original V3 contributions preserved in 60 rows. Deployed renderer showed one research contract. |
| 20261225T223004Z | Inline HTML byte-identical to the scheduled sheet. Zero active signals, two removed contributions collapsed to one off-board contract. |

1. Local checks passed with `python -B -m unittest tests.test_nba_shared` (4 tests), the replay commands above, wrong-date rejection and a modified delivery rejected in temporary storage. In the deployed checkout, `python -B -m unittest tests.test_nba_master_view tests.test_nba_clv tests.test_nba_cash_windows tests.test_nba_policy_fields tests.test_nba_intraday tests.test_nba_priorities tests.test_nba_run` passed 75 tests in 145.915 seconds.
2. Integrate the shared host entry points with the scheduled deployment and its postseason guard. The 59-test contract and consolidated replay run passed. The expanded shared, Forecast Card, master and contract suite passed 54 tests including snapshot and filter isolation.
3. After runtime promotion, run `scripts/install_nba_forecastcard.ps1` from the deployed checkout once. Its new comparison-only task runs at 06:45 and 16:15 Central. Future runtime promotions move its action with the existing NBA tasks. To roll back the initial install disable the comparison task before restoring the saved task XML.
4. The current Central date's public page, URL, HTTP status, retrieval UTC and SHA-256 are sealed under `data/reports/nba-forecastcard`. Only the latest same-date attempt within 30 minutes is eligible. Retain missing and failed captures. Never substitute a future or late price. Check the pregame state and each quote cutoff before showing a moneyline comparison. No spread or total conversion. Keep D&T separate. Historical runs remain unchanged with no backfilled external forecasts.
5. Accept by opening the same scheduled ID and comparing ledger, inline JSON, HTML and master CSV hashes in Claude Code and Codex. Receipts distinguish source scoring and renderer commits. A replay does not establish that the next timed capture succeeded.
