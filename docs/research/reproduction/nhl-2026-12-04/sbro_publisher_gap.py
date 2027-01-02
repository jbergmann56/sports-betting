"""Verify pre-2023 gap rows against archived publisher workbooks."""
import argparse
import base64
import csv
import hashlib
import json
import sys
from pathlib import Path

import openpyxl

from season_end_2021_secondary_totals import HERE, TEAMS

ALIASES = {**TEAMS, "Seattle": "SEA", "SeattleKraken": "SEA"}


def read_csv(name):
    with (HERE / name).open(newline="") as source:
        return list(csv.DictReader(source))


def lookup(root):
    pairs = {}
    for m in json.loads((HERE / "sbro_publisher_manifest.json").read_text()):
        path = root / m["file"]
        body = path.read_bytes()
        digest = base64.b32encode(hashlib.sha1(body).digest()).decode()
        if digest != m["cdx_digest"] or hashlib.sha256(body).hexdigest() != m["sha256"]:
            raise ValueError("archived source digest mismatch")
        if path.suffix != ".xlsx":
            continue
        book = openpyxl.load_workbook(path, read_only=True, data_only=True)
        try:
            sheet = book["Sheet1"]
            rows = list(sheet.values)
            if rows[0][12:16] != ("OpenOU", None, "CloseOU", None) or (len(rows)-1) % 2:
                raise ValueError("unknown sheet layout")
            for i in range(1, len(rows), 2):
                v, h = rows[i:i+2]
                if (v[2], h[2]) != ("V", "H") or v[0] != h[0]:
                    raise ValueError("unpaired publisher rows")
                md = str(v[0]).zfill(4)
                year = 2021 if path.name == "nhl_odds_2021.xlsx" or int(md[:2]) >= 9 else 2022
                key = (f"{year}-{md[:2]}-{md[2:]}", ALIASES[v[3].replace(" ", "")],
                       ALIASES[h[3].replace(" ", "")])
                if key in pairs:
                    raise ValueError("ambiguous publisher game")
                pairs[key] = (path.name, i+1, v, h)
        finally:
            book.close()
    return pairs


def audit(root):
    pairs = lookup(root)
    previous = {r["game_id"]: r for r in read_csv("season_end_2021_secondary_totals.csv")}
    for game in read_csv("pre2023_official_result_audit.csv"):
        gid = game["game_id"]
        key = (game["date"], game["away"], game["home"])
        if key not in pairs:
            yield (gid, *key, "unmatched", "", "", "", "", "", "", "")
            continue
        name, excel_row, v, h = pairs[key]
        result = "match" if (str(v[7]), str(h[7])) == (game["away_goals"], game["home_goals"]) else "score_conflict"
        old = previous.get(gid)
        mirror = ""
        if old:
            source_values = tuple(str(value) for value in (v[14], v[15], h[15]))
            mirror_values = tuple(old[k] for k in ("visitor_close_total", "visitor_close_price_raw", "home_close_price_raw"))
            mirror = "match" if source_values == mirror_values else "cell_difference"
        yield (gid, *key, result, name, excel_row, v[14], v[15], h[14], h[15], mirror)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_directory", type=Path)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("game_id,date,away,home,result_status,file,visitor_excel_row,visitor_total,visitor_price_raw,home_total,home_price_raw,mirror_status".split(","))
    writer.writerows(audit(parser.parse_args().source_directory))
