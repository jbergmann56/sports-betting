"""R4: transfer ChatGPT's Dec 14-18 NHL betsheet runs and Dec 19-22 external captures into the model-data store.

Research only. Nothing is rescored, refit, re-tiered or promoted; V11 (release 0015, CHALLENGER, $0 authorized) is
only used through its own ``sync_state.py archive`` to enroll pregame paper snapshots.

Steps (all against ``--db``; run on a copy of ``gambling.sqlite`` first):
  1. Pin each run as a RESEARCH run with ``gambling.modeldata.nhl_runs.pin_run`` (account guard applies) and
     re-hash it from the store.
  2. Register each external capture file (PuckCast / MomentumNHL rendered pages, NHL score snapshots) as a
     PUBLIC_MARKET source after the same account guard, plus one capture manifest.
  3. Materialize the parent V11 state checkpoint, archive one canonical PREGAME_RESEARCH paper snapshot per date
     where the run completed and its board ingestion time precedes every included puck drop, and register the
     result as a child checkpoint. Quote times were not recorded by these runs, so the ingestion time (an upper
     bound on the observation time) is used as ``observed_utc``.
  4. Write ``R4_TRANSFER_RECEIPT.json`` to ``--work`` and register it.

Usage:
  python scripts/nhl_r4_chatgpt_transfer.py --db COPY.sqlite --src <ChatGPT outputs copy> --v11 <V11 dir>
         --work <empty dir> --parent-state <sha256> [--dry-run]
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from gambling.betsheets.nhl import v11_state  # noqa: E402
from gambling.modeldata import nhl_runs  # noqa: E402
from gambling.modeldata.store import open_store  # noqa: E402

ACTOR = "nhl-r4-transfer"
B1516 = "NHL_BETSHEET_2026-12-15_to_16"
# (run date, label, folder, members or None for the whole folder, canonical scoring dir or None)
RUNS = [
    ("2026-12-14", "ChatGPT Dec 14 betsheet", "NHL_BETSHEET_2026-12-14", None, "scoring-utf8/native"),
    ("2026-12-15", "ChatGPT Dec 15 betsheet", B1516, ["dec15", "scored-15", "schedule-15", "paste-15.txt"],
     "scored-15/native"),
    ("2026-12-16", "ChatGPT Dec 16 board scored Dec 15 evening (superseded by refresh)", B1516,
     ["dec16", "scored-16", "schedule-16", "paste-16.txt"], None),
    ("2026-12-16", "ChatGPT Dec 16 refresh (delivered sheet)", B1516,
     ["refresh16", "NHL_Interactive_Betsheet_Dec15_Dec16.html", "NHL_Betsheet_2026-12-15_to_16.xlsx",
      "NHL_Betsheet_2026-12-15_to_16.xlsx.inspect.ndjson"], "refresh16/run/scoring/native"),
    ("2026-12-17", "ChatGPT Dec 17 betsheet (superseded by update)", "NHL_BETSHEET_2026-12-17", None, None),
    ("2026-12-17", "ChatGPT Dec 17 updated betsheet (delivered sheet)", "NHL_BETSHEET_2026-12-17_UPDATED", None,
     "run/scoring/native"),
    ("2026-12-18", "ChatGPT Dec 18 remaining-slate betsheet", "NHL_BETSHEET_2026-12-18", None, "run/scoring/native"),
]
EXTERNAL = ["NHL_MOMENTUM_20261219_1552", "NHL_PUCKCAST_20261219_1455", "NHL_DEC20_GAMEDAY_0816",
            "NHL_PUCKCAST_20261220_PRELIM_1853", "NHL_PUCKCAST_DEC21_EARLY_0037", "NHL_DEC21_GAMEDAY_CHECK_0556",
            "NHL_DEC21_CHECK_0652_RETRY", "NHL_DEC21_CHECK_0800", "NHL_DEC22_PUCKCAST_20261222T060809Z",
            "NHL_DEC22_EXTERNAL_20261222T060948Z"]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def ts(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def stage_run(src: Path, folder: str, members, dest: Path) -> Path:
    base = src / folder
    if members is None:
        shutil.copytree(base, dest)
    else:
        dest.mkdir(parents=True)
        for m in members:
            p = base / m
            (shutil.copytree if p.is_dir() else shutil.copy2)(p, dest / m)
    return dest


def pregame_check(scoring: Path) -> dict:
    """Status, ingestion time and puck drops of one V11 scoring dir; eligible only if ingestion precedes all."""
    rec = json.loads((scoring / "daily_receipt.json").read_text(encoding="utf-8"))
    intake = json.loads((scoring / "intake" / "receipt.json").read_text(encoding="utf-8"))
    rows = list(csv.DictReader((scoring / "run" / "scored" / "all_scored.csv").open(encoding="utf-8")))
    starts = sorted({r["start_utc"] for r in rows})
    ingested = intake["ingested_utc"]
    ok = (rec.get("status") == "COMPLETE_OFFLINE_RESEARCH" and bool(starts)
          and all(ts(ingested) < ts(s) for s in starts) and intake.get("observed_utc") in (None, ""))
    return {"status": rec.get("status"), "scored_started_utc": rec.get("started_utc"), "ingested_utc": ingested,
            "observed_utc_recorded": intake.get("observed_utc"), "games": intake.get("accepted_games"),
            "rows": len(rows), "first_puck_drop_utc": starts[0] if starts else None,
            "last_puck_drop_utc": starts[-1] if starts else None, "board_raw_sha256": intake.get("raw_sha256"),
            "forecasts_sha256": sha((scoring / "run" / "scored" / "all_scored.csv").read_bytes()), "eligible": ok}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--db", required=True, type=Path)
    ap.add_argument("--src", required=True, type=Path)
    ap.add_argument("--v11", required=True, type=Path)
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("--parent-state", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    a.work.mkdir(parents=True, exist_ok=False)
    receipt = {"format": "nhl-r4-transfer/1", "started_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
               "release_id": nhl_runs.RELEASE_ID, "authorized_stake_usd": 0, "model_promotion": False,
               "parent_state_sha256": a.parent_state, "runs": [], "external": [], "snapshots": []}
    store = None if a.dry_run else open_store(a.db, migrate=False)
    try:
        # 1. runs
        for i, (date, label, folder, members, _canon) in enumerate(RUNS):
            d = stage_run(a.src, folder, members, a.work / "runs" / f"{i}_{date}")
            if a.dry_run:
                r = nhl_runs.dry_run(d, date)
                receipt["runs"].append({"date": date, "label": label, "run_id": r["run_id"],
                                        "files": len(r["pinned"]), "excluded": r["excluded"]})
                continue
            r = nhl_runs.pin_run(store, d, date, label)
            v = nhl_runs.verify_run(store, r["run_id"])
            if v["result"] != "MATCH":
                raise SystemExit(f"verify failed: {r['run_id']}")
            manifest = json.loads(store.read_source(dict((p, s) for p, _, s, _ in store.run_inputs(r["run_id"]))
                                                    [nhl_runs.MANIFEST_NAME]))
            receipt["runs"].append({"date": date, "label": label, "source_folder": folder, "members": members,
                                    **r, "verify": v["result"], "excluded": manifest["excluded_account_files"]})
        # 2. external captures
        for folder in EXTERNAL:
            entry = {"folder": folder, "files": [], "excluded": []}
            for p in sorted((a.src / folder).rglob("*")):
                if not p.is_file():
                    continue
                rel, data = p.relative_to(a.src).as_posix(), p.read_bytes()
                why = nhl_runs.account_reason(rel, data)
                if why:
                    entry["excluded"].append({"path": rel, "reason": why})
                    continue
                if store:
                    store.register_source(data, rel, "PUBLIC_MARKET",
                                          f"ChatGPT NHL external capture (R4 transfer): {rel}", ACTOR)
                entry["files"].append({"path": rel, "sha256": sha(data), "bytes": len(data)})
            cap = a.src / folder / "captures.json"
            if cap.is_file():
                entry["captures"] = json.loads(cap.read_text(encoding="utf-8"))
            receipt["external"].append(entry)
        # 3. paper snapshots
        state = a.work / "state" / "nhl.sqlite"
        state.parent.mkdir()
        dates = sorted({r[0] for r in RUNS})
        if store:
            v11_state.materialize(store, a.parent_state, state)
        for date in dates:
            canon = [r for r in RUNS if r[0] == date and r[4]]
            assert len(canon) == 1, date
            _, label, folder, _, scoring = canon[0]
            chk = pregame_check(a.src / folder / scoring)
            snap = {"date": date, "run_label": label, "scoring_dir": f"{folder}/{scoring}", **chk}
            if chk["eligible"] and store:
                src = (f"ChatGPT V11 run {date} ({label}); board raw sha256 {chk['board_raw_sha256'][:12]}; "
                       f"quote time not recorded, observed_utc = board ingestion {chk['ingested_utc']} (upper bound)")
                scored = a.src / folder / scoring / "run" / "scored"
                # Single-game markets: V11 sync_state takes ML/PL/OU rows only; individual_scored.csv is
                # all_scored.csv without the Grand Salami rows (checked), and runs without GS have only all_scored.
                indiv = scored / ("individual_scored.csv" if (scored / "individual_scored.csv").is_file()
                                  else "all_scored.csv")
                p = subprocess.run([sys.executable, "sync_state.py", "--db", str(state), "archive", "--date", date,
                                    "--forecasts", str(indiv), "--source", src, "--evidence", "PREGAME_RESEARCH",
                                    "--observed-utc", chk["ingested_utc"], "--receipts", str(a.work / "state" / "receipts")],
                                   cwd=a.v11, capture_output=True, text=True)
                if p.returncode:
                    raise SystemExit(f"archive {date} failed: {p.stderr.strip()[-400:]}")
                snap["archive"] = {"forecasts_file": indiv.name, "forecasts_sha256": sha(indiv.read_bytes()),
                                   **json.loads(p.stdout)}
                # Grand Salami: V11 sync_gs (full-slate spec required); a V11 refusal is recorded, not overridden.
                if (scored / "gs_spec.json").is_file() and (scored / "grand_salami.csv").is_file():
                    g = subprocess.run([sys.executable, "sync_gs.py", "--db", str(state), "archive", "--date", date,
                                        "--spec", str(scored / "gs_spec.json"), "--rows", str(scored / "grand_salami.csv"),
                                        "--source", src, "--evidence", "PREGAME_RESEARCH",
                                        "--observed-utc", chk["ingested_utc"]], cwd=a.v11, capture_output=True, text=True)
                    last = (g.stderr.strip().splitlines() or ["?"])[-1]
                    if g.returncode and not last.startswith("ValueError"):
                        raise SystemExit(f"GS archive {date} failed outside V11 validation: {last}")
                    snap["gs_archive"] = json.loads(g.stdout) if g.returncode == 0 else "NOT_ARCHIVED (V11 refused): " + last
                else:
                    snap["gs_archive"] = "NOT_ARCHIVED: run has no Grand Salami spec"
            elif not chk["eligible"]:
                snap["archive"] = "NOT_ARCHIVED: run incomplete or ingestion not before every puck drop"
            receipt["snapshots"].append(snap)
        if store:
            reg = v11_state.register(store, state, ACTOR, a.parent_state)
            receipt["child_state"] = reg
        receipt["unarchivable_dates"] = {"2026-12-11": "no run", "2026-12-12": "no run", "2026-12-13": "no run"}
        receipt["finished_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
        raw = json.dumps(receipt, indent=2, sort_keys=True).encode()
        (a.work / "R4_TRANSFER_RECEIPT.json").write_bytes(raw)
        if store:
            receipt_sha = store.register_source(raw, "R4_TRANSFER_RECEIPT.json", "MODEL_INTERNAL",
                                                "NHL R4 ChatGPT transfer receipt (research only)", ACTOR)
            print(json.dumps({"receipt_sha256": receipt_sha}))
        print(raw.decode())
    finally:
        if store:
            store.con.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
