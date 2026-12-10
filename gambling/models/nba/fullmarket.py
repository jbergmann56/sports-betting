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
# Registry identities (model_releases.release_id; migrations 0005 and 0010).
RELEASE_ID = {"R4": "NBA_R4_V27_20261030", "R3": "NBA_R3_20261029"}
V3_RELEASE_ID = "NBA_V3_FULL_MARKET_20261122"  # V3 manifest: "Effective: 2026-11-22"
RELEASE_DIR = {"R4": R4_DIR, "R3": R3_DIR}
# SHA-256 of each release's RELEASE_HASHES.json (R4: registry migration 0005; R3: ChatGPT pin, migration 0010).
PINNED_MANIFEST = {"R4": "72aba7903aebc4d8595bcb4fb782f44505cf8b05d5cb2439f93d6b88fa8e558a",
                   "R3": "0b7a7519c686cd576fe61c1aa01672419eca87720b8f8c39b96de54ca91beb22"}


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def verify_release(model: str, release_dir: Path | None = None) -> Path:
    """Pinned manifest hash, then every file the manifest lists. Returns the verified directory."""
    d = Path(release_dir) if release_dir is not None else RELEASE_DIR[model]
    manifest = d / "RELEASE_HASHES.json"
    if _sha(manifest) != PINNED_MANIFEST[model]:
        raise ValueError(f"{model} release manifest hash mismatch")
    for rel, h in json.loads(manifest.read_text(encoding="utf-8")).items():
        if _sha(d / rel) != h:
            raise ValueError(f"{model} release file hash mismatch: {rel}")
    return d


def run_frozen(model: str, quotes_json: Path, history: Path, release_dir: Path | None = None,
               workdir: Path | None = None) -> list[dict]:
    """The one launcher for the frozen NBA scorers: verify the pinned release, then run its unchanged
    ``nba.py score`` in a temp copy and return the forecasts rows (release label checked)."""
    src = verify_release(model, release_dir)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(workdir or tmp)
        shutil.copytree(src, work / "pkg", dirs_exist_ok=True)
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


def feature_snapshot(model: str, history: Path, matchups: list[tuple], release_dir: Path | None = None) -> list[dict]:
    """Per game, the frozen core's own model inputs (``makefeature`` at the slate date) plus its structural
    predictions: the record that lets a scored sheet be reproduced and audited. Same verified core, same history
    guards and corrections as the scorer; no quotes, no new model."""
    return structural_forecasts(model, history, matchups, release_dir=release_dir, with_features=True)


def structural_forecasts(model: str, history: Path, matchups: list[tuple], release_dir: Path | None = None,
                         with_features: bool = False) -> list[dict]:
    """Replay the verified core's state with no quote rows, then call its structural functions.

    This is an adapter, not a new model. Never supplies invented prices or authorizes
    wagers. Apply the same release-specific correction keys and history guards as nba.py.
    """
    import datetime
    import math
    import pandas as pd

    src = verify_release(model, release_dir)
    if not matchups:
        return []
    dates = {datetime.date.fromisoformat(q[0]) for q in matchups}
    if len(dates) != 1 or len(set(matchups)) != len(matchups):
        raise ValueError("Expected unique matchups on one slate")
    cutoff = next(iter(dates))
    with Path(history).open(newline="", encoding="utf-8") as f:
        hist = list(csv.DictReader(f))
    days = [datetime.date.fromisoformat(g["date"]) for g in hist]
    if not days or max(days) >= cutoff:
        raise ValueError("History includes forecast date or future results")
    if (cutoff - max(days)).days > 7:
        raise ValueError("Stale history: append completed results")
    if len({g["game_key"] for g in hist}) != len(hist):
        raise ValueError("Duplicate history")
    known = {g["home"] for g in hist} | {g["away"] for g in hist}
    if any(a == h or a not in known or h not in known for _, a, h in matchups):
        raise ValueError("Unknown or identical team")
    correction = "previous_historical_master.csv" if model == "R4" else "corrected_historical_master.csv"
    corrections = pd.read_csv(src / "data" / correction).set_index("Game_Key")
    for g in hist:
        if g["game_key"] in corrections.index:
            c = corrections.loc[g["game_key"]]
            g["home_score"] = str(c.Resolved_Home_Score)
            g["away_score"] = str(c.Resolved_Away_Score)
        if not all(math.isfinite(float(g[k])) and float(g[k]) >= 0 for k in ("home_score", "away_score")):
            raise ValueError("Invalid final scores")
    hist.sort(key=lambda g: (g["date"], g["game_key"]))
    coeff = json.loads((src / "data/v27_coefficients.json").read_text())
    policy = json.loads((src / "ACTIVE_RELEASE.json").read_text())
    result = []
    with tempfile.TemporaryDirectory() as tmp:
        ns = runpy.run_path(str(src / "scoring_core.py"), init_globals=dict(
            BASE=Path(tmp), hist=hist, C=coeff, QUOTES=[], POLICY=policy))
        for day, away, home in matchups:
            f = ns["makefeature"](home, away, cutoff)
            row = dict(Date=day, Game=f"{away} @ {home}", Away=away, Home=home,
                       Model_Home_Margin=ns["predict"]("spread_structural", f),
                       Predicted_Total=ns["predict"]("total_structural", f),
                       Structural_Home_Win_P=ns["predict"]("moneyline_structural", f))
            if with_features:
                row = {**row, "Release": MODELS[model], **{f"f_{k}": v for k, v in sorted(f.items())}}
            result.append(row)
    return result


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



