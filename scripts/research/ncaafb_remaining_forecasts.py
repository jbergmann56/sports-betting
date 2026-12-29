"""Characterize unresolved forecasts and join a pinned saved score pool retrospectively."""
import ast
import hashlib
import io
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile
from zoneinfo import ZoneInfo
from scripts.research.ncaafb_october_score_links import parse, match
from scripts.research.ncaafb_repaired_label_coverage import index, key, resolve, number
from scripts.research.ncaafb_score_provenance import bind_overlay, overlay_score, check


def normalize(text, aliases):
    value = re.sub("[^a-z0-9]", "", unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower())
    return aliases.get(value, value)


def select_event(candidates, original_dates):
    ids = {r["game_id"] for r in candidates}
    if not ids:
        return "missing_event", None
    if len(ids) != 1:
        return "ambiguous_event", None
    values = {(r["away_points"], r["home_points"], r["start_date"]) for r in candidates}
    if len(values) != 1:
        return "conflicting_event", None
    row = candidates[0]
    if row["completed"].lower() != "true":
        return "not_final", None
    a, h = number(row["away_points"]), number(row["home_points"])
    if a is None or h is None or a < 0 or h < 0 or a != int(a) or h != int(h):
        return "invalid_score", None
    date = datetime.fromisoformat(row["start_date"].replace("Z", "+00:00")).astimezone(ZoneInfo("America/Chicago")).strftime("%m/%d/%Y")
    known = {datetime.strptime(d, "%m/%d/%Y").strftime("%m/%d/%Y") for d in original_dates if d}
    if known and known != {date}:
        return "date_conflict", None
    return "source_pool_linked", (a, h)


def main(root):
    hashes = {}
    def data(path):
        b = path.read_bytes()
        hashes[path.name] = hashlib.sha256(b).hexdigest()
        return b
    base = root / "recovered/Gambling"
    old = parse(data(base / "NCAAFB_DB_CLEAN_2025_SCORES_UPDATED.csv"))
    final = parse(data(base / "NCAAFB_DB_MASTER_FINAL_AUDITED_2026.csv"))
    with ZipFile(io.BytesIO(data(root / "overlay/NCAAFB_HISTORICAL_FIXTURE_RECONCILIATION_20261118.zip"))) as z:
        links = bind_overlay(parse(z.read("inputs/02-NCAAFB_DB_CLEAN-3-.csv")), old, parse(z.read("output/SOURCE_ROW_FINAL_SCORE_CROSSWALK.csv")))
        source = z.read("sources/sdv2024.csv")
        pins = json.loads(z.read("output/SOURCE_HASHES.json"))
        check(hashlib.sha256(source).hexdigest() == pins["sources/sdv2024.csv"], "score source pin")
        meta_raw = z.read("sources/sdv2024.meta.json")
        check(hashlib.sha256(meta_raw).hexdigest() == pins["sources/sdv2024.meta.json"], "metadata pin")
        meta = json.loads(meta_raw)
        tree = ast.parse(z.read("reconcile.py").decode())
        aliases = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                       and any(isinstance(t, ast.Name) and t.id == "ALIASES" for t in n.targets))
    source_rows = parse(source)
    hashes["sources/sdv2024.csv"] = hashlib.sha256(source).hexdigest()
    with ZipFile(io.BytesIO(data(root / "overlay/Gambling/NCAAFB_LATE_SEASON_CALIBRATION_RECONCILIATION_20261023.zip"))) as z:
        table, audit, features = [parse(z.read(n)) for n in ("recovered_2024_scores_sources.csv", "game_grade_audit.csv", "source_features.csv")]
    io_, if_ = index(old), index(final)
    source_index = defaultdict(list)
    for s in source_rows:
        source_index[(s["season"], normalize(s["away_team"], aliases), normalize(s["home_team"], aliases))].append(s)
    targets, seen = [], set()
    for phase, years in (("EARLY", ("2022", "2024")), ("LATE", ("2021", "2022", "2024"))):
        forecasts = parse(data(base / f"FINAL_{phase}_PROSPECTIVE_AUDIT.csv"))
        for r in forecasts:
            sig = tuple(r[k] for k in ("game_key", "side", "Away Line", "prob", "return"))
            if r["test_year"] not in years or sig in seen:
                continue
            seen.add(sig)
            if resolve(io_, r)[0] == "unique" or resolve(if_, r)[0] == "unique" or overlay_score(old, r, links)[0] == "linked":
                continue
            if match(r, table, audit, features)[0] == "reference_linked":
                continue
            if r["game_key"] == "2024|15|UTSA|Army" and float(r["Away Line"]) == 7:
                continue
            targets.append(r)
    check(len(targets) == 129, "target population drift")
    status, grades, weeks, blank_dates = Counter(), Counter(), Counter(), Counter()
    line_sets = defaultdict(set)
    keys, event_ids = set(), set()
    date_conflicts = []
    for r in targets:
        weeks[r["week"]] += 1
        line_sets[r["game_key"]].add(float(r["Away Line"]))
        original = [s for s in io_[r["game_key"]] if number(s["Away Line"]) == number(r["Away Line"])]
        dates = {s["Date"] for s in original}
        blank_dates["with_blank_original_date" if "" in dates else "with_recorded_original_date"] += 1
        pool = source_index[(r["test_year"], normalize(r["Away"], aliases), normalize(r["Home"], aliases))]
        state, pair = select_event(pool, dates)
        status[state] += 1
        if state == "date_conflict":
            date_conflicts.append({"game_key":r["game_key"],"original_dates":sorted(dates),"event_id":pool[0]["game_id"],"source_start_utc":pool[0]["start_date"],"source_week":pool[0]["week"]})
        if pair is not None:
            keys.add(r["game_key"]); event_ids.add(pool[0]["game_id"])
            margin = (pair[0] - pair[1] + float(r["Away Line"])) * (1 if r["side"] == "Away" else -1)
            old_grade = number(r["return"])
            grades[f"{int(old_grade > 0)-int(old_grade < 0)}->{int(margin > 0)-int(margin < 0)}"] += 1
    masters = {}
    for path in [base / "NCAAFB_DB_MASTER_2025_REPAIRED.csv", base / "NCAAFB_DB_MASTER_FINAL_AUDITED_2026.csv",
                 root / "sept/Gambling/NCAAFB_DB_MASTER_2025_COMPLETE_2023SRS_REPAIRED.csv"]:
        rows = parse(data(path)); indexed = index(rows)
        masters[path.name] = dict(Counter(resolve(indexed, r)[0] for r in targets))
    return {"sha256": hashes, "records": len(targets), "game_keys": len(line_sets), "weeks": dict(weeks),
            "line_versions_per_key": dict(Counter(map(len, line_sets.values()))), "original_dates": dict(blank_dates),
            "named_master_coverage": masters, "saved_source_rows": len(source_rows), "status": dict(status),
            "date_conflicts": date_conflicts, "linked_game_keys": len(keys), "linked_event_ids": len(event_ids), "grade_transitions": dict(grades),
            "source_url": meta.get("url"), "source_observed_utc": meta.get("observed_utc"),
            "evidence_state": "Unique event in bounded saved source pool; no pregame or exhaustive-schedule certification"}


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1])), indent=2, sort_keys=True))

