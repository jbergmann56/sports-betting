# Adjusted Kelly evidence · net returns and missing joint scenarios

December 30, 2026 · Started 6:42:08 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at befa91cd938b9549e141e0c521d2a0e19568c240. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Plan and previous night](nhl-plan-a-current-progress.md).

**The October 29 research plan defines net returns. The recovered NHL scoring code agrees on the individual-game convention. The actual matrix supplied to the joint optimizer remains unverified.** Adjusted Kelly stays blocked. No exposure, real wager, scenario, forecast, historical settlement or sizing calculation entered this static audit.

## Evidence by date

Applied the [source protocol](2026-12-30-nhl-kelly-inputs-protocol.md) b843020b0ecfe73285cd636ab8e1975d3fd81336b3cd46ea65e845838febe236. Reopened [Gambling cleanup, model progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md), the [Gambling Model overview](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4), [December 6 recovery](2026-12-06-nhl-adjusted-kelly-method-recovery.md) and [October fitting evidence](2026-12-29-nhl-october-kelly-cohort.md). The reconstructed 14 games on October 27–28 were used to fit the experimental posterior. Keep them excluded from independent validation. No inference about the historical master or V15 training roles from the later solver discussion.

Recovered the November 17 benchmark archive c3ed7bf45765d96fcec202672df3366e93814d9c41f4f65f915777c204a9f0be. Its embedded October rollout c6fadc43611f616b348b8e03983606901cca043d66277f045c00da50ba978e91 contains the original V13 archive 956ba6277040d78b9b88247c41db17dc80fed8cd80ce852efb7698c90d521f91. Both nested identities and exact line references are in the [member ledger](../reproduction/nhl-2026-12-04/kelly_inputs_evidence.csv). Dates in archived names alone do not establish issue times.

| Evidence | Verified interpretation |
|---|---|
| October 8 V13, NHL_OU_DAY0_MODEL_SPEC_V5.json lines 50–53 | Full Kelly uses calibrated segment probability, push and live price. Adjusted Kelly requires joint slate inference under uncertainty. No generic second haircut. No generator, solver version or numeric fixture in this clause. |
| October 25 original run_day0.py lines 9 and 40 | The archived totals profit convention is net profit on wins, −1 on losses and zero on pushes. The win conversion excludes returned principal. |
| October 26 authority JSON lines 9 and 46–49 | Full Kelly is diagnostic. Adjusted Kelly awaits validated posterior-aware inference. Authorization is zero. |
| day0_production.py lines 37–38, 201–204 and 212 | Net payout enters expected value. Push mass reduces the loss term. Missing probability leaves the diagnostic empty. Adjusted Kelly is unset. |
| Recovered V15 score_next_slate.py lines 15–29 and 72–78 | Rejects malformed American prices and missing matchup features. Whole totals retain push mass. The returned value is a Full Kelly diagnostic. The B and B+ branches mark sizing blocked for an uncalibrated posterior. Other branches with a zero do not validate a sizing calculation. |
| October 27 merge_day0_v15_oct27.py lines 41, 45 and 71 | Copies diagnostics, preserves missing Adjusted Kelly and does not supply joint scenarios. |
| October 28 scoring_v2.py line 172 and score_seasonal_shadows.py line 87 | The former explicitly distinguishes separate distributions from a portfolio law. The latter marks the posterior unavailable. See the [source index](../reproduction/nhl-2026-12-04/kelly_inputs_sources.csv) for member digests. |

The original V15 scorer copy in the November 19 package and the October rollout scorer have identical SHA-256 9068f17e2248aa5d658a8b2fef9beb33bf4645bdccf3aee5665d27908bd8d2ff. This is one implementation preserved twice. It does not supply the separate October 24 optimizer.

## What the October 29 record establishes

