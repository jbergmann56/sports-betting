# Full totals probabilities on five December slates

Base 3b601639400eaa0be4fb7e9a6f07966c71c1a145 on PR #80. Does the full-outcome advantage observed for Day-0 on December 15–16 also appear on the 28 earlier paired forecasts recovered during the push audit?

| December window | Games | Day-0 / V15 Brier | Day-0 / V15 log loss | Nonpush games | Day-0 / V15 conditional directional log loss |
|---|---:|---|---|---:|---|
| 3–5 | 28 | .561594 / .578090 | .856722 / .870821 | 26 | .698876 / .716518 |
| 15–16 | 15 | .494988 / .506319 | .729504 / .759861 | 15 | .681899 / .680012 |
| Both | 43 | .538359 / .553054 | .812343 / .832114 | 41 | .692665 / .703162 |

The first two scores use all three outcomes. Lower is better. The directional diagnostic excludes pushes and divides the probability of the realized direction by the probability of a nonpush. Day-0 had lower full Brier and log loss in each sampled week. Its directional advantage occurred primarily in the earlier week. Omitting either week gives paired V15 minus Day-0 Brier differences between +.011331 and +.016496, and full log-loss differences between +.014099 and +.030357. This sensitivity range uses whole calendar blocks. Two weeks provide insufficient independent blocks for a reliable confidence interval.

Use NHL-OU-DAY0-V1-2026-10-25 and NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22. The [extended reproduction driver](../reproduction/nhl-2026-12-04/december_totals_push_audit.py) accepts the private Gambling outputs directory as its argument. It verifies five hash-pinned delivery manifests, ten forecast files and the December 18 outcome snapshot through December 17. All 43 ordered matchups and total lines matched, with one forecast per game per model. The [push audit](2026-12-19-0137-nhl-push-calibration.md) documents the input provenance and line-specific findings. This pass reproduced the earlier Day-0 scores and the existing December 15–16 results for both models.

The date windows were already inspected. No fitting, independent holdout, multiplicity testing or market-relative evaluation was performed. Exact pregame completion and V15 archive parity remain unverified. Retain the registered authorities. The original v0.1 rules and independent freeze identity remain necessary for the segment replay. A separate modeling priority is verifying the Week 8 Structural release and its forecast coverage across the same dates.

Verification ran the extended driver against the original snapshots, checked its later-window scores against the separate December 15–16 study, and ran all 22 NHL research tests successfully. The previously recorded broader suite exceptions remain open.
