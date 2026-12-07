"""Invoke the frozen NCAABB V5 prospective-shadow scorer and map it to ScoreRows (fail-closed).

Release ``NCAABB_V5_PROSPECTIVE_SHADOW`` (registry: SHADOW, never wager-authorized). Nothing here retrains,
re-tiers or promotes V5; V5.1 research is not used.

The run stages, in a temporary directory, the UNCHANGED registered files and nothing else:

* ``legacy_models/ncaabb_v5/score_ncaabb_v5_shadow.py`` (registry sha256 ``6e9a65d9...``), with the private
  ``NCAABB_V5_FREEZE_PARAMETERS.json`` beside it, as the scorer expects;
* the frozen V4 anchor it calls: ``score_ncaabb_v4.py``, ``ncaabb_models.py``, ``ncaabb_matchup.py`` under
  ``code/`` and ``NCAABB_V4_PRODUCTION_CANDIDATE.joblib`` under ``models/`` (registry hashes).

The freeze parameters are private and not in Git. They are installed from the verified handoff archive and
must match a SHA-256 the caller supplies from that archive's manifest (or ``FREEZE_PARAMETERS_SHA256`` once
pinned here). Until then every V5 row is BLOCKED with the reason - the V4 champion sheet is unaffected.

Point in time. The original scorer writes ``data_cutoff_timestamp_utc`` = its own run time, which is
always after the quote, so ``v5_shadow.adapt`` would (correctly) block every row. The real cutoff is the
provenance of the scorer's input features, which only the calling pipeline knows. ``score`` therefore
requires ``data_cutoff_utc`` from the caller, writes it into the predictions before mapping, and keeps the
scorer's own value in the diagnostics. No other field is changed.
"""
from __future__ import annotations

import csv
import hashlib
import shutil
import subprocess
import sys
import tempfile
from dataclasses import replace
from pathlib import Path
from typing import Mapping, Optional, Sequence

from gambling.config import PACKAGE_ROOT
from gambling.models.base import BLOCKED, ScoreRow
from gambling.models.ncaabb import v5_shadow

RELEASE = v5_shadow.RELEASE
V5_DIR = PACKAGE_ROOT / "legacy_models" / "ncaabb_v5"
V4_DIR = PACKAGE_ROOT / "legacy_models" / "ncaabb_v4"
FREEZE_NAME = "NCAABB_V5_FREEZE_PARAMETERS.json"
# registry migration 0005 (model_release_artifacts)
PINNED = {
    V5_DIR / "score_ncaabb_v5_shadow.py": "6e9a65d9c3e4eeff940a21e94429b4b3d923c5cd02daad2c240e6414037b67a3",
    V4_DIR / "score_ncaabb_v4.py": "ccc093550cbd87f73fcb3e5bb766811298295e9e506a032f0d75215b5bda60af",
    V4_DIR / "ncaabb_models.py": "395ba5661fda866c0792ef72c657a57ef85adafbe4af8abf777e863be494b304",
    V4_DIR / "ncaabb_matchup.py": "6468a97b1506f6f2f314c69753a15a9e7f815bf4496b49c3517fdaa5954b11f4",
    V4_DIR / "NCAABB_V4_PRODUCTION_CANDIDATE.joblib": "0f5f198fdc448755fd4dd0be48e32434097d14635aa9b868f093d1c402e4fd90",
}
# SHA-256 of the private freeze-parameter file; set from the verified handoff manifest when it is installed.
FREEZE_PARAMETERS_SHA256: Optional[str] = None


class V5Unavailable(RuntimeError):
    """V5 cannot be run with verified artifacts; every V5 row becomes BLOCKED with this reason."""


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _read(p: Path) -> list[dict]:
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def verify(freeze_params: Optional[Path], expected_freeze_sha256: Optional[str] = None) -> dict:
    """Hashes of every staged file; raises V5Unavailable on anything missing, unpinned or modified."""
    for path, h in PINNED.items():
        if not path.is_file():
            raise V5Unavailable(f"V5_ARTIFACT_MISSING: {path.relative_to(PACKAGE_ROOT).as_posix()}")
        if _sha(path) != h:
            raise V5Unavailable(f"V5_ARTIFACT_HASH_MISMATCH: {path.relative_to(PACKAGE_ROOT).as_posix()}")
    expected = expected_freeze_sha256 or FREEZE_PARAMETERS_SHA256
    if freeze_params is None or not Path(freeze_params).is_file():
        raise V5Unavailable("V5_FREEZE_PARAMETERS_NOT_INSTALLED: private freeze file not supplied")
    if not expected:
        raise V5Unavailable("V5_FREEZE_PARAMETERS_NOT_PINNED: no SHA-256 from the verified handoff manifest")
    actual = _sha(freeze_params)
    if actual != expected:
        raise V5Unavailable("V5_FREEZE_PARAMETERS_HASH_MISMATCH")
    return {"freeze_parameters_sha256": actual,
            **{p.relative_to(PACKAGE_ROOT).as_posix(): h for p, h in PINNED.items()}}


