# Historical 2024-25 moneyline replication protocol v1

December 29, 2026, 07:15 UTC. Set after [the 2023-24 comparison](2026-12-29-nhl-common-ml-results.md). Keep that study closed. This separate historical replication uses the original V3 season ending 2025 test role. The archive was evaluated in earlier research and the Day-0 results are known. This is neither an untouched validation season nor a basis for changing production probabilities.

## Prerequisites

Use identical paths and all [common moneyline identity checks](2026-12-29-nhl-common-ml-protocol.md) for the later season. Require 1,312 regular games, no playoffs, one record per physical game, common ordered teams, dates, analysis week, source, price pair, bookmaker selection, snapshot, no-vig market and official home label. Verify original source hashes, season roles, feature cutoff and prediction fit through season ending 2024. Exclude the later full-history fit, which trained on 2025. Verify the Day-0 archive replays and V3 manifest, release, walk-forward and selection ledger. Stop on unexplained mismatches. Preserve source-specific timing limitations. Never substitute retrospective controls for live quotes.

## Question and decision rule

Does the early-to-late change in the relative performance of Day-0 and V3 recur? Preserve the existing weeks 1-7 and week 8 onward phases, using analysis weeks. Use one home win and one unmodified home probability per game and path. No fitted switch or renormalization. Pair V3 OffsetLinear and SegmentChampion with each of the two Day-0 research windows. For each pair take the mean natural log loss of V3 minus Day-0 in each phase, then the late mean minus the early mean. Replicating the directional pattern requires positive early, negative late and a negative phase difference. Report direction and uncertainty separately.

For the phase difference, each game's contribution is its paired loss difference centered in its own phase, divided by that phase's game count, with a minus sign for the early phase. Sum those contributions within Monday-start calendar week across both phases before squaring. Multiply the sum of squares by G/(G-1) for G distinct calendar weeks in the season. Use t with G-1 degrees of freedom, two-sided tests and pointwise 95% intervals. Include the four phase differences and the four full-season paired mean differences in one Holm family at 5%. Use the earlier game-weighted clustered estimator for the latter four. Assign non-estimable tests p=1 for adjustment and label them. Flag any phase under 12 weeks as fragile regardless of p-value.

Show market-relative losses, Brier scores, mean bias and logistic calibration per phase and overall. Repeat descriptive contrasts leaving out one week, each selected bookmaker and all opening fallbacks. Keep the prior season's results separate. No candidate promotion, novel segment search, tier assignment, cash inference, sizing, app or native holdout change.
