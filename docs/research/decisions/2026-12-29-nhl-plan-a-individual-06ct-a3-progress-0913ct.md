# A3 individual NHL research progress

`nhl-plan-a-individual|2026-12-28|PR99|06-CT` · Closing-slot supplement · December 29, 2026 at 09:13 CT (2026-12-29T15:13:17.934Z)

**A3 remains open.** This checkpoint tests whether the new independent calibration study adds evidence to the A3 cohort and whether the latest pregame NHL watch changes admissions. It adds zero distinct historical games and zero native grades.

PR #99 was open and draft at [`13412c7983b92cd8e146c5f377e5861fb2417961`](https://github.com/jbergmann56/sports-betting/commit/13412c7983b92cd8e146c5f377e5861fb2417961), 145 commits beyond `be3b064c4c928f353aa5e68e3e071edb9c23ed8f`. The independent PR #80 advanced to [`44c006fd1b351934f2d1933b9f0228c41c2446c8`](https://github.com/jbergmann56/sports-betting/commit/44c006fd1b351934f2d1933b9f0228c41c2446c8). [PR #94 status](https://github.com/jbergmann56/sports-betting/commit/c4466282bbf282f8948bbfb1caddbe78f5fbe345) was unchanged. The project reporting requirement is already recorded in the pinned engineering policy.

## New evidence and comparison

The calibration hypothesis is that transferring the prior season's goal-count error improves forecasts relative to the unscaled historical NHL-COUNT-TIE-OFFSET-v1 parent. PR #80's NHL-COUNT-MEAN-RATIO-v1 scales the original mean by the prior season's actual-to-predicted goals ratio. Each training season used 1,400 games and ended before the target season. These are previously examined retrospective forecasts over October 10, 2023 to June 17, 2025. The evaluation covers 2,798 matched games, 2,624 regular season and 174 playoffs. Existing roles, exact native release labels and the Week 8 Structural regular-season Week 8+ comparison lead follow the A3 checklist.

| Measure | Parent | Prior-season scaling | Difference |
|---|---:|---:|---:|
| Goal mean, observed 6.142 | 6.277 | 6.251 | −0.026 |
| Count log loss, 2,798 | 2.19103 | 2.19074 | −0.000291 |
| Three-way exact posted-line log loss, 163 | — | — | +0.004154 |
| Conditional posted-line log loss, 156 decisions | 0.69463 | 0.69898 | +0.004350 |

The count-loss 95% week-block interval spans −0.001663 to +0.001082. Count loss worsened in 2023–24 and improved in 2024–25. The posted-line differences use the same inherited 163 archived Bovada rows, including seven pushes for three-way scoring. The normalized conditional market benchmark scored 0.69526. Forecast issuance as of the quote remains unverified, so these scores describe a retrospective exact-line comparison. Neither posted-line difference met the study's Holm-adjusted threshold. The four newly checked archived responses include one exact six-price match to a workbook row, among 20 covered games. There are zero verified time-matched original v0.1 forecasts.

Validation joined both historical forecast files on unique official game ID and checked date, season, phase, historical role, final count and common parent forecast fields. Both files had 2,798 unique IDs and 2,798 matched IDs. Parent mean and Over 6.5 probability agreed exactly, and the maximum absolute tie-probability difference was 2.7755575615628914e-16. The three-way score and conditional score apply to overlapping market samples. No sample sizes were added across studies or variant models.

## Current plan

| Item | Verified work | Remaining |
|---|---|---|
| A3 frozen releases and season comparisons | Retain the established comparison hierarchy. The 35-game Dec 14–18 ordered-score comparison favored Week 8 over V15 by 0.00490, with a 95% date-resample interval crossing zero. The new retrospective calibration result adds no independent validation. | Obtain the exact Dec 15 and Dec 16 selected Week 8 forecast objects and Dec 21 pregame feature member, with the hashes in the source-routing receipt below. |
| A3.11 outside publishers | Dec 26–28 panel graded 25/25. Dec 21 ML/PL close includes both 2026020588 and 2026020589 in its own five-game cohort. Dec 29 has 11 frozen external forecasts per publisher, with eight games in the displayed-goals sensitivity. The predeclared goal baseline is 58/9. | Verify Dec 29 actual starts, final status and settlement before grading the frozen publisher panel. |
| A3.12 native totals | Dec 21 official start clocks 5/5. At 09:00:05 CT, Dec 29 official-watch projection matched all 11 frozen IDs, teams and scheduled UTC starts with zero changes, all FUT. Dec 29 lines are one 5.5, four 6.0 and six 6.5. Two-date total is 16 frozen candidates, ten at exact 6.5. No new admitted grades. | Verify actual Dec 29 starts and preserve the Jan 17 ordered endpoint and Feb 14 exact-6.5 endpoint. Fill the remaining ordered blocks with independently issued eligible pairs. |
| A4 | Prior scope and status carried forward. | Original approval, exposure, market timing and independent validation. |
| A5 | The #80 archive comparison adds a quote provenance lead. | Original dated v0.1 rules and dispatch with eligible timestamp-matched forecasts and original quote provenance. |

