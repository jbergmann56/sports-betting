"""Trace score repair provenance and apply a hash-bound original-row overlay retrospectively."""
import csv
import hashlib
import io
import json
import sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
from scripts.research.ncaafb_repaired_label_coverage import index, key, resolve, number


def parse(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def check(test, message):
    if not test:
        raise ValueError(message)


def bind_overlay(original, updated, links):
    check(len(original) == len(updated), "row count mismatch")
    for a, b in zip(original, updated):
        check(key(a) == key(b) and number(a["Away Line"]) == number(b["Away Line"]), "row identity mismatch")
    result = {}
    for row in links:
        i = int(row["source_row"]) - 2
        check(0 <= i < len(original), "source row out of range")
        source = original[i]
        check([source[k] for k in ("year", "week", "Away", "Home")] ==
              [row[k] for k in ("source_year", "source_week", "source_away", "source_home")], "overlay row identity mismatch")
        check(i not in result, "duplicate overlay row")
        result[i] = row
    return result


def overlay_score(updated, row, links):
    candidates = [i for i, s in enumerate(updated)
                  if key(s) == row["game_key"] and number(s["Away Line"]) == number(row["Away Line"])]
    if not candidates or any(i not in links for i in candidates):
        return "incomplete_mapping", None
    values = {(links[i]["espn_id"], number(links[i]["verified_away_score"]),
               number(links[i]["verified_home_score"])) for i in candidates}
    if len(values) != 1:
        return "ambiguous_fixture_or_score", None
    event, a, h = values.pop()
    if not event or a is None or h is None:
        return "invalid_score", None
    return "linked", (a, h)


def main(root):
    hashes = {}
    def data(path):
        raw = path.read_bytes()
        hashes[path.name] = hashlib.sha256(raw).hexdigest()
        return raw
    old = parse(data(root / "recovered/Gambling/NCAAFB_DB_CLEAN_2025_SCORES_UPDATED.csv"))
    final = parse(data(root / "recovered/Gambling/NCAAFB_DB_MASTER_FINAL_AUDITED_2026.csv"))
    post = parse(data(root / "sept/Gambling/NCAAFB_DB_POSTSEASON_REPAIRED_BASE.csv"))
    with ZipFile(io.BytesIO(data(root / "overlay/NCAAFB_HISTORICAL_FIXTURE_RECONCILIATION_20261118.zip"))) as z:
        pins = json.loads(z.read("output/SOURCE_HASHES.json"))
        missing_members = [path for path in pins if path not in z.namelist()]
        for path, digest in pins.items():
            if path not in missing_members:
                check(hashlib.sha256(z.read(path)).hexdigest() == digest, "source digest mismatch")
        check(all(path.endswith("sdv2024_release.parquet") for path in missing_members), "unexpected missing evidence")
        check("sources/sdv2024.csv" in pins and "sources/espn_2024.json" in pins, "missing available score sources")
        original_bytes = z.read("inputs/02-NCAAFB_DB_CLEAN-3-.csv")
        check(hashlib.sha256(original_bytes).hexdigest() ==
              "271b7290340747a5501a18728620de9485873a2922579852f944ecdef7272d23", "original input pin")
        original = parse(original_bytes)
        links = bind_overlay(original, old, parse(z.read("output/SOURCE_ROW_FINAL_SCORE_CROSSWALK.csv")))
    iold, ifinal, ipost = index(old), index(final), index(post)
    result, seen = {}, set()
    for phase, years in (("EARLY", ("2022", "2024")), ("LATE", ("2021", "2022", "2024"))):
        forecasts = parse(data(root / f"recovered/Gambling/FINAL_{phase}_PROSPECTIVE_AUDIT.csv"))
        for year in years:
            count, grades = Counter(), Counter()
            linked_keys, remaining_keys = set(), set()
            for row in forecasts:
                if row["test_year"] != year:
                    continue
                sig = tuple(row[k] for k in ("game_key", "side", "Away Line", "prob", "return"))
                if sig in seen:
                    continue
                seen.add(sig)
                if resolve(iold, row)[0] == "unique":
                    continue
                final_status, pair = resolve(ifinal, row)
                if final_status == "unique":
                    status, post_pair = resolve(ipost, row)
                    count["prior_52_records"] += 1
                    count["postseason_base_matches_final"] += status == "unique" and pair == post_pair
                    continue
                count["remaining_records"] += 1
                remaining_keys.add(row["game_key"])
                status, pair = overlay_score(old, row, links)
                count[status] += 1
                if status == "linked":
                    linked_keys.add(row["game_key"])
                    a, h = pair
                    margin = (a - h + float(row["Away Line"])) * (1 if row["side"] == "Away" else -1)
                    new = (margin > 0) - (margin < 0)
                    oldgrade = float(row["return"])
                    oldgrade = (oldgrade > 0) - (oldgrade < 0)
                    grades[f"{oldgrade}->{new}"] += 1
            count["linked_keys"] = len(linked_keys)
            count["remaining_keys"] = len(remaining_keys)
            result[f"{phase.lower()}_{year}"] = {"counts": dict(count), "grade_transitions": dict(grades)}
    return {"sha256": hashes, "manifest_source_hashes_verified": len(pins) - len(missing_members),
            "missing_manifest_members": missing_members,
            "source_rows_verified": len(old), "overlay_rows_verified": len(links),
            "results": result, "evidence_state": "Retrospective stored fixture overlay; no pregame certification"}


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1])), indent=2, sort_keys=True))

