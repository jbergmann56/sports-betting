"""Export the portable offline NBA scoring package ``NBA_SCORING_RUNTIME.zip``.

The package holds, byte for byte from the repository at one commit:

* the frozen R4 (``legacy_models/nba_r4``), R3 (``legacy_models/nba_r3``) and V3 (``legacy_models/nba_v3_full_market``)
  releases, including their historical masters / correction files;
* the ``gambling`` package source (scoring launcher, V3 layer, workbook, registry migrations) - no data;
* the current NBA history (frozen base + recorded ESPN finals, built with the pipeline's own functions) and the
  frozen base history and Nov 6-11 bridge (in the golden fixture);
* the NBA regression tests and their fixtures;
* optional pinned dependency wheels (``wheels/``) for offline installation;
* ``nba_runtime.py`` (verify | score | test), ``README.md`` and ``PACKAGE_MANIFEST.json`` (SHA-256 and size of every
  file, source commit, release IDs and pins, history coverage).

Never included: databases, captures, account exports or any other ``data/`` content, credentials, ``.env`` files.
The exporter refuses to write a package that contains any of them.

Usage::

    python -m gambling.pipeline.nba_export --out <dir> [--scoring-db data/gambling.sqlite --through YYYY-MM-DD |
        --history <csv>] [--wheels <dir of .whl>] [--allow-dirty]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import re
import sqlite3
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from gambling.config import PACKAGE_ROOT
from gambling.models.nba import fullmarket as fm

PACKAGE_NAME = "NBA_SCORING_RUNTIME"
EXPORTER_ID = "gambling.pipeline.nba_export/1"
INCLUDE_DIRS = ["gambling", "legacy_models/nba_r4", "legacy_models/nba_r3", "legacy_models/nba_v3_full_market",
                "tests/golden/fixtures/NBA_R4_20261112", "tests/fixtures/nba_20261128_handoff",
                "tests/fixtures/nba_consolidated_20261128"]
INCLUDE_FILES = ["tests/golden/fixtures/NHL_DAY0_20261112/inputs/20261112_quotes.csv",
                 "tests/fixtures/betsheets/NBA_R4_20261112_betsheet.csv",
                 "tests/fixtures/betsheets/NBA_R4_20261112_betsheet.sha256",
                 "tests/test_nba_adapter.py", "tests/test_pipeline_nba.py", "tests/test_nba_fullmarket.py",
                 "tests/test_nba_r3_integration.py", "tests/test_nba_consolidated_golden.py",
                 "tests/test_migration_0010_nba_r3.py", "tests/test_nba_runtime.py",
                 "tests/test_basketball_reference.py", "requirements-models.txt"]
FROZEN_DIRS = ("legacy_models/nba_r4", "legacy_models/nba_r3", "legacy_models/nba_v3_full_market")
# Anything that could be private records or credentials. Checked on every packaged path.
FORBIDDEN = re.compile(r"(^data/|\.sqlite3?$|\.db$|(^|/)\.env|credential|secret|password|token|cookie|"
                       r"accounts?/.*\.(csv|xlsx|json)$|\.pem$|\.key$)", re.I)
# The exact environment that passes the bundled tests (Python 3.11, Windows x64), transitive dependencies included.
RUNTIME_DEPS = ["numpy==1.26.3", "pandas==2.2.0", "scipy==1.15.3", "openpyxl==3.1.2", "et_xmlfile==2.0.0",
                "python-dateutil==2.8.2", "pytz==2024.1", "tzdata==2025.1", "six==1.17.0"]

LAUNCHER = '''"""NBA scoring runtime launcher. Usage: python nba_runtime.py verify | score ... | test (see README.md)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from gambling.pipeline.nba_runtime import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(ROOT))
'''


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _git(*args) -> str:
    return subprocess.run(["git", *args], cwd=PACKAGE_ROOT, capture_output=True, text=True, check=True).stdout.strip()


def collect(root: Path = PACKAGE_ROOT) -> list[str]:
    """Package-relative paths of every repository file to include (sorted, no caches)."""
    paths = set()
    for d in INCLUDE_DIRS:
        for p in (root / d).rglob("*"):
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc":
                paths.add(p.relative_to(root).as_posix())
    for f in INCLUDE_FILES:
        if not (root / f).is_file():
            raise FileNotFoundError(f)
        paths.add(f)
    return sorted(paths)


def build_history(dest: Path, history: Optional[Path], scoring_db: Optional[Path], through: Optional[str]) -> dict:
    """The packaged NBA history: a given file, or frozen base + recorded ESPN finals through ``through``."""
    from gambling.pipeline.nba import BASE_HISTORY
    from gambling.results.espn import nba_history_rows, write_nba_history
    if history:
        dest.write_bytes(Path(history).read_bytes())
        basis = f"supplied file {Path(history).name}"
        added = None
    else:
        if not (scoring_db and through):
            raise ValueError("give --history, or --scoring-db with --through")
        if _sha(BASE_HISTORY) != fm_history_base_sha():
            raise ValueError("frozen base history hash mismatch")
        con = sqlite3.connect(f"file:{Path(scoring_db).resolve().as_posix()}?mode=ro", uri=True)
        try:
            new = nba_history_rows(con, BASE_HISTORY, through)
        finally:
            con.close()
        if new["unknown_teams"]:
            raise ValueError(f"ESPN finals use team names the history never used: {sorted(new['unknown_teams'])}")
        write_nba_history(BASE_HISTORY, new["rows"], dest)
        added = len(new["rows"])
        basis = (f"frozen base {BASE_HISTORY.name} (sha256 {_sha(BASE_HISTORY)[:16]}) + {added} recorded ESPN finals "
                 f"from the scoring database through {through}")
    with open(dest, newline="", encoding="utf-8") as f:
        dates = [r["date"] for r in csv.DictReader(f)]
    return dict(sha256=_sha(dest), rows=len(dates), first_date=min(dates), last_date=max(dates), basis=basis,
                espn_rows_added=added)


def fm_history_base_sha() -> str:
    from gambling.models.nba import r4_legacy as r4
    return r4.HISTORY_SHA


def readme(man: dict) -> str:
    h = man["history"]
    return f"""# NBA scoring runtime (offline)

Frozen NBA scoring package exported from commit `{man['source']['git_commit']}` on {man['created_utc']}.
Scoring availability only: it never places, recommends or authorizes a wager beyond the registry status shown
on each row (R4 champion; R3 challenger, not wager-authorized; V3 shadow).

| Component | Release ID | Pin |
|---|---|---|
| R4 champion | `{man['releases']['R4']['release_id']}` (`{man['releases']['R4']['scorer_label']}`) | RELEASE_HASHES.json `{man['releases']['R4']['manifest_sha256'][:16]}…` |
| R3 challenger | `{man['releases']['R3']['release_id']}` (`{man['releases']['R3']['scorer_label']}`) | RELEASE_HASHES.json `{man['releases']['R3']['manifest_sha256'][:16]}…` |
| V3 full market | `{man['releases']['V3']['release_id']}` | code `{man['releases']['V3']['code_sha256'][:16]}…`, config `{man['releases']['V3']['config_sha256'][:16]}…` |

History: `{h['path']}`, {h['rows']} games, {h['first_date']} to **{h['last_date']}** ({h['basis']}).
The frozen scorer refuses history more than 7 days older than the slate.

## 1. Install (once, offline)

Python {man['environment']['python']} on {man['environment']['platform']} (the tested environment).

    python -m pip install --no-index --find-links wheels -r requirements-runtime.txt

(Without `wheels/`, install the same pinned versions from `requirements-runtime.txt` from a package index.)

## 2. Verify

    python nba_runtime.py verify

Checks the SHA-256 and size of every file in `PACKAGE_MANIFEST.json`, the R4/R3 pinned release manifests and every
file they list, the V3 code/config hashes and the history file. `score` runs this first and stops on any failure.

## 3. Score a board

The NBA application accepts only lines pasted into ChatGPT by the user. ChatGPT converts the supplied
board into the following JSON format; the runtime never retrieves sportsbook prices. No Bovada login,
API access, scheduled price retrieval or network calls are required.

Manually supplied quotes JSON (the scorer's own format, one entry per game):

    [["2026-11-28", "Orlando Magic @ Washington Wizards", "Orlando Magic", "Washington Wizards",
      -4.0, -105, -115, -165, 140, 218.5, -110, -110]]

fields: date, game, away, home, away spread, away spread odds, home spread odds, away ML, home ML, total, over odds,
under odds. An object per game with those names (`date, away, home, away_spread, away_spread_odds,
home_spread_odds, away_ml, home_ml, total, over_odds, under_odds`, optional `start_utc`, `event_id`) also works.

    python nba_runtime.py score --quotes my_lines.json --as-of 2026-11-28T17:17:00Z

`--as-of` is when you read the lines (UTC); it selects the registry status in force and is recorded as
user-asserted. To refresh results from the default ESPN database, pass `--results-db <history.sqlite>`. The
separate `--basketball-reference` option fetches month-specific NBA schedules, validates the history's last-day
overlap, and stores raw HTML plus URL/time/hash provenance beside the run's derived history. It does not write
to the ESPN-keyed database. These refresh modes are mutually exclusive; `--offline` skips result fetching.
Rows are labelled `B. Provisional` unless `--verification VERIFIED`. A capture `quotes.csv` with
Bovada price ids also works for archived evidence replay: `--quotes quotes.csv --date 2026-11-28`.
Invalid supplied odds (|odds| < 100), non-half-point supplied lines, timestamps without a UTC offset,
quotes read at/after tip and mixed dates are rejected. Missing JSON prices or lines are retained in
Current Lines; only complete games are sent to the frozen scorers. Incomplete games have unavailable EV.
If the history has both Clippers aliases, ambiguous Clippers matchups are rejected and unrelated games
carry an identity warning; historical inputs are never silently rewritten.

For a later manually pasted board on the same slate, add `--previous-run /path/to/previous/run`.
The runtime verifies the prior CSV checksum and quote chronology, writes line and EV comparisons to
`line_changes.csv` and the workbook, and preserves the previous run unchanged.

Output (a new folder under `runs/`): `NBA_BETSHEET_<date>_<time>.xlsx` (Betsheet = positive push-aware EV rows,
All Scored, Current Lines, P&L Summary, Status, Line Changes), `all_scored.csv`, both frozen forecast files,
the inputs and `run_manifest.json` with hashes.

EV convention: `EV (per 1u risked)` is unconditional and push-aware; `EV | Decisive (conditional)` and the frozen
scorer's own EV are beside it. Historical backtest sample counts and ROI retain their frozen V27 evidence. Cash P&L is unavailable without documented cash stakes and payouts; no unit amounts are presented as cash.
Actual sportsbook P&L and open exposure are unavailable because private accounts data is excluded.

Optional Dunks & Threes comparison: add `--dunks-probabilities my_dunks.json` to the score command.
Supply a JSON array of selection-level records with `event_id`, `market`, `side`, `line` (null for moneyline),
`captured_utc`, `tip_utc`, `p_win`, `p_push`, `p_loss`, `source_ref` and `probability_method`.
The exact contract must match, the capture must precede tip and be no later than the quote, and probabilities
must sum to one. Supplied inputs are archived and hashed; results are marked SUPPLIED_UNCERTIFIED.
Missing D&T probabilities leave EV unavailable. This interface does not retrieve or calibrate forecasts.

## 4. Regression tests

    python nba_runtime.py test

Runs the bundled NBA tests (archived Nov 12 replay, daily pipeline, R3 integration, Nov 28 handoff and consolidated
golden fixtures, registry migration 0010, this runtime).

## Not included

Sportsbook credentials, account exports and records, databases, captures other than the test fixtures, and any
automated line retrieval.
"""


def export(out_dir: Path, history: Optional[Path] = None, scoring_db: Optional[Path] = None,
           through: Optional[str] = None, wheels: Optional[Path] = None, allow_dirty: bool = False) -> dict:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    zpath = out_dir / f"{PACKAGE_NAME}.zip"
    if zpath.exists():
        raise FileExistsError(f"{zpath} exists; packages are not overwritten")
    commit = _git("rev-parse", "HEAD")
    dirty = [l for l in _git("status", "--porcelain").splitlines() if l.strip()]
    if dirty and not allow_dirty:
        raise RuntimeError(f"working tree has {len(dirty)} uncommitted change(s); commit first or --allow-dirty")
    for m in ("R4", "R3"):
        fm.verify_release(m)
    fm.load_v3()
    files = {p: PACKAGE_ROOT / p for p in collect()}
    created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        hist_name = None
        hist_dest = tmp / "history.csv"
        hinfo = build_history(hist_dest, history, scoring_db, through)
        hist_name = f"data_nba/history/nba_history_through_{hinfo['last_date']}.csv"
        files[hist_name] = hist_dest
        wheel_names = []
        if wheels:
            for w in sorted(Path(wheels).glob("*.whl")):
                files[f"wheels/{w.name}"] = w
                wheel_names.append(w.name)
        req = tmp / "requirements-runtime.txt"
        req.write_text("# Pinned runtime dependencies (the versions that pass the bundled tests).\n"
                       + "\n".join(RUNTIME_DEPS) + "\n", encoding="utf-8")
        files["requirements-runtime.txt"] = req
        launcher = tmp / "nba_runtime.py"
        launcher.write_text(LAUNCHER, encoding="utf-8")
        files["nba_runtime.py"] = launcher
        bad = [p for p in files if FORBIDDEN.search(p) and not p.startswith("data_nba/history/")]
        if bad:
            raise RuntimeError(f"refusing to package possibly private files: {bad}")
        man = dict(
            package=PACKAGE_NAME, exporter=EXPORTER_ID, created_utc=created,
            source=dict(git_commit=commit, branch=_git("rev-parse", "--abbrev-ref", "HEAD"),
                        working_tree_clean=not dirty, uncommitted_changes=len(dirty)),
            releases=dict(
                R4=dict(release_id=fm.RELEASE_ID["R4"], scorer_label=fm.R4_LABEL, role="CHAMPION",
                        manifest_sha256=fm.PINNED_MANIFEST["R4"], directory="legacy_models/nba_r4"),
                R3=dict(release_id=fm.RELEASE_ID["R3"], scorer_label=fm.R3_LABEL, role="CHALLENGER (not wager-authorized)",
                        manifest_sha256=fm.PINNED_MANIFEST["R3"], directory="legacy_models/nba_r3"),
                V3=dict(release_id=fm.V3_RELEASE_ID, label=fm.V3_LABEL, role="SHADOW", code_sha256=fm.V3_CODE_SHA,
                        config_sha256=fm.V3_CONFIG_SHA, directory="legacy_models/nba_v3_full_market")),
            history=dict(path=hist_name, **hinfo),
            correction_files=[p for p in files if p.startswith(FROZEN_DIRS) and p.endswith(".csv")]
            + ["tests/golden/fixtures/NBA_R4_20261112/inputs/nov6_to_nov11_results_bridge.csv",
               "tests/golden/fixtures/NBA_R4_20261112/inputs/nba_history_through_2026-11-11.csv"],
            environment=dict(python=platform.python_version(), platform=platform.platform(),
                             requirements=RUNTIME_DEPS, wheels=wheel_names),
            exclusions="no databases, captures, account exports/records, credentials or .env files; "
                       "no automated line retrieval",
            files=[dict(path=p, sha256=_sha(src), bytes=src.stat().st_size,
                        frozen=p.startswith(FROZEN_DIRS)) for p, src in sorted(files.items())])
        rd = tmp / "README.md"
        rd.write_text(readme(man), encoding="utf-8")
        man["files"].append(dict(path="README.md", sha256=_sha(rd), bytes=rd.stat().st_size, frozen=False))
        files["README.md"] = rd
        man["files"].sort(key=lambda f: f["path"])
        # every frozen artifact byte-identical to the repository and to its release pin
        for f in man["files"]:
            if f["frozen"] and f["sha256"] != _sha(PACKAGE_ROOT / f["path"]):
                raise RuntimeError(f"frozen file changed while packaging: {f['path']}")
        mbytes = json.dumps(man, indent=2).encode("utf-8")
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for p, src in sorted(files.items()):
                z.write(src, f"{PACKAGE_NAME}/{p}")
            z.writestr(f"{PACKAGE_NAME}/PACKAGE_MANIFEST.json", mbytes)
    zsha = _sha(zpath)
    (out_dir / f"{PACKAGE_NAME}.zip.sha256").write_text(f"{zsha}  {PACKAGE_NAME}.zip\n", encoding="utf-8")
    return dict(zip=str(zpath), sha256=zsha, bytes=zpath.stat().st_size, files=len(man["files"]) + 1,
                commit=commit, history=man["history"], wheels=len(wheel_names))


RETIRED = ("RETIRED (NBA migration N6, 2026-12-08, user decision): the portable NBA_SCORING_RUNTIME.zip is no longer "
           "produced. Run NBA from the repository: `python -m gambling daily NBA`. The export function stays for the "
           "evidence tests only; pass --allow-retired to build one anyway.")


def main(argv=None) -> int:
    import sys
    if "--allow-retired" not in (argv if argv is not None else sys.argv[1:]):
        print(RETIRED)
        return 2
    argv = [x for x in (argv if argv is not None else sys.argv[1:]) if x != "--allow-retired"]
    ap = argparse.ArgumentParser(description="Export NBA_SCORING_RUNTIME.zip")
    ap.add_argument("--out", required=True)
    ap.add_argument("--history", help="history CSV to package as-is")
    ap.add_argument("--scoring-db", help="gambling.sqlite with recorded ESPN finals (read-only)")
    ap.add_argument("--through", help="last final date to include from --scoring-db (YYYY-MM-DD)")
    ap.add_argument("--wheels", help="directory of dependency wheels to bundle")
    ap.add_argument("--allow-dirty", action="store_true")
    a = ap.parse_args(argv)
    res = export(Path(a.out), Path(a.history) if a.history else None, Path(a.scoring_db) if a.scoring_db else None,
                 a.through, Path(a.wheels) if a.wheels else None, a.allow_dirty)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
