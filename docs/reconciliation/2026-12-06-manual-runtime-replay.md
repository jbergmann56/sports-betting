# December 6 manual NBA runtime replay

This is an application-path check for the existing Plan A manual scorer. It uses the latest seven-game NBA board supplied in the referenced chat, not an automated sportsbook feed. The user-entered quote time is `2026-12-06T16:56:52Z` (10:56:52 a.m. CT); there are no bookmaker-side quote IDs or raw Bovada response for these hand-entered lines. The run is therefore labelled `PROVISIONAL`.

## Inputs and frozen releases

- Quote JSON SHA-256: `18c95397121a18b150e9c62877baeb49665221fe9fceabe74d67706f531fc883`.
- History: through Dec. 5, 2026; 10,553 rows; SHA-256 `b91854d55ea1657774e54712d88f211605e38a53fe96e1db789dc449f0c3f955`.
- Releases: `NBA_R4_V27_20261030` (champion), `NBA_R3_20261029` (challenger, not wager-authorized), and `NBA_V3_FULL_MARKET_20261122` (shadow).
- History mode: offline snapshot. The mandatory live ESPN refresh was not run for this application-path check.

## Result

The runtime produced 73 workbook rows with zero native tier mismatches. Six matchups scored and one, Los Angeles Clippers at Minnesota, stayed blocked by the known split historical identity. Four positive-EV rows were generated, one production-qualified under the unchanged R4 registry rules. No model release or authorization changed.

The separate accounts database was read-only. Its coverage ended at `2026-12-02T02:06:23.333845Z`, before this board, so open exposure is `UNKNOWN_COVERAGE`. Strict market cash is available only at its existing level; there are zero model-segment groups, so this run does not claim per-bet model cash P&L.

## Reproducibility

Command (run from the repository root; the output directory and private databases remain outside Git):

```powershell
python -m gambling.pipeline.nba_runtime score `
  --quotes outputs/nba-runtime-dec06-20261206T165652Z/quotes.json `
  --as-of 2026-12-06T16:56:52Z `
  --history outputs/nba-results-20261206/nba-history-through-2026-12-05.csv `
  --offline `
  --scoring-db outputs/nba-results-20261206/gambling.sqlite `
  --accounts-db data/accounts/accounts.sqlite `
  --out outputs/nba-runtime-dec06-20261206T165652Z/run `
  --verification PROVISIONAL `
  --note 'Manual NBA board entered in the referenced conversation at 10:56 AM CT; source quote time user asserted. Account export coverage ends Dec 1.' `
  --skip-verify
```

The generated workbook SHA-256 is `f709083f42da673add1b418c5a796fb086e7cc24fcc1823c4d123913dae4bdca`; full scored CSV SHA-256 is `e0c99c32c7d8de2819736d94fdd4ce21982d15bfbcdfcb533c316966b0681b42`; run manifest SHA-256 is `951b526ac1c4440ee6dc73e4315ad60214fccd965310d708a99bf2a58fc1b7bc`. Artifacts are retained in local `outputs/`, not committed. This proves the manual runtime can generate and gate a current user-entered board; it does not complete live-refresh or final certification. Plan A remains 24/33.
