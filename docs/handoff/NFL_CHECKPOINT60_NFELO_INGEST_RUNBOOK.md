# NFL optional nfelo ingestion — Checkpoint 60

## Executed validation (2026-12-04)

Nine new synthetic ingestion and schedule regression tests passed locally, including the module CLI subprocess, artifact hashes, no-admissible-forecast handling, source/reference checksum rejection, unverified schedule rejection, ambiguous local kickoff rejection, duplicate alias rejection and no overwrite. Test blob 9c1a887c60161381428fdba25762f308dfe8ccbf is identical to the executed file, committed in db14b17a873d8d2eea89e8310141fd43eb192c82. Reconstructed implementation copies matched repository blobs exactly:
- nfelo_ingest.py 5e0c46ee1674fab6e74dc6040fa275e8b9a9ddf4
- nfelo_schedule.py 115b64e472bca9b53e8e3b370b455b2da0b04397
- nfelo_import.py e3102fb405c5c38767c5e7546c3e2a6bf100f78c
- nfelo_guard.py edeba6c8d255d5fdafa100972f877a41f59f862e

## Operator procedure

From repository root, use the existing module:
```sh
python -m gambling.betsheets.nfl.nfelo_ingest \
  --source "$SOURCE_CSV" --source-sha256 "$APPROVED_SOURCE_SHA256" \
  --reference "$REVIEWED_REFERENCE_CSV" --reference-sha256 "$APPROVED_REFERENCE_SHA256" \
  --commit "$UPSTREAM_COMMIT" --published-utc "$PUBLICATION_UTC" \
  --retrieved-utc "$OBSERVED_UTC" --season 2026 --output "$NEW_OUTPUT_DIR"
```

Source is the pinned upstream full-schema CSV (or a separately checksum-verified extract with derivation documented). Reference requires game_id, week, gameday, gametime_et, kickoff_independently_verified, source_url, home_score, away_score. The verification flag is supplied by the operator and is not independently checked by the transformer. Review official schedule evidence before setting it. The observation timestamp is the real capture upper bound, not publication time or internal model generation time. Expected digests and commit are a caller trust boundary; do not simply bless unknown files.

Review ingestion_report.json for accepted/rejected counts and normalized_sha256. Require the completed report and matching output checksum before consuming normalized_forecasts.csv. schedule.csv alone is not proof of successful ingestion. Failed source validation can leave a schedule-only output directory; never reuse it as successful output. Use a fresh output directory on retry. No-admissible-forecast runs produce a header-only normalized CSV and explicit status.

The standard manual runner retains its original benchmark behavior without optional input. Existing opt-in path takes --nfelo, --nfelo-forecast-sha256, --nfelo-approved-commit, --nfelo-max-age-seconds. Use an explicitly reviewed age threshold and retain provenance. Never fill canonical verified nfelo EV with provisional values. Runner source inspection at blob b028e7f5fd239306a27d22701ad760c27ae66433 shows optional benchmark failure handling; that newer runner has not been exercised in this checkpoint.

## Remaining acceptance

The CP59 source admission report documents 13/14 genuine Week 13 forecasts admitted with the prior official schedule snapshot. This turn tested CLI using synthetic fixtures only; no live full-board run or newer runner regression was performed. Current user-pasted board not supplied. Plan A remains 5/8 complete pending current board integration, final operational acceptance, and authoritative package update. No changes to frozen models, calibration, SQLite, or promotion.
