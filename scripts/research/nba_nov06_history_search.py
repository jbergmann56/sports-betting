"""Read-only N25-02 source-metadata search. Never reads source payloads."""
import hashlib
import json
import re
import sqlite3
from pathlib import Path

PIN = "0e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f"
TARGET = "NBA_R4_history_through_20261105.csv"


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def exact(value):
    return (value or "").replace("\\", "/").split("/")[-1].casefold() == TARGET.casefold()


def nearby(value):
    name = (value or "").casefold()
    compact = re.sub(r"[-_]", "", name)
    return "nba" in name and "histor" in name and any(
        day in compact for day in ["20261105", "20261106"])


def selected(value):
    value = (value or "").casefold()
    return "nba" in value and "histor" in value


def query(path):
    c = sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    try:
        c.execute("PRAGMA query_only=ON")
        check(c.execute("PRAGMA query_only").fetchone()[0] == 1, "query_only")
        source_sql = """select sha256, original_name, parent_sha256, parent_member_path,
        bytes, chunk_count from md_source_files where
        (lower(original_name) like '%nba%' or lower(parent_member_path) like '%nba%')
        and (lower(original_name) like '%histor%' or lower(parent_member_path) like '%histor%')
        order by sha256"""
        sources = [dict(r) for r in c.execute(source_sql)]
        legacy = [dict(r) for r in c.execute("""select batch_id,source_name,file_sha256,
        source_library_id from source_files where lower(source_name) like '%nba%'
        and lower(source_name) like '%histor%' order by batch_id,source_name,file_sha256""")]
        inputs = [dict(r) for r in c.execute("""select i.run_id,i.stage_path,i.source_sha256
        from md_run_inputs i join md_model_runs r on r.run_id=i.run_id
        where r.sport='NBA' and (lower(i.stage_path) like '%histor%'
        or i.stage_path like '%20261106%' or i.stage_path like '%2026-11-06%')
        order by i.run_id,i.stage_path,i.source_sha256""")]
        history_inputs = [r for r in inputs if selected(r["stage_path"])]
        references = {}
        for r in history_inputs:
            key = (r["stage_path"], r["source_sha256"])
            references[key] = references.get(key, 0)+1
        paths = [dict(stage_path=p, sha256=s, references=n)
                 for (p,s),n in sorted(references.items())]
        hashes = sorted({r["sha256"] for r in sources} |
                        {r["source_sha256"] for r in history_inputs})
        storage = []
        for h in hashes:
            registered = [dict(r) for r in c.execute("""select original_name,bytes,
            chunk_count,parent_sha256,parent_member_path from md_source_files
            where sha256=?""", (h,))]
            actual = c.execute("""select count(*),coalesce(sum(length(data)),0)
            from md_source_file_chunks where sha256=?""", (h,)).fetchone()
            storage.append(dict(sha256=h, registrations=registered,
                                stored_chunks=actual[0], stored_bytes=actual[1],
                                lengths_match=bool(registered) and all(
                                    r["bytes"]==actual[1] and r["chunk_count"]==actual[0]
                                    for r in registered)))
        exact_sources = [r for r in sources if exact(r["original_name"]) or exact(r["parent_member_path"])]
        exact_legacy = [r for r in legacy if exact(r["source_name"])]
        exact_inputs = [r for r in inputs if exact(r["stage_path"])]
        near = [r for r in sources if nearby(r["original_name"]) or nearby(r["parent_member_path"])]
        near_inputs = [r for r in inputs if nearby(r["stage_path"])]
        return dict(database_sha256=PIN, target=TARGET,
                    exact_source_matches=len(exact_sources),
                    exact_legacy_matches=len(exact_legacy),exact_run_input_matches=len(exact_inputs),
                    nearby_source_matches=len(near), nearby_run_input_matches=len(near_inputs),
                    nba_named_history_sources=len(sources),legacy_nba_history_sources=len(legacy),
                    nba_history_run_references=len(history_inputs),
                    nba_runs_with_history=len({r["run_id"] for r in history_inputs}),
                    path_hash_groups=paths, storage=storage,
                    referenced_history_hashes=len({r["source_sha256"] for r in history_inputs}),
                    all_selected_hashes=len(storage),
                    complete_retained_hashes=sum(r["lengths_match"] for r in storage),
                    payload_bytes_read=0, new_forecasts_reproduced=0,new_games_admitted=0,
                    new_certified_oos_games=0)
    finally:
        c.close()


def validate(path):
    check(sha(path)==PIN, "database fingerprint")
    result = query(path)
    check(result==query(path), "deterministic replay")
    check(sha(path)==PIN, "database unchanged")
    positives = [
        exact(TARGET),exact("inputs/"+TARGET),exact("inputs\\"+TARGET.lower()),
        nearby("inputs/nba_history_through_2026-11-05.csv"),
        nearby("NBA_history_through_20261106.csv"),
    ]
    negatives = [
        exact(TARGET+".bak"), exact("prefix"+TARGET),
        nearby("nfl_history_through_20261105.csv"),
        nearby("NBA_history_through_20261127.csv"),
        nearby("NBA_forecasts_20261106.csv"),
        exact(None), nearby(None),
    ]
    check(all(positives) and not any(negatives), "filename fixtures")
    result["validation"] = dict(deterministic=True,database_unchanged=True,
                               positive_filename_checks=len(positives),
                               negative_filename_checks=len(negatives))
    return result
