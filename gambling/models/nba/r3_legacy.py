"""Recovered R3 challenger adapter (no model changes).

R3 (``NBA_AUTHORITATIVE_R3_20261029``, registry ``NBA_R3_20261029``) is a CHALLENGER: scored when its
pinned release verifies, never wager-authorized. Its rows use R4's identical native mapping; R3 totals
must stay SHADOW (the frozen scorer demotes them itself; this adapter rejects anything else).
"""
from __future__ import annotations

from dataclasses import replace
from typing import Iterable

from gambling.models.base import BLOCKED, ScoreRow
from gambling.models.nba import fullmarket as fm
from gambling.models.nba import r4_legacy as r4

SCORER_LABEL = fm.R3_LABEL
RELEASE_ID = r4.CHALLENGER
PINNED_MANIFEST = fm.PINNED_MANIFEST["R3"]
# In-repo copy of the recovered release (legacy_models/nba_r3, see its PROVENANCE.md); registered with its
# file hashes in migration 0010. Scored by default in the daily NBA pipeline when it verifies.
BUNDLED_RELEASE_DIR = fm.R3_DIR


def verify_release(release_dir):
    """Pinned manifest hash plus every listed file (``fullmarket.verify_release``)."""
    return fm.verify_release("R3", release_dir)


def run_frozen_scorer(quotes_json, history, release_dir=BUNDLED_RELEASE_DIR):
    """Run the unchanged frozen R3 scorer through the shared launcher (verifies the release first)."""
    return fm.run_frozen("R3", quotes_json, history, release_dir=release_dir)


def adapt(forecasts, quotes):
    """Reuse R4's identical native row mapping, then restore R3 identity and role.

    The temporary release-label translation is internal only. Original model
    signals and numerical outputs are retained; R3 totals must remain shadow.
    """
    forecasts = list(forecasts)
    quotes = list(quotes)
    translated = []
    for row in forecasts:
        if row["Release"] != SCORER_LABEL:
            raise ValueError("unexpected R3 release label")
        if row["Market"] == "Total" and (
                r4._f(row["Model_P"]) is not None or row["Tier"] not in ("Shadow", "Pass")):
            raise ValueError("R3 total violates shadow policy")
        translated.append(dict(row, Release=r4.SCORER_LABEL))
    rows = r4.adapt(translated, quotes)
    return [replace(s, release_id=RELEASE_ID, recorded_role="CHALLENGER")
            for s in rows if s.release_id == r4.CHAMPION]


def blocked(quotes: Iterable, reason: str) -> list[ScoreRow]:
    """One explicit BLOCKED R3 row per quote (scorer unavailable, release failed verification, or disabled)."""
    return [ScoreRow(RELEASE_ID, q.quote_id, BLOCKED, reason=reason, recorded_role="CHALLENGER")
            for q in quotes if q.sport == "NBA"]


def combine(r4_forecasts, r3_forecasts, quotes):
    """Replace only the legacy R3 placeholders; preserve every R4 row."""
    quotes = list(quotes)
    champion = [s for s in r4.adapt(list(r4_forecasts), quotes)
                if s.release_id == r4.CHAMPION]
    return champion + adapt(r3_forecasts, quotes)
