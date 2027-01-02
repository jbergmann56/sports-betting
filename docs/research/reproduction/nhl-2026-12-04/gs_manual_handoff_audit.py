"""Reconcile an archived manual Grand Salami handoff to pinned historical sources."""
import argparse
import csv
import hashlib
import io
import json
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def verified(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("source digest mismatch")
    return data


def records(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def reconcile(recovery, segment, authority):
    blob = verified(recovery.read_bytes(), "fe490092eb63a56fc94d89f0a13bf11e4b72111667e9a217896e5c0820d06999")
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        for line in archive.read("SHA256SUMS").decode().splitlines():
            digest, name = line.split()
            verified(archive.read(name), digest)
        matched = records(archive.read("matched_dates.csv"))
        manual = records(archive.read("manual_rows.csv"))
    if len(manual) != 159 or any(r["price_eligibility"] != "BLOCKED" for r in manual):
        raise ValueError("unexpected handoff population")
    with zipfile.ZipFile(segment) as archive:
        source = archive.read("nhl_validation/data/raw/modern_nhl_schedule.json")
    schedule = defaultdict(list)
    for g in json.loads(verified(source, "79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8")):
        if g["game_type"] in ("R", "P"):
            schedule[g["game_date"]].append(g)
    with zipfile.ZipFile(authority) as archive:
        daily = archive.read("NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv")
    history = {r["date"]: r for r in records(verified(daily, "bbb0a6944bae7c4993079d842c3d28732ff9e9e5ccec6ccfc68c1d67f99eae4e"))}
    with (HERE / "grand_salami_archived_total_line_comparison.csv").open(newline="") as f:
        direct = {r["slate_date"]: r for r in csv.DictReader(f)}
    for r in matched:
        day = r["date"]
        games = schedule[day]
        if sorted(str(g["game_id"]) for g in games) != sorted(r["game_ids"].split("|")):
            raise ValueError(f"slate membership mismatch on {day}")
        for team in ("away", "home"):
            if sum(g[team+"_score"] for g in games) != int(r[team+"_goals"]):
                raise ValueError(f"aggregate final mismatch on {day}")
        if len(games) != int(r["games"]):
            raise ValueError("slate size mismatch")
        board = direct.get(day, {})
        yield (day, r["source"], r["row"], len(games), r["stored_total"], r["game_line_sum"],
               history[day]["sum_individual_totals"], board.get("direct_total", ""),
               board.get("constituent_line_sum", ""), r["price_eligibility"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("recovery","segment","authority"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("date,manual_source,workbook_row,games,stored_total,handoff_game_sum,v14_game_sum,bovada_direct_total,bovada_game_sum,manual_quote_eligibility".split(","))
    writer.writerows(reconcile(args.recovery,args.segment,args.authority))