In Gambling Model overview, message 83e018ea describes a research-only posterior using 14 games and claims same-game dependence via final scores plus shared calibration uncertainty. Message e96b8e04 explicitly defines the scenario return as net of principal, including pushes. Message 46a1c943 identifies the calculation as experimental and withholds certification, citing limited data and inadequate cross-game calibration. The [research archive](https://chatgpt.com/library?file_id=libfile_7646f24110788191a22e924b7c30d0c8&account_id=personal) and [execution archive](https://chatgpt.com/library?file_id=libfile_94d603692b388191b6776213476843be&account_id=personal) are links in the conversation. Their bytes were unavailable. No release approval follows from these messages.

**Correction to the terminology in the December 6 note.** A decimal payout includes returned principal. Net profit on a win excludes it. The earlier note labels a 0.91 win return as decimal odds. In the documented wealth expression with the starting wealth already present, that value represents a net gain per unit. Adding principal again would overstate a win. No evidence here shows that the actual historical caller made that mistake. Preserve the original note and distinguish the intended convention from executable proof.

The December 6 record describes a matrix with scenarios by row and positions by column, at least 1,000 complete finite scenarios, and blocked sizing on absent draws or solver failure. It reports an independent one-position demonstration and a negative calibration and authorization gate. Those details are prior evidence only. Unable to reverify the [three original digests](2026-12-06-nhl-adjusted-kelly-method-recovery.md) for NHL_V15_EXECUTED_UPGRADE_2026_10_24.zip (8329a9ef), Reproduction_Sources/nhl_joint_portfolio.py (f8104117) and NHL_UPGRADE_ACCEPTANCE_STATUS.json (79733d81). No verified solver line number, caller, scenario constructor, calibration, draw weights, joint dependence fixture, approval or numerical reference output. The October 29 implementation cannot be equated to the earlier one.

## Search scope and gaps

- Examined 39 NHL-path ZIP copies under Gambling documents, Downloads and project data. Recursed through embedded ZIPs, deduplicating by hash. Of 28 distinct archives, 27 were readable with 880 file entries. The same unreadable NHL_ML_MODEL_CURRENT_AUTHORITATIVE_V3.zip occurred loose and nested. No size or depth exclusions. Reviewed 99 distinct archived source files for named optimizer imports, return matrices, scenario construction and related terms. No named NHL joint optimizer caller located.
- Revalidated the earlier 2,080-object registry snapshot and checked 2,100 public-market or model-internal registrations through 06:28:17.358156 UTC on December 30, inventory a105953be398ef5982772db7c66125a2cfdf60d44f294884c347d2a905d2ec4b. SQLite 74b160ab38ba97b1ab8c9246f1f122c13a01e053437c0b8fd0069d6c0602eefb. Including catalog code yielded 140 distinct source files. The catalog joint solver in core.py is attributed to NFL Authority V1, so it cannot establish the NHL method. No match for the three V15 digests in the catalog. Tracked Python references pointed to the NFL implementation. No tracked optimizer or dated ZIP at the searched names in available Git history.
- The Drive name query returned no candidates. Browser startup failed before Library access, including after a reset. The conversation reader returned links without the packages. Static name and text checks cannot exclude renamed implementations, private libraries or unreadable archives. No archived code executed. No scoring cohort, holdout, uncertainty interval, clustering, multiple test or P&L estimate applies to this evidence check.

[Schedule and receipts](2026-12-29-nhl-prospective-watch.md). All 21 prospective pairs remain sealed. No change to Day-0, the daily application, releases or authorizations. Missing dispatch and historical forecast evidence keep v0.1 and dependent discovery blocked. Next [check same-game market dependence using verified historical events](2026-12-30-nhl-kelly-dependence-protocol.md). Keep the missing solver and approval open.

## Reproduction

[Static audit](../reproduction/nhl-2026-12-04/kelly_inputs.py) and [tests](../reproduction/nhl-2026-12-04/test_kelly_inputs.py). Seven focused tests passed before the first write. The pinned rerun reproduced all three tables.

| Evidence | Rows | SHA-256 |
|---|---:|---|
| [Exact member references](../reproduction/nhl-2026-12-04/kelly_inputs_evidence.csv) | 8 | 5d5581bb6ca5d127770a836bc4fcd501f431bb0cdc221e3c3a1997da0b04d1ae |
| [Archive coverage](../reproduction/nhl-2026-12-04/kelly_inputs_archives.csv) | 28 | e8de5b61c7a26e53d294b2215776a61b6497ed410e064069a29b67069c50e912 |
| [Archive source markers](../reproduction/nhl-2026-12-04/kelly_inputs_sources.csv) | 99 | 23634328e6d52c259ed1b7063df24167a98d2e7800e24105b707542ed967ea56 |

Commands from docs/research/reproduction/nhl-2026-12-04 with private snapshots

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python dec30_export.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python -m unittest test_kelly_inputs -q
python kelly_inputs.py "$HOME/Documents/ChatGPT/Gambling" "$HOME/Downloads" C:/Github/Sports-Betting/data --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py" -q` passed 1021 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 6:50 a.m. Central.
