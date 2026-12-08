# Week13 Nov24–Nov25 feature-value and normalization lineage — 2026-12-06

## Objective and hypothesis
Continue PR #26 from `26ba46b82a7768f311bd8c994321698bfa33fe11`, after reading VERIFICATION_LEDGER_EVALUATOR.md, current PLAN_B.md and PROBABILITY_OUTPUT_CONTRACT.md. The next task is all65-game Nov24-to-Nov25 value/normalization lineage, not a repeat of the50-game saved probability replay or finals verification.

Hypothesis: the Nov25 raw slope/description values may be numerically consistent with the retained Nov24 recovery output, while differences in Z arise from reference-population selection. **Result:** all65 raw slopes agree within2.90e-14 and reconstructed PFPA agrees within printed-mean rounding. Nov25's stored sample-SD divisor matches307 historical+65 current rows, whereas the original Nov24 writer explicitly uses307+69. The resulting Z magnitude differs by approximately0.409%. This is feature-value lineage evidence, not a certified source execution, new fit or approved replacement normalization.

## Exact sources, population and inclusion/exclusion
Read four saved original artifacts, checksum-gated before parsing:
| Artifact | SHA-256 |
|---|---|
|NCAAFB_WEEK13_REPRODUCIBLE_RESEARCH_RUN_20261124.zip |505a5a3555be3ae8909addd823136ed7f29b2bab515f0bfc53325b928fed462a |
|NCAAFB_20261125_WEEK13_REBUILT_SLOPE_Z_PARITY.csv |8a414740a10765fc44a6862bf9d7d2eb864d575b434ca7684569e993e74fefba |
|NCAAFB_20261125_WEEK13_RECONSTRUCTED_DESCRIPTIVE_FEATURES.csv |fcb880c7e2ccf6f7a11e07b26a4163566b4b5a6db1b9f1b692c915525ee7ec01 |
|GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip |d48390447e7450de5b90a76e8071ac668145dcdc6bd5acefbc771ae0bb5144bf |

The first ZIP's persistent source ID is libfile_530cc34c79508191a6e0f7fa4d86e048; other original source IDs and recovery context are in the [Week13 source audit](WEEK13_SOURCE_AUDIT_20261204.md). Inputs remain available as retained project artifacts; no new source discovery or Git-only absence claim is needed.

From that ZIP, read only these relevant members:
- NCAAFB_WEEK13_RECOVERED_FEATURES_65.csv, SHA75e9cc0db7161dc4ee3863e8fba1aea2ed0ae38ad71a5312a8efe70ec12088ea.
- NCAAFB_WEEK13_RECOVERED_FEATURES_FULL69_20261124.csv, SHA88b971afd5f7765164df0413c6730a3a10277ae6266b9bfe8791407846533087.
- NCAAFB_WEEK13_RESEARCH_RUN_MANIFEST_20261124.json, SHA4e899d968cfc9b633e4d8f969007e1a15e818fc8f463fd557fca8944287ab6e3.
- ncaafb_week13_scored_refresh_20261124.py, SHAfefb3a328d80267d31f5e949eb3e02db95965d14cec1ae9f5568230f425f0d3b, read as text only.

From the rolling archive, read NCAAFB_20261117_134423Z_WEEK12_RESEARCH/research_features/features_weeks8_12.csv, SHA5b8e148037bed2953dd8837cd91b2cf91f8926fd93610e1bfcb090bd5943db04. Use only its307 stored SlopeDiff values as historical normalization reference; do not adopt its outcome fields.

All five member hashes are checked, and the Nov24 internal manifest's three relevant dependency declarations are reconciled. No source script, fitting function, model scorer, execution entry point or external finals text runs.

Include every65 archived ID shared by the Nov24 raw feature output, Nov25 rebuilt slope table and Nov25 descriptive table. All ID sets match exactly; all65 canonical away/home pairs match. Also retain the original69-game rounded feature table to inspect the declared normalization population. Four flex games are outside the65-ID population, not excluded by outcome/EV: Boise State–Colorado State; San Diego State–Washington State; Texas State–Utah State; Oregon State–Fresno State.

