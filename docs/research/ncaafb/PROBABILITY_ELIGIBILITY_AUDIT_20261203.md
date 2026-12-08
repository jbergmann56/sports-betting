# Probability estimation and betting eligibility audit — 2026-12-03

**Decision:** Keep model probabilities and betting eligibility as separate research outputs. The current scoring records provide estimates only inside each strategy's eligibility gate. That leaves most of the scored game population without a probability estimate; those rows are unsupported/unscored, not evaluated probabilities that merely failed a bet rule. A frozen continuous posterior equation exists, but the current scorer also gates it; the research question is whether it is validated over the full spread population, not whether it can return a numerical value there. No model or betting authority was changed.

## Scope and provenance

Read-only audit of the local archived Nov. 17, 2026 Week 12 scoring replay. The matched cohort contains 66 NCAAFB games, 66 game-feature matches, and 198 game-market summary rows (66 spreads, 66 moneylines, 66 totals). Bovada quotes were captured 2026-11-17 13:44:23.846721 UTC; the feature cutoff is completed Week 11 games through Nov. 15. The separate authoritative-history archive records 396 quote-side rows and 792 Champion/Challenger score rows. This is one 2026 FBS regular-season cohort, not a multi-season holdout.

The repo's archived model identity is in `legacy_models/ncaafb/authority.json`; the scored artifact IDs are Champion `NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028` and Challenger `FROZEN-CONTINUOUS-v1-20261023`. The Week 12 replay source names those same models, but it has no Shadow V3 predictions. The repo artifacts inspected do not identify a numbered “Challenger 1” vs. “Challenger 2” mapping; that mapping remains to be recovered before a version-to-version comparison.

| Immutable local input/output | SHA-256 |
|---|---|
| Week 12 Bovada quotes, `quoted_lines.csv` | `277dc4d695ee0f7cb176cc732caadb13f65a081c2c970b7e8761e3984073097c` |
| Week 12 model authority, `authority.json` | `9e5e0678171b31fc595a72d8396aa5437259545b1ba044fb0446dddf36fb96bb` |
| Continuous posterior quadrature, `posterior_quadrature.csv` | `2779e0f259236df43ecd446ba139236006997bfa0cc8d0c24cf2c6faf79828c4` |
| Week 8–12 features, `features_weeks8_12.csv` | `5b8e148037bed2953dd8837cd91b2cf91f8926fd93610e1bfcb090bd5943db04` |
| Week 12 scorer source, `score_both.py` | `073cb93e2dc39b35a3fc9ad452cf5e26222943a409ce0e9510ab8ca4c5eb1e64` |
| Replayed 66-game summary, `ALL_62_GAMES_BOTH_MODEL_TIERS.csv` (filename is stale) | `db352f048ff2768fc6f0c3ab49fc1cd29491d737458f3d39140860dad2979ebc` |

Raw scoring inputs remain in the local authoritative archive. The GitHub report preserves their hashes and the reproducible counts; the raw archive was not copied into this report.

## Probability coverage in the 66-game cohort

| Market | Games with probability | Games without probability | Existing probability rule represented in the output |
|---|---:|---:|---|
| Spread | 2 / 66 | 64 / 66 | Champion partial-pooling group probability and continuous Challenger probability, only for the higher-slope underdog with `|Z| >= 1.243` |
| Moneyline | 7 / 66 | 59 / 66 | Same shared existing strategy; long-underdog odds/total gate and favorite-SRS rule, with fixed +0.10 log-odds uplift only when its SRS gate passes |
| Total | 2 / 66 | 64 / 66 | Same shared PFPA research rule; fixed `54/99` probability for qualifying unders only |

```mermaid
xychart-beta
    title "Week 12 games receiving a probability estimate (66 games per market)"
    x-axis ["Spread", "Moneyline", "Totals"]
    y-axis "Games" 0 --> 66
    bar [2, 7, 2]
    line [66, 66, 66]
```

