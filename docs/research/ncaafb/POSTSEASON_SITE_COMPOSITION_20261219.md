# Postseason site and orientation composition

December19,2026,01:00 Central checkpoint, night beginning December18. Item N18-2d, after `656b17f28a0e5648bf562f37d32df8ea0c77ce39`. Read evaluator integration, latest PLAN_B, probability contract and reporting instructions first. The same [night plan](NIGHT_20261218.md) continues. Finals, feature reproduction and original pooled comparisons were not repeated.

## Objective, data and coverage

Test whether neutral-site and nominal home/away composition help locate the win model's calibration shortfall and small pooled Brier advantage. Classify original metadata before evaluating segments. Use all119 original held-out postseason games, seasons2023/2024/2025 (41/39/39), without selecting by probabilities or outcomes. Baseline is the original training away-win constant .4744525547445255.

Source paths and Drive IDs are pinned in [the recovery manifest](evidence/20261218_postseason_recovery/manifest.json). Holdout SHA256 e8575ace5a7895e7ce473e756d065d04dcfdabb6e343180c9730ebd453d06c3a; parameters c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e. The three original postseason response digests and receipt digests match research_receipt.json. All three saved schedule hashes match. Release NCAAFB_BOWLS_SRS_PFPA_20261218_R1 remains fixed, with 274 training games in2015–2019/2021–2022. No new game or model fit.

Include each school's first postseason appearance under the original regular-weeks1–15/FBS-v-FBS rule. Exclude canceled, repeat playoff,2020 and exploratory2014 records. Actual holdout starts December16,2023 through January3,2026. Archived responses were observed December18,2026 at19:55:06/16/25UTC. Original feature cutoffs precede target starts retrospectively. Historical quote and independently captured pregame forecast times remain unavailable.

## Classification and method

Match each held-out ID to its exact source competition and schedule. Require two distinct teams with unique away/home labels. Verify schedule a/h IDs and the source neutralSite boolean. Site is NEUTRAL/NON_NEUTRAL only for a true JSON boolean. Missing or malformed values stay UNKNOWN. All119 source/schedule orientation and neutrality checks agree, with zero unknown site flags. No labels repaired.

Separately compare the game venue ID with each team's venue ID in the same later response. This is metadata correspondence, not independent historical campus/home-advantage evidence. Preserve the provider's site flag even if venue IDs differ. Do not convert nominal homeAway into actual home-field authority.

A separate, deliberately conservative note classifier recognizes the full phrase College Football Playoff. Eight events carry it, all non-neutral first-round games.111 carry bowl labels without that full phrase. This is not a complete CFP/bowl classifier. Abbreviated or bowl-branded playoff notes can fall in the latter group, so no claim that those111 are non-playoff games.

After classifications, compare observed outcomes and fixed predictions with the original constant baseline. For segment uncertainty, draw20000 paired game samples within season, retaining each season's segment count, NumPy seed20261220. The resulting95% percentile intervals condition on three observed seasons and fixed parameters, omit shared-team dependence and parameter uncertainty, and are exploratory. They cannot establish a causal venue effect or future-season reliability.

## New results

| Source site flag | Games | Away wins expected / observed | Mean prediction / observed rate | Brier baseline / candidate | Gain |
|---|---:|---:|---:|---:|---:|
| Neutral |108 |51.53 /43 |47.72% /39.81% |.245449 /.251525 |−.006076 |
| Non-neutral |11 |4.10 /3 |37.31% /27.27% |.239040 /.163520 |+.075520 |

Gain is baseline minus candidate Brier. Weighting by sample size gives −.005514 from neutral games and +.006981 from non-neutral games, summing to the prior pooled gain+.001467. Thus the small pooled point advantage is carried by11 non-neutral games,9.2% of this population. This is a descriptive decomposition, not an estimate of neutral-site impact.