## Model family, version and timing
No release or feature authority changes. Shadow stays NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119; frozen ChampionV2, provisional Continuous Challenger1 and shared ML/totals identities stay unchanged. No distinct Challenger2 is invented.

The Nov24 manifest's asof is date-only. It is not a UTC execution timestamp or source-observation receipt. The Nov25 files still lack the original writer/build execution receipt and independent feature cutoff. Exact quote capture, feature execution and feature observation times remain unknown; the source's completed-Week12 construction claim is preserved as a claim, not upgraded to verified chronology. Historical762 training/142 holdout timing/generation is still unresolved.

The existing probability contract keeps support separate from betting eligibility. Numerical feature consistency does not populate unsupported model sides, authorize a wager or validate stale prices.

## Method and comparison baseline
[The standard-library audit](../../../scripts/research/ncaafb_week13_feature_lineage.py) performs read-only arithmetic and source text inspection:
1. join Nov24 raw65 and Nov25 tables by exact archived ID, requiring canonical away/home agreement;
2. compare raw SlopeDiff values before any normalization;
3. reconstruct PFPA from Nov25's four printed means: (away PF+away PA+home PF+home PA)/2, comparing to Nov24 PFPA with a1e-4 rounding allowance;
4. join original full69 rows to raw65 by stored ID where available and the original writer's deterministic canonical team-pair rule; preserve original blank IDs;
5. inspect the original writer's normalization expression without executing it;
6. calculate sample SD (ddof1) for the stored307 historical slopes plus either65 raw current slopes or69 rounded roster slopes; compare with stored Nov25 SD and Z.

The two explicit source-writer aliases are Middle Tennessee→Middle Tennessee State and Pittsburgh→Pitt, following Unicode/ASCII/punctuation canonicalization. No fuzzy matching or provider-ID guessing is used. The full69 table has11 blank archived IDs:7 can be linked to already-existing raw65 IDs through canonical pairs, while4 remain outside. Those7 are **derived joins**, not writes into the original source and not new primary provider-ID verification.

Original writer line19 reads:
```python
sigma=statistics.stdev([float(x['SlopeDiff']) for x in f if x['SlopeDiff']!='']+slopes)
```
The preceding loop builds slopes over the full69 roster. This documents its declared arithmetic population. The Nov25 divisor's372-row equality is a numerical reconstruction, not recovery of the missing Nov25 writer/execution path.

The baseline is stored feature values and source normalization metadata, not predictive accuracy. The audit neither recomputes ratings from finals nor creates a trained model.

## Quantitative results

| Lineage check | Result |
|---|---:|
|Matched raw-feature IDs / canonical away-home pairs |65/65 |
|Nov25 descriptive IDs matched |65/65 |
|Maximum absolute raw SlopeDiff difference |2.8976820943e-14 |
|Maximum PFPA difference using printed Nov25 averages |0.0000454545 |
|Full69 rows matched to raw65 / remaining flex games |65 /4 |
|Original full69 blank IDs retained / derived links among them |11 /7 |
|New feature-execution/cutoff receipts |0 |
|New independently timed prospective games |0 |

The PFPA difference is consistent with four-decimal printed means; it is not claimed to be an exact raw copy. Raw slope agreement is floating-point numerical agreement, not byte equality or proof that the actual Nov25 process copied Nov24 output.

Nov25's inspected inputs lack the two per-team Week12 SRS rating columns present in the Nov24 raw65 output. New rating fields therefore remain null with NOV25_INPUT_HAS_NO_RATING_COLUMNS; no reconstructed rating lineage is invented.

### Normalization population difference
| Reference population | Rows | Sample SD (ddof1) | Evidence |
|---|---:|---:|---|
|Historical stored slopes only |307 |2.595266652020 |Diagnostic reference |
|Week13 raw slopes only |65 |1.371766037644 |Diagnostic reference |
|Historical307 + raw Week13 65 |372 |2.4260393184964255 |Matches stored Nov25 divisor2.4260393184964273 within1.78e-15 |
|Historical307 + full Week13 69 |376 |approximately2.416120204626 |Reconstructed from original full69 slopes rounded to8 decimals; matches writer's declared population |

