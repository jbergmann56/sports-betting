# Day-0 puck-line comparison on December 15–16

Run at 23:31 UTC on December 18. PR #80 base 71b02035668537c9196462be8cbdf7047095a67a. Test the direction of the [December 3–5 finding](2026-12-18-2236-nhl-day0-pl-ou.md) on the later, jointly archived December 15–16 board. Use its original scored-15 and scored-16 runs, before the separate refresh16. Take all games on those boards. No parameters were fitted. This is a retrospective chronological comparison across two sampled weeks. Final pregame publication of the exact score files remains unverified.

| Sample | Physical games | Home covers | Day-0 Brier | Even-split Brier | Day-0 log loss | Even-split log loss |
|---|---:|---:|---:|---:|---:|---:|
| Earlier December 3–5 | 28 | 13 | .587841 | .500000 | .784626 | .693147 |
| December 15 | 11 | 3 | .295220 | .500000 | .481020 | .693147 |
| December 16 | 4 | 3 | .573218 | .500000 | .768733 | .693147 |
| Later board combined | 15 | 6 | .369353 | .500000 | .557743 | .693147 |

Lower is better. Day-0 minus baseline Brier changed from +.087841 on the earlier board to −.130647 on the later board. Omitting either later date leaves differences of −.204780 and +.073218. The sign depends on the date retained. Two sampled weeks cannot support a reliable calendar-week confidence interval. The analysis selected one market in advance, used a single record per physical game, and performed no significance testing or candidate search. It supplies no evidence for a tier or probability change.

## Inputs and reproduction

Use the following SHA-256 digests under the private Gambling outputs directory. The scoring release was NHL-PL-DAY0-V1-2026-10-25. Both daily receipts record a run start on December 15 at 22:26:44 UTC. Exact completion and quote observation times are unavailable. Both delivery manifests identify the exact native scoring files. The final-score ledger ends on December 17.

| File relative to outputs | SHA-256 |
|---|---|
| NHL_BETSHEET_2026-12-15_to_16/scored-15/excel_delivery_manifest.json | c44c0840ec7f6f41a2c51b5aaee66159a5c27a706cd1cfcbdd27f9cc775791d2 |
| NHL_BETSHEET_2026-12-15_to_16/scored-15/native/run/scored/day0_all.csv | 86d68da8612a8aa19e447f9089b01bf4d0114baf5afd4a7f5b2c3cec920b6425 |
| NHL_BETSHEET_2026-12-15_to_16/scored-16/excel_delivery_manifest.json | c0d6483d8aba08c3d1bd35005796252b89f8ec1d68abc8142aab6a753cd82437 |
| NHL_BETSHEET_2026-12-15_to_16/scored-16/native/run/scored/day0_all.csv | 7f5966f5788ca364614bd320465782f5b3f4f0a69076333bf89bcf39f77b71bd |
| NHL_BETSHEET_2026-12-18/run/scoring/native/run/asof/results.csv | e8b78ac5d1c762f8ed2b0319031d69c322ae7e152f59ca3bb369acd06307e1eb |

Filter native score rows by the exact release, PL market, date and home selection. Match the ordered away/home teams and date uniquely to results. All 15 results cite the corresponding NHL score endpoint. The paired check verified 15 distinct game IDs, both score-file hashes against the delivery manifests, signed half-goal handicaps of magnitude 1.5, zero push probability and complementary win/loss probabilities. Set y to one if final home goals plus the signed home handicap exceed away goals. Average 2(p−y)² and the negative natural log of the probability assigned to the realized outcome. The baseline assigns 0.5 to each outcome for this diagnostic. No odds or cash outcomes enter the comparison.

All 22 NHL research tests passed. The broader suite's earlier exceptions remain recorded. Next check the separately archived V15 forecast files on the later board for usable totals probabilities and compare eligible games against Day-0 using win/loss/push scores.
