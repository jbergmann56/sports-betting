# NFL Week 15 timing correction (December 18, 2026)

The implementation branch `feature/nfl-phase1-20261218` starts at `895bb76ae4a3e09e01b4620641457542437c1560` on main. This review covers intake and event timing only. The application remains an unvalidated generalized wrapper.

## Evidence and decision

The original Dec 16 message matches the archived board for all 96 sides and all 15 supplied starts. Chat processing began at 16:09:51 UTC. The value 16:10:46 UTC recorded in the original command was assistant processing time. The user gave no read time, and no bookmaker receipt identifies that paste. The four NFL feed attempts from the Dec 16 morning capture were stale.

Keep run `20261216T161154Z` immutable. Its 57 files verify and its values reproduce, including the unsupported timing label. In the separate correction all 384 manual rows (96 sides × four releases) are audit-only with `MISSING_PREGAME_RECEIPT`, blank quote time and no numerical model outputs. The original two research-positive rows were one distinct moneyline. Neither is eligible from this paste. The corrected audit retains line, price, release, and kickoff evidence.

The frozen nflverse schedule agrees with two separately replayed Bovada captures on 16/16 starts. Both sets of 96 sides reconcile to the observed quote records in SQLite. The [NFL Week 15 release](https://media.nfl.com/content/dam/communications/football-communications/2026/capsules/Week%2015%20Capsules.pdf) also lists SF at LAC on Dec 17 at 8:15 pm Eastern (7:15 pm Central). The paste omitted that kickoff. Event 29514781 corroborates it, without establishing the time of the pasted -10.5 line. The earlier capture recorded -11 and the later one -9.

Run `20261218T001606Z` used a separate pregame capture on Dec 17 Central time. It covered 16 games with 384 rows, including 24 for SF at LAC (14 pass, 8 not evaluated, 1 production qualified, 1 qualified without wager authority). These are historical statuses. No scorer, release role, authorization, historical result or cash record changed.

| Evidence | SHA-256 |
|---|---|
| Original run seal | `682423738ef1164f5193ed2460ccd0885ff25560809f5bb95f7395c39038940c` |
| Original normalized markdown | `ddc279fa0050bfa0ca6797bdf697a522077413b340892d31b7d49379c8020000` |
| Schedule snapshot | `3680199705daf3f3f2e7f1deb162c499abfb350f20fdcea89dd2935840183418` |
| `20261215T133105Z_ac0a56:0003` response | `d8344785d375861640042c02f609026834872f349f0d00fb4bfa6c612fcddb76` |
| `20261218T001603Z_432f84:0004` response | `06a1b4a9f9b05af3bae9858641d1962b3050da1d35efbebfd653c56597c02e31` |

## Verification

- `python -m gambling audit` reported integrity OK and zero foreign key errors.
- `python -m gambling replay --date 2026-11-11` returned 41 games.
- `python -m gambling reproduce <data>/daily/NFL/2026-W15/<run>` reproduced both runs above. The original matched exactly. The separate capture had identical betsheet values and intermediate files within 1e-9 on Python 3.11.9.

- `python -m unittest tests.test_nfl_manual_timing tests.test_nfl_capture_provenance -q` passed 15/15 with the project's Python 3.12.7. The receipt-only run preserved all 96 sides, marked all 16 games missing a receipt and reported zero started games. Raw intake separately flags the missing SF kickoff. The independent kickoff review above resolves that question using the raw feed evidence.
- `python -m unittest tests.test_nfl_board tests.test_pipeline_nfl tests.test_nfl_v1 -q` passed 38 tests. The separate private exporter rerun passed 36 comparison and display checks using the SHA-256 verified Authority V1 package from SQLite.
- The first Windows suite run uncovered open temporary SQLite connections in the backup and NFL provenance tests. Test-only cleanup closes both. The workbook checks require the project environment here. For hash checks use Git checkout with `core.autocrlf=false` so Windows line endings preserve frozen bytes.

The initial serial discovery run was stopped after the Windows cleanup errors. Final verification used a fresh checkout of `4fc48cd7088a1924866dd2d75169055a74fa7c98` with Git line-ending conversion disabled, the project's Python 3.12.7 and the verified private `NFL_FROZEN_EXPORT`. The unittest discovery list from `tests` was divided by module into ten parallel groups. All ten groups returned success in 432 seconds total. Of 1,364 tests discovered, 1,331 passed and 33 skipped. The skips required external fixtures, a separate runtime package, or optional dependencies. Five of the skipped V1 checks were subsequently run separately and passed.

### Separate validation question for Phase 2

For optional archived V1 checks I recovered the read-only `NFL_BETSHEET_AUTHORITY_V1.zip` from SQLite (SHA-256 `6431b1f6e4861e308f203ef4cf9f8f869d921a7779307c43e16c0a8265d297d3`). All 83 payloads verified. The strict mode, tamper, no-overwrite, unknown board, and timeout checks passed. The research runner creates ledger files before attempting the historical Excel export. That export needs the unavailable `artifact_tool` package. The ledgers also differ from the reference hashes. Changing newline convention alone did not resolve the mismatch. The effect on individual columns has not been established. Keep the old research replay unverified.

| Board | V1 expected ledger SHA-256 | Windows replay SHA-256 |
|---|---|---|
| Week 11 | `2638403adf44b69944efd52afcfe38d76af6c3d55a45325bc93e10f150edd948` | `6c18e2af2d89059769d50870edbe7cae1e5b6831f44de290d2b04178a9b331d5` |
| Week 12 | `30c1afbb1cf1e44ba4cabeedf69405f8bd1d08ea48ad1a49fb609483602688ab` | `243315b9a3746852b867dec7ca67b3c93f7775d74247fe3f5dc365e444fd8fc6` |
| Nov 17 | `74623fac6df53d52b3ffe16e2ac1f588fb4dba0ce0fdea981a268ec959189d65` | `4010692b9d181adbf5eecfc9d8e73e2e506bf929de0c853615fe168de2d993e5` |
| Nov 18 | `b1ee195d375707ff317213a6a9a11b621c1fcaec0c9efc5e181d8c788612b40b` | `6a965e7e211ba5e8d686170a0ff68a99ce9cb10295e79a789eddbc63da7aa88f` |
