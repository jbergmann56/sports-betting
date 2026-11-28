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
