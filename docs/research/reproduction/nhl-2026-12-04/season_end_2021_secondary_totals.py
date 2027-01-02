"""Audit secondary-source closing totals. Never emit executable bookmaker quotes."""
import argparse
import csv
import hashlib
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEAMS = dict(item.split("=") for item in """
Anaheim=ANA Arizona=ARI Boston=BOS Buffalo=BUF Calgary=CGY Carolina=CAR Chicago=CHI
Colorado=COL Columbus=CBJ Dallas=DAL Detroit=DET Edmonton=EDM Florida=FLA
LosAngeles=LAK Minnesota=MIN Montreal=MTL NYIslanders=NYI NYRangers=NYR
Nashville=NSH NewJersey=NJD Ottawa=OTT Philadelphia=PHI Pittsburgh=PIT
SanJose=SJS St.Louis=STL TampaBay=TBL Toronto=TOR Vancouver=VAN Vegas=VGK
Washington=WSH Winnipeg=WPG""".split())


def read(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"unexpected source digest: {path.name}")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=None)))


def reconcile(gap, mirror):
    gaps = read(gap, "e6599ac39b42d1ee48f526929fcc63e9f25acbb34a5dd97fc227feed4a40cb03")
    source = read(mirror, "3e536d50c2c9e1f7aaa0168d283000b1f70d0083a9ce3575bdb8e77164e3e590")
    with (HERE / "pre2023_official_result_audit.csv").open(newline="") as f:
        finals = {r["game_id"]: r for r in csv.DictReader(f)}
    pairs = {}
    if len(source) != 1904:
        raise ValueError("unexpected season length")
    for i in range(0, len(source), 2):
        v, h = source[i:i+2]
        if (v["VH"], h["VH"]) != ("V", "H") or v["Date"] != h["Date"]:
            raise ValueError("invalid team/date pair")
        key = (v["Date"].zfill(4), TEAMS[v["Team"].replace(" ", "")], TEAMS[h["Team"].replace(" ", "")])
        if key in pairs:
            raise ValueError("duplicate game key")
        pairs[key] = (i + 1, v, h)
    for r in gaps:
        if r["season_end"] != "2021":
            continue
        key = (r["date"][5:].replace("-", ""), r["away_abbr"], r["home_abbr"])
        ordinal, v, h = pairs.get(key, ("", {}, {}))
        final = finals[r["game_id"]]
        status = "matching_archive_pair"
        if not ordinal:
            status = "unmatched_game"
        elif (v["Final"], h["Final"]) != (final["away_goals"], final["home_goals"]):
            status = "score_conflict"
        elif r["total_source"] != "SportsbookReview archive via flancast90; book unspecified":
            status = "different_or_missing_original_source"
        elif v["CloseOU"] != h["CloseOU"] or float(h["CloseOU"]) != float(r["total_line"]):
            status = "line_conflict"
        elif h["CloseOUOdds"] != r["under_price"].lstrip("+"):
            status = "home_price_conflict"
        elif not v["CloseOUOdds"].lstrip("+-").isdigit() or abs(int(v["CloseOUOdds"])) < 100:
            status = "invalid_visitor_price"
        yield (r["game_id"], r["date"], status, ordinal,
               v.get("CloseOU", ""), v.get("CloseOUOdds", ""), h.get("CloseOUOdds", ""))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gap", type=Path)
    parser.add_argument("mirror", type=Path)
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("game_id,date,status,visitor_record_ordinal,visitor_close_total,visitor_close_price_raw,home_close_price_raw".split(","))
    writer.writerows(reconcile(args.gap, args.mirror))