Neutral Brier-gain interval [−.027960,+.015379], non-neutral [.038080,.113129]. Calibration residual intervals (predicted minus observed) are [−1.44,+17.20] percentage points and [−14.25,+30.85]pp. The11-game result is too sparse for a promotion or segment rule even with its conditional Brier interval above zero. The training constant is a weak comparator for a differently composed site subset; no market probability baseline exists.

| Season | Neutral games | Neutral expected / observed wins | Non-neutral games | Non-neutral expected / observed |
|---|---:|---:|---:|---:|
|2023 |40 |19.15 /17 |1 |.19 /0 |
|2024 |34 |16.44 /16 |5 |1.98 /1 |
|2025 |34 |15.95 /10 |5 |1.93 /2 |

All16 previously identified >=60% away-win forecasts occur on source-neutral fields. They went6–10, expected10.61 wins. None of the11 non-neutral games was in that band. Site composition therefore locates the high-band shortfall, without proving its cause.

## Venue correspondence and limitations

| Source flag / same-response venue match | Games |
|---|---:|
| Neutral / neither team venue |107 |
| Neutral / nominal home team venue |1 |
| Non-neutral / nominal home team venue |10 |
| Non-neutral / neither team venue |1 |

The source flags Iowa State–Memphis in the2023 AutoZone Liberty Bowl as neutral, while its venue ID equals Memphis's listed team venue. California–Hawaiʻi in the2025 Sheraton Hawaiʻi Bowl is non-neutral, while the game venue differs from Hawaiʻi's listed team venue. The latter may reflect venue metadata scope or changes, which this audit does not authenticate. Source flags remain immutable and both cases remain visible.

On the107 neutral/neither-venue games, baseline/candidate Brier is .245639/.249869, still a candidate shortfall. Their high band is6/15 wins. This sensitivity indicates the Memphis record alone does not explain the neutral-site pattern. The fixed source classifier and venue metadata are not substitutes for independently reviewed stadium or travel evidence.

## Validation and decision

Six focused tests passed: malformed/missing site status, conservative CFP note classification, venue/site independence, ambiguous orientation, original population and changed-input rejection. Complete JSON replay was byte-identical. No operational scorer or model-fitting code ran. [Result with119 identities, source notes and all segment metrics](evidence/20261219_postseason_sites/result.json), [script](evidence/20261219_postseason_sites/site_composition.py), [tests](evidence/20261219_postseason_sites/test_site_composition.py). Run python3 site_composition.py recovered and python3 -m unittest -v test_site_composition from the evidence directory, using the original manifest-listed validation files and three raw source/receipt pairs under recovered/. NumPy required.

The result supports auditing training-to-holdout composition before considering a new probability calibration. It does not support a new neutral-site rule, promotion, tier/sizing change or a probability correction. Quote-level EV, ROI, Kelly and actual cash P&L remain unavailable. No modeldata import or wagers.

N18-1 recovery, N18-2a prediction/outcome parity, N18-2b source/feature parity, N18-2c calibration uncertainty and N18-2d site/orientation audit are complete. N18-3 remains open. Bounded Drive searches for new NCAAFB/pregame filenames modified since06:00UTC and saved-title query NCAAFB_20261219 returned no packet. Independent pregame timing, four provider crosswalks, distinct Challenger2 and original R47 ledger/receipt remain unresolved.

Full Plan B remains B1 seasonal/site segmentation Partial, B2 spread Partial, B3 moneyline Partial, B4 totals Partial, B5 validation Partial, B6 portfolio/sizing Pending, B7 promotion Pending, B8 probability coverage/eligibility Partial. Existing regular-season130 verified finals/111 paired games are prior evidence only. Prospective admissions zero. Frozen models and operational authority unchanged.

Next N18-2e. Audit site and nominal orientation composition in the274 original training games against the119 holdout games. Use original schedules/source metadata and fixed parameters to determine whether baseline population shift could account for part of the subgroup pattern. Do not fit new parameters or infer chronological calibration validity. Keep N18-3 pregame screening open within the December18 night plan.
