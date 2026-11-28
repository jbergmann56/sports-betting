# NHL V11 source pin and private-artifact bridge (2026-11-28)

Status: **draft integration; not live certified; no wagering authorization or model promotion.**

## Verified source identity

- Exact archive: NHL_BETSHEET_AUTHORITY_V11.zip
- Archive SHA-256: 9a07e822a91341d8a4f48825e48bba278ca67a7af401f8a69953f88c35ef879a
- AUTHORITY_MANIFEST.json SHA-256: 877d0231c1ef35c18b01202c7e0e9117177a13e1603c5dcef00726ee910ecdb7
- All 161 listed member digests checked against the available original archive.
- Day-0 scorer SHA-256: ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579; matches the existing day0_legacy.py scorer pin.
- V11 archive records 101 automated tests and 486 archived model rows with parity. These are V11 acceptance results, not evidence of complete GitHub integration.

Model members (private bytes, public identity only):

| Relative path | SHA-256 |
|---|---|
| models/FROZEN_DAY0_SEGMENT_PARAMETERS.json | 32461fb1adf0e3dfa8ede4e2109522f6b00465bd7f2c94b8bc2a181c28e42437 |
| models/FROZEN_day0_production.py | ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579 |
| models/NHL_OU_CONDITIONAL_COUNT_V6.joblib | 88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff |
| models/PRIOR_SRS_FROZEN.csv | 717d8b0cd167a6ebfc0c3baa2e6541ee9ad8a70a5a142d0ee2245b02edc8acea |
| models/grand_salami/margin_pmf.json | 9ed135e6760440b576624a75f5a328a7fafe4f3e77d5f528a259f67c25a7049d |
| models/grand_salami/training_2621.csv | e7ed2114efd02d78a47999138e43d3577de621f336af26353fd4f0a00422b25a |
| models/model_nhl.py | e051d1665616c51e038a73cdc8a38f7c37c976bb4b73f3c8ab5d5aea71f90bfa |
| models/segment_nhl.py | daff0ce38266d27d0567b1f452c1cda53743c6739acc18e4bf21470206e28657 |

## Local setup (same for ChatGPT and Claude)

Use a private local copy of the exact original ZIP. Never commit it: the outer archive includes actual ticket data, and the nested NHL_MODEL_CURRENT_AUTHORITATIVE.zip includes historical wager evidence. Use the existing modeldata migration, not a second model registry. Keep state and accounts DBs outside Git and outside synced working directories. Explicitly supply compatible V11 schema snapshots; do not point the bridge at an unrelated DB or silently seed the old embedded account ledger.

```bash
python -m gambling.betsheets.nhl.v11_bridge --archive /private/NHL_BETSHEET_AUTHORITY_V11.zip verify
python -m gambling.betsheets.nhl.v11_bridge --archive /private/NHL_BETSHEET_AUTHORITY_V11.zip register --modeldata-db /private/gambling.sqlite --actor local-import
python -m gambling.betsheets.nhl.v11_bridge --archive /private/NHL_BETSHEET_AUTHORITY_V11.zip run --date 2026-11-23 --board /private/board.json --source "Archived Bovada research board" --nhl-db /private/nhl.sqlite --accounts-db /private/actual.sqlite --output /private/replay-20261123 --modeldata-db /private/gambling.sqlite --csv-only
```

The register command imports only eight explicitly enumerated model members into existing md_source_files, with byte-for-byte readback and a duplicate/new reconciliation receipt. It does not import accounts, nested archives, or register/promote model releases. The run command is an offline research bridge; it checks the full archive then stages the unchanged scorer in a temporary local directory and passes explicit state paths. Output and temporary execution are private. Use the original V11 pinned dependencies plus its workbook export dependency for Excel. Run mode requires either --modeldata-db, which loads and checks every registered model member by digest against the trusted archive, or an explicit --archive-only offline replay. The shared database is not yet directly consumable as V11 game-state or account-state schema.

## Local evidence (2026-11-28)

An independent local staging check using the same exclusion rules and account-header-only staging executed the unchanged run_daily.py on the November 23 fixture with explicit V11 state snapshots. Exit 0, COMPLETE_OFFLINE_RESEARCH; all 126 individual rows match the archived probability, EV, Full Kelly and tiers exactly, with two Grand Salami totals rows. This is a staging/replay check, not execution of the committed bridge in a clean clone. The public-safe bridge tests are committed but not yet executed in a clean checkout; shared-store integration is pending.