For spread, only 2 of 66 games met both current feature gates. In this cohort, the higher-slope side was an underdog in 34 games, but only 5 games had `|Z| >= 1.243`; just 2 satisfied both conditions. The cohort's maximum `|Z|` was 1.4296, so both model estimates fell in the moderate group and no strong-group case was observed. The 64 excluded games divide evenly: 32 higher-slope underdogs below the `|Z|` cutoff and 32 games where the higher-slope team was favorite or pick'em. The remaining 64 games did not receive saved probabilities.

For those two scored spread selections, Champion probabilities were both 0.498788; both had negative EV at the quoted prices and were Pass. Challenger probabilities were 0.540457 and 0.546419; both had positive EV under the replay's research tier logic and were marked B provisional. Their final outcomes were one loss and one win, as recorded in the [paired Week 12 check](WEEK12_PAIRED_SPREAD_CHECK_20261203.md). This illustrates that an estimate can be retained when eligibility is denied. It does not establish broad calibration: n=2, same feature-gated segment, no Shadow V3.

A read-only Challenger 1 extension probe applied the frozen quadrature equation to all 66 Week 12 absolute-Z values. It reproduced the two saved probabilities to within 1.2e-16 and would emit a number for each of the 64 other games. Those 64 *candidate extrapolations* range from 0.3784 to 0.5502 (median 0.4249); the equation does not establish that those are supported probabilities. The archived `finals_67.json` covers Nov. 10–15 (SHA-256 `985e6d7bd7436b3e927b391c0f8d80fb57ec27136fd2882261f5f79eee435e0d`) and has zero matching game IDs for these 66 Nov. 17–22 quotes. The active scoring-history database (SHA-256 `81e559819e43f5f58eda94fd5643e5321375616ccfdb1fca1b4dbc672b4663be`) contains zero NCAAFB rows in `official_game_results`. Only the two official results in the paired check are verified for the cohort, so no full-population Brier/log-loss can be calculated and no outcome was imputed.

```mermaid
xychart-beta
    title "Challenger 1 equation values outside support (not validated forecasts)"
    x-axis ["<0.40", "0.40–0.45", "0.45–0.50", "0.50–0.55", ">=0.55"]
    y-axis "Candidate values" 0 --> 35
    bar [16, 31, 12, 6, 1]
```

The archived `score_both.py` computes spread probabilities only inside the eligibility condition (`selected higher-slope side is an underdog` and `abs(Z) >= 1.243`). It then calculates price EV and applies the tier rule. The feature gate therefore controls whether an estimate exists at all; only the later price check acts as a distinct wagering-eligibility layer. Moneyline and totals similarly emit probabilities only for their narrow strategy conditions. The current pipeline does not yet represent the probability for every supported game/side independently of whether any strategy would bet it.

The Champion V2 authority is expressly selective: regular-season FBS-v-FBS, Weeks 8+, higher-slope underdog, `|Z| >= 1.243`, with moderate and strong groups. Its listed calibration uses 45 decisive contracts (25 wins, 20 losses): moderate 31 (14–17), probability 0.498788; strong 14 (11–3), probability 0.584404. These rates are not all-game spread probabilities. The current scoring program also emits the frozen continuous Challenger only on the gated slope-signal population. Its quadrature equation can return a number for other Z values, but the original Challenger training coverage is not fully described in the checked-in authority record. Numerical extrapolation is not evidence that the estimate is calibrated or supported there.

## Research findings for the added priorities

