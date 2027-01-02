"""Reconcile the Gambling cleanup master with historical calibration and sensitivity cohorts."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile

from capture_sensitivity_lock import ORIGINAL,write_once
from capture_sensitivity import LOCK
from count_forward import HERE,local,records,table

ARCHIVE = "508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2"
MEMBER = "17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8"
COLUMNS = {"date":"date","season":"season_label","role":"validation_role","away":"away_abbr",
           "home":"home_abbr","start_utc":"start_time_utc","feature_before":"feature_cutoff_exclusive"}


def verify(r,h):
    assert r["game_id"]==h["game_id"] and all(r[k]==h[v] for k,v in COLUMNS.items())
    assert r["feature_before"]==r["date"] and int(r["fit_through"])<int(h["season_end"])
    assert all(h[t+"_history_through"]<r["date"] for t in ("away","home") if h[t+"_history_through"])
    a,b = int(h["away_goals"]),int(h["home_goals"])
    assert a!=b
    side,line,outcome = {"ML":("H","",b>a),"PL":("H","-1.5",b-a>=2),"OU":("O","6.5",a+b>=7)}[r["market"]]
    assert (r["side"],r["handicap"],r["observed"])==(side,line,str(int(outcome)))
    prefix = {"ML":"ml","PL":"pl","OU":"total"}[r["market"]]
    return h[prefix+"_source"] or "UNAVAILABLE",h[prefix+"_snapshot"] or "UNAVAILABLE"


def report(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    locked = {(r["game_id"],r["market"]) for r in records(local(HERE/"capture_sensitivity_lock.csv",LOCK))}
    archive = root/"NHL_RESEARCH_20261205_RECOVERED/NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip"
    assert sha256(archive.read_bytes()).hexdigest()==ARCHIVE
    with ZipFile(archive) as z:
        body = z.read("NHL_HISTORICAL_MARKET_MASTER_ML_DIRECT_V3.csv")
    assert sha256(body).hexdigest()==MEMBER
    rows = records(body)
    master = {h["game_id"]:h for h in rows}
    assert len(master)==len(rows)==6551
    counts = Counter()
    seen = set()
    for r in records(local(HERE/"anchor_market_pairs.csv",ORIGINAL)):
        key = r["game_id"],r["market"]
        assert key not in seen
        seen.add(key)
        source,snapshot = verify(r,master[key[0]])
        counts[r["season"],r["role"],r["market"],source,snapshot,"matched" if key in locked else "no_pair"]+=1
    assert len(seen)==326 and len(locked)==45 and locked<=seen
    return table([dict(season=s,role=v,market=m,cleanup_source=src,cleanup_snapshot=snap,
                       sensitivity=status,contracts=n,cleanup_price_used=0)
                  for (s,v,m,src,snap,status),n in sorted(counts.items())])


if __name__=="__main__":
    write_once("cleanup",report(Path(sys.argv[1])))
