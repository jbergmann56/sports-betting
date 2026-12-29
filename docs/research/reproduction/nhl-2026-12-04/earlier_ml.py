"""Verify early V13 game results and derive missing paired market normalizations separately."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile
import json

import gap_edition as gap
import gs_v13_margin as v
import sbro_publisher_gap as publisher
from day0_forward import HERE, local, records, source, csv_report
from november_linkage import write_once

FIELDS = "a45fa4a9122634d4e2f923b816ee40b80a79f7b5871f0d1eab5c1f319a12c3ac"
SCHEDULE = "04f977e312b96b2eacb3a87c7de1f3e6b376638502388c2841e65378b11c4a59"
BOOKS = "65c602495e10ffa56e983aede58dc7705c7c5f98e4f1fd2dd2de31d1478b63ec"
AUDIT = "8f2861c2850d92e51a0352ecacdcf4a1f1b25e87c9152ca692f14a00a95f677d"
CSV = "ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12"
MASTER = "17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8"


def normalize(away,home):
    def rate(s):
        n = Decimal(s)
        if not n.is_finite() or int(n)!=n or abs(n)<100:
            raise ValueError("Invalid American odds")
        n = int(n)
        return Fraction(100 if n>0 else -n,100+abs(n))
    p,q = rate(away),rate(home)
    return p/(p+q),q/(p+q)


def historic():
    manifest = json.loads(local(HERE/"pre2023_official_schedule_manifest.json",SCHEDULE))
    seen = defaultdict(dict)
    with ZipFile(HERE/"pre2023_official_club_schedules.zip") as z:
        assert sorted(z.namelist())==sorted(r["file"] for r in manifest) and len(manifest)==63
        for r in manifest:
            team,y = r["file"][:-5].split("_")
            season = str(int(y)-1)+y
            assert r["url"]==f"https://api-web.nhle.com/v1/club-schedule-season/{team}/{season}"
            assert datetime.fromisoformat(r["retrieved_utc"]).tzinfo
            for g in json.loads(source.checked(z.read(r["file"]),r["sha256"]))["games"]:
                if g["gameType"] not in (2,3):
                    continue
                gid = str(g["id"])
                assert str(g["season"])==season and g["gameState"] in ("OFF","FINAL")
                a,b = g["awayTeam"],g["homeTeam"]
                assert team in (a["abbrev"],b["abbrev"]) and team not in seen[gid]
                assert a["score"]!=b["score"]
                seen[gid][team] = (y,"R" if g["gameType"]==2 else "P",g["gameDate"],g["startTimeUTC"],
                    a["abbrev"],b["abbrev"],a["score"],b["score"])
    return {i:v.consensus(x) for i,x in seen.items()}


def disposition(row):
    sides = [bool(row["market_"+side+"_no_vig"]) for side in ("away","home")]
    if sides[0]!=sides[1]:
        raise ValueError("One-sided probability")
    if row["ml_eligible"]=="0":
        assert not row["ml_away"] and not row["ml_home"] and not any(sides)
        return "BLOCKED"
    assert row["ml_eligible"]=="1"
    pair = normalize(row["ml_away"],row["ml_home"])
    if all(sides):
        for side,p in zip(("away","home"),pair,strict=True):
            assert abs(float(row["market_"+side+"_no_vig"])-float(p))<=5.01e-11
        return "VERIFIED_STORED"
    assert all(row["ml_"+s+"_audit_status"]=="directly_recovered" for s in ("away","home"))
    return "CHECK_SOURCE"


def derive(r,fields,book,secondary,raw):
    assert r["ml_source"]=="SportsbookReview archive via flancast90; book unspecified"
    assert r["ml_snapshot"]=="closing" and disposition(r)=="CHECK_SOURCE"
    assert secondary["official_score_check"]=="match" and secondary["game_id"]==r["game_id"]
    name,j,a,b = book
    assert (name,j,j+1)==(secondary["source_file"],int(secondary["visitor_excel_row"]),int(secondary["home_excel_row"]))
    for side,cell in (("away",a),("home",b)):
        key = "ml_"+side
        e = fields[key]
        assert e["game_id"]==r["game_id"] and e["v3_status"]=="directly_recovered"
        assert e["v3_source_id"]==r["ml_source_row"] and e["original"]=="MISSING"
        assert e["raw_field"]==side+"_close_ml"
        record = raw[int(e["raw_index"])]
        assert str(record["date"])==r["date"].replace("-","")
        assert Decimal(r[key])==Decimal(str(record[e["raw_field"]]))==Decimal(e["v3_and_v13_raw_value"])==Decimal(str(cell[9]))
        assert Decimal(r[side+"_goals"])==Decimal(str(cell[7]))
    assert fields["ml_away"]["raw_index"]==fields["ml_home"]["raw_index"]
    away,home = normalize(r["ml_away"],r["ml_home"])
    return dict(game_id=r["game_id"],date=r["date"],game_type=r["game_type"],away=r["away_abbr"],home=r["home_abbr"],
        source=r["ml_source"],source_row=r["ml_source_row"],archive_index=fields["ml_away"]["raw_index"],
        workbook=name,visitor_row=j,home_row=j+1,away_close=a[9],home_close=b[9],
        away_fair_fraction=str(away),home_fair_fraction=str(home),away_fair=float(away),home_fair=float(home),
        status="DERIVED_RESEARCH_ONLY",bookmaker="UNSPECIFIED",capture="UNKNOWN",replay="BLOCKED")


def run(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    dl = home/"Downloads"
    root = home/"Documents/ChatGPT/Gambling/outputs"
    gap.run(root,dl)
    with ZipFile(dl/'NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip') as z:
        raw = json.loads(source.checked(z.read('data/raw/sbr_historical_odds.json'),gap.SBR))
    fields = defaultdict(dict)
    for r in records(local(HERE/"gap_edition_fields.csv",FIELDS)):
        if r["market"]=="ML":
            fields[r["game_id"]][r["field"]] = r
    assert len(fields)==10 and all(set(g)=={"ml_away","ml_home"} for g in fields.values())
    local(HERE/"sbro_publisher_manifest.json",BOOKS)
    books = publisher.lookup(root/"NHL_SBRO_PUBLISHER_20261218")
    secondary = {r["game_id"]:r for r in records(local(HERE/"pre2023_gap_secondary_ml.csv",AUDIT))}
    assert fields.keys()==secondary.keys()
    with ZipFile(root/"NHL_RESEARCH_20261205_RECOVERED/NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip") as z:
        source.checked(z.read(v.V3),MASTER)
        older = v.indexed(z,v.V3)
    master = [r for r in records(source.checked((dl/"NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv").read_bytes(),CSV))
              if r["season_end"] in ("2021","2022")]
    past = historic()
    assert len(past)==len(master)==2353 and {r["game_id"] for r in master}==past.keys()
    supplement,counts = [],Counter()
    for r in sorted(master,key=lambda g:(g["date"],g["game_id"])):
        gid = r["game_id"]
        assert past[gid]==(r["season_end"],r["game_type"],r["date"],r["start_time_utc"],r["away_abbr"],
                           r["home_abbr"],Decimal(r["away_goals"]),Decimal(r["home_goals"]))
        for k in ("date","home_abbr","away_abbr","ml_eligible","ml_away","ml_home","ml_source","ml_source_row",
                  "ml_snapshot","market_home_no_vig","market_away_no_vig","ml_home_audit_status","ml_away_audit_status"):
            assert r[k]==older[gid][k]
        status = disposition(r)
        if status=="CHECK_SOURCE":
            supplement.append(derive(r,fields[gid],books[r["date"],r["away_abbr"],r["home_abbr"]],secondary[gid],raw))
            status = "DERIVED_RESEARCH_ONLY"
        if status=="BLOCKED":
            assert gid in fields and r["ml_away_audit_status"] in ("source_conflicted","suspicious_quarantine")
        counts[r["season_end"],r["game_type"],status,r["ml_source"],r["ml_snapshot"]] += 1
    assert len(supplement)==7 and sum(n for k,n in counts.items() if k[2]=="BLOCKED")==3
    return supplement,[dict(year=y,game_type=g,status=k,source=s,snapshot=t,games=n)
                       for (y,g,k,s,t),n in sorted(counts.items())]


if __name__=="__main__":
    for key,data in zip(("derived","counts"),run(Path.home()),strict=True):
        write_once("earlier_ml_"+key,csv_report(data))
