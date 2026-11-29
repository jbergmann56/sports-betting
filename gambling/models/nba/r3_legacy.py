"""Recovered R3 challenger compatibility adapter (no model changes)."""
from __future__ import annotations

import hashlib
from pathlib import Path
from dataclasses import replace

from gambling.models.nba import fullmarket as fm
from gambling.models.nba import r4_legacy as r4

SCORER_LABEL = fm.R3_LABEL
RELEASE_ID = r4.CHALLENGER
PINNED_MANIFEST = "0b7a7519c686cd576fe61c1aa01672419eca87720b8f8c39b96de54ca91beb22"
# In-repo copy of the recovered release (legacy_models/nba_r3, see its PROVENANCE.md); its
# RELEASE_HASHES.json hashes to PINNED_MANIFEST. Use is still opt-in (``--r3-release-dir``).
BUNDLED_RELEASE_DIR = fm.R3_DIR


def verify_release(release_dir):
    """Require the exact recovered release manifest; the scorer checks its dependencies."""
    release_dir = Path(release_dir)
    manifest = release_dir / "RELEASE_HASHES.json"
    if hashlib.sha256(manifest.read_bytes()).hexdigest() != PINNED_MANIFEST:
        raise ValueError("R3 release manifest hash mismatch")
    return release_dir


def run_frozen_scorer(quotes_json, history, release_dir):
    """Verify the pinned manifest, then run the unchanged frozen scorer (shared launcher in ``fullmarket``)."""
    return fm.run_frozen("R3", quotes_json, history, release_dir=verify_release(release_dir))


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


def combine(r4_forecasts, r3_forecasts, quotes):
    """Replace only the legacy R3 placeholders; preserve every R4 row."""
    quotes = list(quotes)
    champion = [s for s in r4.adapt(list(r4_forecasts), quotes)
                if s.release_id == r4.CHAMPION]
    return champion + adapt(r3_forecasts, quotes)
