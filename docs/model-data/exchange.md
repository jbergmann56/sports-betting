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
| A ChatGPT package in the inbox is imported with a receipt | Passes in `tests/test_sync_exchange.py` (synthetic package); first real package pending |
| A Claude package is imported the same way | Same |
| A duplicate package adds nothing; a conflicting one is quarantined | Same |
| Snapshot + catalog rebuild a pinned run's inputs | Same; `sync push` + `sync verify` also run on a copy of the real Dec 7 database (7 sources, integrity ok) |
| ChatGPT and Claude produce the same output hashes from the same snapshot | Snapshot side proven deterministic in tests; the cross-assistant run needs one golden fixture run by each assistant and is still open |
