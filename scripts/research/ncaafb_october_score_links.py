"""Bind remaining archived forecasts to the October score audit, without model execution."""
import csv
import hashlib
import io
import json
import sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
from scripts.research.ncaafb_repaired_label_coverage import index, resolve, key, number
from scripts.research.ncaafb_score_provenance import bind_overlay, overlay_score, check


def parse(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def match(row, table, audit, features):
    pair = [r for r in table if (r["Away"], r["Home"]) == (row["Away"], row["Home"])]
    if not pair:
        return "no_source_pair", None
    values = {(number(r["AwayScore"]), number(r["HomeScore"]), r["SourceURL"]) for r in pair}
    if len(values) != 1:
        return "ambiguous_source_pair", None
    a, h, url = values.pop()
    if a is None or h is None or not url.startswith("https://"):
        return "invalid_source", None
    qualified = []
    for r in audit:
        if number(r["Year"]) != number(row["test_year"]) or number(r["Week"]) != number(row["week"]):
            continue
        if (r["Away"], r["Home"]) != (row["Away"], row["Home"]) or r["ScoreRecovered"] != "True":
            continue
        if r["Selection"] not in (r["Away"], r["Home"]):
            continue
        line = number(r["SelectedLine"])
        if line is None:
            continue
        away_line = line if r["Selection"] == r["Away"] else -line
        if away_line == number(row["Away Line"]):
            qualified.append(r)
    if not qualified:
        return "no_exact_audit_line_week", None
    if any((number(r["AwayScore"]), number(r["HomeScore"]), r["Source"]) != (a, h, url) for r in qualified):
        return "audit_score_source_conflict", None
    source = [r for r in features if key(r) == row["game_key"] and number(r["Away Line"]) == number(row["Away Line"])]
    if not source:
        return "no_feature_identity_line", None
    dates = {r["Date"] for r in source}
    if len(dates) != 1:
        return "ambiguous_feature_date", None
    return "reference_linked", (a, h)


def main(root):
    hashes = {}
    def data(p):
        raw = p.read_bytes()
        hashes[p.name] = hashlib.sha256(raw).hexdigest()
        return raw
    base = root / "recovered/Gambling"
    old = parse(data(base / "NCAAFB_DB_CLEAN_2025_SCORES_UPDATED.csv"))
    final = parse(data(base / "NCAAFB_DB_MASTER_FINAL_AUDITED_2026.csv"))
    with ZipFile(io.BytesIO(data(root / "overlay/NCAAFB_HISTORICAL_FIXTURE_RECONCILIATION_20261118.zip"))) as z:
        original = parse(z.read("inputs/02-NCAAFB_DB_CLEAN-3-.csv"))
        links = bind_overlay(original, old, parse(z.read("output/SOURCE_ROW_FINAL_SCORE_CROSSWALK.csv")))
    with ZipFile(io.BytesIO(data(root / "overlay/Gambling/NCAAFB_LATE_SEASON_CALIBRATION_RECONCILIATION_20261023.zip"))) as z:
        names = ("recovered_2024_scores_sources.csv", "game_grade_audit.csv", "source_features.csv", "audit.py", "finalize.py", "source_hashes.csv")
        for n in names:
            hashes["October/" + n] = hashlib.sha256(z.read(n)).hexdigest()
        table, audit, features = [parse(z.read(n)) for n in names[:3]]
    targets, seen = [], set()
    io_, if_ = index(old), index(final)
    for phase, years in (("EARLY", ("2022", "2024")), ("LATE", ("2021", "2022", "2024"))):
        forecasts = parse(data(base / f"FINAL_{phase}_PROSPECTIVE_AUDIT.csv"))
        for r in forecasts:
            sig = tuple(r[k] for k in ("game_key", "side", "Away Line", "prob", "return"))
            if r["test_year"] not in years or sig in seen:
                continue
            seen.add(sig)
            if resolve(io_, r)[0] == "unique" or resolve(if_, r)[0] == "unique" or overlay_score(old, r, links)[0] == "linked":
                continue
            targets.append(r)
    check(len(targets) == 143, "remaining population mismatch")
    status, matrix, linked_keys, allkeys = Counter(), Counter(), set(), set()
    for r in targets:
        allkeys.add(r["game_key"])
        state, pair = match(r, table, audit, features)
        status[state] += 1
        if state == "reference_linked":
            linked_keys.add(r["game_key"])
            a, h = pair
            margin = (a-h+float(r["Away Line"])) * (1 if r["side"] == "Away" else -1)
            new = int(margin > 0)-int(margin < 0)
            v = float(r["return"])
            old_grade = int(v > 0)-int(v < 0)
            matrix[f"{old_grade}->{new}"] += 1
    return {"sha256": hashes, "target_records": len(targets), "target_keys": len(allkeys),
            "source_table_rows": len(table), "audit_rows": len(audit), "feature_rows": len(features),
            "status": dict(status), "linked_keys": len(linked_keys), "grade_transitions": dict(matrix),
            "evidence_state": "Archived source-reference and exact audit week/line link; source bodies not reverified"}


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1])), indent=2, sort_keys=True))

