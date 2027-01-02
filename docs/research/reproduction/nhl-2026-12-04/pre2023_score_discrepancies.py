"""Classify discrepancies between publisher finals and both official club schedules."""
import csv
import hashlib
import json
import sys
import zipfile
from pathlib import Path

from sbro_publisher_gap import HERE, lookup, read_csv


def audit(workbooks):
    publisher = lookup(workbooks)
    official = {}
    manifest = json.loads((HERE / "pre2023_official_schedule_manifest.json").read_text())
    with zipfile.ZipFile(HERE / "pre2023_official_club_schedules.zip") as archive:
        for entry in manifest:
            body = archive.read(entry["file"])
            assert hashlib.sha256(body).hexdigest() == entry["sha256"]
            official[entry["file"]] = {str(g["id"]): g for g in json.loads(body)["games"]}
    for row in read_csv("pre2023_official_result_audit.csv"):
        gid = row["game_id"]
        games = [official[row[name]][gid] for name in ("away_file", "home_file")]
        scores = tuple(int(row[k]) for k in ("away_goals", "home_goals"))
        period = games[0]["gameOutcome"]["lastPeriodType"]
        for game in games:
            assert game["gameOutcome"]["lastPeriodType"] == period
            assert tuple(game[s]["score"] for s in ("awayTeam", "homeTeam")) == scores
        name, source_row, away, home = publisher[row["date"], row["away"], row["home"]]
        raw = (str(away[7]), str(home[7]))
        if not all(s.isdecimal() for s in raw):
            yield (gid, row["date"], row["away"], row["home"], period, *scores, *raw,
                   "NONNUMERIC_FINAL", name, source_row)
            continue
        raw = tuple(map(int, raw))
        if raw == scores:
            continue
        status = "OTHER_DISCREPANCY"
        if period in ("OT", "SO") and raw[0] == raw[1] == min(scores) and abs(scores[0] - scores[1]) == 1:
            status = "TIED_BEFORE_DECIDING_GOAL"
        elif raw == tuple(reversed(scores)):
            status = "REVERSED_FINAL"
        yield (gid, row["date"], row["away"], row["home"], period, *scores, *raw, status, name, source_row)


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("game_id date away home final_period official_away official_home publisher_away publisher_home discrepancy workbook visitor_row".split())
    writer.writerows(audit(Path(sys.argv[1])))
