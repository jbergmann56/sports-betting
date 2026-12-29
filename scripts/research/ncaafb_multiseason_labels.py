"""Retrospective consistency checks for original archived spread test labels."""
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
import sys


def sign(x):
    return (x > 0) - (x < 0)


def finite(value):
    try:
        value = float(value)
        return value if math.isfinite(value) else None
    except (ValueError, TypeError):
        return None


def source_key(row):
    return "|".join(row[k] for k in ("year", "week", "Away", "Home"))


def audit(source, forecasts):
    indexed = defaultdict(list)
    for row in source:
        indexed[source_key(row)].append(row)
    seen = set()
    total = Counter()
    matrix = Counter()
    covered_keys, changed_keys = set(), set()
    for row in forecasts:
        line, prob, returned = (finite(row[k]) for k in ("Away Line", "prob", "return"))
        if line is None or prob is None or returned is None or row["side"] not in ("Away", "Home"):
            raise ValueError("invalid archived forecast")
        signature = (row["game_key"], row["side"], line, prob, returned)
        total["raw_rows"] += 1
        if signature in seen:
            total["exact_repeats_removed"] += 1
            continue
        seen.add(signature)
        total["unique_forecast_records"] += 1
        candidates = indexed.get(row["game_key"], [])
        if not candidates:
            total["missing_key"] += 1
            continue
        matching = [r for r in candidates if finite(r["Away Line"]) == line]
        if not matching:
            total["line_mismatch"] += 1
            continue
        scores = {(finite(r["Away Score"]), finite(r["Home Score"])) for r in matching}
        if any(None in s for s in scores):
            total["missing_scores"] += 1
            continue
        if len(scores) != 1:
            total["conflicting_scores"] += 1
            continue
        away, home = scores.pop()
        outcome = sign((away - home + line) * (1 if row["side"] == "Away" else -1))
        old = sign(returned)
        matrix[old, outcome] += 1
        total["covered_records"] += 1
        covered_keys.add(row["game_key"])
        if old != outcome:
            changed_keys.add(row["game_key"])
            total["grade_disagreements"] += 1
        flags = {finite(r["Away SWin"]) for r in matching}
        if len(flags) == 1 and None not in flags:
            flag = flags.pop()
            if flag in (0, 1):
                total["covered_binary_flags"] += 1
                total["archive_agrees_source_flag"] += old == (2 * int(flag) - 1) * (1 if row["side"] == "Away" else -1)
    total["covered_keys"] = len(covered_keys)
    total["changed_keys"] = len(changed_keys)
    return {"counts": dict(sorted(total.items())),
            "matrix": {f"{a}->{b}": matrix[a, b] for a in (1, 0, -1) for b in (1, 0, -1)}}


def main(root):
    files = ("NCAAFB_DB_CLEAN_2025_SCORES_UPDATED.csv",
             "FINAL_EARLY_PROSPECTIVE_AUDIT.csv", "FINAL_LATE_PROSPECTIVE_AUDIT.csv")
    rows, hashes = {}, {}
    for name in files:
        data = (root / name).read_bytes()
        hashes[name] = hashlib.sha256(data).hexdigest()
        rows[name] = list(csv.DictReader(data.decode("utf-8-sig").splitlines()))
    source = rows[files[0]]
    results = {}
    for phase, name, years in (("early", files[1], ("2022", "2024")),
                              ("late", files[2], ("2021", "2022", "2024"))):
        for year in years:
            results[f"{phase}_{year}"] = audit(source, [r for r in rows[name] if r["test_year"] == year])
    return {"sha256": hashes, "results": results,
            "interpretation": "Stored score consistency only. Training membership and pregame timing unverified."}


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1])), indent=2, sort_keys=True))

