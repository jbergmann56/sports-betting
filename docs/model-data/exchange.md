# Package exchange (S3)

One writer, two channels. ChatGPT and Claude never write a working database. They hand over **packages**; the importer on the PC applies them to `data/gambling.sqlite` as STAGED dataset versions and writes a receipt. The PC publishes a consistent snapshot of `gambling.sqlite` plus a catalog to the outbox for the assistants to read. Account data (`accounts.sqlite`, cash fields) never passes through the exchange.

Location (decided 2026-12-09): `G:\My Drive\Analytics\Gambling\exchange`. Set it once in PowerShell with `setx GAMBLING_EXCHANGE "G:\My Drive\Analytics\Gambling\exchange"`, or pass `--exchange`.

```
exchange/
  inbox/<package_id>/manifest.json + the archives it lists   (dropped by you; never edited afterwards)
  receipts/<package_id>.receipt.json                          (written by the importer; retries get .receipt.2.json)
  outbox/<UTC>/gambling.sqlite, catalog.csv, OUTBOX_MANIFEST.json   (written by `sync push`; never overwritten)
```

## Commands (PC)

| Command | What it does |
| --- | --- |
| `python -m gambling sync status` | Inbox packages with their receipt state; newest outbox snapshot and its age |
| `python -m gambling sync verify <folder>` | Checks one package (manifest, archive and member SHA-256, CSV shape) or one outbox snapshot (file hashes, integrity, every source re-reads, catalog matches); reads no working database |
| `python -m gambling sync pull` | Check only: reports each package as READY, DUPLICATE, MISSING_DEPENDENCIES or QUARANTINED; writes nothing |
| `python -m gambling sync pull --apply` | Imports READY packages in one transaction each and writes receipts |
| `python -m gambling sync push` | Online-backup snapshot of `gambling.sqlite` + `catalog.csv` + manifest into `outbox/<UTC>/`; refuses a database with account tables |

Run `python -m gambling sync preflight` and take a backup before `pull --apply` (single-writer rule).

## Receipt states

| State | Meaning | Final |
| --- | --- | --- |
| IMPORTED | New STAGED versions written; receipt lists them | yes |
| DUPLICATE | Every dataset in the package is already stored byte-for-byte; nothing written | yes |
| QUARANTINED | Bad manifest, checksum failure, cash fields, different bytes under an existing dataset label, or a package id reused with different content; nothing written | yes |
| MISSING_DEPENDENCIES | A listed archive is not in the folder yet; retried on the next pull | no |

Every receipt records the manifest SHA-256, source system, datasets, checksums verified, row counts before and after, `model_promotion: false` and `authority_changes: none`. The importer also confirms `model_release_status` is unchanged.

## Package manifest

The `modeldata-dataset-sync/1` plan read by `gambling.modeldata.sync_sources`, plus four package fields. The folder name must equal `package_id`.

```json
{
  "format": "modeldata-dataset-sync/1",
  "package_id": "chatgpt-nfl-research-20261209",
  "source_system": "chatgpt",
  "created_utc": "2026-12-09T14:00:00+00:00",
  "release_ids": [],
  "datasets": [{
    "sport": "NFL", "dataset": "nfl/research/20261209/example", "domain": "predictions",
    "label": "EXAMPLE_V1", "description": "what this is and what it must not be used for",
    "archive": "payload.zip", "archive_sha256": "<sha256 of payload.zip>",
    "member": "results/example.csv", "sha256": "<sha256 of the CSV>",
    "rows": 100, "columns": 12, "sensitivity": "MODEL_INTERNAL"
  }]
}
```

`source_system` is `chatgpt`, `claude` or `user`. Members must be CSV inside a zip; allowed domains and sensitivities are those of `sync_sources`. A package never carries account exports or cash columns.

## Acceptance tests (revised plan, Exchange)

