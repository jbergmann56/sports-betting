# Do elapsed weeks improve the historical NHL base models?

December 29, 2026, from 7:38 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) head 4343a265c9ad7c0d6f450b540032a1fbe7506324. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Protocol fixed before comparison](2026-12-29-nhl-elapsed-phase-protocol.md) · [Earlier training audit](2026-12-29-nhl-week-inputs.md) · [Pregame watch](2026-12-29-nhl-prospective-watch.md).

**Keep the original week definitions.** Changing only the timing of the switch from prior-season to current-season inputs in 370 earlier games moved 2024–25 forecasts by 0.20 to 0.26 percentage points on average. Log loss improved slightly for home wins and Over 6.5 and worsened for home −1.5. All three weekly intervals included zero. These small differences do not support a model change.

## Scope and replay

NHL-RESEARCH-ELAPSED-PHASE-20261229-V1 is a diagnostic copy of the October 6 base models. Consulted the three [original training conversations](2026-12-29-nhl-original-training-sources.md) and original archives in the linked audit. First reproduced five annual fits on 1,200 warmup games and 6,551 subsequent games. All 39 archived features and forecast fields per row agreed within 5 × 10⁻¹⁰. The original fitted probabilities also reproduced the [previous baseline metrics](2026-12-29-nhl-structural-anchor-results.md) within 1e-8.

Rebuilt with the identical frozen functions and changed weeks only on the pinned regular-season rows. Exactly 339, 10 and 21 rows changed in season ends 2021, 2022 and 2023. Confirmed Seattle's missing prior remained flagged. The alternative uses the archive's zero prior-strength and 3-goal defaults for that team. Checked every feature on all 2,798 later targets for equality. Differences can enter only through earlier training and earlier forecast calibration. The later target seasons use 4,953 and 6,353 training games, with 3,753 and 5,153 previous out-of-season predictions respectively. Both use strictly earlier seasons. No price or segment filters.

## Findings

One row per physical game within market. All movements are absolute probability differences in percentage points. Loss changes are elapsed minus original. Negative favors the diagnostic. The original outcomes have been examined before. Keep the historical validation and test separate. The native holdout remains sealed.

| Season | Market | Mean / max move | Original loss | Elapsed loss | Brier change | Bias in points, original → elapsed |
|---|---|---:|---:|---:|---:|---:|
| 2023–24 validation | ML | 0.344 / 0.683 | .666299 | .666233 | −.000042 | −1.25 → −0.91 |
| | PL | 0.343 / 0.903 | .620200 | .620782 | +.000282 | +2.66 → +2.99 |
| | OU | 0.341 / 0.880 | .689783 | .689404 | −.000188 | +3.17 → +3.16 |
| 2024–25 historical test | ML | 0.210 / 0.509 | .669381 | .669228 | −.000074 | −3.30 → −3.10 |
| | PL | 0.199 / 0.573 | .643590 | .643816 | +.000110 | +0.52 → +0.71 |
| | OU | 0.257 / 0.963 | .688062 | .687958 | −.000051 | +3.50 → +3.61 |

2023–24 has 1,400 games on 232 dates in 38 Monday-start calendar weeks. 2024–25 has 1,398 games on 224 dates in 37 weeks. Only the latter supplies the three primary tests. Bias is average probability less the observed frequency. The slightly lower totals loss in the test season coexists with greater average overprediction.

| 2024–25 | Loss change | Weekly 95% interval | Omit one week range | Holm p |
|---|---:|---:|---:|---:|
| ML | −.000153 | −.000405 to +.000100 | −.000205 to −.000114 | .458 |
| PL | +.000225 | −.000025 to +.000476 | +.000166 to +.000264 | .228 |
| OU | −.000104 | −.000490 to +.000283 | −.000225 to −.000062 | .590 |

Paired natural log loss, equal game weight, full calendar-week clusters, G/(G−1) correction and Student t with 36 degrees of freedom. Checked log ratios, cluster sums and omit-one-week ranges by a second calculation. Holm controls the three primary tests at 5% within this diagnostic. It does not account for the entire historical research program. No inference about monetary return, market edge or forecast issuance.

## Reproduction and decision

In the [research directory](../reproduction/nhl-2026-12-04/elapsed_phase.py), run

```powershell
python elapsed_phase.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip"
python -m unittest test_elapsed_phase -q
```

Two executions produced identical tables. [Four focused tests](../reproduction/nhl-2026-12-04/test_elapsed_phase.py) passed. SHA-256 for protocol 8734482070540d6d4acc72e9f21c97e50d6da4d635fb665946b0bfcaa9f97621, [original package](../results/2026-12-22-nhl-segment-archive-identity.json) cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96, [metrics](../reproduction/nhl-2026-12-04/elapsed_phase_metrics.csv) 18d28bf8222fccfd8ec8a77fe4026e73f3b4eb4942e9e5b4d5f468b919b109a4 and [contrasts](../reproduction/nhl-2026-12-04/elapsed_phase_tests.csv) 9b9fab4d40ce006661fd131165b0611718a4a4f47b1ee45aa67cc300f5f90629.

No authority, authorization, sizing, tier or application change. Keep v0.1 and dependent discovery blocked until the complete dated definitions, boundary and missing-input conventions, dispatch and provenance-complete market and forecast receipts are verified. Next review the remaining 666 Over and 16 Under gaps for independent side labels and timed evidence.

## Separate gap check after the historical comparison

[Reconciliation test](../reproduction/nhl-2026-12-04/test_week_price_gaps.py) passed with python -m unittest test_week_price_gaps -q. Each of the 339 affected 2020–21 IDs links once to the [original gaps](../reproduction/nhl-2026-12-04/pre2023_original_field_disposition.csv), [publisher rows](../reproduction/nhl-2026-12-04/publisher_orientation_games.csv) and [mirror comparison](../reproduction/nhl-2026-12-04/sbro_publisher_gap.csv). All have matching finals, lines and home-row prices equal to the recorded Under. Every original Over is blank. Of the visitor entries, 338 remain secondary-only. Vancouver at Ottawa on April 26, 2021 has raw text a100 in row 1470. Do not parse it as even money. No selected ID occurs in the [120 timed side observations](../reproduction/nhl-2026-12-04/wayback_pre2023_multisport_side_observations.csv). Matching one price does not prove the opposite side, book or timestamp. No changes to any of the 1,086 original gaps. All table digests are pinned in the test.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 358 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 7:43 a.m. Central.
