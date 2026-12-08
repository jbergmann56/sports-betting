"""Research <-> application synchronization controls (docs/migration/..._2026-12-07.md, ownership amendment).

Three read-mostly controls built on the existing stores; no new database or registry:

* :func:`preflight` -- record what a work session starts from: Git base, applied vs. code migrations,
  current registered release roles (``current_release_status``), model-data versions, data cutoff and
  latest pipeline runs. Read-only.
* :func:`build_receipt` -- validate an implementation receipt (decision reference, release, Git SHAs,
  input/parity hashes, workflow state, blockers). A receipt is evidence only: it never writes the
  registry, and ``APPROVED_DEPLOYED`` is refused unless the registry already shows the claimed role and
  an approval reference is given.
* :func:`reconcile` -- compare receipts with the registry and Git, and list every mismatch.

Workflow states track handoff progress; they are not model authority (``model_release_status`` is).
"""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from ..db.migrate import MIGRATIONS_DIR, applied_migrations, apply_migrations, available_migrations, connect

WORKFLOW_STATES = ("RESEARCH", "READY_FOR_IMPLEMENTATION", "IMPLEMENTED", "VALIDATED", "APPROVED_DEPLOYED", "BLOCKED")
ROLES = ("CHAMPION", "CHALLENGER", "SHADOW", "RESEARCH", "RETIRED")
SPORTS = ("NFL", "NBA", "NHL", "NCAAFB", "NCAABB")
RECEIPTS_DIR = Path("docs/research/implementations/receipts")
_SHA40 = re.compile(r"^[0-9a-f]{40}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class SyncError(ValueError):
    pass


def _utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# -- git ----------------------------------------------------------------------------------------

def _git(repo: Path, *args: str) -> str | None:
    try:
        out = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def git_state(repo: Path) -> dict:
    head = _git(repo, "rev-parse", "HEAD")
    origin_main = _git(repo, "rev-parse", "--verify", "-q", "origin/main")
    fetch_head = repo / ".git" / "FETCH_HEAD"
    return {
        "head_sha": head,
        "branch": _git(repo, "rev-parse", "--abbrev-ref", "HEAD"),
        "dirty": bool(_git(repo, "status", "--porcelain")) if head else None,
        "origin_main_sha": origin_main,
        "origin_main_is_ancestor": (_git(repo, "merge-base", "--is-ancestor", origin_main, "HEAD") is not None)
        if head and origin_main else None,
        "last_fetch_utc": datetime.fromtimestamp(fetch_head.stat().st_mtime, timezone.utc).replace(microsecond=0).isoformat()
        if fetch_head.exists() else None,
    }


def is_ancestor(repo: Path, sha: str, of: str = "HEAD") -> bool | None:
    if _git(repo, "cat-file", "-e", f"{sha}^{{commit}}") is None:
        return None  # unknown commit (shallow clone or never pushed)
    return _git(repo, "merge-base", "--is-ancestor", sha, of) is not None


# -- database views -----------------------------------------------------------------------------

def _registry_connection(db: Path | None) -> tuple[sqlite3.Connection, str]:
    """The live database read-only, or (no database) the registry built from the code's migrations."""
    if db is not None and Path(db).exists():
        con = sqlite3.connect(Path(db).resolve().as_uri() + "?mode=ro", uri=True)
        con.row_factory = sqlite3.Row
        return con, "DATABASE"
    tmp = Path(tempfile.mkdtemp()) / "registry.sqlite"
    con = connect(tmp)
    apply_migrations(con)
    return con, "CODE_MIGRATIONS_ONLY"


def _has(con, name: str) -> bool:
    return con.execute("SELECT 1 FROM sqlite_master WHERE name=?", (name,)).fetchone() is not None


def current_releases(con) -> list[dict]:
    rows = con.execute(
        """SELECT m.sport, c.release_id, c.role, c.scoring_authority, c.wagering_authorized,
                  m.artifact_status, c.evidence_level, c.effective_from_utc, c.decision_source
           FROM current_release_status c JOIN model_releases m USING (release_id)
           ORDER BY m.sport, c.role, c.release_id""").fetchall()
    return [dict(r) for r in rows]


def migration_state(con) -> dict:
    code = {m.version: (m.name, m.sha256) for m in available_migrations(MIGRATIONS_DIR)}
    applied = {v: (r["name"], r["sha256"]) for v, r in applied_migrations(con).items()}
    return {
        "code_versions": max(code) if code else 0,
        "applied_versions": max(applied) if applied else 0,
        "pending": [f"{v:04d}_{code[v][0]}" for v in sorted(set(code) - set(applied))],
        "unknown_to_code": [f"{v:04d}_{applied[v][0]}" for v in sorted(set(applied) - set(code))],
        "hash_mismatch": [f"{v:04d}" for v in sorted(set(code) & set(applied)) if code[v][1] != applied[v][1]],
    }


def data_snapshot(con) -> dict:
    out: dict = {}
    if _has(con, "market_quotes"):
        cols = {r[1] for r in con.execute("PRAGMA table_info(market_quotes)")}
        tcol = next((c for c in ("snapshot_as_of_utc", "as_of_utc", "captured_utc") if c in cols), None)
        out["market_quotes"] = con.execute("SELECT COUNT(*) FROM market_quotes").fetchone()[0]
        out["quote_cutoff_utc"] = con.execute(f"SELECT MAX({tcol}) FROM market_quotes").fetchone()[0] if tcol else None
    if _has(con, "model_scores"):
        out["model_scores"] = con.execute("SELECT COUNT(*) FROM model_scores").fetchone()[0]
    if _has(con, "md_dataset_version_status"):
        out["modeldata_versions"] = [dict(r) for r in con.execute(
            """SELECT v.dataset_id, v.version_label, v.content_sha256, v.available_from_utc, s.status
               FROM md_dataset_versions v JOIN md_dataset_version_status s USING (version_id)
               ORDER BY v.dataset_id, v.version_label""")]
    if _has(con, "latest_pipeline_runs"):
        out["latest_pipeline_runs"] = [dict(r) for r in con.execute(
            "SELECT sport, slate_date, run_id, validation_status, code_commit, champion_release, "
            "challenger_release, betsheet_sha256 FROM latest_pipeline_runs ORDER BY sport")]
    return out


def preflight(repo: Path, db: Path | None, hash_db: bool = False) -> dict:
    """Record the base of a work session. Read-only; never applies migrations to the live database."""
    con, source = _registry_connection(db)
    try:
        report = {
            "kind": "sync_preflight_v1",
            "created_utc": _utc(),
            "git": git_state(repo),
            "registry_source": source,
            "database": str(db) if source == "DATABASE" else None,
            "database_sha256": sha256_file(Path(db)) if source == "DATABASE" and hash_db else None,
            "migrations": migration_state(con),
            "releases": current_releases(con),
            "data": data_snapshot(con) if source == "DATABASE" else None,
            "open_receipts": [r["receipt_id"] for r in load_receipts(repo) if r["workflow_state"] not in ("APPROVED_DEPLOYED",)],
        }
    finally:
        con.close()
    problems = []
    g, m = report["git"], report["migrations"]
    if g["dirty"]:
        problems.append("working tree has uncommitted changes")
    if g["origin_main_is_ancestor"] is False:
        problems.append("HEAD does not contain origin/main: rebase or merge before work")
    if m["unknown_to_code"]:
        problems.append(f"database has migrations this code lacks: {m['unknown_to_code']}")
    if m["hash_mismatch"]:
        problems.append(f"applied migration files changed: {m['hash_mismatch']}")
    report["problems"] = problems
    report["preflight_id"] = hashlib.sha256(_canonical({k: v for k, v in report.items() if k != "created_utc"}).encode()).hexdigest()[:16]
    return report


# -- receipts -----------------------------------------------------------------------------------

REQUIRED = ("decision_ref", "sport", "release_id", "role", "workflow_state", "base_sha", "implementation_sha",
            "inputs", "parity", "blockers")


def build_receipt(fields: dict, con: sqlite3.Connection, repo: Path | None = None) -> dict:
    """Validate an implementation receipt against the registry. Raises SyncError with every problem."""
    errors = [f"missing field: {k}" for k in REQUIRED if k not in fields]
    if errors:
        raise SyncError("; ".join(errors))
    r = dict(fields)
    if r["sport"] not in SPORTS:
        errors.append(f"sport must be one of {SPORTS}")
    if r["workflow_state"] not in WORKFLOW_STATES:
        errors.append(f"workflow_state must be one of {WORKFLOW_STATES}")
    if r["role"] not in ROLES:
        errors.append(f"role must be one of {ROLES}")
    for k in ("base_sha", "implementation_sha"):
        if not _SHA40.match(str(r[k])):
            errors.append(f"{k} must be a full 40-character Git SHA")
    if not isinstance(r["inputs"], list) or not r["inputs"]:
        errors.append("inputs must list at least one {name, sha256}")
    else:
        for i in r["inputs"]:
            if not _SHA256.match(str(i.get("sha256", ""))):
                errors.append(f"input {i.get('name')!r} needs a SHA-256")
    p = r["parity"]
    if not isinstance(p, dict) or p.get("status") not in ("EXACT", "WITHIN_TOLERANCE", "MISMATCH", "NOT_RUN", "SKIPPED_EXTERNAL_INPUT"):
        errors.append("parity.status must be EXACT, WITHIN_TOLERANCE, MISMATCH, NOT_RUN or SKIPPED_EXTERNAL_INPUT")
    if not isinstance(r["blockers"], list):
        errors.append("blockers must be a list (empty if none)")

    reg = con.execute(
        "SELECT c.role, c.scoring_authority, c.wagering_authorized, m.sport FROM current_release_status c "
        "JOIN model_releases m USING (release_id) WHERE release_id=?", (r["release_id"],)).fetchone()
    r["registry_at_receipt"] = dict(reg) if reg else None
    state = r.get("workflow_state")
    if reg is None and state not in ("RESEARCH", "READY_FOR_IMPLEMENTATION", "BLOCKED"):
        errors.append(f"release {r['release_id']} is not registered; register it (append-only migration) before {state}")
    if reg is not None and reg["sport"] != r["sport"]:
        errors.append(f"release {r['release_id']} is registered for {reg['sport']}, not {r['sport']}")
    if state in ("VALIDATED", "APPROVED_DEPLOYED") and isinstance(p, dict) and p.get("status") not in ("EXACT", "WITHIN_TOLERANCE"):
        errors.append(f"{state} requires parity EXACT or WITHIN_TOLERANCE")
    if state == "APPROVED_DEPLOYED":
        if not r.get("approval_ref"):
            errors.append("APPROVED_DEPLOYED requires approval_ref (dated user decision record)")
        if reg is None or reg["role"] != r["role"]:
            errors.append("APPROVED_DEPLOYED requires the registry to already show this role; "
                          "a receipt never changes authority (append a model_release_status migration first)")
        if r["blockers"]:
            errors.append("APPROVED_DEPLOYED cannot carry open blockers")
    if repo is not None and _SHA40.match(str(r.get("implementation_sha", ""))):
        r["implementation_in_head"] = is_ancestor(repo, r["implementation_sha"])
    if errors:
        raise SyncError("; ".join(errors))
    r.setdefault("recorded_utc", _utc())
    r["kind"] = "implementation_receipt_v1"
    body = {k: v for k, v in r.items() if k not in ("receipt_id", "implementation_in_head")}
    r["receipt_id"] = f"{r['recorded_utc'][:10]}-{r['sport']}-{r['release_id']}-{hashlib.sha256(_canonical(body).encode()).hexdigest()[:8]}"
    return r


def write_receipt(receipt: dict, repo: Path) -> Path:
    """Append-only: a receipt file is never overwritten."""
    d = repo / RECEIPTS_DIR
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{receipt['receipt_id']}.json"
    if path.exists():
        raise SyncError(f"{path} already exists; receipts are append-only")
    stored = {k: v for k, v in receipt.items() if k != "implementation_in_head"}
    path.write_text(json.dumps(stored, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def load_receipts(repo: Path) -> list[dict]:
    d = repo / RECEIPTS_DIR
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(d.glob("*.json"))] if d.exists() else []


# -- reconciliation -----------------------------------------------------------------------------

def reconcile(repo: Path, db: Path | None) -> dict:
    """Registry vs. latest receipt per release vs. Git. Every disagreement is listed, nothing is changed."""
    con, source = _registry_connection(db)
    try:
        releases = current_releases(con)
    finally:
        con.close()
    latest: dict[str, dict] = {}
    for r in load_receipts(repo):
        if r["release_id"] not in latest or r["recorded_utc"] >= latest[r["release_id"]]["recorded_utc"]:
            latest[r["release_id"]] = r
    rows, issues = [], []
    registered = {r["release_id"] for r in releases}
    for rel in releases:
        rc = latest.get(rel["release_id"])
        row = {**{k: rel[k] for k in ("sport", "release_id", "role", "scoring_authority", "wagering_authorized", "artifact_status")},
               "workflow_state": rc["workflow_state"] if rc else "NO_RECEIPT",
               "receipt_id": rc["receipt_id"] if rc else None,
               "implementation_sha": rc["implementation_sha"] if rc else None,
               "implementation_in_head": is_ancestor(repo, rc["implementation_sha"]) if rc else None,
               "parity": rc["parity"]["status"] if rc else None,
               "blockers": rc["blockers"] if rc else []}
        if rc and rc["workflow_state"] == "APPROVED_DEPLOYED" and rc["role"] != rel["role"]:
            issues.append(f"{rel['release_id']}: receipt says deployed as {rc['role']}, registry role is {rel['role']}")
        if rc and rc["workflow_state"] in ("IMPLEMENTED", "VALIDATED", "APPROVED_DEPLOYED") and row["implementation_in_head"] is False:
            issues.append(f"{rel['release_id']}: implementation {rc['implementation_sha'][:10]} is not in HEAD")
        if rel["scoring_authority"] and not rc:
            issues.append(f"{rel['release_id']}: scoring champion has no implementation receipt")
        rows.append(row)
    for rid, rc in latest.items():
        if rid not in registered:
            rows.append({"sport": rc["sport"], "release_id": rid, "role": None, "workflow_state": rc["workflow_state"],
                         "receipt_id": rc["receipt_id"], "blockers": rc["blockers"]})
            issues.append(f"{rid}: receipt for an unregistered release ({rc['workflow_state']})")
    return {"kind": "sync_reconciliation_v1", "created_utc": _utc(), "registry_source": source,
            "git": git_state(repo), "releases": rows, "issues": issues}


def reconcile_markdown(report: dict) -> str:
    lines = [f"# Model release reconciliation — {report['created_utc']}", "",
             f"Git HEAD `{(report['git']['head_sha'] or '')[:12]}` on `{report['git']['branch']}`; registry from {report['registry_source']}.", "",
             "| Sport | Release | Registry role | Scoring | Wagering | Workflow state | Parity | Impl. in HEAD | Blockers |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in report["releases"]:
        lines.append("| {} | `{}` | {} | {} | {} | {} | {} | {} | {} |".format(
            r["sport"], r["release_id"], r.get("role") or "UNREGISTERED", r.get("scoring_authority", ""),
            r.get("wagering_authorized", ""), r["workflow_state"], r.get("parity") or "", r.get("implementation_in_head", ""),
            "; ".join(r.get("blockers") or []) or ""))
    lines += ["", "## Issues", ""] + ([f"- {i}" for i in report["issues"]] or ["- none"])
    return "\n".join(lines) + "\n"
