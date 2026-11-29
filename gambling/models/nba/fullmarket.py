"""NBA champion/challenger structural scorers + V3 full-market probability layer (frozen replay).

Imported from ChatGPT's consolidated V4.14 package (``NBA_V414_CONSOLIDATED_OFFLINE.zip``, SHA-256
``52ed64a1...``, members ``platform/live_platform/frozen_r3`` and ``frozen_v3``); provenance in
``legacy_models/nba_r3/PROVENANCE.md`` and ``legacy_models/nba_v3_full_market/PROVENANCE.md``.

* **R4 champion** (``NBA_PREVIOUS_PRODUCTION_R4_20261030``): ``legacy_models/nba_r4`` (byte-identical to the
  V4.14 ``frozen_r4`` member).
* **R3 challenger** (``NBA_AUTHORITATIVE_R3_20261029``): ``legacy_models/nba_r3``. Same V27 coefficients as R4
  (``df214c5c...``); different feature code (``scoring_core.py``) and score-corrections master. Run on the SAME
  quotes JSON and the SAME history file as R4 (as the V4.14 live platform does). R3 totals are SHADOW_ONLY in
  its own ``ACTIVE_RELEASE.json``; R3 is never wager-authorized here.
* **V3 full market** (``NBA_MODEL_AUTHORITY_V3_FULL_MARKET``): a pure function of a structural forecast
  (home margin, total, structural home-win P) and the six prices. It gives
  - a *broad* calibrated P(win/push/loss) for every side (authoritative for complete scoring, SHADOW for
    wager authorization), and
  - the *original V27 tier* probability (segment rate conditional on a decisive result) made unconditional with
    the frozen V3 push table. EV is push-aware; Full Kelly equals the frozen scorer's (push cancels).

Nothing here refits, re-tiers or promotes anything. The frozen files verify their own hashes (R3 ``nba.py``)
or are hash-checked on load (V3).
"""
from __future__ import annotations

import csv
import hashlib
import json
import runpy
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from gambling.config import PACKAGE_ROOT

R3_DIR = PACKAGE_ROOT / "legacy_models" / "nba_r3"
V3_DIR = PACKAGE_ROOT / "legacy_models" / "nba_v3_full_market"
R4_DIR = PACKAGE_ROOT / "legacy_models" / "nba_r4"
V3_CODE_SHA = "5816e61209845c11229833eefba5491a2c5336164eb1b21b8f7832507bf517ff"
V3_CONFIG_SHA = "02d89a32ae590558549e876af0d2366fd0eea7fdb8c01386217fa62568356887"
V27_COEFFICIENTS_SHA = "df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771"

R4_LABEL = "NBA_PREVIOUS_PRODUCTION_R4_20261030"
R3_LABEL = "NBA_AUTHORITATIVE_R3_20261029"
V3_LABEL = "NBA_MODEL_AUTHORITY_V3_FULL_MARKET"
MODELS = {"R4": R4_LABEL, "R3": R3_LABEL}
ROLE = {"R4": "CHAMPION", "R3": "CHALLENGER"}


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def run_frozen(model: str, quotes_json: Path, history: Path, release_dir: Path | None = None) -> list[dict]:
    """Run the unchanged frozen ``nba.py score`` of R4 or R3 in a temp copy; return forecasts rows.

    ``release_dir`` overrides the in-repo release (the caller verifies it, e.g. ``r3_legacy.verify_release``).
    """
    src = Path(release_dir) if release_dir is not None else {"R4": R4_DIR, "R3": R3_DIR}[model]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copytree(src, work / "pkg")
        out = work / "out"
        done = subprocess.run([sys.executable, "-B", str(work / "pkg" / "nba.py"), "score", "--quotes",
                               str(Path(quotes_json).resolve()), "--history", str(Path(history).resolve()),
                               "--out", str(out)], cwd=work, capture_output=True, text=True)
        if done.returncode != 0:
            raise RuntimeError(f"{model} frozen scorer failed: {done.stderr[-2000:]}")
        with open(out / "forecasts.csv", newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    if any(r["Release"] != MODELS[model] for r in rows):
        raise ValueError(f"{model}: unexpected release label")
    return rows


def load_v3():
    """(module namespace, config) of the frozen V3 layer, hash-checked."""
    code, cfg = V3_DIR / "nba_v3_full_market_scoring.py", V3_DIR / "NBA_MODEL_AUTHORITY_V3_FULL_MARKET_CONFIG.json"
    if _sha(code) != V3_CODE_SHA or _sha(cfg) != V3_CONFIG_SHA:
        raise ValueError("V3 full-market frozen file hash mismatch")
    ns = runpy.run_path(str(code))
    return ns, json.loads(cfg.read_text(encoding="utf-8"))


def v27_segments() -> dict:
    """Frozen V27 historical segment evidence (hypothetical units), read from the coefficients file."""
    path = R4_DIR / "data" / "v27_coefficients.json"
    if _sha(path) != V27_COEFFICIENTS_SHA:
        raise ValueError("V27 coefficients hash mismatch")
    rules = json.loads(path.read_text(encoding="utf-8"))["production_rules"]
    out = {}
    for key, seg, ev in (("SPREAD_B", "Spread B", "combined_posterior"), ("OU_B", "Total Under B", "combined_posterior"),
                         ("ML_BPLUS", "Moneyline B+", "combined"), ("ML_LEAN", "Moneyline Lean", "combined")):
        e = rules[key]["evidence"][ev]
        out[seg] = dict(n=int(e["n"]), units=e["n"] * e["roi"], per_bet=e["roi"], roi=e["roi"],
                        basis=("frozen V27 dev+holdout backtest (includes previously consumed validation; "
                               "not prospective)" + ("; -110 proxy prices" if key in ("SPREAD_B", "OU_B") else
                                                     "; observed ML prices")),
                        wager_authorized=key != "ML_LEAN")
    return out


def score_game(v3, cfg, structural: dict, quote_row: list) -> dict:
    """V3 scores for the six sides of one game from one model's structural forecast.

    ``quote_row`` is the frozen scorer's 12-field quote (date, game, away, home, away_line, away_sp, home_sp,
    away_ml, home_ml, total, over, under). Returns {(market, side): v3 dict}.
    """
    _, _, _, _, aline, asp, hsp, aml, hml, total, op, up = quote_row
    hm, mt, hp = structural["Model_Home_Margin"], structural["Predicted_Total"], structural["Structural_Home_Win_P"]
    sp = v3["score_spread"](float(hm), float(aline), float(asp), float(hsp), cfg)
    tt = v3["score_total"](float(mt), float(total), float(op), float(up), cfg)
    ml = v3["score_moneyline"](float(hp), float(aml), float(hml), cfg)
    return {("Spread", "Away"): sp["away"], ("Spread", "Home"): sp["home"], ("Total", "Over"): tt["over"],
            ("Total", "Under"): tt["under"], ("Moneyline", "Away"): ml["away"], ("Moneyline", "Home"): ml["home"]}


__all__ = ["MODELS", "R3_LABEL", "R4_LABEL", "ROLE", "V3_LABEL", "load_v3", "run_frozen", "score_game",
           "v27_segments"]