def score_available_markets(v3, cfg, structural: dict, quote_row: list) -> dict:
    """Evaluate fully quoted individual markets with frozen V3, without imputing odds.

    Original-tier decisions and portfolio sizing are deliberately not inferred.
    A market requires both prices and its line when applicable.
    """
    import math
    if len(quote_row) != 12:
        raise ValueError("Expected twelve quote fields")
    _, _, _, _, aline, asp, hsp, aml, hml, total, op, up = quote_row
    out = {}
    for market, fn, forecast, line, prices, sides in (
        ("Spread", "score_spread", "Model_Home_Margin", (aline,), (asp, hsp), ("Away", "Home")),
        ("Total", "score_total", "Predicted_Total", (total,), (op, up), ("Over", "Under")),
        ("Moneyline", "score_moneyline", "Structural_Home_Win_P", (), (aml, hml), ("Away", "Home")),
    ):
        if any(v is None or v == "" for v in (*line, *prices)):
            continue
        nums = tuple(float(v) for v in (*line, *prices))
        if not all(math.isfinite(v) for v in nums) or any(abs(float(v)) < 100 for v in prices):
            raise ValueError("Invalid supplied market quote")
        if line and float(line[0]) * 2 != round(float(line[0]) * 2):
            raise ValueError("Invalid supplied market line")
        scores = v3[fn](float(structural[forecast]), *nums, cfg)
        for side in sides:
            out[(market, side)] = scores[side.lower()]
    return out



def available_market_tiers(model: str, scores: dict) -> dict:
    """Project frozen V3 tier decisions with release-specific policy.

    These are candidate decisions, not native scorer parity or wager authority.
    No adjusted Kelly is available from this path.
    """
    src = verify_release(model)
    policy = json.loads((src / "ACTIVE_RELEASE.json").read_text(encoding="utf-8"))
    result = {}
    for (market, side), score in scores.items():
        tier = score["tier"]
        if model == "R3" and tier in ("B", "B+") and not policy["markets"][market]["normal_wager"]:
            tier = "Shadow"
        result[(market, side)] = dict(tier=tier, tier_score=score.get("tier_score"),
                                      native_tier_check="NOT_REPLAYED",
                                      production_authorized=False, adjusted_kelly=None)
    return result


PUSH_SOURCE = f"{V3_LABEL} frozen line push table (config {V3_CONFIG_SHA[:16]})"


def v3_push_probability(v3, cfg, market: str, line: float | None) -> float | None:
    """Frozen V3 push probability for a quoted line (depends on the line only, not on the model)."""
    if line is None or market == "Moneyline":
        return None
    return v3["_spread_push_prob"](float(line), cfg) if market == "Spread" else v3["_total_push_prob"](float(line), cfg)


def push_aware(row, market: str, line: float | None, v3, cfg):
    """Turn a CONDITIONAL_SCORED row (P(win | decisive), push unknown) into SCORED using the frozen V3 push
    probability: P(win) = (1 - P(push)) * P(win | decisive). The model's conditional number stays in
    ``p_win_given_decisive`` and the frozen scorer's own conditional EV in ``legacy_ev``. Other rows unchanged."""
    from dataclasses import replace
    from gambling.models.base import CONDITIONAL_SCORED, PUSH_MODEL, SCORED, UNCONDITIONAL
    if row.status != CONDITIONAL_SCORED:
        return row
    pp = v3_push_probability(v3, cfg, market, line)
    if pp is None:
        return row
    p = row.p_win_given_decisive
    diag = dict(row.diagnostics, push_probability_source=PUSH_SOURCE,
                conditional_probability_basis="P(win | decisive) from the frozen release")
    return replace(row, status=SCORED, p_win=(1 - pp) * p, p_loss=(1 - pp) * (1 - p), p_push=pp,
                   probability_basis=UNCONDITIONAL, push_probability_status=PUSH_MODEL, diagnostics=diag)


__all__ = ["MODELS", "PINNED_MANIFEST", "PUSH_SOURCE", "R3_LABEL", "R4_LABEL", "RELEASE_ID", "ROLE", "V3_LABEL",
           "V3_RELEASE_ID", "load_v3", "push_aware", "run_frozen", "score_game", "v27_segments", "v3_push_probability",
           "verify_release"]
