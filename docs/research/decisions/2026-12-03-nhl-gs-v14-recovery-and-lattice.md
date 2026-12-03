# NHL Plan A — V14 authority recovery and coherent integer-goal-lattice checkpoint

**Research date:** 2026-12-03. **Status:** reproducible research only; **no change** to production champions, tiers, adjusted Kelly, betsheet, or actual cash P&L.

## Inputs and authority trace

- Saved `NHL_UNIFIED_AUTHORITY_V14_PACKAGE.zip` SHA-256 `535487cda369273e0367500c50be8434372782e62b3c01318009b1e2a7d85147`.
- `NHL_MODEL_AUTHORITY_V14.json` SHA-256 `4db1e217587d762df9f4c11bf7d26e10f225f0555e3f703c9d3e4a8923eacb24`.
- `NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv` SHA-256 `bbb0a6944bae7c4993079d842c3d28732ff9e9e5ccec6ccfc68c1d67f99eae4e`.
- `NHL_GRAND_SALAMI_BUCKET_STATS_V1.csv` SHA-256 `59d7321a37297ea1f4fea27c9acc8fe2979bdd4ad9e84f6d803fab202b126f6a`.
- Source inputs are user-research Library artifacts; they are deliberately not committed to Git.
- The V14 JSON specifies weighted residuals `R=actual slate goals - sum of individual game totals`, five slate buckets and `alpha=N_bucket/(N_bucket+50)`, with separate actual Grand Salami line and side prices needed for any value decision.

## Verified original-archive statistics

The recovered daily file contains **1,077** records: **850 regular-season** and 227 postseason. Recomputing the regular-season bucket count, sum of confidence weights, weighted residual mean, weighted population standard deviation and empirical Over/Under/Push proportions exactly reproduces **all five** rows of the archived V14 bucket-statistics CSV. The maximum absolute error across these fields is **0** with the same floating-point evaluation order.

This recovers the V14 *historical distribution inputs* but does **not** constitute bit-for-bit parity with the original executable V14 scorer. In particular, the frozen October 10, 2026 reference output was not reproduced exactly.

## Settlement-consistency finding: half-point pushes

The V14 authority's October 10 example has **Grand Salami line 87.5** and saved `P(push)=0.02144859181831569`. The scored total number of NHL goals is an integer; an 87.5 total therefore has **exactly zero push probability**. This saved result is inconsistent with an integer outcome lattice. The example must remain an immutable archival artifact; any correction belongs to a new challenger version rather than a silent production edit.

A plausible cause is pooling residuals from summed game-total benchmarks with mixed integer/half-integer parity, then treating `R=G-S` as a literal push mass without remapping to legal integer goal totals. This is a hypothesis about the defect, not a proven reconstruction of the missing implementation.

## New research experiment: coherent integer-goal lattice

Run:

```bash
python docs/research/reproduction/nhl-gs-2026-12-03/compare_integer_lattice.py --input /path/to/NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv --bucket-stats /path/to/NHL_GRAND_SALAMI_BUCKET_STATS_V1.csv
python -m unittest discover -s tests -p 'test_nhl_gs_lattice_research.py' -v
```

Models: (1) 50/50 reference; (2) Poisson with mean equal to summed individual market lines; (3) discretized normal with pooled prior-season residual mean/variance; (4) previous-season-only discretized normal; (5) slate-bucket discretized normal hierarchically mixed with pooled probabilities using `N/(N+50)`. Each discrete-normal model assigns mass only to **integer total goals** and thereby enforces zero pushes at half lines. Train only on earlier seasons, score the held-out year's regular-season slates. These are **market-sum proxy predictions**; without actual GS line/price captures no EV, wager ROI, or bankroll sizing is established.

### Conditional non-push Brier (lower is better)

| Model | 2022 (182) | 2023 (168) | 2024 (173) | 2025 (169) |
|---|---:|---:|---:|---:|
| 50/50 | 0.250000 | 0.250000 | 0.250000 | 0.250000 |
| Sumline Poisson | 0.254010 | 0.250812 | 0.250165 | **0.249128** |
| Pooled lattice | 0.232848 | 0.257232 | 0.258282 | 0.264422 |
| Previous-year lattice | 0.232848 | 0.265712 | **0.250110** | 0.250908 |
| Slate-bucket lattice | **0.232037** | 0.256726 | 0.257835 | 0.263759 |

Annual *multiclass* outcomes (Under/Push/Over) were also scored, with the precise push probability included on integer lines; these metrics and predictions are emitted by the script. The 50/50 row is a non-push reference, not a calibrated three-class push model. The results show substantial season drift: empirical/lattice residual forecasts worked best in 2022 and failed to generalize reliably thereafter. No lattice candidate consistently beat the market-sum Poisson benchmark in 2023–25.

### Scope, chronology, and future work

- This is a new retrospective exploratory comparison, **not** a pristine untouched 2024–25 test; those years were previously inspected in the research.
- The per-day market-sum proxy is not a captured Grand Salami line. Explicitly keep price provenance separate and do not calculate imaginary Bovada GS P&L.
- The daily file does not contain game-by-game home/away score distributions, simultaneous bookmaker GS prices, or across-game dependence parameters. Aggregate ML, aggregate spread and same-time GS value still require additional source data.
- Frozen v0.1 segment registry (required for unchanged segment replay) is still unlocated. Do not synthesize it from remembered rules or mark the replay complete.
- **Decision:** Retain current GS authority; correct half-line push logic only in a separately versioned, tested challenger. Do not change production or delay the daily NHL betsheet.
