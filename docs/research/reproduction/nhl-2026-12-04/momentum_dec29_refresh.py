"""December 29 MomentumNHL refresh diagnostic. Never replace the first edition."""
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path
import json
import re

import momentum_dec29 as first
import momentum_editions as audit
from v11_selection import HERE,local,records,csv_report,write_once

FOLDER = "NHL_WINDOW_CHECK_20261229T171220Z"
RECEIPT = "3f190887002e0e5c2dc3dc63c2304482d1a41b4030fd1945e5e053aa737caf4c"
BASE = "c48f71725e9ab27d431f25853f08c0f9d0d9a8e6d14dabffb7bb93d1e992452b"


def compare(row,game,item,card,times):
    p = item["projection"]
    current = {k:row[k] for k in ("game_id","away","home","start_utc")}
    current.update(p_away=D(card[4])/100,p_home=D(card[6])/100)
    home = audit.verify_pregame(game,item,current,card,times)
    assert datetime.fromisoformat(row["received_utc"])<datetime.fromisoformat(p["as_of"])<=times[-1]
    assert p["game_date"]==first.DAY and row["version"]==p["model_version"]
    check = audit.compare(p,home,times[-1].isoformat(),"refresh")
    assert check["market_home_status"] in ("MATCH","DIFFERENT")
    old,raw,pure = D(row["momentum_p_home"]),D(row["raw_p_home"]),p["pure_home_win_prob"]
    return dict(game_id=p["game_id"],away=row["away"],home=row["home"],start=row["start_utc"],
                first_received=row["received_utc"],published=p["as_of"],received=check["received"],
                first_home=old,new_home=home,display_change_pp=100*(home-old),
                pure_change_pp=100*(pure-raw),final_minus_pure_pp=check["home_shift_pp"],
                market_home_match=check["market_home_status"],midpoint_total=check["total_midpoint_match"],
                old_total=row["raw_total"],new_total=p["model_total"],
                favorite_changed=int((old-D(".5"))*(home-D(".5"))<0),use="DIAGNOSTIC_ONLY")


def run(root):
    frozen = local(HERE/"momentum_dec29_pregame.csv",BASE)
    assert first.freeze(root/"NHL_WINDOW_CHECK_20261229T080107Z").encode()==frozen
    folder = root/FOLDER
    league,pub = json.loads(audit.checked((folder/"receipts.json").read_bytes(),RECEIPT))
    assert league["status"]==pub["status"]==200
    assert pub["url"]=="https://www.renenunez.dev/nhl/games"
    assert league["url"].split("?")[0]=="https://api-web.nhle.com/v1/score/2026-12-29"
    times = [datetime.fromisoformat(r["received"]) for r in (league,pub)]
    assert times[0]<times[1]
    official = json.loads(audit.checked((folder/"score.json").read_bytes(),league["sha256"]))
    soup = first.BeautifulSoup(audit.checked((folder/"momentum.html").read_bytes(),pub["sha256"]),"html.parser")
    cards = audit.index(re.findall(first.CARD," ".join(soup.stripped_strings)),lambda c:(c[3],c[5]))
    games = audit.index(official["games"],lambda g:str(g["id"]))
    new = audit.index(first.predictions(soup),lambda i:i["projection"]["game_id"])
    original = audit.index(records(frozen),lambda r:r["game_id"])
    assert len(cards)==len(games)==11 and games.keys()==new.keys()==original.keys()
    return [compare(r,games[k],new[k],cards[r["away"],r["home"]],times) for k,r in original.items()]


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable verification")
    write_once("momentum_dec29_refresh",csv_report(run(Path.home()/"Documents/ChatGPT/Gambling/outputs")))
