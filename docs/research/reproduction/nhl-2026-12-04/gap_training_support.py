"""Reconcile the original 2021/22 blanks to October 6 training eligibility. No fitted scores."""
from collections import Counter, defaultdict
from pathlib import Path
from decimal import Decimal
import sys

import champion_registry_lineage as registry
from slate_composition import HERE, local, records, csv_report, write_once

GAPS = "a45fa4a9122634d4e2f923b816ee40b80a79f7b5871f0d1eab5c1f319a12c3ac"
FIELDS = {"ML":("ml_away","ml_home"),"PL":("pl_price_away","pl_price_home","pl_away"),
          "OU":("over_price","under_price","total_line")}
SOURCE = {"ML":"ml","PL":"pl","OU":"total"}
SBR = "SportsbookReview archive via flancast90; book unspecified"
ORIGIN = {"Workbook":"capture_time_unknown",SBR:"closing","":""}


def index(rows):
    out = defaultdict(dict)
    for g in rows:
        key = g["game_id"],g["market"]
        assert g["field"] in FIELDS[g["market"]] and g["field"] not in out[key]
        assert g["original"]=="MISSING"
        out[key][g["field"]] = g
    return out


def classify(r,market,gaps):
    fields = FIELDS[market]
    assert {k for k in fields if not r[k]}==set(gaps)
    for f,g in gaps.items():
        assert (r["game_id"],market,r["date"],r["away_abbr"],r["home_abbr"])==(
            g["game_id"],g["market"],g["date"],g["away"],g["home"])
    for k in fields[:2]:
        if r[k]:
            assert Decimal(r[k]).is_finite() and abs(Decimal(r[k]))>=100
    if market=="OU":
        assert int(r["total_line_eligible"])==int(bool(r["total_line"]))
        for side in ("over","under"):
            assert int(r[side+"_roi_eligible"])==int(bool(r[side+"_price"] and r["total_line"]))
    else:
        assert int(r[market.lower()+"_eligible"])==int(not gaps)
        if market=="PL" and r["pl_away"]:
            assert abs(Decimal(r["pl_away"]))==Decimal("1.5")
    if gaps:
        return "MISSING_FIELDS"
    if market=="OU" and Decimal(r["total_line"])==int(r["total_goals"]):
        return "PUSH"
    return "PRICE_TRAINING"


def audit(base,gaps):
    # Restrict to the two development seasons, before the 2023 schema choice.
    by_key = index(gaps)
    gap_games = {gid for gid,m in by_key}
    used,seen,groups = set(),set(),defaultdict(Counter)
    for r in base:
        year = int(r["season_end"])
        if year not in (2021,2022):
            continue
        gid = r["game_id"]
        assert gid not in seen and int(gid[:4])+1==year
        assert int(r["base_fit_through_season"])==year-1
        seen.add(gid)
        for market,prefix in SOURCE.items():
            source,snap = r[prefix+"_source"],r[prefix+"_snapshot"]
            assert ORIGIN[source]==snap
            missing = by_key.get((gid,market),{})
            state = classify(r,market,missing)
            if missing:
                used.add((gid,market))
            scope = "this_market" if missing else ("other_only" if gid in gap_games else "no_gaps")
            group = groups[year,market,scope,source,snap]
            group["outcome_games"]+=1
            group[state]+=1
            group["missing_fields"]+=len(missing)
            later = [g for g in missing.values() if g["v3_and_v13_raw_value"]]
            group["later_values"]+=len(later)
            group["later_all_present"]+=int(bool(later) and len(later)==len(missing))
            group["later_day0_control"]+=int(any(g["day0_control_market"]=="1" for g in later))
    assert used==set(by_key) and len(seen)==2353 and len(gap_games)==1009
    rows = []
    for (year,m,scope,source,stamp),g in sorted(groups.items()):
        assert g["outcome_games"]==sum(g[k] for k in ("PRICE_TRAINING","PUSH","MISSING_FIELDS"))
        assert not g["PRICE_TRAINING"] or source
        rows.append(dict(year=year,market=m,scope=scope,source=source,snapshot=stamp,
                         outcome_games=g["outcome_games"],price_games=g["PRICE_TRAINING"],
                         pushes=g["PUSH"],incomplete=g["MISSING_FIELDS"],missing_fields=g["missing_fields"],
                         later_values=g["later_values"],later_all_present=g["later_all_present"],
                         later_day0_control=g["later_day0_control"],authenticated_bovada=0))
    for market in FIELDS:
        for kind,col in (("price","price_games"),("outcome","outcome_games")):
            counts = registry.chronology(base,market+"_"+kind)
            for year in (2021,2022):
                assert sum(r[col] for r in rows if r["year"]==year and r["market"]==market)==sum(
                    n for (_,y),n in counts.items() if y==year)
    assert [sum(r[k] for r in rows) for k in ("missing_fields","later_values","later_day0_control")]==[1086,57,14]
    return rows


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Require assertions")
    home = Path.home()
    _,files = registry.archives(home/"Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip",
           home/"Documents/ChatGPT/Gambling/outputs/NHL_RESEARCH_20261205_RECOVERED/NHL_MODEL_CURRENT_AUTHORITATIVE.zip")
    result = audit(files[registry.BASE],records(local(HERE/"gap_edition_fields.csv",GAPS)))
    body = csv_report(result)
    print(len(result),registry.sha256(body.encode()).hexdigest())
    if "--save" in sys.argv:
        write_once("gap_training_support",body)