def run_frozen(input_csv: Path, freeze_params: Path, snapshot_id: str,
               expected_freeze_sha256: Optional[str] = None, workdir: Optional[Path] = None) -> dict:
    """Run the unchanged V5 scorer (which runs the unchanged V4 anchor). Needs the pinned model environment
    (scikit-learn 1.8.0 for the V4 binary). Returns predictions, opportunities and the verified hashes."""
    hashes = verify(freeze_params, expected_freeze_sha256)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(workdir or tmp)
        v5, v4 = work / "v5", work / "v4"
        (v4 / "code").mkdir(parents=True)
        (v4 / "models").mkdir()
        v5.mkdir()
        shutil.copy2(V5_DIR / "score_ncaabb_v5_shadow.py", v5)
        shutil.copy2(freeze_params, v5 / FREEZE_NAME)
        for name in ("score_ncaabb_v4.py", "ncaabb_models.py", "ncaabb_matchup.py"):
            shutil.copy2(V4_DIR / name, v4 / "code")
        shutil.copy2(V4_DIR / "NCAABB_V4_PRODUCTION_CANDIDATE.joblib", v4 / "models")
        pred, opp = work / "v5_predictions.csv", work / "v5_opportunities.csv"
        done = subprocess.run([sys.executable, "-B", str(v5 / "score_ncaabb_v5_shadow.py"),
                               str(Path(input_csv).resolve()), "--v4-root", str(v4), "--prediction-output",
                               str(pred), "--opportunity-output", str(opp), "--snapshot-id", snapshot_id],
                              cwd=work, capture_output=True, text=True)
        if done.returncode != 0:
            raise V5Unavailable(f"V5_SCORER_FAILED: {done.stderr.strip()[-300:]}")
        for staged, src in ((v5 / "score_ncaabb_v5_shadow.py", V5_DIR / "score_ncaabb_v5_shadow.py"),
                            (v5 / FREEZE_NAME, Path(freeze_params))):
            if _sha(staged) != _sha(src):
                raise V5Unavailable("V5_STAGED_FILE_CHANGED_DURING_RUN")
        return dict(predictions=_read(pred), opportunities=_read(opp), hashes=hashes,
                    stdout=done.stdout.strip()[-500:])


def blocked(quotes: Sequence, reason: str) -> list[ScoreRow]:
    return [ScoreRow(RELEASE, q.quote_id, BLOCKED, reason=reason, recorded_role="SHADOW")
            for q in quotes if q.sport == "NCAABB"]


def with_data_cutoff(predictions: Sequence[Mapping], data_cutoff_utc: str) -> list[dict]:
    """Replace the scorer's run-time 'cutoff' with the caller-verified input cutoff; keep the original."""
    if v5_shadow.timestamp(data_cutoff_utc) is None:
        raise ValueError("data_cutoff_utc must be an ISO timestamp with a UTC offset")
    return [dict(p, data_cutoff_timestamp_utc=data_cutoff_utc,
                 scorer_reported_cutoff_utc=p.get("data_cutoff_timestamp_utc", "")) for p in predictions]


def score(quotes: Sequence, event_to_game: Mapping[str, str], input_csv: Optional[Path],
          freeze_params: Optional[Path], snapshot_id: str, data_cutoff_utc: str,
          expected_freeze_sha256: Optional[str] = None, runner=None) -> tuple[list[ScoreRow], dict]:
    """V5 shadow ScoreRows for one capture cohort plus evidence. Never raises for an unavailable V5:
    every V5 row is BLOCKED with the reason instead (the V4 champion is scored independently)."""
    quotes = list(quotes)
    try:
        if input_csv is None:
            raise V5Unavailable("V5_INPUTS_NOT_SUPPLIED: no scorer input CSV for this cohort")
        run = (runner or run_frozen)(input_csv, freeze_params, snapshot_id, expected_freeze_sha256)
        preds = with_data_cutoff(run["predictions"], data_cutoff_utc)
        rows = v5_shadow.adapt(preds, run["opportunities"], quotes, event_to_game, snapshot_id)
    except (V5Unavailable, ValueError, OSError) as exc:
        reason = str(exc) if isinstance(exc, V5Unavailable) else f"V5_UNAVAILABLE: {type(exc).__name__}: {exc}"
        return blocked(quotes, reason[:400]), {"status": "BLOCKED", "reason": reason[:400]}
    scorer_cutoffs = {p.get("data_cutoff_timestamp_utc") for p in run["predictions"]}
    rows = [replace(r, diagnostics=dict(r.diagnostics, scorer_reported_cutoff_utc=sorted(scorer_cutoffs)[0]
                                        if scorer_cutoffs else "")) if r.diagnostics else r for r in rows]
    return rows, {"status": "SCORED_SHADOW", "release_id": RELEASE, "snapshot_id": snapshot_id,
                  "data_cutoff_utc": data_cutoff_utc, "hashes": run["hashes"],
                  "predictions": len(run["predictions"]), "opportunities": len(run["opportunities"]),
                  "wagering_authorized": False}


__all__ = ["FREEZE_PARAMETERS_SHA256", "PINNED", "RELEASE", "V5Unavailable", "blocked", "run_frozen", "score",
           "verify", "with_data_cutoff"]