| Test | Status |
| --- | --- |
| A ChatGPT package in the inbox is imported with a receipt | **Done on the live database** 2026-12-19: `chatgpt-nba-r4-replay-20261112-4a72884d528e`, IMPORTED, dataset version 17 STAGED (receipt below) |
| A Claude package is imported the same way | **Done on the live database** 2026-12-21T18:40:57Z: `claude-nba-r4-replay-forecasts-20261112-a46d9745a0c3`, IMPORTED, version 18 VERIFIED_STAGED |
| A duplicate package adds nothing; a conflicting one is quarantined | Passes in `tests/test_sync_exchange.py` (synthetic); re-pull of both real packages on the scratch database skipped as already receipted |
| Snapshot + catalog rebuild a pinned run's inputs | **Done** 2026-12-22: corrected snapshot `20261222T050251632671Z` rebuilt NBA_R4_20261112 from database pins and replayed it: PASSED (see below). The first snapshot `20261221T184117314540Z` was withdrawn and deleted |
| ChatGPT and Claude produce the same output hashes from the same snapshot | **Accepted** 2026-12-22: Codex independently verified snapshot `20261222T050251632671Z` and accepted S3 (Berg, 2026-12-21 23:57 CT). The rule is the fixture tolerance; on Windows/Python 3.12.7 both assistants also got the same normalized forecasts `578aae52…` |

## Replay from a snapshot (acceptance test 5)

`python -m gambling sync replay <outbox/UTC folder> --list` lists pinned runs. `python -m gambling sync replay <outbox/UTC folder> --run <run id> --out <new folder>` does the following:
1. Runs `verify_outbox` and refuses a snapshot that fails it.
2. Copies `gambling.sqlite` into `<out>/db/`. The snapshot itself is never opened for writing.
3. Re-hashes every pinned input against its pin.
4. Materializes the run and replays it with the unchanged archived scorer. `GOLDEN_FIXTURE` runs use the `tests.golden.replay` runner and the fixture's own comparison rule. `NBA_LIVE_*` and `NFL_LIVE_MO_*` runs use their existing provers.
5. Writes `<out>/REPLAY_EVIDENCE.json`, containing: snapshot and catalog SHA-256, pins (path, role, SHA-256, dataset version), every produced file's SHA-256, a normalized SHA-256 for each produced CSV with the fixture's run-time columns removed, the archived expected-output hashes, environment, code SHA, `authority_changes: none` and `parity_claim: none`.

Normalization: parse the CSV with Python's `csv` module, drop the run-time columns (NBA_R4_20261112: `Frozen_UTC`), write the remaining cells unchanged with `csv.writer(lineterminator="\n")`, then SHA-256 the UTF-8 bytes. `gambling.sync.replay_evidence.normalized_csv_sha256` is the reference implementation.

## First real transfers (2026-12-19 to 2026-12-21)

### Inbound: ChatGPT → PC (done)

| Field | Value |
| --- | --- |
| Package | `chatgpt-nba-r4-replay-20261112-4a72884d528e` |
| Manifest SHA-256 | `a9ca1e189f49e5486bee0691e32b87765d9555ddf2d441c8c5da281d51adcb70` |
| Archive `payload.zip` | `8210e20cb5bfedc1deeebbda8510a454341c6fafbbe3db281bceac20850c9071` |
| Member `inputs/nov6_to_nov11_results_bridge.csv` | `4a72884d528e0d13796c7da543abfb1a60157823511e58551bb12807d5ba96c9` (47 rows, 8 columns); identical to the NBA_R4_20261112 golden input |
| Receipt | IMPORTED 2026-12-19T03:09:59Z; `nba/replay/20261112/results-bridge` version 17 STAGED; `md_source_files` 671→672, `md_dataset_versions` 16→17, `md_dataset_rows` 30,471→30,518; `model_promotion: false`, `authority_changes: none` |

The source count rose by one, so these bytes were new to the live store. The NBA_R4_20261112 golden fixture is therefore probably not imported into the live database (golden imports so far ran on copies; M1 verification 2026-11-25). Checking with `sync replay <snapshot> --list` resolves this.

### Outbound: Claude → PC (delivered; live import pending)

