# NFL-B02 calibration-input boundary — December 4, 2026

## Decision

Keep NFL-B02 Partial. Earlier calibration research remains historical evidence
only; the underlying immutable export and independently authenticated source
rows were not available in this repository run.

Add a research-only calibration-input boundary. It validates release identity,
unconditional probability coherence, source hashes, feature and training
cutoffs, outcome chronology, market/segment labels, and duplicate observations.
It computes no calibration metric and changes no probability.

## Leakage controls

Training data must end no later than the feature cutoff, feature information
must be available before the forecast, and the observed outcome must occur
after the forecast. Pregame evidence after the audit cutoff is rejected.
Evaluation outcomes are retained as observations and are never used to select
or rewrite forecasts.

## Evidence boundary

The prior segment/calibration archive reports retrospective controls and
limitations, but its external source package is not available for independent
replay here. No new calibration result, refit, threshold change, release, or
Plan A integration is claimed.
