"""The one place the frozen NCAABB V4 scorer is invoked on a CSV (stdlib only).

Both routes call ``run_v4``: the capture route (``v4_live.run_score_ncaabb_v4``) and the
manual route (``betsheets/ncaabb_operational/replay_board.run``, also when it is run as a
standalone script). The command, the arguments and the scorer itself are unchanged; only
the duplicated ``subprocess.run`` call is gone.

Evidenced facts this module encodes (checked against the repo files by tests):

* The entry script ``score_ncaabb_v4.py`` and the model ``NCAABB_V4_PRODUCTION_CANDIDATE.joblib``
  are byte-identical in both routes once ``.py`` line endings are normalized to LF.
* The two routes' pinned helper libraries (``ncaabb_models.py``, ``ncaabb_matchup.py``) are
  *different* files that intentionally handle unverified quote eligibility differently.
  Each route keeps its own profile and path; nothing here substitutes one for the other, and
  nothing relaxes eligibility or changes a model.

``expect`` is how a route opts in to hash verification. Capture always passes
``CAPTURE_PROFILE``. The manual route's files are pinned and verified by ``daily_score``
against ``phase4_pins.json`` before and after the run, so ``replay_board`` passes none
(its synthetic-root tests run a stand-in scorer).
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

__all__ = ["CAPTURE_PROFILE", "RESEARCH_PROFILE", "EngineError", "Profile", "describe", "describe_render",
           "run_v4", "sha256_file", "verify"]

MODEL_SHA256 = "0f5f198fdc448755fd4dd0be48e32434097d14635aa9b868f093d1c402e4fd90"
SCRIPT_SHA256 = "ccc093550cbd87f73fcb3e5bb766811298295e9e506a032f0d75215b5bda60af"  # LF-normalized
HELPER_NAMES = ("ncaabb_models.py", "ncaabb_matchup.py")
REPO = Path(__file__).resolve().parents[3]


class EngineError(RuntimeError):
    """A pinned scorer, helper or model file is missing or does not match its pinned hash."""


@dataclass(frozen=True)
class Profile:
    """Expected hashes for one route's scorer directory and model. ``.py`` hashes are LF-normalized."""
    name: str
    scorer: str
    model: str
    helpers: tuple  # ((file name, sha256), ...) -- files next to the scorer script


# legacy_models/ncaabb_v4 (capture route).
CAPTURE_PROFILE = Profile(
    "capture", SCRIPT_SHA256, MODEL_SHA256,
    (("ncaabb_models.py", "395ba5661fda866c0792ef72c657a57ef85adafbe4af8abf777e863be494b304"),
     ("ncaabb_matchup.py", "6468a97b1506f6f2f314c69753a15a9e7f815bf4496b49c3517fdaa5954b11f4")),
)
# run28/research_adapter (manual route). The helper values are the raw hashes in phase4_pins.json (that model
# root is not in the repo, so they could not be recomputed here); ``daily_score`` enforces them from the pins.
RESEARCH_PROFILE = Profile(
    "research", SCRIPT_SHA256, MODEL_SHA256,
    (("ncaabb_models.py", "c8abdfb3e36c13799e96cfaa09526b5d2c08aa47b74af0299d3a6f44eda2a3b7"),
     ("ncaabb_matchup.py", "38c95f6966e57295de2f0ccd461b71d1f1f7e3609f1dfad80d8a26b6727bd184")),
)


def sha256_file(path, *, raw: bool = False) -> str:
    """SHA-256 of a file; ``.py`` sources have CRLF normalized to LF first (never other files)."""
    data = Path(path).read_bytes()
    if not raw and Path(path).suffix == ".py":
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def _entry(path: Path) -> Optional[dict]:
    if not path.is_file():
        return None
    out = {"path": str(path), "sha256": sha256_file(path)}
    if path.suffix == ".py":
        out["sha256_raw"] = sha256_file(path, raw=True)
    return out


def describe(scorer, model, helpers=HELPER_NAMES) -> dict:
    """Hashes of the selected scorer script, model and helper libraries; a missing file is ``None``."""
    scorer = Path(scorer)
    return {
        "scorer": _entry(scorer),
        "model": _entry(Path(model)),
        "helpers": {name: _entry(scorer.parent / name) for name in helpers},
    }


def describe_render() -> dict:
    """Hashes of the shared renderer (``publish.py``) and the shared inline template."""
    return {
        "renderer": _entry(REPO / "gambling/betsheets/ncaabb/publish.py"),
        "template": _entry(REPO / "docs/betsheets/all-sports-inline.html"),
        "engine": _entry(Path(__file__).resolve()),
    }


def verify(scorer, model, profile: Profile) -> None:
    """Raise ``EngineError`` unless scorer, helpers and model all match ``profile``."""
    scorer = Path(scorer)
    checks = [("scorer " + scorer.name, scorer, profile.scorer), ("model " + Path(model).name, Path(model), profile.model)]
    checks += [("helper " + n, scorer.parent / n, h) for n, h in profile.helpers]
    bad = []
    for label, path, want in checks:
        if not path.is_file():
            bad.append(f"{label}: missing ({path})")
        elif sha256_file(path) != want:
            bad.append(f"{label}: sha256 {sha256_file(path)} != pinned {want}")
    if bad:
        raise EngineError(f"{profile.name} V4 files do not match their pins: " + "; ".join(bad))


def run_v4(inputs_csv, output_csv, *, scorer, model, python_executable: Optional[str] = None,
           cwd=None, expect: Optional[Profile] = None) -> None:
    """Run the frozen V4 scorer script on ``inputs_csv``, writing ``output_csv``.

    A subprocess so the scorer's own pinned environment applies. ``expect`` verifies the
    files first (fail closed); the scorer is never altered, patched or substituted.
    """
    if expect is not None:
        verify(scorer, model, expect)
    subprocess.run(
        [python_executable or sys.executable, str(scorer), str(inputs_csv), "--model", str(model),
         "--output", str(output_csv)],
        check=True, cwd=None if cwd is None else str(cwd),
    )