| Field | Value |
| --- | --- |
| Package | `claude-nba-r4-replay-forecasts-20261112-a46d9745a0c3` (`source_system: claude`, release `NBA_R4_V27_20261030`) |
| Manifest SHA-256 | `dbd4b3e6d9f24748a7646dd7072bec0360e7b56fc9f2b6f74b028af9d2cb0eaa` |
| Archive `payload.zip` | `9deb92351e5c3d480b81f2c6d87b3e822eee86f8d270fe838b05ef26bf62147f` (stored, fixed member timestamp) |
| Member `outputs/forecasts.csv` | `a46d9745a0c308ec24727945607352c6fcee6a6f46a53fce0a46bd4dd77d0c95` (12 rows, 34 columns, `MODEL_INTERNAL`) |
| Dataset / label | `nba/replay/20261112/claude-r4-forecasts` / `NBA_R4_20261112_CLAUDE_REPLAY_FORECASTS_V1`, domain `predictions` |
| Content | Unchanged frozen NBA R4 scorer (`legacy_models/nba_r4`) run by Claude Code at `f432cea` on the golden inputs (quotes `9dc34495…`, history `29fb3330…`, bridge `4a72884d…`). Python 3.13.18, numpy 2.5.5, pandas 3.1.1, scipy 1.18.1. Every column except `Frozen_UTC` is string-identical to the archived `expected/forecasts.csv` (`749f63b8…`). Normalized SHA-256 `c965625c912aaf255c57745880a47192f7af596bc5dc1a8c454f6b4860878e05` for both. No account, wager or cash field |
| Pre-validation | `sync verify`: ok. `sync pull`: READY. `sync pull --apply` on a scratch database (fresh migrations, ChatGPT package first): IMPORTED, version STAGED. Re-pull: skipped as already receipted. Drive copy re-downloaded and byte-identical |

### Expected replay evidence for Codex (NBA_R4_20261112)

These values come from Claude's runs: the repo fixture, the package above, and a scratch snapshot rebuilt through `sync replay` twice. Codex should reproduce them independently from the real outbox snapshot once it is published.

| Item | SHA-256 |
| --- | --- |
| Pinned inputs: quotes / history / bridge / build script | `9dc344953e4f066e9767ca26a924b2e1160b02f8d2f7cdda55a38e955eb596ee` / `29fb33308a2c51b8f4c951cae8a504bcc9c57c3aae895c20955463ea9e0561f3` / `4a72884d528e0d13796c7da543abfb1a60157823511e58551bb12807d5ba96c9` / `6d243940c85fa70a47af40d7a54fc7b4c32e887376277000e47ae3c719442630` |
| `out/forecasts.csv` normalized (minus `Frozen_UTC`) | `c965625c912aaf255c57745880a47192f7af596bc5dc1a8c454f6b4860878e05` |
| Byte-stable outputs: `NBA_V27_OCT29_FEATURES.csv`, `_QUALIFIERS`, `_PROJECTIONS`, `_CONTRACTS`, `_ALL_MARKETS`, `NBA_HISTORY_THROUGH_OCT28.csv`, `portfolio.json`, `run_manifest.json` | `9bc7f425…`, `eee052a1…`, `b9ee6f22…`, `90e8931c…`, `b42e3661…`, `f8350300…`, `8c64776e…`, `04960257…` (full values in `expected/OUTPUT_HASHES.json`) |
| Raw `forecasts.csv` and `OUTPUT_HASHES.json` | Differ on every run (they contain `Frozen_UTC`); compare normalized only |

Comparison rule: same row count and columns; numeric |diff| ≤ 1e-9 with identical NaN positions; other columns equal as strings; `Frozen_UTC` excluded. Claude's runs were string-identical on every compared column.

## PC runbook: finish the exchange acceptance

Run these from the merged commit. The working database stays on local disk; only the verified snapshot copy goes to Drive.

```powershell
cd C:\Github\Sports-Betting
$env:GAMBLING_EXCHANGE = "G:\My Drive\Analytics\Gambling\exchange"
python -m gambling sync preflight --hash-db --out data\archives\preflight-exchange-20261221.json
python -m gambling db backup --dest "G:\My Drive\Analytics\Gambling\db_backups" --keep 14   # verified backup first (single writer)
python -m gambling sync pull                                  # expect: claude-nba-r4-... READY, chatgpt-... already receipted
python -m gambling sync pull --apply --actor berg-pc          # receipt -> exchange\receipts\claude-nba-r4-...receipt.json (IMPORTED, STAGED)
# snapshot: build and verify locally first, then publish
python -m gambling sync push --exchange C:\Github\Sports-Betting\data\archives\exchange_local
$snap = (Get-ChildItem data\archives\exchange_local\outbox | Sort-Object Name | Select-Object -Last 1).FullName
python -m gambling sync verify $snap                          # ok: true; review privacy_warnings
python -m gambling sync replay $snap --list                   # which pinned runs the snapshot holds
$dest = Join-Path $env:GAMBLING_EXCHANGE ("outbox\" + (Split-Path $snap -Leaf))
robocopy $snap $dest /XF OUTBOX_MANIFEST.json                 # data first
Copy-Item (Join-Path $snap OUTBOX_MANIFEST.json) $dest        # manifest last
python -m gambling sync verify $dest
```

