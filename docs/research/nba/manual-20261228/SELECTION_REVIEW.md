# MOD-01 • Release-content timing resolved for December comparison

Manual December 28, 2026, night 20261228. [Protocol](SELECTION_PROTOCOL.md), [full source audit](ALL_CAPTURE_REVIEW.md). Outcome-blind source metadata review. No forecast or target-outcome calculation.

## Findings

All eight original archived files match the dated repository versions byte for byte.

|Release|Repository revision|Recorded commit UTC|Files|
|---|---|---|---:|
|R4|39a8f89f2b7d33ab10f39145db87638083c866cd|2026-11-12 22:07:32|4/4|
|R3|b20b5cbc80ec68cb9698a1297a8f8628790260ed|2026-11-28 17:40:17|4/4|

For each, compare scoring_core.py, data/v27_coefficients.json, ACTIVE_RELEASE.json and RELEASE_HASHES.json under legacy_models/nba_r3 and legacy_models/nba_r4 at those immutable revisions with NBA_AUTHORITATIVE_R3_20261029.zip and NBA_PREVIOUS_PRODUCTION_R4_20261030.zip. Original archive SHA256 values remain those in TRAINING_EVIDENCE.md. Both coefficient files equal df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771. The authority revisions explicitly identify their respective releases.

R3 core hash d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e. R4 core hash 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864. Both existed in recorded Git history before the first selected December 15 slate. Producing pipeline commit 895bb76ae4a3e09e01b4620641457542437c1560 has recorded author time December 16 01:45:38 UTC, preceding its first selected snapshot at 01:51:04 UTC. This is source-history evidence, not recovery of the original October execution script.

The source query was GitHub path-specific commits through 2026-12-16T01:51:00Z, then exact content fetch at each revision. No date chosen using outcomes. The registry separately records October 29/30 local release dates and November 11 registration timestamps. Those fields alone do not establish statistical fit dates. R3 training_cutoff is null, R4 describes history through October 29. Neither is a complete statistical fitting manifest.

## Gate reconciliation

1. Dated release content before December forecasts is now supported by eight exact matches.
2. Original source content and internally recorded pregame ordering pass for all 93 pairs; original recent historical inputs have the separately documented 93 score matches.
3. Reconstructed 7,588-game V27 fitting membership remains supported by earlier fingerprint reproduction, not an original fit execution log.
4. The December cohort was specified and examined retrospectively. Its findings do not become a prospective experiment retroactively.
5. Earlier emphasis on external clock authentication is a limitation, not a blanket reason to prevent further eligible retrospective statistics. Do not add a new trusted-time-signature requirement without a specific need. Existing hash-checked original receipts, source history and recording clocks establish the documented chronology at their stated level of evidence.

MOD-01 therefore has a source-verified, temporally post-release retrospective comparison. Original-model reconstruction certification and a genuinely prospective comparison are separate open conditions. Keep zero certified untouched pairs under the existing reporting definition. No promotion, probability refit, original fitting claim, role or runtime change. Continue eligible market/calibration/stability research with retrospective labels rather than repeating the source searches.

Personal-context searches for the original authority messages returned INVALID_ARGUMENT for both detailed queries and one shortened retry. Original messages were not newly read this iteration. The repository and archived-file route succeeded independently. Do not describe this as absence of the user's original information or ask the user to provide the already recovered historical database.

## Next work

Advance MOD-02–05 with descriptive fixed-rule paper-return diagnostics on the now source-verified quote cohort if settlement and market identity checks pass. Use the existing positive-EV threshold only, no threshold optimization, simulated risk stated explicitly, no inference of real cash P&L or executable fills. Keep original tier signals separate from broad V3 shadow probabilities. Before any prospective outcomes, record a separate future evaluation protocol using frozen releases and capture admission rules. Preserve earlier 154 graded games, four pending finals and all task status boundaries.

```json
{
  "R3": {
    "scoring_core.py": {
      "equal": true,
      "archive_sha256": "d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e",
      "repo_sha256": "d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e"
    },
    "data/v27_coefficients.json": {
      "equal": true,
      "archive_sha256": "df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771",
      "repo_sha256": "df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771"
    },
    "ACTIVE_RELEASE.json": {
      "equal": true,
      "archive_sha256": "f08344defb9babcb5c412e98365f150cc364a6f02a75b999cbd880b521683636",
      "repo_sha256": "f08344defb9babcb5c412e98365f150cc364a6f02a75b999cbd880b521683636"
    },
    "RELEASE_HASHES.json": {
      "equal": true,
      "archive_sha256": "0b7a7519c686cd576fe61c1aa01672419eca87720b8f8c39b96de54ca91beb22",
      "repo_sha256": "0b7a7519c686cd576fe61c1aa01672419eca87720b8f8c39b96de54ca91beb22"
    }
  },
  "R4": {
    "scoring_core.py": {
      "equal": true,
      "archive_sha256": "774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864",
      "repo_sha256": "774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864"
    },
    "data/v27_coefficients.json": {
      "equal": true,
      "archive_sha256": "df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771",
      "repo_sha256": "df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771"
    },
    "ACTIVE_RELEASE.json": {
      "equal": true,
      "archive_sha256": "fb66e35f0ea518c3f1bee44cae2bd10a235c6f8ef8f79542f6b19dc4ff0a6f4d",
      "repo_sha256": "fb66e35f0ea518c3f1bee44cae2bd10a235c6f8ef8f79542f6b19dc4ff0a6f4d"
    },
    "RELEASE_HASHES.json": {
      "equal": true,
      "archive_sha256": "72aba7903aebc4d8595bcb4fb782f44505cf8b05d5cb2439f93d6b88fa8e558a",
      "repo_sha256": "72aba7903aebc4d8595bcb4fb782f44505cf8b05d5cb2439f93d6b88fa8e558a"
    }
  }
}
```