| Priority | Finding from this audit | Status |
|---:|---|---|
| 1. Separate probability estimation from betting eligibility | Probability fields are missing outside signal gates. Define the model estimate stage and the eligibility stage as separate outputs; keep unsupported probabilities explicitly `UNSCORED/UNSUPPORTED`. | Partial |
| 2. Challenger 1 across the full spread population | In the 67-game replay, 1 game meets the frozen higher-slope-underdog/|Z| gate; only that game is a supported estimate. Applying the same equation to 62 out-of-gate games (61 decisive, one push) yields exploratory Brier 0.2804/log loss 0.7550 on decisive outcomes versus a 0.50 baseline's 0.2500/0.6931. Quotes lack source timestamps and the equation is not supported on those segments. | Partial |
| 3. Challenger 2 across the full spread population | No distinct Challenger 2 release ID appears in the checked-in authority/scorer or Nov. 26–30 workbook. Champion V2 is the partial-pooling Champion and must not be relabeled; no Challenger 2 extension was run. | Partial |
| 4. Shadow V3 as a comprehensive spread model | Separate Nov. 26–30 workbook replay has two-sided probabilities for 63/67 games; the recovery branch contains model source and a freeze manifest, but the manifest's frozen inputs/output are missing from Git and the pasted quote timestamps are unknown. Independent replay and prospective validation remain open. | Partial |
| 5. Comprehensive moneyline probabilities | Week 12 archive has 7/66 under the shared underdog strategy; the Week 13 replay has one saved W8+ ML probability (Akron +255). No distinct ML challenger or full-population model is present. | Partial |
| 6. Comprehensive totals probabilities | The Week 12 replay has 2/66 fixed research estimates (`54/99`) under a PFPA Under gate. The Week 13 replay has one conditional Under row that cites `54/99` as a decisive-only value; it has no unconditional push calibration. No comprehensive totals model is present. | Partial |
| 7. Retain selective strategies as eligibility rules | Preserve these rules as named research/eligibility policies, separate from the probability model outputs. Do not erase historic selected or Pass records. | Partial |
| 8. Identical out-of-sample comparison | Champion V2, Continuous V1 and Shadow V3 overlap on only Arkansas +14.5 in the Week 13 replay; all three forecasts lost. This is a matched one-game description, not a useful out-of-sample comparison. | Pending |

## Proposed scoring contract

```mermaid
flowchart LR
  A["Frozen features + exact quote"] --> B["Probability estimate"]
  B --> C["Eligibility policy"]
  C --> D["EV, tier, action"]
  B --> E["Unsupported reason"]
  E --> D
```

For each game and market side, the probability stage should record model/release ID, input cutoff, exact quote line, `P(win)`, `P(push)`, `P(loss)` where support exists, probability provenance, and an explicit supported/unscored reason. The eligibility stage should independently record the strategy rule, price gate, EV result, tier/action, and authorization. For integer spreads/totals, push probability must be modeled or left explicitly unavailable; do not turn conditional decisive probability into unconditional probability by assumption.

Do not widen the old selective models by merely removing their gates. The Challenger 1 formula was applied to all 66 Week 12 feature rows only as a numeric extrapolation probe; its 64 added values remain unsupported. The Shadow V3 source adapter and a freeze manifest are present on `ncaafb-r6-recovery`, but the manifest's frozen input and prediction CSVs are absent from Git. A separate Drive replay supplies broad Shadow probabilities but has unknown quote timestamps. Recover the missing artifacts, define full-population estimands and train/validation boundaries, and score every model on the same game-and-price cohort with paired uncertainty. The coverage and metrics in this audit are descriptive only.

## Challenger 1 full-population extension diagnostic — Nov. 26–30, 2026

