# Tonight’s analysis plan

`nhl-plan-a-individual|2026-12-26|PR99|22-CT` · December 26, 2026 · A3–A5 individual NHL games.

## Carry forward

The [verified December 25 close](../results/2026-12-26-nhl-plan-a-individual-06ct.json) completed seven of nine results. December 21 games 2026020588 and 2026020589 were resolved. December 22 external scores and December 14–18 native archival tests are complete as descriptive or retrospective work. Their samples stay separate. Report SHA-256 `c2524bd54c0092980abd1b7e3375d920e6c5a9e2fff6b0bc9557332a65eed4f6`.

PR #99 starting head `d4d6f8da248acc81dc5ded07ebd23446870dcdfe`, 17 commits from be3b064. Read-only #80 is `62fc1788c9acc932d91ab997c851b818080eb578`. [#94 status only](https://github.com/jbergmann56/sports-betting/pull/94), open draft at `b77473be9f00f8c459824f02bcfc1ccb9ee20c20`.

## Priorities

1. **A3.11** Test whether the frozen December 26 PuckCast and MomentumNHL home-win probabilities differ in paired Brier score and log loss versus each other and 0.5. Join official NHL IDs 2026020601–0611, date, ordered teams, scheduled start and exact moneyline editions, with official actual start and complete final. Score games once as official results become available. Report incomplete coverage, leave-one-game-out sensitivity and the one-date limitation. A direction change when omitting one game limits any source preference to a descriptive observation. Freeze inputs, exclusions and result hashes.
2. **A3.12** Search for newly documented native pregame editions and retain exact game, market, line, release and snapshot. Week 8 Structural leads regular-season Week 8+ comparisons, with Day-0 as comparator and V15 for totals only. Estimate conditional direction and push by exact line when available. Prior 6.5 ranking equality and higher Week 8 Over probabilities are hypotheses for independent dates. Preserve both sealed study windows.
3. **A4** Recover original approval, exposure state, market timing and independent validation. Report evidence status.
4. **A5** Recover independently dated v0.1 rules and exact eligible line, both prices and forecast issuance. Preserve the sealed holdout. Report evidence status.

Record a dated result or blocker for every slot, with exact source hashes, validation and remote readback. Keep [the shared checkpoint](../decisions/2026-12-21-nhl-plan-a-consolidated.md) intact.