If `--list` shows no `NBA_R4_20261112` run, the golden fixtures are not in the live store, and Berg decides between two options:
- (a) After a backup, run `python -m gambling.modeldata --db data\gambling.sqlite golden` once to register the five golden fixtures as `GOLDEN_FIXTURE` runs (this is gate step 5 for every sport; their versions are marked PUBLISHED as golden fixture evidence; no release or authority change), then push again.
- (b) Replay a pinned LIVE run that is already in the snapshot (`NBA_LIVE_*` or `NFL_LIVE_MO_*`).

Replay command (Claude and Codex each run it separately):

```bash
python -m gambling sync replay <outbox/UTC> --run NBA_R4_20261112 --out <new folder>
```

`data\archives\` is git-ignored, so the local staging copy and the preflight record stay out of Git.

## Remaining blockers and per-sport cutover requirements (2026-12-21)

| # | Blocker | Owner | Unblocks |
| --- | --- | --- | --- |
| B1 | PC offline during delivery. The live Claude-package import, the first real snapshot and its publication need the PC | Berg (PC online) or Claude via the device bridge | Tests 2, 4 and 5 on real data |
| B2 | The live store probably has no `GOLDEN_FIXTURE` runs (see Inbound). Choose option (a) or (b) in the runbook | Berg | A golden fixture replay from the real snapshot |
| B3 | Codex's independent replay of the published snapshot | Codex | Test 5 (cross-assistant parity) |
| B4 | Privacy scan warnings are reported, not blocking (owner decision 2026-12-15). Each published snapshot's `scan_warnings` must be reviewed before it is announced. The scratch rehearsal warned on 110 `md_dataset_rows` values from the frozen NCAAFB golden `result_update_provenance.csv`, which hold ChatGPT sandbox paths (`/mnt/data/...`); these are frozen evidence and are not rewritten | Claude (review) | Snapshot announcement |

Per sport, the exchange is ready for cutover when the sport's data gate step 5 reproduces from database pins inside a published snapshot, and Codex confirms the same hashes:

| Sport | Pinned run to replay from a snapshot | State |
| --- | --- | --- |
| NBA | `NBA_R4_20261112` (golden); `NBA_LIVE_*` slate pins | Claude side proven on scratch; live depends on B1–B3 |
| NFL | `NFL_20261110_072712CST` (golden); `NFL_LIVE_MO_*` model-only daily pins | Model-only pins exist on the live store (C23); snapshot replay not yet run |
| NHL | `NHL_DAY0_20261112` (golden); V11 research pins | Gate partly merged; V11 runs are not replayable (recovery bundle) |
| NCAABB | `NCAABB_V4_20261101` (golden, needs the external package) | Master storage on Drive still open |
| NCAAFB | `NCAAFB_20261102` (golden) | After the bowls |

## First real snapshot, 2026-12-21 (withdrawn)

Run on the PC from a clean worktree at `b9316cc` (origin/main `d6d1c0c` + PR #117), with `GAMBLING_DATA_DIR` set to the live data folder. Logs are in `G:\My Drive\Analytics\Gambling\exchange_runlogs\20261221T183847Z`.

| Step | Result |
| --- | --- |
| Preflight | Clean: 15 of 15 migrations, no unknown or changed migrations |
| Backup | `db_backups\db_backup_20261221T183851Z`. `gambling.sqlite` snapshot `1429d8ff…` (352,477,184 bytes), accounts `d44cce75…`, both `integrity_check ok` |
| Claude package import | IMPORTED. Version 18 `nba/replay/20261112/claude-r4-forecasts` VERIFIED_STAGED. `md_source_files` 948→949, `md_dataset_versions` 17→18, `md_dataset_rows` 30,518→30,530. `model_promotion: false`, `authority_changes: none` |
| Golden fixtures (owner approval 2026-12-20 23:24 CT, after the backup) | 5 `GOLDEN_FIXTURE` runs registered (994 sources, 35 versions). Replays from pins: NBA_R4_20261112, NCAAFB_20261102, NFL_20261110_072712CST and NHL_DAY0_20261112 PASSED. NCAABB_V4_20261101 SKIPPED (external package not supplied) |
| Snapshot | `outbox/20261221T184117314540Z`: `gambling.sqlite` `6088d50f…` (376,074,240 bytes), catalog `9366347f…` (937 rows), 53 dataset versions, 82 runs (64 LIVE, 13 RESEARCH, 5 GOLDEN_FIXTURE). Integrity ok. `sync verify` ok locally and on Drive. 44 NFL account pins and 222 operational paths redacted |
| Replay NBA_R4_20261112 from the Drive copy | PASSED: 12×34, `differing_columns: []`, max absolute numeric difference 7.8e-16 |

**Why it is withdrawn.** The account-pin check covered NFL pins only. The NBA daily runs pin their whole sealed folder, so the snapshot still held NBA run-context files: `inputs/context/accounts_tickets.csv` (2 distinct files), `lookback_tickets.csv` (4), `accounts.json` (7), `lookback.json` (17), `betsheet_v1_positive_ev.csv` (26), `previous_positive_ev.csv` (3) and `previous_run.json` (21). It also held the workbooks and pages (`betsheet.xlsx`, `master_betsheet_pos_ev.*`, `nba_inline.html`), plus the account columns of the 28 `betsheet_v1.csv` and 30 `fullmarket.csv` files where accounts were supplied. These files live as source bytes, which the text-column scan does not read, so the manifest wrongly said `contains_account_data: false`. The Drive copy is private, but it fails the "no account data, cash fields or private paths" rule for exchange snapshots, and Codex must not use it.

**Fix (PR #117).** `inventory_account_pins` checks every non-golden LIVE and RESEARCH pin of every sport. NFL keeps its audited check. Other sports' pins are removed from the copy when:
- they are a known run-context file (the NFL model-only `WITHHELD` list);
- they are a workbook or page (never scanned, so never shared);
- a CSV column or JSON key with an account word has a value beyond a status label;
- they contain a private path.

`GOLDEN_FIXTURE` pins are the committed repository fixtures and stay. `push` now refuses to publish if any account finding remains after redaction. Tests: `tests/test_sync_exchange_account_pins.py` (fails without the fix, passes with it). Consequence: NBA LIVE runs can no longer be proven from a snapshot, because their context and sheet pins are withheld. An NBA model-only view, like NFL's, would be needed for that.

**Remaining scan warning (reported, not blocking).** 110 `md_dataset_rows.row_json` values contain a private path. The cloud rehearsal gave exactly the same count, and there every hit came from the frozen NCAAFB golden fixture `result_update_provenance.csv`, which holds ChatGPT sandbox paths (`/mnt/data/...`). Frozen evidence is not rewritten.

### Replay hashes depend on the environment

The PC replay ran on Windows 11 with Python 3.12.7 (numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, scikit-learn 1.8.0). The pinned reference is Python 3.13.18 on Linux, recorded with the golden run.

| Output | Linux 3.13.18 (cloud, archived) | Windows 3.12.7 (PC) |
| --- | --- | --- |
| `NBA_V27_OCT29_FEATURES`, `_PROJECTIONS`, `_CONTRACTS`, `NBA_HISTORY_THROUGH_OCT28` | equal to `OUTPUT_HASHES.json` | equal |
| `forecasts.csv` normalized | `c965625c…` | `578aae52…` |
| `_QUALIFIERS`, `_ALL_MARKETS`, `portfolio.json` | equal to `OUTPUT_HASHES.json` | differ (last-digit float formatting) |
| `run_manifest.json` | `04960257…` | differs (records the environment) |

The fixture rule (numeric difference at most 1e-9) passes on both. So exact hash parity holds only within the pinned environment (`requirements-models.txt`, Python 3.13). Across environments, the acceptance rule is the fixture's tolerance comparison. Codex should report its environment with its hashes.

## Corrected snapshot `20261222T050251632671Z` (2026-12-22, published)

Built on the PC from a clean worktree at `9834ad8` (origin/main `d6d1c0c` + PR #117) with `exchange_snapshot_rebuild_pc.ps1`. It reads the live database only. Logs: `G:\My Drive\Analytics\Gambling\exchange_runlogs\20261222T050248Z`.

| Item | Value |
| --- | --- |
| Folder | `G:\My Drive\Analytics\Gambling\exchange\outbox\20261222T050251632671Z` (the only snapshot in the outbox) |
| `gambling.sqlite` | `0f3dba409146b79bbf8bad69ff07e446331258679e427ada58c0dac17ac7899a`, 361,705,472 bytes, migrations 1–15, `integrity_check ok` |
| `catalog.csv` | `f8a027600413e9ca867e53a62561bd411ab9e22edfaa7e51d8f89dfd9afb3bdf`, 542 rows |
| `OUTBOX_MANIFEST.json` | `038f42988e2dfb9b609658d0367c2f0609559591ffe6dc3ba93a47aa2192885c` |
| Contents | 53 dataset versions; 84 runs (66 LIVE, 13 RESEARCH, 5 GOLDEN_FIXTURE); 541 sources |
| Verification | `sync verify` ok locally and on Drive, no problems |
| Account data | `contains_account_data: false`. 612 account-bearing pins withheld: 543 NBA daily-run, 60 NFL, 9 NHL V11 research. Main files withheld: manifests, `betsheet_v1.*`, workbooks and pages, `accounts*.json/csv`, `lookback*`, `previous_*`, `run_archive.json`, `fullmarket.csv` with account values. Operational paths reduced in 237 cells |
| Independent catalog review (Claude) | 0 private paths. 0 withheld file names, workbooks or pages left. Remaining account-like names, all model data: NHL V11 `ledgers/actual.csv` and `ledgers/paper.csv` (headers only, 249 and 200 bytes), NCAAFB golden `POSITIVE_EV_BOTH_MODEL_TIERS.csv` (hypothetical), NFL Authority V1 release `manifest.json` |
| Scan warning (reported) | 110 `md_dataset_rows.row_json` values with a private path: the frozen NCAAFB golden fixture's ChatGPT sandbox paths, as above |
| NBA daily runs kept | Model files only (quotes, history, features, forecasts, `betsheet.csv` core). Not provable from the snapshot |

Replay `NBA_R4_20261112` from the Drive copy. Windows 11, Python 3.12.7, numpy 2.5.5, pandas 3.1.1, scipy 1.18.1, scikit-learn 1.8.0, joblib 1.6.0. Evidence `REPLAY_EVIDENCE.json` `2d9142b6…`:

| Item | Value |
| --- | --- |
| Pins (version id) | quotes `9dc34495…` (19), history `29fb3330…` (20), bridge `4a72884d…` (21), expected OUTPUT_HASHES `272cca09…` (22), expected forecasts `749f63b8…` (23), expected run_manifest `04960257…` (24), MANIFEST `5139d970…`, build script `6d243940…` |
| Result | PASSED: forecasts 12×34, `differing_columns: []`, max abs numeric diff 7.771561172376096e-16 |
| `forecasts.csv` normalized | `578aae52dcd8d78b930358d60505ff5bb36d2b1fa4372c1aaf9cc7850bcc7f04` |
| Byte-stable on this machine | FEATURES `9bc7f425…`, PROJECTIONS `b9ee6f22…`, CONTRACTS `90e8931c…`, HISTORY_THROUGH_OCT28 `f8350300…` (all equal to `OUTPUT_HASHES.json`); QUALIFIERS `cdc3a675…`, ALL_MARKETS `6717e243…`, portfolio `bfa079fd…`, run_manifest `f72d7193…` (equal to the first PC run, different from the Linux archive) |

### Codex fixture verification (2026-12-22, reported by Berg)

Codex did not download, open or use the withdrawn snapshot. It verified the Claude package (all three SHA-256 values) and found versions 17 and 18 STAGED and lossless. Its independent repository fixture replay of NBA_R4_20261112 gave:

| Environment | Result | Normalized forecasts |
| --- | --- | --- |
| Windows, Python 3.12.7 | PASS, 12×34, max diff 7.771561172376096e-16 | `578aae52dcd8d78b930358d60505ff5bb36d2b1fa4372c1aaf9cc7850bcc7f04`, identical to Claude's PC replay from the snapshot |
| Linux, Python 3.13.18, pinned dependencies | PASS, 12×34, max diff 2.08e-17 | `56d4c03dd03978a598a4fb9adb5f167af2d31c3f1883559f8ecfd4d2438f94b7`. One `Adjusted_Kelly` cell differs from the archived reference |
| Claude cloud, Linux, Python 3.13.18 (2026-12-21) | PASS, string-identical to the archive | `c965625c912aaf255c57745880a47192f7af596bc5dc1a8c454f6b4860878e05` |

So even with identical Python and package versions, outputs can differ at the last float digit: Codex's OpenBLAS diagnostics show the numerical kernel varies by CPU. **Acceptance rule (agreed):** the fixture tolerance, numeric |diff| ≤ 1e-9 with identical NaN positions and other columns equal as strings. Exact hash equality is supporting evidence only within one machine and environment. Codex's evidence: `C:\Github\Sports-Betting\data\archives\codex-s3-20261222T0503Z\S3_FIXTURE_EVIDENCE.json`.

## S3 acceptance (2026-12-22)

Berg relayed Codex's result on 2026-12-21 at 23:57 CT: "S3 is independently verified and accepted." The five acceptance tests are met:
1. Inbound ChatGPT package.
2. Outbound Claude package.
3. Duplicate and conflict handling (synthetic, plus real re-pulls skipped).
4. Snapshot rebuild of a pinned run.
5. Cross-assistant replay, judged by the fixture tolerance.

No model, tier, release role or authorization changed. Exact-hash agreement is expected only within one machine and environment, per the table above.

Owner decision D4 (2026-12-22): snapshots keep sources registered `CONTAINS_USER_OBSERVATION_FLAGS` (bet-status flags, zero stakes, no cash). `sync push` already includes them, so no code changed. Account tables, cash fields and private paths stay withheld.

From here on, the exchange is routine. A new snapshot is built and verified locally, published (manifest last), and its catalog reviewed for account data and paths before it is announced.

## Planned: independent per-sport snapshots (owner request 2026-12-22)

**Why.** Today `sync push` writes one snapshot holding every sport (about 362 MB). Replays are already independent: each one picks a single pinned run, copies the snapshot into its own private folder and reads only that run's pins. The shared snapshot still couples the sports, though: a problem in one sport holds up publication for all of them. On 12/21, account files in NBA run folders withdrew the whole snapshot, NFL and NHL included.

**Design.**
- `sync push --sport <SPORT>` writes `outbox/<SPORT>/<UTC>/` holding that sport's sources, runs, pins and dataset versions. It also copies the shared tables (release registry, migrations, schema version), each recorded by hash.
- Each sport snapshot has its own `catalog.csv`, `OUTBOX_MANIFEST.json`, privacy review and publication schedule. A failed check for one sport blocks only that sport.
- `sync verify` and `sync replay` take a sport snapshot unchanged. A replay refuses a run whose pins are not all inside that sport's snapshot, so no sport snapshot depends on another.
- The all-sport snapshot stays available until every sport has passed acceptance on its own.
- D4 applies: bet-status flag sources are included; account tables, cash fields and private paths are withheld.

**Parlays (later).** Parlay research will be built on this design. A parlay snapshot (or a parlay run's inputs) pins the exact sport snapshots it draws legs from, by manifest SHA-256, and adds only its own sources: combined book odds, promotion rules, push behaviour. It never copies another sport's data. Replaying a parlay means verifying each referenced sport snapshot and then the parlay pins. The existing rules still apply: one leg per physical game, book-quoted combined odds, and research-only status until separately authorized.

**Acceptance per sport.** The sport snapshot's privacy review is clean; its golden fixture replays from the sport snapshot within the fixture tolerance; Codex independently replays it. Cross-assistant parity is not claimed for a sport until Codex confirms it.

**Order.** Planned after NFL certification (12/30), so the NFL runtime does not change during its seven-day window. NFL goes first, then NBA, NHL, NCAABB and NCAAFB, then parlays.
