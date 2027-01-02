"""Season-forward archive coverage. Metadata and prices only. No forecast grading."""
from collections import Counter,defaultdict
from datetime import date,datetime
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import track_chronology as chrono
import workbook_formula_trace as w
from slate_composition import HERE,local,records,csv_report,write_once,monday
from selected_market_provenance import odds,line

PLAN = "4b38ec2ec97556caa26f224cf1966daca6813924e589f79fbc18b54a9dbebcbc"
PINS = {
    "historical_market_recovery_index":"604a13e8975fc72729fded2796e6bb439f95ecf2be4606d22f7d0dd3da3a0861",
    "early_quotes_boards":"28a90d0740a4acd18985b40ea5c6c55ca007dbf9092d5f57a81562471a707851",
    "early_quotes_markets":"7ba7ba1664e2eeedb807957293ae79bf80bf5473594dd4912af7bff43a53fbb8",
    "edition_market_pairs":"c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb",
    "track_chronology_summary":"e0c235b32e63973a9a1c7701b43a270a9e14c46c851b9784ae788aea5cafd591",
    "track_chronology_archive":"803f892688d0cdd565b801a2142e46ef62d2e8ffd8ab7cc1f53190efa8d4c439"
}
MARKETS = {"ML":("H","A"),"PL":("H","A"),"OU":("O","U")}
PRICE = ("no_quote","inputs","no_track","line","prices","issuance")
STRUCT = ("no_quote","inputs","line","issuance")
IDENTITY = ("game_id","capture_utc","response_sha256","event_id")


def read(name):
    return records(local(HERE/(name+".csv"),PINS[name]))


def unique(rows,fields):
    data = {}
    for r in rows:
        key = tuple(r[f] for f in fields)
        assert all(key) and key not in data
        data[key] = r
    return data


def archives(home):
    package = home/"Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip"
    repair = home/"Documents/ChatGPT/Gambling/outputs/NHL_RESEARCH_20261205_RECOVERED/NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip"
    for name,rows in zip(("summary","archive"),chrono.audit(package),strict=True):
        assert csv_report(rows).encode()==local(HERE/("track_chronology_"+name+".csv"),PINS["track_chronology_"+name])
    with ZipFile(package) as z:
        master = unique(records(w.checked(z,w.MASTER)),("game_id",))
        tracks = unique(records(w.checked(z,w.PRED)),("game_id","track"))
    assert sha256(repair.read_bytes()).hexdigest()==w.REPAIR
    with ZipFile(repair) as z:
        v3 = unique(records(w.checked(z,w.V3)),("game_id",))
    assert len(master)==6551 and master.keys()==v3.keys() and len(tracks)==13604
    return master,tracks,v3


def observed():
    boards = unique(read("early_quotes_boards"),IDENTITY)
    pairs = unique(read("edition_market_pairs")+read("early_quotes_markets"),(*IDENTITY,"market"))
    assert len(boards)==272 and len({k[2] for k in boards})==41
    assert set(pairs)=={(*key,k) for key in boards for k in MARKETS}
    groups = defaultdict(list)
    for key,board in boards.items():
        assert board["common_clock"] in ("0","1") and board["forecast_issuance"]=="UNVERIFIED"
        datetime.strptime(key[1],"%Y%m%d%H%M%S")
        assert key[1]<datetime.fromisoformat(board["cutoff_utc"]).strftime("%Y%m%d%H%M%S")
        for k in MARKETS:
            r = pairs[(*key,k)]
            assert (r["side"],r["other"])==MARKETS[k]
            assert all(r[x] for x in ("market_id","outcome_id","other_outcome_id","price_id","other_price_id"))
            assert r["outcome_id"]!=r["other_outcome_id"] and r["price_id"]!=r["other_price_id"]
            left,right = line(r["handicap"]),line(r["other_handicap"])
            if k=="ML":
                assert left is None and right is None
            elif k=="PL":
                assert abs(left)==Decimal("1.5") and left==-right
            else:
                assert left==right and left>0
            groups[key[0],k].append((board,r))
    assert len(groups)==654 and all(sum(b["edition"]=="selected" for b,r in g)==1 for g in groups.values())
    return groups


def failure(clock,present,compatible,prices=None):
    if not clock:
        return "inputs"
    if not present:
        return "no_track"
    if not compatible:
        return "line"
    if prices is False:
        return "prices"
    return "issuance"


def deepest(part,kind):
    # Maximum consecutive checks passed by any *one* observation. Never merge conditions across editions.
    stages = PRICE if kind=="price" else STRUCT
    return max((r[kind+"_first"] for r in part),key=stages.index,default="no_quote")


