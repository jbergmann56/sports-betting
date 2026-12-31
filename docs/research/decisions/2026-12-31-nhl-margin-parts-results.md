# Where the NHL home margin forecasts lost ground to Bovada

December 31, 2026 · 12:45 a.m. Central · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80)

**Predicting the winner was the consistent source of excess error on the 95 matched games.** All three historical models had higher binary home-win log loss than Bovada in both seasons. The margin comparison changed by season and model. In 2024–25 the original anchor's larger problem was the winning margin. Prior slightly improved on Bovada given a home win, but the improvement offset only about one fifth of its deficit on the winner.

The population matters. In the [earlier study of 90 moneylines in 2024–25](2026-12-29-nhl-anchor-market-results.md#scores-against-market), Anchor had lower log loss than Bovada, 0.66386 versus 0.66854. On the 54 of those games with an eligible home −1.5 price as well, Anchor trailed by 0.005955 on the winner alone. The other 36 games need separate examination. The present result cannot be extended to every moneyline.

## Error per game

All numbers are natural-log loss differences, model minus normalized Bovada. Positive means higher error for the model. Both contributions divide by all matched games so they add to the joint difference. The omission columns count groups whose removal leaves the model with lower error on that component.

| Season | Model | Winner | Margin | Joint | Winner lower | Margin lower |
|---|---|---:|---:|---:|---:|---:|
| 2023-24 | anchor | +0.019095 | -0.009564 | +0.009531 | 0 / 8 | 8 / 8 |
| 2023-24 | prior | +0.028408 | +0.007542 | +0.035950 | 0 / 8 | 0 / 8 |
| 2023-24 | update | +0.019011 | +0.011469 | +0.030480 | 0 / 8 | 0 / 8 |
| 2024-25 | anchor | +0.005955 | +0.013826 | +0.019781 | 1 / 8 | 1 / 8 |
| 2024-25 | prior | +0.007534 | -0.001486 | +0.006048 | 1 / 8 | 6 / 8 |
| 2024-25 | update | +0.010071 | +0.002528 | +0.012599 | 0 / 8 | 2 / 8 |

The market retained lower winner error in 46 of 48 linked group omissions and lower margin error in 31. The two winner reversals both came from removing the ten games in the group starting December 9, 2024. That omission favored Anchor and Prior on the winner. Anchor still trailed on joint loss because of the margin contribution. Removing the 13 games in the November 11, 2024 group instead favored both models overall through the margin contribution, while both still trailed on the winner.

## Error among home wins

These means use home wins only. They show how well each source distinguished a one-goal win from a larger win. A loss contributes zero to the all-game margin term and is excluded from this conditional denominator.

| Season | Home wins / games | One / larger | Source | Conditional log loss | Bovada | Difference |
|---|---:|---:|---|---:|---:|---:|
| 2023-24 | 28 / 41 | 8 / 20 | anchor | 0.593913 | 0.607917 | -0.014004 |
| 2023-24 | 28 / 41 | 8 / 20 | prior | 0.618961 | 0.607917 | +0.011044 |
| 2023-24 | 28 / 41 | 8 / 20 | update | 0.624712 | 0.607917 | +0.016795 |
| 2024-25 | 31 / 54 | 13 / 18 | anchor | 0.775081 | 0.750997 | +0.024084 |
| 2024-25 | 31 / 54 | 13 / 18 | prior | 0.748409 | 0.750997 | -0.002588 |
| 2024-25 | 31 / 54 | 13 / 18 | update | 0.755401 | 0.750997 | +0.004404 |

The 2023–24 anchor had a margin advantage under all eight omissions. In 2024–25 that component trailed under seven of eight. Prior's 2024–25 margin difference on the all-game denominator ranged from −0.008249 to +0.002777. There are only eight linked calendar groups per season. The overlapping omissions measure sensitivity. No significance tests, model selection or multiplicity claims. The earlier holdout has already been inspected. No promotion, cash or hypothetical return estimate, sizing or change to Day-0.

## Method and evidence

Applied the [fixed comparison](2026-12-31-nhl-margin-bovada-results.md#next-comparison), SHA-256 98dea430635dad71906265589d0dbda2523e1ad35679be3fad5446f0396a54ba. Let W be home win probability and C home −1.5 cover probability. The winner loss uses W on a home win and 1 − W on a home loss. Given a win the observed margin probability is (W − C)/W for one goal or C/W for two or more. Take the negative natural logarithm of each observed probability. Their sum exactly recovers the original three-category loss. This is an attribution of log loss, without conditioning a pregame forecast on a known result.

Reopened [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) and [archived NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54). Followed the [training evidence audit](2026-12-29-nhl-original-training-sources.md). The recovered NHL-ML-DIRECT-V3-2026-10-07 master supplied identities, role and outcomes. Kept six-book repairs, actual wagers, later rebuilds and V14 aggregate statistics separate. [Source verifier](../reproduction/nhl-2026-12-04/kelly_contract_check.py) pins the master CSV 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8 and original segment ZIP cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96. Five annual fits and 18 checks reproduced within 5.10e−11.

- **2023–24 development** covered November 28, 2023 through June 15, 2024. Anchor_probability used training and calibration through the season ending 2023. The 41 games came from 11 responses.
- **2024–25 holdout_2025** covered October 8, 2024 through June 4, 2025. The cutoff was the season ending 2024. The 54 games came from 12 responses.
- [NHL-ANCHOR-PRIOR-v1 and NHL-ANCHOR-UPDATE-v1](2026-12-29-nhl-anchor-season-protocol.md) are historical recalibrations. Prior uses the preceding season. Update weights that season as 100 games and adds results at least seven calendar days old.

Of 174 games with 326 archived contracts, 79 lacked this exact pair. Required same game, event, response and both sides of both pregame markets before both cutoffs. Normalized implied probabilities separately for ML and PL. No verified model issuance time. No substituted prices, excluded vectors, zero observed probabilities, clipping, new fits or prospective outcomes. Grouped weeks linked by game, response or capture day. All 380 source-game scores reconciled with the joint identity. Both absolute losses and differences reproduced the six locked season comparisons and 48 omissions within 1e−12. An independent calculation using decimal prices and the joint loss minus the binary loss matched all reported means.

[Commands, validation and watch evidence](2026-12-29-nhl-prospective-watch.md#december-31-winner-and-margin-errors). SHA-256 uses repository LF line endings.

- [Season estimates](../reproduction/nhl-2026-12-04/anchor_season_games.csv) d282cfe1b955ec1eb2ba4368785b56dbba49f2cb9106e9d53ee4abe9ed37136d
- [Archived contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Locked scores](../reproduction/nhl-2026-12-04/margin_bovada.csv) 0ad71280d6a064af52c22dc373d9cb5b3ff755c2d4c28799c74892e057dca968
- [Locked omissions](../reproduction/nhl-2026-12-04/margin_bovada_blocks.csv) 378a02b1b4af0c02dc3faaa7815da3046fa8c54b3095a7b7d6ac1aca68b51456
- [Calculation](../reproduction/nhl-2026-12-04/margin_parts.py) c1fa6e0e178c2da95935cedde849c10e48fc4b576f7fcd52c30f909bb60a4565
- [Components](../reproduction/nhl-2026-12-04/margin_parts.csv) 403388abe55c6430b94b5f6b255c1a2c977def3b02de7d749eff3bc029eeb1ea
- [Group omissions](../reproduction/nhl-2026-12-04/margin_parts_blocks.csv) 560f26104d5cd63c777d5776775917c4684e9ad7b77b5c245f4190ffe159ef51

## Next moneyline coverage comparison

Lock the same 163 moneylines, 73 and 90 games respectively. Split each season by presence of the eligible same-event home −1.5 pair. Reproduce full moneyline and paired winner losses before computing the remainder, then reconcile the weighted parts. Report each source's binary log loss and model minus market differences across full, paired and remaining games. Omit each linked calendar group on the full sample and both subsets together. Record empty subsets explicitly. No imputation, post hoc selection, causal claim, promotion or sizing.
