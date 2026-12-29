"""Reconcile only previously excluded archived spread forecasts against repaired masters."""
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path


def number(value):
    try:
        n = float(value)
        return n if n == n and abs(n) != float("inf") else None
    except (ValueError, TypeError):
        return None


def key(row):
    return "|".join(row[k] for k in ("year", "week", "Away", "Home"))


def index(rows):
    result = defaultdict(list)
    for row in rows:
        result[key(row)].append(row)
    return result


def resolve(indexed, row):
    candidates = indexed.get(row["game_key"], [])
    if not candidates:
        return "missing_key", None
    same = [r for r in candidates if number(r["Away Line"]) == number(row["Away Line"])]
    if not same:
        return "line_mismatch", None
    scores = {(number(r["Away Score"]), number(r["Home Score"])) for r in same}
    if any(None in pair for pair in scores):
        return "missing_scores", None
    if len(scores) != 1:
        return "conflicting_scores", None
    return "unique", scores.pop()


def analyze(original, repaired, final, forecasts):
    sources = [index(x) for x in (original, repaired, final)]
    seen, results, selected_keys = set(), [], set()
    accepted_keys, unresolved_keys = set(), set()
    for row in forecasts:
        sig = (row["game_key"], row["side"], float(row["Away Line"]), float(row["prob"]), float(row["return"]))
        if sig in seen:
            continue
        seen.add(sig)
        old, _ = resolve(sources[0], row)
        if old == "unique":
            continue
        if old not in ("missing_scores", "conflicting_scores"):
            raise ValueError("Unexpected baseline exclusion")
        selected_keys.add(row["game_key"])
        a, pair_a = resolve(sources[1], row)
        b, pair_b = resolve(sources[2], row)
        accepted = b == "unique" and (a != "unique" or pair_a == pair_b)
        outcome = None
        if accepted:
            away, home = pair_b
            margin = (away - home + float(row["Away Line"])) * (1 if row["side"] == "Away" else -1)
            outcome = int(margin > 0) - int(margin < 0)
        (accepted_keys if accepted else unresolved_keys).add(row["game_key"])
        old_grade = float(row["return"])
        old_grade = int(old_grade > 0) - int(old_grade < 0)
        results.append((old, a, b, "accepted" if accepted else "unresolved", old_grade, outcome))
    return {
        "selected_records": len(results), "selected_keys": len(selected_keys),
        "accepted_keys": len(accepted_keys), "unresolved_keys": len(unresolved_keys),
        "baseline_reasons": dict(Counter(r[0] for r in results)),
        "repaired_status": dict(Counter(r[1] for r in results)),
        "final_status": dict(Counter(r[2] for r in results)),
        "decision": dict(Counter(r[3] for r in results)),
        "grade_transitions": {f"{a}->{b}": n for (a, b), n in Counter((r[4], r[5]) for r in results if r[3] == "accepted").items()},
        "repair_pair_disagreements": sum(r[1] == r[2] == "unique" and r[3] == "unresolved" for r in results)
    }


def main(root):
    names = ["NCAAFB_DB_CLEAN_2025_SCORES_UPDATED.csv", "NCAAFB_DB_MASTER_2025_REPAIRED.csv",
             "NCAAFB_DB_MASTER_FINAL_AUDITED_2026.csv", "FINAL_EARLY_PROSPECTIVE_AUDIT.csv", "FINAL_LATE_PROSPECTIVE_AUDIT.csv"]
    rows, hashes = [], {}
    for name in names:
        data = (root / name).read_bytes()
        rows.append(list(csv.DictReader(data.decode("utf-8-sig").splitlines())))
        hashes[name] = hashlib.sha256(data).hexdigest()
    out = {}
    for phase, i, years in (("early", 3, ("2022", "2024")), ("late", 4, ("2021", "2022", "2024"))):
        for year in years:
            forecasts = [r for r in rows[i] if r["test_year"] == year]
            out[f"{phase}_{year}"] = analyze(*rows[:3], forecasts)
    return {"sha256": hashes, "results": out, "evidence_state": "Retrospective repair agreement, independently observed finals and pregame timing unverified"}


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1])), indent=2, sort_keys=True))