def check(pair,info,struct,price,v3):
    b,r = pair
    gid,k = info["game_id"],info["market"]
    assert (b["season"],b["date"],b["away"],b["home"])==tuple(info[x] for x in ("season","date","away","home"))
    clock = b["common_clock"]=="1"
    book = line(r["handicap"])
    a,h = odds(r["american"]),odds(r["other_american"])
    structural = book==line(struct["line"])
    assert int(r.get("contract_match",r.get("outcome_line_match")))==structural
    compatible = left = right = None
    status = "NO_ARCHIVED_TRACK"
    if price:
        compatible = book==line(price["line"])
        left = a==odds(price["home_price"])
        right = h==odds(price["away_price"])
        status = ("DIFFERENT_LINE" if not compatible else "LINE_AND_BOTH_PRICES_MATCH"
                  if left and right else "LINE_ONLY")
    assert status==r.get("price_contract",r.get("workbook_contract"))
    price_first = failure(clock,bool(price),compatible,left and right)
    assert (price_first=="issuance")==(k in b["price_candidate"].split())
    repaired = ""
    if k=="ML" and v3["ml_eligible"]=="1":
        assert v3["ml_direct_selected_book"] and "bovada" not in v3["ml_direct_selected_book"].lower()
        repaired = int((a,h)==(Decimal(v3["ml_home"]),Decimal(v3["ml_away"])))
    keys = ("market_id","outcome_id","other_outcome_id","price_id","other_price_id")
    def bit(x):
        return "" if x is None else int(x)
    return dict(game_id=gid,market=k,edition=b["edition"],capture_utc=b["capture_utc"],
                response_sha256=b["response_sha256"],event_id=b["event_id"],**{x:r[x] for x in keys},
                clock=int(clock),struct_line=int(structural),price_line=bit(compatible),
                left_price_equal=bit(left),right_price_equal=bit(right),source_status=status,
                v3_other_book_equal=repaired,price_first=price_first,
                structural_first=failure(clock,True,structural),issuance="UNVERIFIED")


def measures(part,has_track):
    p = deepest(part,"price")
    s = deepest(part,"structural")
    return dict(p_first=p,s_first=s,
                clock_failed=int(any(not r["clock"] for r in part)),
                no_track=int(not has_track),
                struct_line_failed=int(any(r["struct_line"]==0 for r in part)),
                price_line_failed=int(any(r["price_line"]==0 for r in part)),
                price_failed=int(any(r["source_status"]=="LINE_ONLY" for r in part)),
                exact_terms=int(any(r["source_status"]=="LINE_AND_BOTH_PRICES_MATCH" for r in part)),
                v3_equal=int(any(r["v3_other_book_equal"]==1 for r in part)),
                issuance_unverified=int(bool(part)))


def summarize(rows,cohort):
    c = Counter()
    for r in rows:
        c["games"]+=1
        c["original_games"]+=r["original_game"]
        c["tracks"]+=r["price_track"]
        c["observed"]+=int(r["editions"]>0)
        c["observed_track"]+=int(r["editions"]>0 and r["price_track"])
        for f in ("p_first","s_first"):
            c[f+"_"+r[cohort+"_"+f]]+=1
        for f in measures([],False):
            if not f.endswith("_first"):
                c[f]+=r[cohort+"_"+f]
    for f,stages in [("p_first",PRICE),("s_first",STRUCT)]:
        assert sum(c[f+"_"+k] for k in stages)==len(rows)
    return {k:c[k] for k in ("games","original_games","tracks","observed","observed_track",
            *("p_first_"+x for x in PRICE),*("s_first_"+x for x in STRUCT),
            *(x for x in measures([],False) if not x.endswith("_first")))}


def strata(games,by_week):
    groups = defaultdict(list)
    for g in games:
        key = (g["season"],g["role"],g["stage"],g["week"] if by_week else "all",g["market"])
        groups[key].append(g)
        if not by_week:
            groups["all","mixed","mixed","all",g["market"]].append(g)
    return [dict(season=y,role=r,stage=s,monday=w,market=k,cohort=c,**summarize(rows,c))
            for (y,r,s,w,k),rows in sorted(groups.items()) for c in ("selected","any")]


def build(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE.parents[1]/"decisions/2026-12-29-nhl-market-coverage-protocol.md",PLAN)
    master,tracks,v3 = archives(home)
    groups = observed()
    schedule = unique(read("historical_market_recovery_index"),("game_id",))
    assert len(schedule)==4198
    games,editions = [],[]
    for key,g in sorted(schedule.items()):
        gid = key[0]
        m,v = master[key],v3[key]
        for f in ("date","season_label","away_abbr","home_abbr"):
            assert g[f]==m[f]==v[f]
        assert m["validation_role"]==v["validation_role"]
        assert int(m["original_game_present"])+int(m["reconstructed_game"])==1
        for k,(left,right) in MARKETS.items():
            struct = tracks[gid,k+"_outcome"]
            price = tracks.get((gid,k+"_price"))
            field = chrono.SOURCES[k][0]
            assert bool(m[field+"_source_row"])==bool(price)
            pair_state = "PAIRED" if (gid,k) in groups else "UNSCORED"
            info = dict(game_id=gid,season=g["season_label"],role=m["validation_role"],
                        stage=struct["evaluation_status"],date=g["date"],week=monday(date.fromisoformat(g["date"])),
                        away=g["away_abbr"],home=g["home_abbr"],market=k,left=left,right=right,
                        left_quote=pair_state,right_quote=pair_state,original_game=int(m["original_game_present"]),
                        price_track=int(bool(price)),source_row=m[field+"_source_row"],struct_line=struct["line"],
                        price_line=price["line"] if price else "",v3_other_book=v["ml_direct_selected_book"] if k=="ML" else "",
                        v3_observation=v["ml_direct_observation_id"] if k=="ML" else "",replay="BLOCKED")
            subset = [check(pair,info,struct,price,v) for pair in groups.pop((gid,k),[])]
            editions.extend(subset)
            info["editions"] = len(subset)
            for name,part in (("selected",[r for r in subset if r["edition"]=="selected"]),("any",subset)):
                info.update({name+"_"+f:x for f,x in measures(part,bool(price)).items()})
            games.append(info)
    assert not groups and len(games)==12594 and len(editions)==816
    assert len({r["game_id"] for r in editions})==218
    return games,editions,strata(games,False),strata(games,True)


if __name__=="__main__":
    for label,rows in zip(("games","editions","summary","weeks"),build(Path.home()),strict=True):
        write_once("market_coverage_"+label,csv_report(rows))
