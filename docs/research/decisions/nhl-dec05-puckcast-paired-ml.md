# December 5 PuckCast and Day-0 moneyline comparison

The archived provisional PuckCast export, Day-0 moneyline output, and later results ledger matched on all 12 December 5, 2026 home/away matchups. Using one home-win probability and one final result per physical game, mean squared probability error (Brier) was 0.191352 for PuckCast and 0.174888 for NHL-ML-DAY0-V1-2026-10-25. Day-0 minus PuckCast was -0.016464.

The snapshot directory is NHL-Dec05/Snapshot-20261205-1009 under the local Gambling outputs. Select the home team from Chat-Betsheet/NHL_BETSHEET_2026-12-05_1009CT_PUCKCAST.csv (p_win), and from final05/native/run/scored/day0_all.csv (market ML, model_p_win). Match date and ordered team pair to NHL_BETSHEET_2026-12-17/run/scoring/native/run/asof/results.csv. All 12 final-score rows cite the December 5 NHL score endpoint. Use the indicator that home goals exceed away goals.

| Artifact | SHA-256 |
|---|---|
| PuckCast export | 063aab7b74930995e43aebe3d63c2b47b8a1b850c167a68ce954e9f63fa3247c |
| Day-0 output | 5ae037f23cf252f8d82039f3013e5aac912079542ae4d1237dcbabf521dd0e27 |
| Results ledger | 4d4043cc71197cc8a9bacc32e948207c8f8804afdb570ee1c6175c0913a60b9c |
| Dated PuckCast HTML | 10d84ef9be604320859c980473760868ff1b8d21f129e5d1005a5a7f3d974ce6 |

The HTML digest matched the local capture receipt and the source digest on each selected PuckCast row. The capture at 13:13:52 UTC preceded every scheduled start. Independent verification of Day-0 run completion time and a fresh parse of the HTML probabilities remain open. The comparison is retrospective. One calendar date supplies one time block, insufficient for week-cluster uncertainty. No model or segment selection was performed.

### Independent page check

The saved HTML contains both rounded percentages in the game cards and the publisher's embedded todaysPredictions array. Comparing the 24 exported sides with the card accessibility labels found 22 exact matches. The CBJ and VAN export probabilities each fall 0.001 below the card label. The export is therefore a distinct precision convention. Reading homeWinProb directly from the embedded December 5 records and matching date and ordered teams uniquely to the final scores gives PuckCast Brier 0.191298287 across 12 games. Day-0 minus this source-based score is -0.016410693. Use the embedded result for the publisher comparison and retain the prior figure for export replay.

The native daily receipt records a start at 16:09:55 UTC and lists output digests for the combined scores and audit. It supplies neither a completion timestamp nor a direct digest for day0_all.csv. Pregame completion for that exact forecast file remains unverified.