## Remaining integration gate

- Place the exact private archive where both environments can retrieve it; no verified private remote artifact locator yet.
- Run registration on the actual shared migrated database and verify duplicate/no-op and no promotion.
- Reconcile V11 roles and release IDs with the existing registry, without altering prior status history.
- Build a reviewed md_* chronology/forecast adapter and compatible accounts export; no shadow authoritative DB.
- Port V11 all-row output, baseline EV, inline P&L, Grand Salami and delivery checks into the shared betsheet contract. Grand Salami spread reconstruction remains partly certified; original totals model not recovered.
- Run bridge and frozen replay in a clean checkout; then compare same snapshot across both assistants.
- Keep draft until verified; do not merge merely because source hashes match.

No raw model coefficients, database, account records, workbook or user-specific paths are published by this change. No probability, EV, Kelly, tier, or actual P&L definition is changed.

## Store-only runtime (2026-11-28)

`gambling/betsheets/nhl/v11_runtime.py` and `v11_runtime_pins.json` now pin 33 runtime assets (29 outer files, including two ledger **headers only**, and four inner archive members). Registration needs the exact original ZIP once. Subsequent saved-board scoring resolves each byte stream from the existing md_source_files store using the public pins, verifies the digest, and reconstructs a derived nested archive of only four required members. It does not import the original nested archive, embedded wager ledger, actual/paper rows, or SQLite runtime files. The two historical input CSVs include observation-count flags and are classified CONTAINS_USER_OBSERVATION_FLAGS; they remain in private local modeldata. A derived runtime manifest explicitly distinguishes itself from the original V11 archive manifest.

```bash
# Existing local, migrated database; no automatic promotion or replacement.
python -m gambling.betsheets.nhl.v11_runtime --modeldata-db /private/gambling.sqlite register --archive /private/NHL_BETSHEET_AUTHORITY_V11.zip --actor local-import
python -m gambling.betsheets.nhl.v11_runtime --modeldata-db /private/gambling.sqlite verify
python -m gambling.betsheets.nhl.v11_runtime --modeldata-db /private/gambling.sqlite run --date 2026-11-23 --board /private/board.json --source "Archived Bovada research board" --nhl-db /private/nhl.sqlite --accounts-db /private/actual.sqlite --gs-spec /private/gs_totals.json --output /private/replay-20261123 --csv-only
```

The original archive is not required for the last two commands. Keep the original private evidence backed up nonetheless. Current-game chronology and paper settlement still require explicit compatible V11 state; actual account state remains separate. This is not yet the shared chronology/accounts adapter, and the runtime does not claim authenticated live scoring.

### Execution evidence

- Seven previously committed bridge tests and five new runtime tests passed locally using connector-recovered files. The bridge, runtime code, pin manifest and five-test file Git blob hashes matched the fetched repository versions.
- All 161 original archive manifest members verified. Committed bridge replay (November 23) reproduced 126 individual records and two Grand Salami records, with zero probability/EV/Full Kelly difference and exact tiers.
- A temporary SQLite test used the source-table DDL and append-only triggers from migration 0006 and the repository Store's source registration, transaction and readback methods, copied as an isolated excerpt. This is not a clean checkout of the full migrator. Eight model sources registered and read back exactly; a second import skipped all eight. Runtime import added 25 further sources, reused eight, and a repeated import skipped all 33. Total bytes 32,045,577. SQLite integrity and append-only checks passed. No account data rows were imported.
- Store-only replay (no archive passed to the resolver or scorer): November 23, 126 individual + 2 GS rows, byte-identical individual, GS, all-scored-with-P&L and actual/paper segment P&L CSVs versus the archive-backed bridge. November 24, 18 individual rows, exact frozen probability, EV, Full Kelly and tiers, two PuckCast benchmark contracts. Both run receipts COMPLETE_OFFLINE_RESEARCH; output hashes verified. Initial Nov 24 comparison attempted an individual_scored.csv filename that exists only with GS; corrected to all_scored.csv; scoring itself had succeeded.
- A full-migrator integration regression was added to CI; it has not yet been executed in this container because direct GitHub clone DNS is unavailable. GitHub PR checks and actual operational DB import are still pending.

The exact original archive is available in the user's private ChatGPT Library; an independently accessible private remote artifact location for Claude is not verified. After one successful real shared-store runtime registration, daily runtime resolution does not require that archive. GitHub contains the code and pins, not the private bytes.