Both source paths include historical and current-week **feature slopes**, not just current cross-sectional SD. These calculations do not establish historical feature observation times or prove that their source population was authorized for the frozen release.

| Z comparison | Result |
|---|---:|
|Maximum Nov25 Z minus slope/stored-Nov25-SD residual |0.0 |
|Maximum old rounded Z minus rounded-slope/reconstructed376-row-SD residual |6.03e-9 |
|Implied uniform Z-magnitude change, Nov25 versus376-row reference |approximately−0.40886% |
|Maximum absolute Z difference over65 common raw slopes |0.0072574335 |

The old divisor is an approximation because its four additional roster slopes and exported Z are rounded. Residuals remain within the audit's1e-8 old-rounding tolerance. The Nov25 values are consistent with372-row normalization; old69 values are consistent with376-row normalization. This explains the Z difference without fitting a replacement.

No gate, tier, probability, EV or sizing output is recalculated. Shadow's saved V3 mathematics uses raw slope, so this Z comparison is not a claim of a changed Shadow prediction. The prior exact100-side probability replay remains separate and unchanged.

[Per-game evidence and source hashes](evidence/20261206_week13_feature_lineage/results.json) retain all65 comparisons, original blank-ID states, approximate old-population Z candidates, normalization diagnostics and the four omitted roster slopes. They contain no source outcomes, actual cash records or wager data.

## Uncertainty, calibration and limitations
This is deterministic descriptive feature lineage, not validated OOS/prospective performance. Equal slopes, rounded PFPA consistency and algebraically matching divisors do not authenticate source capture/build times or establish that either reference population is the frozen release's required normalization contract.

The original Nov24 script is inspected, not executed. Its source provenance includes previously recovered external finals, but this audit does not verify/adopt those finals or infer cash P&L. The actual Nov25 normalization writer is not recovered by this comparison. Hypothetical old-population Z values are diagnostic candidates only.

No Brier/log loss, calibration slope/intercept, ROI, cash P&L, parameter uncertainty interval or promotion decision is estimated. The65-feature population and69-roster population have explicit coverage differences; neither is another independent sample. Existing Week12 scores and intervals remain unchanged.

## Decision impact and next task
Complete this65-game source-value/normalization comparison while retaining B2/B5/B8 Partial, B6 sizing Pending and B7 promotion Pending. The numerical lineage is stronger; execution chronology and normalization authority remain unverified. Do not silently choose either divisor, modify source features or promote a replacement release. Original probability/eligibility separation remains intact.

Next safe task: inspect the retained frozen Champion/Continuous release and scorer artifacts for the declared Z normalization contract—fixed versus rolling reference, required population and any source cutoff. Compare that declaration with these two observed feature paths. This is authority/source-contract research only; do not refit, recompute gates or change a model. Exact feature-execution/native quote receipts and older training chronology remain separate blockers.

No source file, original model, tier, eligibility, sizing or operational betsheet is modified. No wager, realized cash P&L or modeldata import/receipt is claimed.

## Reproduction and verification
With the four original files in SRC:
```sh
python3 scripts/research/ncaafb_week13_feature_lineage.py --source-dir SRC --out new_feature_lineage.json
python3 -m unittest discover -s tests -p 'test_ncaafb_*.py'
```
The CLI uses exclusive create. Twelve new tests (111 combined local research tests) pass, covering exact IDs/raw values, sample-SD degrees of freedom/population effects, legacy blank-ID preservation, outside-roster states, PFPA rounding, unsupported ratings/cutoffs, missing/duplicate/reversed/conflicting identities, nonfinite/zero scales and hash rejection before ZIP parsing. Two complete audits are byte-identical; four independently altered original inputs reject before parsing, and original source hashes remain unchanged. Internal member/hash declarations and actual65/69/307 populations reconcile. GitHub documentation/regression/frozen-history checks are inspected after synchronization.
