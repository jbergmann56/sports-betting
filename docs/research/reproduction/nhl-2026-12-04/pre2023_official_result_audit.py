"""Compare both official club schedules with the archived result for each gap game."""
import argparse
import csv
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAP_SHA = "e6599ac39b42d1ee48f526929fcc63e9f25acbb34a5dd97fc227feed4a40cb03"
REBUILT_SHA = "9eeb84d9a7a201380aa6118c14bfa03b59330172ee6ddbc351041274c2cb341f"


def checked(data, expected):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("source digest mismatch")
    return data


def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def index(records, key):
    indexed = {str(r[key]): r for r in records}
    if len(indexed) != len(records):
        raise ValueError(f"duplicate {key}")
    return indexed


def audit(gap, archive, raw):
    gaps = index(rows(checked(gap.read_bytes(), GAP_SHA)), "game_id")
    with zipfile.ZipFile(archive) as z:
        data = z.read("outputs/nhl_rebuild_2025/NHL_DB_CLEAN_REBUILT_2025.csv")
    master = index(rows(checked(data, REBUILT_SHA)), "game_id")
    schedules = {}
    manifest = json.loads((HERE / "pre2023_official_schedule_manifest.json").read_text())
    for entry in manifest:
        body = checked((raw / entry["file"]).read_bytes(), entry["sha256"])
        schedules[entry["file"]] = index(json.loads(body)["games"], "id")
    for gid, row in sorted(gaps.items()):
        y = int(row["season_end"])
        away, home = row["away_abbr"], row["home_abbr"]
        old = master[gid]
        files = [f"{team}_{y}.json" for team in (away, home)]
        pair = [schedules[name][gid] for name in files]
        finals = []
        for g in pair:
            if (g["gameState"] not in {"OFF", "FINAL"} or
                    (g["awayTeam"]["abbrev"], g["homeTeam"]["abbrev"]) != (away, home) or
                    g["gameDate"] != row["date"] or g["season"] != int(f"{y-1}{y}") or
                    g["gameType"] != (3 if row["is_postseason"] == "1" else 2)):
                raise ValueError(f"unresolved official game identity: {gid}")
            finals.append((g["awayTeam"]["score"], g["homeTeam"]["score"]))
        if finals[0] != finals[1] or finals[0][0] == finals[0][1]:
            raise ValueError(f"unresolved official final: {gid}")
        if (old["date"], old["away_abbr"], old["home_abbr"]) != (row["date"], away, home):
            raise ValueError(f"archived identity mismatch: {gid}")
        archived = (old["away_goals"], old["home_goals"])
        status = "missing" if not all(archived) else (
            "match" if tuple(map(float, archived)) == finals[0] else "conflict")
        yield (gid, row["date"], away, home, *finals[0], status, *files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("gap", "archive", "raw"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("game_id,date,away,home,away_goals,home_goals,archived_result,away_file,home_file".split(","))
    writer.writerows(audit(args.gap, args.archive, args.raw))
