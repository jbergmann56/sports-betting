# NHL Adjusted Kelly method recovery (partial)

December 6, 2026. This is a source-method recovery only. It uses no prices, wagers, account records, model outcomes, or posterior draws and does not certify or calculate any stake.

## Frozen source evidence

| Artifact | Release / date | SHA-256 |
| --- | --- | --- |
| `NHL_DAY0_CHAMPION_AUTHORITY_V13_PACKAGE.zip` | Unified authority `NHL-MODEL-AUTHORITY-V13-2026-10-08`; totals `NHL-OU-DAY0-AUTH-V5-2026-10-08`; effective 2026-10-08 | `956ba6277040d78b9b88247c41db17dc80fed8cd80ce852efb7698c90d521f91` |
| `NHL_OU_DAY0_MODEL_SPEC_V5.json` inside V13 package | V13 frozen specification | `20748ba922247eb9328e1fc78f78db6f90dc59dfde467a5ada6e0c8580a09bef` |
| `NHL_V15_EXECUTED_UPGRADE_2026_10_24.zip` | Unified V15 authority `NHL-MODEL-AUTHORITY-V15-2026-10-22`; run dated 2026-10-24 | `8329a9efeb0eb5eeb705e416f3e688a56d9ac6236d01b877c48b355acede1fb2` |
| `Reproduction_Sources/nhl_joint_portfolio.py` inside V15 package | Later reference optimizer; not proven to be the original approved solver | `f8104117f94cd4f1305ad46783f0b1fffcc32336daa263a695c7a9cd5717fb10` |
| `NHL_UPGRADE_ACCEPTANCE_STATUS.json` inside V15 package | V15 sizing and release gate, 2026-10-24 | `79733d811c9cbd9e8465e5a228be7b372093f8cd58d0f83767ed0d2bb158ffbf` |

No game-level dataset or chronological performance cohort was consumed for this method-source audit. Outcome records, sportsbook quotes, open exposures, and personal account transactions are excluded.

## Recovered method

The V13 specification states that Full Kelly is displayed from calibrated segment probability, push probability, and the actual live price. Adjusted Kelly is described as posterior-aware joint portfolio Kelly at slate level, with `no_generic_double_haircut=true`. It does not specify a posterior construction procedure, probability-uncertainty distribution, dependence structure, solver artifact, or numerical reference output.

The later V15 package contains a reference optimizer that maximizes the sample mean of `log(1 + R x)` over joint return scenarios. Each scenario row contains each bet's per-dollar return: decimal odds for a win, -1 for a loss, and 0 for a push. The optimizer requires at least 1,000 complete finite scenario rows, limits each long position to [0,1], constrains total slate allocation to at most 1, and fails closed if posterior draws are missing or the optimizer fails. Its source comment says a posterior draw should include shared league, game, and market-model uncertainty, rather than independent point-estimate Bernoulli outcomes.

The code's demonstration uses one independent synthetic bet (60,000 draws, win probability 0.56, decimal odds 0.91). It does not exercise cross-game dependence or calibrate NHL probability uncertainty. The V15 acceptance record explicitly marks `posterior_joint_kelly_uncertainty_calibrated=false` and `production_stake_authorization=false`; the package README says risk sizing remains pending. The later optimizer is therefore a partial implementation lead, not proof of the originally approved production method.

## Disposition and remaining gate

**Partial recovery; sizing remains blocked.** The high-level V13 objective and a later fail-closed sample-average log-growth optimizer are hash-verified. The original approval record, exact approved solver/version, posterior draw-generation procedure, calibrated probability uncertainty, and within-/across-game dependence assumptions remain unverified. No verified prices, portfolio exposures, or calibrated joint draws are available here, so no stake, log-growth result, drawdown, or cash P&L is computed.

Next, recover the original approval/solver evidence and the procedure that generates calibrated joint posterior predictive outcomes. Then assess calibration and dependence chronologically using verified prices and exposure records, and evaluate log growth and drawdowns out of sample. Do not substitute Full Kelly, point-estimate independent Bernoulli draws, or an arbitrary haircut for that evidence. No model authority, tier, production Kelly, wager, or daily betsheet behavior changes.
