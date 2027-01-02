# Prospective NHL totals follow-up

Base 36e1eb36bf3c67ed5ec1b1c8e0add39e58bc22ea. The retrospective 6.5-goal finding motivates one fixed line and one prospective enrollment window. This is an outcome-calibration study. The historical v0.1 segment replay remains separately gated.

## Enrollment and analysis fixed before collection

Use the eight full ISO weeks from December 21, 2026 through February 14, 2027 inclusive, using the official NHL slate date. Include every regular-season physical game on available archived main-market boards where both NHL-OU-DAY0-V1-2026-10-25 and NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22 supply valid probability vectors at the same 6.5 line. Preserve the first complete paired snapshot evidenced by a remote pre-start timestamp and its content hash. Match ordered teams, game ID, signed side and line. Count one Over per physical game. Record missing boards, incomplete vectors, lines other than 6.5, timing failures, postponements and unresolved results separately. If a source is revised, preserve the enrolled row. Exclude games not played under the recorded matchup and contract. Use official final goals including overtime and the NHL final shootout adjustment.

Primary estimates for each model are observed Over rate minus mean P(Over) and the game-weighted binary Brier score. Report the paired Brier difference, each week separately and leave-one-week-out sensitivity. Resample entire occupied ISO weeks together for a descriptive 95% interval using 10,000 draws and seed 20261219, reporting the number of blocks. A single occupied week supplies no block interval. Publish coverage and results after the fixed window, even for sparse coverage. No stopping on score, subgroup search, additional cut points or automatic promotion. This protocol does not authorize new prices, a production calibration or a change to betsheet collection.

## Separate pregame timing check on December 18

At 02:24 UTC on December 19 all five 6.5 games on the available December 18 board had started. None enters prospective validation. The remaining game, NYI at VGK (official ID 2026020566), was FUT with a 03:00 UTC scheduled start. Its 6.0 line is useful for an independent three-outcome timing check outside the eight-week cohort. This is the only remaining game in that board. Grade once from the official final using Over if goals exceed six, Under if below and push at six. Use negative log probability of the observed outcome and the sum of three squared errors.

| Archived model | P(Over) | P(Under) | P(push) | SHA-256 of native forecast CSV |
|---|---:|---:|---:|---|
| Day-0 | .48209129178625987 | .4088457281830182 | .10906298003072197 | 055638dd7b5c0b6ec5799e080543850e7ed8124922768d8ce348b71e2a4a9c7b |
| V15 Conditional Count | .4254856724686098 | .4144044669242154 | .16010986060717483 | 385bca08b803183e5b1e477de93e4d355fc69f597b568c0c0cb4210467bb4056 |
| Week 8 Structural, Legacy SegmentChampion (research) | .4663971996536101 | .36392032170515637 | .1696824786412335 | a95667b849e4c93000c6e6c5f57645f18ef62f1631039ec901851ed995c9f244 |

Reproduced the three unique Over rows at line 6.0 from NHL_BETSHEET_2026-12-18/run/scoring and checked the files against excel_delivery_manifest.json, SHA-256 74a8a39aec902a4d3715dc993555a540eb8c3cba9a526ffd46a53718a1f250ec. The dated official score response at collection had SHA-256 adb4edd5af4763e60de8695dc0f33db992d0aaa1aa8750a6a7c182e2aad99767. No outcome was available for this game. Archive parity and quote capture time remain provisional. The public PR update supplies a separate observation of these predictions. Record GitHub receipt time against scheduled start before grading. No prices, outcomes for earlier games, or sizing calculations were used. All 24 NHL research tests passed. Wider-suite exceptions remain previously documented.