The archived scorer identifies the Continuous V1 challenger as `FROZEN-CONTINUOUS-v1-20261023`. It computes `Σ wᵢ × logistic(aᵢ + bᵢ × (|Z| − 1.243))`, interpreted as the higher-slope side's cover probability conditional on a decisive settlement. The scorer emits it only when the higher-slope side is an underdog and `|Z| >= 1.243`; it does not estimate push probability. The ordinal mapping from the Plan's “Challenger 1” label to this explicit release ID is still not recorded in `authority.json`, so this mapping is provisional. See [the scorer](https://github.com/jbergmann56/sports-betting/blob/main/legacy_models/ncaafb/score_both.py) and [model authority](https://github.com/jbergmann56/sports-betting/blob/main/legacy_models/ncaafb/authority.json).

From the same Nov. 26–30 replay and its Nov. 25 reconstructed `Z` features, 63 of 67 games have a complete feature/quote/result join. Only one game satisfies the archived scoring gate: LSU–Arkansas, with Arkansas +14.5 and `|Z| = 1.768`. The other 25 games have a higher-slope underdog below the threshold; 37 have the higher-slope side favored or at pick'em; four lack the feature. The workbook's saved Continuous V1 probabilities likewise appear only on LSU–Arkansas.

| Population | Games | Use in this diagnostic |
|---|---:|---|
| Frozen gate satisfied | 1 | Supported equation output; one loss, too small to assess |
| Higher-slope underdog, `|Z| < 1.243` | 25 | Outside support due to feature threshold |
| Higher-slope favorite/pick'em | 37 | Outside the model's trained/operational segment |
| Missing reconstructed slope feature | 4 | No probability can be computed |

```mermaid
xychart-beta
    title "Continuous V1 coverage versus out-of-gate replay population"
    x-axis ["Gate met", "Dog below cutoff", "Favorite/pick'em", "Feature missing"]
    y-axis "Games" 0 --> 67
    bar [1, 25, 37, 4]
```

For a diagnostic only, I applied the frozen quadrature equation to all 63 feature-complete games, preserving the higher-slope side and the recorded spread. It produces candidate conditional cover probabilities from 0.3729 to 0.5937. Outside the gate, 62 games receive candidate values; 61 were decisive and one pushed. On the 61 decisive out-of-gate games, Brier is 0.2804 and log loss is 0.7550; a constant 0.50 conditional probability on those same outcomes scores 0.2500 and 0.6931. The one gate-supported game lost at `p=0.5937` (Brier 0.3525/log loss 0.9008). These outcome-conditioned calculations show that removing the current gate is not justified by this replay. They are not validation results: 62 estimates are outside the supported segment, the quotes have unknown capture times, and reconstructed features have not been independently source-audited. All model probabilities remain conditional on decisive settlement.

## Additional Shadow V3 replay — Nov. 26–30, 2026

A second, separate source was located: the Drive workbook [ALL_SPORTS_BETSHEET_20261126_USER_BOARD_FEATURE_REPLAY.xlsx](https://docs.google.com/spreadsheets/d/16jTU6QcoKPTCSxVqFasIypoVTxWcBuOt/edit), created Nov. 26, 2026. It contains a 67-game NCAAFB Week 13 replay with reconstructed Nov. 25 slope features and a Shadow V3 output. The pasted Bovada quote rows explicitly lack native source timestamps. This is not a certified prospective forecast archive.

The score rows were deduplicated to one row per game, side, and line. NCAA.com final scores were joined to the 67-game board; 63 games had supported Shadow probabilities and four were unscored for missing slope features. The model gave both sides P(win)/P(push)/P(loss) for the 63 scored games. The available Champion V2 and Continuous V1 estimates were confined to one game (LSU–Arkansas) in this replay.

| Spread model in replay | Games with probabilities | Two-sided coverage | Observation |
|---|---:|---:|---|
| Champion V2 | 1 / 67 | 1 / 67 | Probability saved only for LSU–Arkansas |
| Continuous V1 | 1 / 67 | 1 / 67 | Probability saved only for LSU–Arkansas |
| Shadow V3 | 63 / 67 | 63 / 67 | Four games unscored for missing features |

```mermaid
xychart-beta
    title "Week 13 probability coverage in the 67-game replay"
    x-axis ["Champion V2", "Continuous V1", "Shadow V3"]
    y-axis "Games with probabilities" 0 --> 67
    bar [1, 1, 63]
    line [67, 67, 67]
```

The 63 supported Shadow forecasts were joined to official final scores at the quoted spread and scored as three settlement outcomes. Across 126 side forecasts (two sides for each of 63 games), there were 62 covers, 2 pushes, and 62 losses. The descriptive three-category Brier score is 0.5158, log loss is 0.7452, and top-probability-category accuracy is 55.6%. The effective independent game sample is 63, not 126: paired sides are complementary outcomes. These are exploratory replay metrics, with no uncertainty interval, quote-time certification, contemporaneous feature-source audit, or same-population model baseline; they do not establish calibration, profitability, or promotion readiness.

The model design is consistent with the requested separation: Shadow V3 emits P(win/push/loss) for both sides even when the research action is Pass. Its scorer marks the output research-only and production unauthorized. The replay workbook classifies five unique Shadow contracts as positive research candidates; none are production-authorized. Keep that eligibility/action record separate from probability coverage.

A related recovery branch, `ncaafb-r6-recovery`, contains `ncaafb_shadow.py`, `score_shadow.py`, and a Nov. 19 freeze manifest for model `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119` (beta 0.3930207; training rows 762; frozen rows 61). The manifest lists frozen source and output CSVs, but those files are not committed on the branch or present in the current workspace, so the freeze cannot yet be independently rebuilt. The Drive workbook is therefore useful coverage/probability evidence but not an artifact-complete reproduction. No Shadow model or operational authority was changed.

Source records: [NCAA Week 13 scoreboard](https://www.ncaa.com/scoreboard/football/fbs/2026/13); replay workbook Drive ID `16jTU6QcoKPTCSxVqFasIypoVTxWcBuOt`; recovery branch `ncaafb-r6-recovery`.

## Moneyline, totals and identical-population comparison

The same 67-game replay confirms that broad coverage is specific to Shadow V3's spread output. The shared W8+ ML strategy emits one probability, for Akron ML +255 (`p=0.2917`); the [official final](https://www.ncaa.com/scoreboard/football/fbs/2026/13) was Buffalo 17, Akron 9. The OU research rule emits no unconditional `P(win/push/loss)` fields. One record for Temple–Memphis Under 66 says its old `54/99` probability is decisive-only and push calibration is unverified; the final total was exactly 66, a push. The ML quote timestamp is unknown, and the totals row is research-only. Neither is broad model validation.

The one shared spread side among all three model outputs is Arkansas +14.5 at -115 in LSU–Arkansas. All models put cover probability above 0.55, and Arkansas lost by 15 (the spread result was a loss).

| Model | P(cover) | P(push) | P(no cover) | Brier | Log loss |
|---|---:|---:|---:|---:|---:|
| Champion V2 | 0.5844 | 0 | 0.4156 | 0.3415 | 0.8780 |
| Continuous V1 | 0.5937 | 0 | 0.4063 | 0.3525 | 0.9008 |
| Shadow V3 | 0.5534 | 0 | 0.4466 | 0.3063 | 0.8061 |

```mermaid
xychart-beta
    title "Same-game cover probabilities versus the lost spread result"
    x-axis ["Champion V2", "Continuous V1", "Shadow V3"]
    y-axis "P(cover)" 0 --> 1
    bar [0.5844, 0.5937, 0.5534]
    line [0, 0, 0]
```

This overlap is one observation and the three probabilities are not independent evidence. It cannot establish a model ranking or satisfy priority 8. The workbook contains no same-population spread forecasts for 62 other games from Champion/Continuous, no distinct Challenger 2 artifact, one ML output, and no unconditional totals output. Prioritize recovering a separate Challenger 2 identity and developing broad ML/totals probabilities before claiming an ensemble.

## Operational boundary

No model, model probability, tier, bet eligibility, release authority, betsheet, or sizing rule was modified. No regression tests were run because this was a read-only data/source audit and documentation update. The current result is a research assessment only; any scoring implementation or promotion requires a separately scoped, versioned change and explicit authorization.
