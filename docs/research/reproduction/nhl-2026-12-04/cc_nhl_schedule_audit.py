"""Inspect historical rendered NHL coupons without assigning missing book IDs."""
import argparse
import csv
import hashlib
import json
import re
import sys
import zipfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup
from cc_nhl_coupon_timing import HERE, payload

TEAMS = dict(x.split("=") for x in """
anaheim-ducks=ANA arizona-coyotes=ARI boston-bruins=BOS buffalo-sabres=BUF
calgary-flames=CGY carolina-hurricanes=CAR chicago-blackhawks=CHI colorado-avalanche=COL
columbus-blue-jackets=CBJ dallas-stars=DAL detroit-red-wings=DET edmonton-oilers=EDM
florida-panthers=FLA los-angeles-kings=LAK minnesota-wild=MIN montreal-canadiens=MTL
nashville-predators=NSH new-jersey-devils=NJD new-york-islanders=NYI new-york-rangers=NYR
ottawa-senators=OTT philadelphia-flyers=PHI pittsburgh-penguins=PIT san-jose-sharks=SJS
seattle-kraken=SEA st-louis-blues=STL tampa-bay-lightning=TBL toronto-maple-leafs=TOR
utah-hockey-club=UTA utah-mammoth=UTA vancouver-canucks=VAN vegas-golden-knights=VGK
washington-capitals=WSH winnipeg-jets=WPG""".split())


def read(name):
    with (HERE / name).open(newline="") as source:
        return list(csv.DictReader(source))


def schedule(archive):
    with zipfile.ZipFile(archive) as z:
        data = z.read("nhl_validation/data/raw/modern_nhl_schedule.json")
    if hashlib.sha256(data).hexdigest() != "79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8":
        raise ValueError("unexpected schedule")
    games = defaultdict(list)
    for g in json.loads(data):
        if g["game_type"] in ("R", "P"):
            games[g["away_team_abbr"], g["home_team_abbr"]].append((str(g["game_id"]), datetime.fromisoformat(g["game_time"])))
    return games


def audit(cache, archive):
    games = schedule(archive)
    slugs = {a+"-"+h: (away, home) for a, away in TEAMS.items() for h, home in TEAMS.items() if a != h}
    known = {r["game_id"] for name in ("wayback_pregame_boards_v4_selection.csv","wayback_pre2023_multisport_side_observations.csv") for r in read(name)}
    by_source = defaultdict(list)
    for row in read("cc_nhl_rendered_coupon_timing.csv"):
        if int(row["seconds_to_nominal_start"]) > 0:
            by_source[row["warc_sha256"]].append(row)
    for rec in read("cc_nhl_warc_manifest.csv"):
        sha = rec["warc_sha256"]
        if sha not in by_source:
            continue
        soup = BeautifulSoup(payload(rec, cache), "html.parser")
        coupons = defaultdict(list)
        for el in soup.select("sp-coupon"):
            if not el.select_one(".bet-price"):
                continue
            for link in {a["href"] for a in el.select("a[href]")}:
                coupons[link].append(el)
        metadata = defaultdict(list)
        for tag in soup.select('script[type="application/ld+json"]'):
            data = json.loads(tag.get_text(),strict=False)
            if isinstance(data,dict) and data.get("@type") == "SportsEvent":
                metadata[urlsplit(data.get("url","")).path].append(data)
        for row in by_source[sha]:
            link = row["event_link"]
            slug, clock = link.split("/")[-1].rsplit("-",1)
            nominal = datetime.strptime(clock,"%Y%m%d%H%M").replace(tzinfo=ZoneInfo("America/New_York"))
            capture = datetime.strptime(row["capture"],"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            els = coupons[link]
            el = els.pop(0)
            events = metadata[link]
            start_values = {x["startDate"] for x in events if x.get("startDate")}
            stamps = "|".join(sorted(start_values))
            ids = set()
            for node in [el, *el.find_all()]:
                for key, val in node.attrs.items():
                    if re.search(r"(event|market|outcome|selection|price)[-_]?id$",key,re.I) or (key=="id" and val):
                        ids.add(key+"="+str(val))
            for event in events:
                for key in ("@id","identifier","offers"):
                    if key in event:
                        ids.add(key+"="+str(event[key]))
            options = [(gid,t) for gid,t in games.get(slugs.get(slug),[]) if abs((t-nominal).total_seconds())<=3600]
            gid, t = options[0] if len(options)==1 else ("",None)
            seconds = int((t-capture).total_seconds()) if t else ""
            status = ("aggregate" if slug=="away-goals-home-goals" else "unresolved_schedule" if not t else
                      "after_official_start" if seconds<=0 else "matched_before_start")
            buttons = [p.find_parent("button") for p in el.select(".bet-price")]
            if len(buttons) != int(row["price_elements"]):
                raise ValueError("coupon control count mismatch")
            displayed = "|".join(b.get_text(" ",strip=True) if b else "" for b in buttons)
            yield (row["capture"],sha,link,status,gid,t.isoformat() if t else "",seconds,
                   int(gid in known) if gid else "",stamps,"|".join(sorted(ids)),displayed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    parser.add_argument("archive",type=Path)
    args = parser.parse_args()
    writer = csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow("capture,warc_sha256,event_link,status,game_id,official_start,seconds_to_start,existing_board,embedded_start,identifier_candidates,displayed_controls".split(","))
    writer.writerows(audit(args.cache,args.archive))

