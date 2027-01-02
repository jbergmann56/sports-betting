# NHL | Week 8 Structural champion decision

December 19, 2026 | Effective for new ChatGPT slates starting December 20, 2026 CT

## User decision and scope

The user requested Week 8 as the new champion, with the other models as challengers. Apply this selection prospectively in the regular-season Week 8+ window of the evaluated model. Week 8 Structural becomes the primary forecast and comparison baseline for the three individual-game markets. Preserve the opening seven weeks, playoff handling and Grand Salami as separate regimes. No authorization to place wagers, change stake rules or alter past records.

| Market | Selected champion | Challengers |
|---|---|---|
| Moneyline | Week 8 Structural | Day-0 ML |
| Puck line | Week 8 Structural | Day-0 PL |
| Game total | Week 8 Structural | Day-0 OU, V15 Conditional Count |

Keep PuckCast and MomentumNHL external. Other research models retain existing status. The selected forecast is the exact V11 track called `Legacy SegmentChampion (research)` in `week8_all.csv`, presented as `Week 8 Structural`. The aggregate V11 release includes multiple tracks. Promoting the entire bundle would be incorrect.

## Evidence

The base for production review is main at `0a92fa6ec2544fb402397627641ebf66e2a58741`. The [first 29 paired games](https://github.com/jbergmann56/sports-betting/commit/fc7c98aa0bd8496b0ead6ffbb5400bf01e55020c) and the private December 19 addendum provide the research evidence. The addendum used 79 completed games on 11 dates in December 2–19, 2026. The 121-game sensitivity sample includes incomplete histories, untimed exports and fixtures and is excluded from the primary comparison. Exclude live games. Preserve the corrected 3–5 Buffalo at Seattle final for evaluation on December 6. Never rewrite frozen source inputs.

All models used paired sides at the same contract and price. Quote observation times are unverified. The comparison measures forecast accuracy. Neither price-relative profitability nor out-of-sample portfolio growth is established. No new fitting, transformations, training or holdout selection.

| Market | Week 8 Brier / log loss | Day-0 Brier / log loss | V15 Brier / log loss |
|---|---:|---:|---:|
| ML | .417703 / .606861 | .425665 / .615740 | — |
| PL | .479039 / .671985 | .485527 / .678393 | — |
| OU | .553205 / .845097 | .557675 / .869905 | .559843 / .851470 |

Lower is better. Every paired date-bootstrap interval crosses zero. Eight two-sided comparisons with Holm correction are inconclusive. About 98% of the totals log-loss improvement over Day-0 comes from predicting pushes. The decision records a user-selected lead model. Track the next independent slates without refitting, retaining push and conditional direction loss separately.

## Application handoff

The ChatGPT preference is in effect. The production switch remains pending implementation and verification. Current application releases are `NHL_ML_DAY0_V1_20261025`, `NHL_PL_DAY0_V1_20261025` and `NHL_OU_DAY0_V1_20261025`. Preserve the challenger `NHL_V15_CONDITIONAL_COUNT`. The V11 parent `NHL_V11_BETSHEET_AUTHORITY_20261128` is registered with partial artifacts. Pin the exact structural track separately with market-specific identity, or use an equivalent scoped release with unambiguous resolution. Record new effective-dated status rows after parity, review and CI. Do not backdate activation. File an implementation receipt with the actual release IDs, effective time, branch, commit, fixture digests and parity results.

Use unchanged V11 date-batched features, weights, structural probabilities, segment logic and original price conventions. No new smoothing, issuer substitution or tier escalation. Ties and pushes refund. Preserve all source labels, roles, tier assignments, scores, Kelly fields and original authorizations. Resolve the historical name `Day-0 Champion` by source key and show Day-0 alongside its current role. Role filters and new exports use the prospective hierarchy. If Week 8 cannot be scored, show its missing reason and leave the champion forecast unavailable. Retain valid challenger rows.

### Acceptance and rollback

- Verify complete, partial and unsupported boards, the Week 7/8 boundary, chronology exclusions, historical replay and a missing Week 8 input. Require exactly one primary model for each supported, scorable market side and zero fabricated rows.
- On the saved December 20 board, a read-only mapping check found nine games, 54 distinct priced sides, 54 Week 8 primary rows, 54 Day-0 challenger rows and 18 V15 totals challenger rows. There were 18 / 6 / 6 positive-EV rows respectively. Exclude 36 unsupported V15 side slots from scored counts. This is an assignment check before deployment.
- Verify probability, EV, push mass and Full Kelly parity with frozen per-model rows to 1e-10. Preserve null Adjusted Kelly and every eligibility reason. Historical P&L remains keyed to the actual model and tier. Revert the prospective role selection on parity, missing-data handling, chronology or duplicate-champion failure. Retain the immutable approval history.
- Run the NHL regression suite and the full repository suite. Record app release and activation independently of the research decision.

### Private evidence identifiers

| Artifact | SHA-256 |
|---|---|
| V11 authority archive | 9a07e822a91341d8a4f48825e48bba278ca67a7af401f8a69953f88c35ef879a |
| V11 authority manifest | 877d0231c1ef35c18b01202c7e0e9117177a13e1603c5dcef00726ee910ecdb7 |
| pipeline/structural.py | 3f7e8aa3eb32685eab33231ef3293c2c020a08c40b8a7afa1d91ef2b3ef8c01e |
| pipeline/score.py | efe1f509b2a5f69f5baffffb8550348a67d5aaf571356993e9df7a3096ed8263 |
| NHL_Plan_A_79_Games_2026-12-19.zip | c5fd5007cf07cbf6afcd96e8e78b0933e04b5d03e8e03f2e7ef62535537af52a |
| results.json in addendum | 271ca087ad0a5a34c6d83a0fea0170a647ac339051f11ab58428ef52cc2cf3dc |
| December 20 all_scored.csv | 16b5c7d4471caec9fafda4966d8da740f18aeb87f8b1455c512a9fe900407703 |