Native run `NHL_V11_RESEARCH_2026-12-29_6796531045f2` uses `NHL-OU-DAY0-V1-2026-10-25` and `NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22`. Forecast inputs were as of 13:13:14 UTC on Dec 29 and received at 13:13:35 UTC. All 22 prior-date team slots were independently corroborated. First remote receipt at 13:27:28 UTC preceded the first scheduled start at 18:00 CT. The next task is to check the 11 actual starts upon availability, then evaluate only eligible external forecasts after official finals. Native results remain sealed. Prospective calibration, error, returns and actual cash evidence are unavailable in this supplement. The preceding night’s 06 CT receipt is still unresolved. The current night’s nine scheduled receipts remain verified once.

## Source hashes and validation

Verified the exact pinned PR ancestry, matched all 11 frozen fixtures to the latest schedule projection, and reconciled the common historical cohort. Prior #99 CI passed both checks. This supplement's remote readback and CI are reported separately after publication.

| Source pinned to commit | SHA-256 |
|---|---|
| [JOB_SCOPE_RULES.md](https://github.com/jbergmann56/sports-betting/blob/13412c7983b92cd8e146c5f377e5861fb2417961/docs/research/JOB_SCOPE_RULES.md) | `48bd86c2e8eb2ca1351c769603d4a1751f2a9f0e130202346f43f4ab42822bed` |
| [ROADMAP.md](https://github.com/jbergmann56/sports-betting/blob/13412c7983b92cd8e146c5f377e5861fb2417961/ROADMAP.md) | `2fa434f49c110f818592753b8423061fd52958576abb934ed71ace34b7bb8c48` |
| [2026-12-21-nhl-plan-a-consolidated.md](https://github.com/jbergmann56/sports-betting/blob/13412c7983b92cd8e146c5f377e5861fb2417961/docs/research/decisions/2026-12-21-nhl-plan-a-consolidated.md) | `8312bd6dafa43bcba6a0e1d5d354b14f0f23ad52f3ee5c45afcdfd238b9f0450` |
| [2026-12-29-nhl-plan-a-individual-a3-current-checkpoint.md](https://github.com/jbergmann56/sports-betting/blob/13412c7983b92cd8e146c5f377e5861fb2417961/docs/research/decisions/2026-12-29-nhl-plan-a-individual-a3-current-checkpoint.md) | `112f1aef583b31bf7451fce13f1ee96e5b5df5da94b2cf80dc12fccc89c3b20c` |
| [2026-12-29-nhl-plan-a-individual-06ct-regulation-path-versus-binary-scoring.json](https://github.com/jbergmann56/sports-betting/blob/13412c7983b92cd8e146c5f377e5861fb2417961/docs/research/results/2026-12-29-nhl-plan-a-individual-06ct-regulation-path-versus-binary-scoring.json) | `badfb74fdcfc8549b191fe32f2821aefea9cbfeb1554f902fadd73f983eb261e` |
| [2026-12-29-nhl-plan-a-individual-06ct-publisher-goal-closeout-readiness.json](https://github.com/jbergmann56/sports-betting/blob/13412c7983b92cd8e146c5f377e5861fb2417961/docs/research/results/2026-12-29-nhl-plan-a-individual-06ct-publisher-goal-closeout-readiness.json) | `da58e14f199d6ac865dcc8e386f18114ba1af350373321a7edcc918bf7b36ab2` |
| [2026-12-29-nhl-plan-a-individual-06ct-native-11-pregame-readback.json](https://github.com/jbergmann56/sports-betting/blob/13412c7983b92cd8e146c5f377e5861fb2417961/docs/research/results/2026-12-29-nhl-plan-a-individual-06ct-native-11-pregame-readback.json) | `98cc3ec5a9cc96290fbaa3af4fbab55255d7920f5086ae76536bda6c79da8454` |
| [2026-12-29-nhl-plan-a-individual-06ct-dec29-team-history-cutoff.json](https://github.com/jbergmann56/sports-betting/blob/13412c7983b92cd8e146c5f377e5861fb2417961/docs/research/results/2026-12-29-nhl-plan-a-individual-06ct-dec29-team-history-cutoff.json) | `acaad52edcd22d358b6ed71601433e42c7f0cce5e01da919ce0c80074b444095` |
| [2026-12-29-nhl-plan-a-individual-06ct-dec21-native-start-readback.json](https://github.com/jbergmann56/sports-betting/blob/13412c7983b92cd8e146c5f377e5861fb2417961/docs/research/results/2026-12-29-nhl-plan-a-individual-06ct-dec21-native-start-readback.json) | `6114e90772f0e8374b4d75d3fd1d150a46d046244069fc0c3e73fff8f5cb83cb` |
| [2026-12-29-nhl-plan-a-individual-a3-work-03ct-dec16-edition-route-correction.json](https://github.com/jbergmann56/sports-betting/blob/13412c7983b92cd8e146c5f377e5861fb2417961/docs/research/results/2026-12-29-nhl-plan-a-individual-a3-work-03ct-dec16-edition-route-correction.json) | `21b532eabf97ee6ec5a4aaa223df9684c6f2c6e0d511db1e4cc710107544dd0f` |
| [2026-12-29-nhl-prospective-watch.md](https://github.com/jbergmann56/sports-betting/blob/44c006fd1b351934f2d1933b9f0228c41c2446c8/docs/research/decisions/2026-12-29-nhl-prospective-watch.md) | `6349cc39c817fce6b5a081d78aaa6271204ecd927b907d762778027c83b7cdda` |
| [2026-12-29-nhl-mean-ratio-results.md](https://github.com/jbergmann56/sports-betting/blob/44c006fd1b351934f2d1933b9f0228c41c2446c8/docs/research/decisions/2026-12-29-nhl-mean-ratio-results.md) | `cace7a99c5865074b5cfaeccaa99e2117f1d57d68b5604bf7c3a03cc2646d9f1` |
| [2026-12-29-nhl-early-boards.md](https://github.com/jbergmann56/sports-betting/blob/44c006fd1b351934f2d1933b9f0228c41c2446c8/docs/research/decisions/2026-12-29-nhl-early-boards.md) | `a9e82e9b6708cc19d17aa42284462afbb6de8d34a8dba4ed3ec5dc5cba2e4121` |
| [dec29_slate_enrollment_20261229T145958Z.csv](https://github.com/jbergmann56/sports-betting/blob/44c006fd1b351934f2d1933b9f0228c41c2446c8/docs/research/reproduction/nhl-2026-12-04/dec29_slate_enrollment_20261229T145958Z.csv) | `1db110d9c7196510ec5dbfff6d9181065dc0d77015752d6bfb145d40685e2c2f` |
| [mean_ratio_forecasts.csv](https://github.com/jbergmann56/sports-betting/blob/44c006fd1b351934f2d1933b9f0228c41c2446c8/docs/research/reproduction/nhl-2026-12-04/mean_ratio_forecasts.csv) | `89d8a228105e0ff642c24fbd72b81da787551f724094074773366a993e98298d` |
| [mean_ratio_market.csv](https://github.com/jbergmann56/sports-betting/blob/44c006fd1b351934f2d1933b9f0228c41c2446c8/docs/research/reproduction/nhl-2026-12-04/mean_ratio_market.csv) | `bffb8cb91d118163d98aa06146d770288b52df5d5017c601c5310cbdc005fee5` |
| [nhl-plan-a-current-progress.md](https://github.com/jbergmann56/sports-betting/blob/44c006fd1b351934f2d1933b9f0228c41c2446c8/docs/research/decisions/nhl-plan-a-current-progress.md) | `cb88be02839c55ef985f16d0f127183b85b620b7965e841805cfdd2faa6873cc` |
| [regulation_shape_forecasts.csv](https://github.com/jbergmann56/sports-betting/blob/380e6b15763f2268e75891f42548a2326e5355c7/docs/research/reproduction/nhl-2026-12-04/regulation_shape_forecasts.csv) | `a09060900fe55b056f31c20903e0c99d2ef1cc311fa47890ba70504bcf0a67b9` |
| [engineering-policy.md](https://github.com/jbergmann56/sports-betting/blob/c136c5211f93095ad9539662ce66ef8b2228df23/docs/engineering-policy.md) | `58d8cc613b7c77a647cb77697fed69f2a30f9b16ea8faf511cceb5ec964ed88b` |
