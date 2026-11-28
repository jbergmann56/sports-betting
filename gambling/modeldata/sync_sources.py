"""Synchronize reviewed, hash-pinned CSV research datasets to the existing modeldata store.

No recursive discovery/import, no account exports, no release/status promotion.
All new dataset versions are STAGED; separate review is required to publish.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sqlite3
import zipfile
from contextlib import closing
from pathlib import Path, PurePosixPath

from gambling.modeldata.store import Store, open_store, guard_columns


def sha(data):
    return hashlib.sha256(data).hexdigest()


def safe_relative(name):
    p = PurePosixPath(name)
    if p.is_absolute() or ".." in p.parts or "\\" in name or ":" in name:
        raise ValueError(f"unsafe relative path: {name}")
    return p


def load_plan(path):
    p = json.loads(Path(path).read_text(encoding="utf-8"))
    if p["format"] != "modeldata-dataset-sync/1":
        raise ValueError("unsupported plan")
    seen = set()
    for item in p["datasets"]:
        key = (item["dataset"], item["label"])
        if key in seen or item["sport"] not in {"NBA","NHL","NFL","NCAABB","NCAAFB"}:
            raise ValueError("duplicate or unsupported dataset")
        seen.add(key)
        safe_relative(item["archive"])
        safe_relative(item["member"])
        if not item["member"].endswith(".csv"):
            raise ValueError("only reviewed CSV dataset members are accepted")
        if item["domain"] not in {"games","results","odds","ratings","features","predictions","evaluations","reference","replay_input"}:
            raise ValueError("unsupported dataset domain")
        if item["sensitivity"] not in {"PUBLIC_MARKET","MODEL_INTERNAL","CONTAINS_USER_OBSERVATION_FLAGS"}:
            raise ValueError("unsupported sensitivity")
    return p


def preflight(plan, source_dir):
    payloads, missing, conflicts = [], [], []
    root = Path(source_dir).resolve()
    for item in plan["datasets"]:
        path = (root / safe_relative(item["archive"])).resolve()
        try:
            if not path.is_relative_to(root):
                raise ValueError("archive escapes source directory")
            if not path.is_file():
                missing.append(item["archive"])
                continue
            raw = path.read_bytes()
            if sha(raw) != item["archive_sha256"]:
                raise ValueError("archive checksum mismatch")
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                if z.namelist().count(item["member"]) != 1:
                    raise ValueError("missing or duplicated archive member")
                data = z.read(item["member"])
            if sha(data) != item["sha256"]:
                raise ValueError("member checksum mismatch")
            reader = csv.reader(io.StringIO(data.decode("utf-8"), newline=""))
            columns = next(reader)
            if len(set(columns)) != len(columns):
                raise ValueError("duplicate CSV columns")
            guard_columns(columns, item["sensitivity"])
            if any(c.lower() in {"actual_pnl_usd", "actual_segment_pnl_usd", "actual_stake_usd"} for c in columns):
                raise ValueError("actual cash fields require separate review")
            rows = 0
            for row in reader:
                if len(row) != len(columns):
                    raise ValueError("ragged CSV")
                rows += 1
            if rows != item["rows"] or len(columns) != item["columns"]:
                raise ValueError("CSV dimension mismatch")
            payloads.append((item, data))
        except (ValueError, KeyError, UnicodeError, csv.Error, zipfile.BadZipFile, RuntimeError, StopIteration) as e:
            conflicts.append({"dataset": item["dataset"], "reason": str(e)})
    return payloads, sorted(set(missing)), conflicts


def status(store, plan):
    rows = []
    for item in plan["datasets"]:
        version = store.fetchone("SELECT version_id,source_sha256 FROM md_dataset_versions WHERE dataset_id=? AND version_label=?",
                                 (item["dataset"], item["label"]))
        source = store.fetchone("SELECT sha256 FROM md_source_files WHERE sha256=?", (item["sha256"],))
        state = "MISSING"
        if version and version[1] != item["sha256"]:
            state = "CONFLICT"
        elif source:
            try:
                store.read_source(item["sha256"])
                if version:
                    if not store.verify_version(version[0])["lossless"]:
                        raise ValueError("dataset row verification failed")
                    state = "VERIFIED_" + str(store.status(version[0]))
                else:
                    state = "SOURCE_ONLY"
            except (RuntimeError, ValueError):
                state = "CONFLICT"
        elif version:
            state = "CONFLICT"
        rows.append({"dataset":item["dataset"],"label":item["label"],"sport":item["sport"],"status":state})
    return rows


def apply(store, payloads, actor):
    if not actor.strip():
        raise ValueError("actor required")
    result = {"new":[], "duplicates":[], "checksum_verified":[], "model_promotion":False}
    with store.tx():
        for item, data in payloads:
            existing = store.fetchone("SELECT domain,sport FROM md_datasets WHERE dataset_id=?", (item["dataset"],))
            if existing and tuple(existing) != (item["domain"], item["sport"]):
                raise ValueError("dataset identity conflict")
            prior = store.fetchone("SELECT version_id,source_sha256 FROM md_dataset_versions WHERE dataset_id=? AND version_label=?",
                                   (item["dataset"],item["label"]))
            if prior and prior[1] != item["sha256"]:
                raise ValueError("dataset version conflict")
            prior_source = store.fetchone("SELECT sensitivity FROM md_source_files WHERE sha256=?", (item["sha256"],))
            if prior_source and prior_source[0] != item["sensitivity"]:
                raise ValueError("source sensitivity conflict")
            digest = store.register_source(data,item["member"],item["sensitivity"],
                       f'{item["archive"]} sha256={item["archive_sha256"]}; member={item["member"]}',actor)
            if digest != item["sha256"] or store.read_source(digest) != data:
                raise ValueError("source readback mismatch")
            store.ensure_dataset(item["dataset"],item["domain"],item["sport"],item["description"])
            vid = store.import_version(item["dataset"],item["label"],digest,"csv",actor)
            if not store.verify_version(vid)["lossless"]:
                raise ValueError("dataset verification failed")
            state = store.status(vid)
            if not prior and state != "STAGED":
                raise ValueError("new imports must remain STAGED")
            result["duplicates" if prior else "new"].append({"dataset":item["dataset"],"version_id":vid,"status":state})
            result["checksum_verified"].append(digest)
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db",required=True,type=Path)
    ap.add_argument("--plan",required=True,type=Path)
    ap.add_argument("--source-dir",type=Path)
    ap.add_argument("--actor",default="dataset-sync")
    ap.add_argument("--apply",action="store_true",help="Explicitly write staged versions; otherwise read-only audit")
    a = ap.parse_args()
    if not a.db.is_file():
        ap.error("existing migrated local SQLite required")
    plan = load_plan(a.plan)
    with closing(sqlite3.connect(a.db.resolve().as_uri()+"?mode=ro",uri=True)) as con:
        before = status(Store(con),plan)
    report = {"before":before,"files_found":0,"new":[],"duplicates":[],"missing_dependencies":[],
              "conflicts":[],"checksum_verified":[],"model_promotion":False,"applied":False}
    if a.apply and not a.source_dir:
        ap.error("--apply requires --source-dir")
    if a.source_dir:
        payloads, missing, conflicts = preflight(plan,a.source_dir)
        report.update(files_found=len(payloads),missing_dependencies=missing,conflicts=conflicts,
                      checksum_verified=[i["sha256"] for i,_ in payloads])
    else:
        payloads = []
    if any(r["status"]=="CONFLICT" for r in before):
        report["conflicts"].append({"reason":"existing database source/version conflict"})
    if a.apply and not report["conflicts"] and not report["missing_dependencies"]:
        store = open_store(a.db,migrate=False)
        try:
            report.update(apply(store,payloads,a.actor),applied=True)
            report["after"] = status(store,plan)
        except (ValueError,RuntimeError,sqlite3.Error) as e:
            report["conflicts"].append({"reason":str(e)})
        finally:
            store.con.close()
    observed = report.get("after", before)
    report["all_plan_versions_verified"] = all(r["status"].startswith("VERIFIED_") for r in observed)
    print(json.dumps(report,indent=2))
    if report["conflicts"] or report["missing_dependencies"]:
        return 1
    return 0 if report["all_plan_versions_verified"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
