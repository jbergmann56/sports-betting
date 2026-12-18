# December 5 PuckCast and Day-0 moneyline comparison

The archived provisional PuckCast export, Day-0 moneyline output, and later results ledger matched on all 12 December 5, 2026 home/away matchups. Using one home-win probability and one final result per physical game, mean squared probability error (Brier) was 0.191352 for PuckCast and 0.167903 for NHL-ML-DAY0-V1-2026-10-25. Day-0 minus PuckCast was -0.023448.

The snapshot directory is NHL-Dec05/Snapshot-20261205-1009 under the local Gambling outputs. Select the home team from Chat-Betsheet/NHL_BETSHEET_2026-12-05_1009CT_PUCKCAST.csv (p_win), and from final05/native/run/scored/day0_all.csv (market ML, exact model NHL-ML-DAY0-V1-2026-10-25, model_p_win). Match date and ordered team pair to NHL_BETSHEET_2026-12-17/run/scoring/native/run/asof/results.csv. All 12 final-score rows cite the December 5 NHL score endpoint. Use the indicator that home goals exceed away goals.

| Artifact | SHA-256 |
|---|---|
| PuckCast export | 063aab7b74930995e43aebe3d63c2b47b8a1b850c167a68ce954e9f63fa3247c |
| Day-0 output | 5ae037f23cf252f8d82039f3013e5aac912079542ae4d1237dcbabf521dd0e27 |
| Results ledger | 4d4043cc71197cc8a9bacc32e948207c8f8804afdb570ee1c6175c0913a60b9c |
| Dated PuckCast HTML | 10d84ef9be604320859c980473760868ff1b8d21f129e5d1005a5a7f3d974ce6 |

The HTML digest matched the local capture receipt and the source digest on each selected PuckCast row. The capture at 13:13:52 UTC preceded every scheduled start. Independent verification of Day-0 run completion time and a fresh parse of the HTML probabilities remain open. The comparison is retrospective. One calendar date supplies one time block, insufficient for week-cluster uncertainty. No model or segment selection was performed.

### Independent page check

The saved HTML contains both rounded percentages in the game cards and the publisher's embedded todaysPredictions array. Comparing the 24 exported sides with the card accessibility labels found 22 exact matches. The CBJ and VAN export probabilities each fall 0.001 below the card label. The export is therefore a distinct precision convention. Reading homeWinProb directly from the embedded December 5 records and matching date and ordered teams uniquely to the final scores gives PuckCast Brier 0.191298287 across 12 games. Day-0 minus this source-based score is -0.023394863. Use the embedded result for the publisher comparison and retain the prior figure for export replay.

The native daily receipt records a start at 16:09:55 UTC and lists output digests for the combined scores and audit. It supplies neither a completion timestamp nor a direct digest for day0_all.csv. Pregame completion for that exact forecast file remains unverified.

### Corrected model identity and three-slate comparison

The earlier Dec 5 Day-0 figure of 0.174888 was misattributed. The score file contains both Day-0 and NHL ML V3. Keying by matchup before filtering the model allowed a later row to overwrite the intended forecast. Filtering by the exact model identifier first gives 12 unique home forecasts on Dec 5. The figures above incorporate that correction.

| December date | Unique matched games | Day-0 Brier | Embedded PuckCast Brier |
|---|---:|---:|---:|
| 3 | 12 | .238307 | .246634 |
| 4 | 4 | .182884 | .195474 |
| 5 | 12 | .167903 | .191298 |
| Game-weighted | 28 | .200216 | .215610 |

For Dec 3 and 4 use NHL-Dec03-04/puckcast-decDD.html and finalDD/native/run/scored/day0_all.csv. HTML and score-file SHA-256 pairs are 60d3cfd63d75547028b0afde6802afc9b804b715d3a56d48539b7c6e30e216b6 / 7ae1a13869147df1fc6461f01830ba41ab157ed78b9840c62bab87bc6e4edbc6 and d31837933cb5ad3d46bab8b4d0a9332ce5c0232c03656a23a1e1aa36bb93ce41 / 3891c46a3735fd984d99876911e7222b3f28920651080186e112bc89232d62f8 respectively. Read homeWinProb on the matching gameDate. All 28 dated team pairs matched the results ledger and exact model. Three consecutive slates in one calendar week provide descriptive evidence only.

On the same 28 games, Day-0 had lower squared error in 19 and PuckCast in nine, with zero ties. Removing each physical game in turn gave mean Day-0 minus PuckCast Brier differences from -0.020091 to -0.011484 (full cohort -0.015394). As a second proper scoring rule, the mean natural-log loss difference was -0.031197 per game. Compute it as the mean log ratio of the probabilities that PuckCast and Day-0 assigned to the observed winner, in that order. Omission of one game measures sensitivity to individual results. It supplies no interval for variation across calendar weeks.

### December 17 source check

The December 17 inputs/puckcast.html matches its capture receipt (SHA-256 ee86dc3164d39fb7d3b4785832cb1a264c898057516853fb23b266291a33d7ba, captured 16:44:44 UTC). The document title is Page Not Found | PuckCast. It has neither the embedded predictions array nor the game-card probability labels used above. This specific capture contributes zero eligible external forecasts. A separate request to the NHL score endpoint returned HTTP 403 during this audit. The paired comparison still covers 28 games in one calendar week.
