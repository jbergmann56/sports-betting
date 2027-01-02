"""Read-only NBA evidence inventory; no CLI, fitting, network, or DB writes.

Returns safe aggregate metadata. Private inputs are supplied by the caller.
Never reads account/context sources or calculates wagering returns.
"""
import collections
import csv
import hashlib
import io
import json
from datetime import datetime
from pathlib import Path
import sqlite3
import zipfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def csv_rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def inspect_v414(path):
    """Verify archive pins, receipts, histories and recorded pregame pair times.

    Integrity and locally recorded time ordering do not authenticate clocks,
    quote creation time, training cutoff, or untouched-holdout status.
    """
    root = "platform/live_platform/"
    with zipfile.ZipFile(path) as z:
        pins = json.loads(z.read(root + "RELEASE_PINS.json"))
        for name, sha in pins.items():
            if digest(z.read(root + name)) != sha:
                raise ValueError("Archive release pin mismatch: " + name)
        batches = []
        all_pairs = []
        for name in sorted(z.namelist()):
            if not (name.startswith(root + "runs/") and name.endswith("/PREDICTIONS.csv")):
                continue
            folder = name.rsplit("/", 1)[0]
            rows = csv_rows(z.read(name))
            manifest = json.loads(z.read(folder + "/RUN_MANIFEST.json"))
            receipt = manifest["source_receipt"]
            raw = z.read(root + "receipts/" + receipt["raw_file"])
            if digest(raw) != receipt["sha256"]:
                raise ValueError("Raw receipt hash mismatch")
            history = z.read(folder + "/HISTORY_ASOF.csv")
            history_rows = csv_rows(history)
            if not all(r["history_sha256"] == digest(history) for r in rows):
                raise ValueError("Prediction history hash mismatch")
            groups = collections.defaultdict(dict)
            for r in rows:
                if r["basis"] == "Broad":
                    if r["model"] in groups[r["contract_id"]]:
                        raise ValueError("Duplicate within-batch model/contract")
                    groups[r["contract_id"]][r["model"]] = r
            pairs = [(v["R4 champion"], v["R3 challenger"]) for v in groups.values()
                     if set(v) == {"R4 champion", "R3 challenger"}]
            all_pairs.extend(pairs)
            def pregame(r):
                return (datetime.fromisoformat(r["quote_received_utc"])
                        <= datetime.fromisoformat(r["scored_utc"])
                        < datetime.fromisoformat(r["start_utc"]))
            batches.append(dict(
                batch_id=folder.rsplit("/", 1)[-1], rows=len(rows),
                dates=sorted({r["date"] for r in rows}),
                broad_contract_pairs=len(pairs), games=len({a["game_key"] for a, _ in pairs}),
                recorded_pregame_pairs=sum(pregame(a) and pregame(b) for a, b in pairs),
                history_rows=len(history_rows), history_last=max(r["date"] for r in history_rows),
                raw_response_sha256=receipt["sha256"],
                provider_creation_time_available=bool(receipt.get("provider_quote_creation_time")),
            ))
        return dict(archive_sha256=digest(Path(path).read_bytes()), release_pins_verified=len(pins),
                    batches=batches, total_prediction_rows=sum(b["rows"] for b in batches),
                    batch_contract_pairs=len(all_pairs),
                    unique_games=len({a["game_key"] for a, _ in all_pairs}),
                    distinct_contract_ids=len({a["contract_id"] for a, _ in all_pairs}),
                    certified_oos=False)


def inspect_pinned_runs(path):
    """Read only explicitly allowed model sources; omit account/context files."""
    allowed = {"manifest.json", "forecasts.csv", "forecasts_r3.csv",
               "features_r3.csv", "features_r4.csv", "inputs/capture_quotes.csv"}
    con = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        runs = [dict(r) for r in con.execute(
            "SELECT run_id,input_cutoff_utc FROM md_model_runs WHERE sport='NBA' ORDER BY run_id")]
        verified = 0
        game_union = set()
        results = []
        for run in runs:
            data = {}
            for pin in con.execute("SELECT stage_path,source_sha256 FROM md_run_inputs WHERE run_id=?",
                                   (run["run_id"],)):
                name = pin["stage_path"]
                if name not in allowed and not (name.startswith("inputs/nba_history_through_") and name.endswith(".csv")):
                    continue
                sha = pin["source_sha256"]
                if not sha:
                    raise ValueError("Missing source hash")
                raw = b"".join(r[0] for r in con.execute(
                    "SELECT data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no", (sha,)))
                if digest(raw) != sha:
                    raise ValueError("Pinned source bytes mismatch")
                data[name] = raw
                verified += 1
            m = json.loads(data["manifest.json"])
            r4 = csv_rows(data["forecasts.csv"])
            r3 = csv_rows(data["forecasts_r3.csv"]) if "forecasts_r3.csv" in data else []
            def keys(rows):
                return {(r["Date"], r["Away"], r["Home"]) for r in rows}
            paired = keys(r4) & keys(r3)
            game_union |= paired
            results.append(dict(run_id=run["run_id"], slate_date=m.get("slate_date"),
                                quote_cutoff=run["input_cutoff_utc"], r4_rows=len(r4), r3_rows=len(r3),
                                paired_games=len(paired),
                                r4_only_games=len(keys(r4) - keys(r3)),
                                r3_only_games=len(keys(r3) - keys(r4)),
                                r3_status=m.get("r3_evidence", {}).get("status"),
                                wrapper_status=m.get("validation_status"),
                                history_last=m.get("inputs", {}).get("history", {}).get("last_date")))
        recorded = collections.Counter(r[0] for r in con.execute(
            "SELECT r.status FROM md_run_results r JOIN md_model_runs m USING(run_id) WHERE m.sport='NBA'"))
        return dict(database_sha256=digest(Path(path).read_bytes()), run_count=len(runs),
                    verified_allowed_pins=verified, runs_with_paired_forecasts=sum(r["paired_games"] > 0 for r in results),
                    unique_paired_games=len(game_union), recorded_prior_reproduction_statuses=dict(recorded),
                    runs=results, certified_oos=False)
    finally:
        con.close()
