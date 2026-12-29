"""Audit archived NCAAFB labels and ID coverage. Read private inputs, emit only aggregates."""
import csv
import hashlib
import io
import json
import sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile


def check(condition, message):
    if not condition:
        raise ValueError(message)


def key(row):
    return "|".join(row[k] for k in ("year", "week", "Away", "Home"))


def parse(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def sign(x):
    return int(x > 0) - int(x < 0)


def single(values):
    distinct = set(values)
    check(len(distinct) == 1, "conflicting duplicates")
    return distinct.pop()


def grades(raw, repaired, audit):
    counts = Counter(row["game_key"] for row in audit)
    check(all(n == 2 for n in counts.values()), "duplicate multiplicity")
    check(all(r["side"] == "Away" for r in audit), "side")
    matrix = Counter()
    for k in counts:
        original = [r for r in raw if key(r) == k]
        fixed = [r for r in repaired if key(r) == k]
        check(len(original) == len(fixed) == 2, "source key")
        line, away, home = single((float(r["Away Line"]), int(r["Away Score"]),
                                   int(r["Home Score"])) for r in original + fixed)
        observed = single(sign(float(r["return"])) for r in audit if r["game_key"] == k)
        check(observed == single(2 * int(r["Away SWin"]) - 1 for r in original),
              "original flag mismatch")
        check(observed == sign(line), "line sign mismatch")
        margin = away - home + line
        check(margin == single(float(r["DIFF VS SPREAD"]) for r in fixed), "repair mismatch")
        matrix[observed, sign(margin)] += 1
    return {"rows": len(audit), "games": len(counts),
            "old_W_to_WLP": [matrix[1, i] for i in (1, -1, 0)],
            "old_L_to_WLP": [matrix[-1, i] for i in (1, -1, 0)]}


def main(root):
    hashes = {}

    def fetch(name):
        data = (root / name).read_bytes()
        hashes[name] = hashlib.sha256(data).hexdigest()
        return data

    def read(name):
        return parse(fetch(name + ".csv"))

    clean = read("NCAAFB_DB_CLEAN")
    updated = read("NCAAFB_DB_CLEAN_2025_SCORES_UPDATED")
    repaired = read("NCAAFB_DB_MASTER_2025_REPAIRED")
    validation = read("EARLY_2025_GAME_LEVEL_VALIDATION")
    early = read("FINAL_EARLY_PROSPECTIVE_AUDIT")
    late = read("FINAL_LATE_PROSPECTIVE_AUDIT")
    market = read("NCAAFB_2023_RECONSTRUCTED_GAME_MARKET_LAYER")
    ml = read("NCAAFB_DB_MASTER_CURRENT_AUTHORITATIVE_2023_ML_RECONSTRUCTED")
    calibration = read("NCAAFB_SPREAD_CALIBRATION_ELIGIBLE_V1_1")
    raw = [r for r in updated if r["year"] == "2025"]
    fixed = [r for r in repaired if r["year"] == "2025"]
    original = [r for r in clean if r["year"] == "2025"]
    check(Counter(map(key, original)) == Counter(map(key, raw)), "changed 2025 keys")
    check(all(not r["Away Score"] and not r["Home Score"] for r in original), "score coverage")
    check(all(r["Away Score"] and r["Home Score"] for r in raw), "score update")
    check(Counter((key(r), r["Away SWin"]) for r in original) ==
          Counter((key(r), r["Away SWin"]) for r in raw), "flag drift")
    audit = [r for r in early if r["test_year"] == "2025"]
    check(Counter((r["game_key"], r["side"], sign(float(r["return"]))) for r in audit) ==
          Counter((r["game_key"], r["side"], sign(float(r["return"]))) for r in validation),
          "early and validation outputs differ")
    lines = {key(r): float(r["Away Line"]) for r in raw if r["Away Line"]}
    check(all(lines[r["game_key"]] == float(r["Away Line"]) for r in audit), "line mismatch")
    check(Counter(key(r) for r in raw if r["Away Line"] and r["Away Line Odds"]) ==
          Counter(r["game_key"] for r in validation), "spread membership")

    def size(rows, field):
        return [len(rows), len({r[field] for r in rows})]

    def cohorts(rows):
        return {y: size([r for r in rows if r["test_year"] == y], "game_key")
                for y in sorted({r["test_year"] for r in rows})}

    def coverage(rows):
        return [len(rows), len(set(map(key, rows)))]

    complete = [r for r in raw if all(r[k] for k in
                ("Away Line", "Spread Diff", "Away SRS", "Home SRS", "Away Win"))]
    paired = [r for r in complete if r["Away Odds"] and r["Home Odds"]]
    band = [r for r in validation if 0.05 <= float(r["cal_ev"]) < 0.10]
    check(band == [r for r in validation if r["EV band"] in ("5-8%", "8-10%")], "band")
    out = {"clean": coverage(clean), "2025": coverage(raw), "weeks": Counter(r["week"] for r in raw),
           "ML_complete_candidates": coverage(complete), "ML_paired_candidates": coverage(paired),
           "early_test": cohorts(early), "late_test": cohorts(late),
           "spread": grades(raw, fixed, validation), "spread_band": grades(raw, fixed, band),
           "Oct_calibration": Counter(r["Season"] for r in calibration)}
    with ZipFile(io.BytesIO(fetch("NCAAFB_Plan_B_Research_2026-12-21.zip"))) as z:
        p6 = parse(z.read("data/p6_validation.csv"))
        p7 = parse(z.read("data/p7_season_tests.csv"))

    def events(rows, year):
        return list(dict.fromkeys(r["event"] for r in rows if r["year"] == year))

    for year in ("2024", "2025"):
        check(events(p6, year) == events(p7, year), "control order")
    ids = events(p6, "2023")
    check(not events(p7, "2023"), "new P7 coverage")
    check(len(set(r["Source Game ID"] for r in market)) == len(market), "ambiguous IDs")
    matched = [r for r in market if r["Source Game ID"] in ids]
    check(len(matched) == len(ids) == 415, "ID coverage")
    check(all(r["year"] == "2023" for r in matched), "year mismatch")
    week = {r["event"]: r["week"] for r in p6 if r["year"] == "2023"}
    check(all(week[r["Source Game ID"]] == ("16" if r["week"] == "90" else r["week"])
              for r in matched), "week mismatch")
    synthetic = [r for r in ml if r["year"] == "2023" and
                 r["Source Game ID"].removesuffix(".0") in ids]
    check(len(synthetic) == len(ids) and all(r["Market Source"] ==
          "RECONSTRUCTED_2023_ML_FROM_SPREAD_TOTAL" for r in synthetic), "ML provenance")
    out["2023"] = {"market_rows": len(market), "matched": len(matched),
                   "identical_positions": sum(r["Source Game ID"] == e for r, e in zip(matched, ids)),
                   "final_srs_note": sum("final 2023 SRS" in r["Reconstruction Notes"] for r in matched),
                   "postseason_90_to_16": sum(r["week"] == "90" for r in matched),
                   "synthetic_ML": len(synthetic),
                   "present": {k: sum(bool(r.get(k)) for r in matched) for k in
                               ("strength", "points", "Total OFF", "Away Slope", "Home Slope")}}
    out["sha256"] = hashes
    return out


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1])), indent=2, sort_keys=True))
