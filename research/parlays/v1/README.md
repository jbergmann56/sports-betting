# Original Parlay Research V1 assets

These are original historical research files retrieved from the Gambling project's saved Library artifacts. They are intentionally preserved without changing their model predictions or prices.

- `parlay_core/PARLAY_RESEARCH_AUTHORITY_V1_20261110.md`: frozen research authority protocol.
- `parlay_core/PARLAY_FORWARD_OBSERVATIONS_V1_20261110.jsonl`: original 41 research observations; all `real_stake = null`.
- `parlay_core/freeze_parlay_forward_research_v1.py`: original freeze implementation. Its full original execution environment includes auxiliary archived inputs which may not be present in the Git copy.
- `parlay_core/bonus_parlay_dual_objective_v1.py`: original expected log-growth/bonus-constraint optimizer, unverified research only.
- `validation_and_score_sheets/NOV10_BONUS_PARLAY_QUOTE_AUDIT.json`: frozen historical research optimizer policy allocations and price audit.

The canonical byte-level archive remains in the Gambling Library (version 87 at the time of the 2026-11-29 research), and not all original source captures or production model artifacts are committed to this public repository. Some original V1 code expects additional archived paths: no claim that standalone V1 replay is complete without those dependencies. V2 replay is designed for the full archive, and V3 is self-contained using a derived frozen fixture.

**Authority labels:** V1 *protocol and frozen observation* are authoritative research evidence; V1 parlay EV, combined ticket prices and sizing remain theoretical challenger results. No production promotion.
