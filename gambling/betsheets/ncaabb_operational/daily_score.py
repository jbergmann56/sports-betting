"""Shared NCAABB daily research board for the 2027 season.

Verifies pinned releases and Phase 1 receipts, builds same-date features, replays
both frozen scorers and exports one checked delivery. Every mode is research only:
archive replays an earlier day, official live intake stays blocked and inferred
evaluates pregame eligibility as of an explicit cutoff. No odds are requested and
no mode grants production use or wager authorization.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path, PurePosixPath

import replay_board
from bovada_paste import parse
from intake import CHICAGO, SHA256, check_sources, parse_time

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
# Standalone script: sibling modules import by bare name, shared code by absolute ``gambling.*``.
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
SHARED = REPO / "gambling" / "betsheets" / "ncaabb"
PUBLICATION = "publication"
PINS = HERE / "phase4_pins.json"
SEASON = 2027
SEASON_START = date(2026, 11, 1)
MODES = ("inferred", "archive", "official")
V4_SCORER = "run28/research_adapter/score_ncaabb_v4.py"
V4_MODEL = "run28/legacy_models/ncaabb_v4/NCAABB_V4_PRODUCTION_CANDIDATE.joblib"
V5_SCORER = "overlay/run28/v5/score_ncaabb_v5_research_portable.py"
PRIOR = "run28/source_captures/NCAABB_20261126_USER_PASTE/prior_2026_ratings.csv"
REQUIRED_PINS = (V4_SCORER, V4_MODEL, V5_SCORER, PRIOR)
# Anything Python could import or unpickle from the model root must be pinned.
EXECUTABLE = frozenset(
    (".py", ".pyc", ".pyo", ".pyd", ".pth", ".so", ".dll")
    + (".joblib", ".pkl", ".pickle")
)
REFERENCE_KEYS = (
    "game_id",
    "espn_game_id",
    "game_date",
    "tip",
    "start_time_utc",
    "away_team",
    "home_team",
    "neutral_site",
    "season_week",
    "block_reason",
)
OFFICIAL_BLOCK = "Official live features uncertified"
ARCHIVE_BLOCK = "Week 8 features uncertified"
STATUSES = (
    "RESEARCH ONLY",
    "BLOCKED - ",
    "UNSCORED - ",
    "NOT OFFERED",
    "NOT EVALUATED BY MODEL",
)
CODE = (
    "daily_score.py",
    "daily_features.py",
    "replay_board.py",
    "receipts.py",
    "intake.py",
    "bovada_paste.py",
    "export_board.py",
    "delivery.py",
    "cash_cohorts.py",
    "comparison_input.py",
    "build_workbook.mjs",
)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _unique(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(f"Duplicate JSON key {key!r}")
        out[key] = value
    return out


@contextmanager
def no_bytecode():
    """Keep scorer subprocesses from writing unpinned ``__pycache__`` into the root."""
    previous = os.environ.get("PYTHONDONTWRITEBYTECODE")
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop("PYTHONDONTWRITEBYTECODE", None)
        else:
            os.environ["PYTHONDONTWRITEBYTECODE"] = previous


def load_json(path):
    text = Path(path).read_text(encoding="utf-8-sig")
    return json.loads(text, object_pairs_hook=_unique)


def check_day(day):
    if not isinstance(day, date) or isinstance(day, datetime):
        raise ValueError("day must be a datetime.date")
    if day.year + (day.month >= 7) != SEASON or day < SEASON_START:
        raise ValueError(f"Only the {SEASON} season from {SEASON_START} is supported")


def parse_cutoff(raw, now):
    cutoff = parse_time(raw, "cutoff")
    if cutoff > now:
        raise ValueError(f"Cutoff {cutoff.isoformat()} is after now {now.isoformat()}")
    return cutoff


def verify_pins(root, pins_path=None):
    """Check every pinned release file and reject unpinned executable content."""
    pins = load_json(pins_path or PINS)
    if not isinstance(pins, dict) or not pins:
        raise ValueError("Release pins must be a nonempty mapping")
    root = Path(root).resolve()
    for rel, digest in pins.items():
        path = PurePosixPath(rel)
        if (
            "\\" in rel
            or path.is_absolute()
            or ".." in path.parts
            or str(path) != rel
            or ":" in rel
        ):
            raise ValueError(f"Invalid pinned path {rel!r}")
        if not isinstance(digest, str) or not SHA256.match(digest):
            raise ValueError(f"{rel}: sha256 must be 64 lowercase hex characters")
        target = root / rel
        if not target.is_file() or not target.resolve().is_relative_to(root):
            raise ValueError(f"Pinned release file missing: {rel}")
        if sha(target) != digest:
            raise ValueError(f"Pinned release mismatch: {rel}")
    missing = [rel for rel in REQUIRED_PINS if rel not in pins]
    if missing:
        raise ValueError(f"Required release pins missing: {missing}")
    for path in root.rglob("*"):
        if path.suffix.lower() in EXECUTABLE and path.is_file():
            rel = path.relative_to(root).as_posix()
            if rel not in pins:
                raise ValueError(f"Unpinned executable content in model root: {rel}")
    return dict(sorted(pins.items()))


def required_receipts(day, *, next_day=True):
    """Every daily receipt from the season start through ``day`` plus T-Rank.

    The next-day receipt is required unless ``next_day`` is false; only archive
    replays may omit it, matching ``intake.check_sources``.
    """
    days = (day - SEASON_START).days + (2 if next_day else 1)
    return [
        (SEASON_START + timedelta(days=n)).strftime("%Y%m%d") + ".json"
        for n in range(days)
    ] + ["trank.json"]


def verify_receipts(sources, day, cutoff, mode, now):
    """Return the manifest digest and receipt digests; every capture is <= cutoff."""
    sources = Path(sources)
    manifest = load_json(sources / "manifest.json")
    if mode == "inferred":
        if cutoff.astimezone(CHICAGO).date() != day:
            raise ValueError("Inferred cutoff must fall on the slate date in CT")
        check_sources(manifest, now=cutoff, day=day, archive=False)
    else:
        check_sources(manifest, now=now, day=day, archive=mode == "archive")
    receipts = {}
    for entry in manifest:
        name = entry["file"]
        if Path(name).name != name:
            raise ValueError(f"Receipt name must be a plain file name: {name!r}")
        if parse_time(entry["captured"], f"{name} captured") > cutoff:
            raise ValueError(f"{name}: captured after cutoff {cutoff.isoformat()}")
        path = sources / name
        if not path.is_file() or sha(path) != entry["sha256"]:
            raise ValueError(f"Missing or changed receipt {name}")
        receipts[name] = entry["sha256"]
    needed = required_receipts(day, next_day=mode != "archive")
    missing = [name for name in needed if name not in receipts]
    if missing:
        raise ValueError(f"Missing season receipts: {missing}")
    return sha(sources / "manifest.json"), receipts


def prepare(rows, day, mode):
    """Check uniform builder rows and apply mode blocks before any scoring."""
    if not isinstance(rows, list) or not rows:
        raise ValueError("Feature builder returned no rows")
    if not all(isinstance(r, dict) for r in rows):
        raise ValueError("Feature builder returned no rows")
    fields = list(rows[0])
    missing = [key for key in REFERENCE_KEYS if key not in fields]
    if missing:
        raise ValueError(f"Feature rows missing keys: {missing}")
    if any(list(r) != fields for r in rows):
        raise ValueError("Feature rows are not uniform")
    out = []
    for row in rows:
        row = {k: "" if v is None else v for k, v in row.items()}
        if row["game_date"] != day.isoformat():
            raise ValueError("Feature row outside the slate date")
        reason = str(row["block_reason"])
        if mode == "official":
            reason = reason or OFFICIAL_BLOCK
        elif mode == "archive" and not 1 <= int(str(row["season_week"])) < 8:
            reason = reason or ARCHIVE_BLOCK
        row["block_reason"] = reason
        out.append(row)
    return fields, out


def export(
    run_dir, output, history, *, retrospective=None, payload_only=False, previous=None
):
    cmd = [
        sys.executable,
        str(HERE / "export_board.py"),
        str(run_dir),
        "--data-root",
        str(REPO / "data"),
        "--ncaabb-history",
        str(history),
        "--output",
        str(output),
    ]
    if retrospective:
        cmd += ["--retrospective", str(retrospective)]
    if previous:
        cmd += ["--previous", str(previous)]
    if payload_only:
        cmd.append("--payload-only")
    subprocess.run(cmd, check=True)


def verify_delivery(output, report, payload_only):
    """Check the delivered files, honest labels and the one cash snapshot used."""
    manifest_path = output.with_suffix(".manifest.json")
    manifest = load_json(manifest_path)
    expected = {output.with_suffix(e).name for e in (".json", ".positive.csv", ".html")}
    if not payload_only:
        expected.add(output.name)
    if set(manifest["files"]) != expected:
        raise ValueError("Unexpected delivery file set")
    for name, digest in manifest["files"].items():
        if sha(output.parent / name) != digest:
            raise ValueError(f"Delivered file changed: {name}")
    payload = load_json(output.with_suffix(".json"))
    rows = payload["allContracts"]
    if (
        payload["revision"] != manifest["revision"]
        or payload["status"] != "RESEARCH ONLY"
        or payload["runMode"] != report["mode"]
        or len(rows) != report["expected_export_rows"]
    ):
        raise ValueError("Delivery revision, labels or inventory mismatch")
    if any(not str(r[15]).startswith(STATUSES) for r in rows):
        raise ValueError("Unexpected contract status")
    if not report["eligible"] and (
        payload["positiveSignals"] or any(r[11] is not None for r in rows)
    ):
        raise ValueError("Blocked board produced scores")
    coverage = payload.get("cashCoverage") or {}
    if not coverage.get("fingerprint"):
        raise ValueError("Cash history fingerprint missing")
    return dict(
        revision=payload["revision"],
        manifest_sha256=sha(manifest_path),
        files=manifest["files"],
        cash=dict(
            fingerprint=coverage["fingerprint"],
            account_run=coverage["dq"],
            as_of=payload["cashAsOf"],
            cutoff=coverage["cutoff"],
        ),
    )


def shared_code():
    """SHA-256 of every shared NCAABB betsheet module (not tests) used by publication."""
    return {
        p.relative_to(REPO).as_posix(): sha(p)
        for p in sorted(SHARED.glob("*.py"))
        if not p.name.startswith("test_")
    }


def engine_digest(root):
    """Hashes of the V4 files selected from ``root`` plus the shared engine, renderer and template.

    The same shape the capture route records in its manifest. Pins stay the authority; this only
    records what was run. A helper absent from the root is recorded as ``None``, not invented.
    """
    from gambling.models.ncaabb import v4_engine

    root = Path(root)
    return {
        "profile": "research",
        **v4_engine.describe(root / V4_SCORER, root / V4_MODEL),
        **v4_engine.describe_render(),
    }


def publish_shared(out, output, delivery, run_id, subtitle, payload_only, previous=None):
    """Publish the verified board once through the same shared call the live route uses.

    Only ``board.json`` (re-hashed against the verified delivery manifest) and the run's
    ``board.csv`` are read; nothing is refetched and no model or quote is touched. The optional
    manual ``previous`` positive CSV is forwarded to the translation, which keys it like delivery.
    """
    from gambling.betsheets.ncaabb.from_research import translate
    from gambling.betsheets.ncaabb.publish import publish

    board_json = output.with_suffix(".json")
    raw = board_json.read_bytes()
    if hashlib.sha256(raw).hexdigest() != delivery["files"].get(board_json.name):
        raise ValueError("board.json changed after delivery verification")
    board_csv = out / "run" / "board.csv"
    payload = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique)
    rows = translate(payload, board_csv, previous=previous) if previous else translate(payload, board_csv)
    folder = out / PUBLICATION
    folder.mkdir()
    result = publish(
        folder, rows, features_csv=board_csv, run_id=run_id, subtitle=subtitle,
        payload_only=payload_only,
    )
    return dict(
        dir=PUBLICATION,
        rows=len(rows),
        board_json=sha(board_json),
        board_csv=sha(board_csv),
        result=json.loads(json.dumps(result, default=str)),
        files={
            p.relative_to(out).as_posix(): sha(p)
            for p in sorted(folder.rglob("*"))
            if p.is_file()
        },
        code=shared_code(),
    )


def run(
    day,
    mode,
    paste,
    sources,
    cutoff,
    root,
    out,
    history,
    *,
    retrospective=None,
    payload_only=False,
    previous=None,
):
    started = datetime.now(timezone.utc)
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    check_day(day)
    cutoff = parse_cutoff(cutoff, started)
    paste, sources, root, out = map(Path, (paste, sources, root, out))
    if out.exists():
        raise ValueError("Output folder must be new")
    releases = verify_pins(root)
    manifest_sha, receipts = verify_receipts(sources, day, cutoff, mode, started)
    paste_bytes = paste.read_bytes()
    quotes = parse(paste_bytes.decode("utf-8-sig"))

    import daily_features

    # Inferred replays evaluate receipts as of the explicit cutoff, not the wall clock.
    as_of = cutoff if mode == "inferred" else None
    clock = {"now": as_of} if as_of else {}
    features = daily_features.build(day, quotes, sources, root / PRIOR, mode, **clock)
    fields, rows = prepare(features, day, mode)
    out.mkdir(parents=True)
    reference = out / "reference.csv"
    replay_board.write(reference, rows, fields)
    with no_bytecode():
        report = replay_board.run(
            paste,
            reference,
            day.isoformat(),
            root,
            out / "run",
            sources=sources,
            archive=mode == "archive",
            as_of=as_of,
        )
    archived = report["source_archive"]
    if (
        archived["paste"]["sha256"] != hashlib.sha256(paste_bytes).hexdigest()
        or archived["feature_reference"]["sha256"] != sha(reference)
    ):
        raise ValueError("Paste or reference changed during replay")
    if report["authorization"] != "RESEARCH_ONLY" or report["model_retraining"]:
        raise ValueError("Replay must remain research only")
    if mode == "official" and report["eligible"]:
        raise ValueError("Official live board must remain blocked")
    if verify_pins(root) != releases or sha(sources / "manifest.json") != manifest_sha:
        raise ValueError("Releases or receipts changed during run")
    output = out / "board.xlsx"
    export(
        out / "run",
        output,
        history,
        retrospective=retrospective,
        payload_only=payload_only,
        previous=previous,
    )
    delivery = verify_delivery(output, report, payload_only)
    shutil.copyfile(PINS, out / PINS.name)
    run_id = "NCAABB-" + day.isoformat() + "-" + mode + "-" + started.strftime("%Y%m%dT%H%M%SZ")
    publication = publish_shared(
        out, output, delivery, run_id,
        "NCAABB " + day.isoformat() + " - " + report["mode"] + " (research only)",
        payload_only,
        previous=previous,
    )
    optional = {"retrospective": retrospective, "previous": previous}
    record = dict(
        schema="ncaabb-daily-v1",
        day=day.isoformat(),
        season=SEASON,
        mode=mode,
        run_mode=report["mode"],
        cutoff=cutoff.isoformat(),
        started_at=started.isoformat(),
        authorization="RESEARCH_ONLY",
        production_eligible=False,
        quote_timing="unverified",
        inputs=dict(
            paste=hashlib.sha256(paste_bytes).hexdigest(),
            manifest=manifest_sha,
            receipts=receipts,
            pins=sha(PINS),
            history_config=sha(history),
            reference=sha(reference),
            report=sha(out / "run" / "report.json"),
            **{k: sha(v) for k, v in optional.items() if v},
        ),
        releases=releases,
        engine=engine_digest(root),
        code={name: sha(HERE / name) for name in CODE if (HERE / name).is_file()},
        events=report["events"],
        eligible=report["eligible"],
        blocked=report["blocked"],
        delivery=delivery,
        publication=publication,
        payload_only=payload_only,
    )
    record["finished_at"] = datetime.now(timezone.utc).isoformat()
    (out / "daily.json").write_text(json.dumps(record, indent=2), encoding="utf8")
    return record


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--day", required=True, type=date.fromisoformat)
    p.add_argument("--mode", required=True, choices=MODES)
    p.add_argument("--paste", required=True, type=Path)
    p.add_argument("--sources", required=True, type=Path)
    p.add_argument("--cutoff", required=True)
    p.add_argument("--root", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--ncaabb-history", required=True, type=Path)
    p.add_argument("--retrospective", type=Path)
    p.add_argument("--payload-only", action="store_true")
    p.add_argument("--previous", type=Path)
    a = p.parse_args(argv)
    record = run(
        a.day,
        a.mode,
        a.paste,
        a.sources,
        a.cutoff,
        a.root,
        a.out,
        a.ncaabb_history,
        retrospective=a.retrospective,
        payload_only=a.payload_only,
        previous=a.previous,
    )
    keys = ("day", "mode", "run_mode", "events", "eligible", "authorization")
    summary = {k: record[k] for k in keys}
    print(json.dumps(summary | {"revision": record["delivery"]["revision"]}))


if __name__ == "__main__":
    main()
