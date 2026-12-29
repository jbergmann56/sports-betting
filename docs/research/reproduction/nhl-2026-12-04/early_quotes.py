"""Historical board timing and August additions. No issuance inference or scoring."""
from collections import Counter,defaultdict
from datetime import datetime,timedelta
from pathlib import Path

import edition_24h as prior
import edition_market_provenance as ep
import summer_coupons as summer
import summer_inputs as inp
from alternate_bovada_editions import utc
from nhl_club_clock import index
from selected_market_provenance import line,odds
from summer_inputs import HERE,local,records,csv_report,write_once

PLAN = "1efd9b41f7c325430ce26e1ad6a46ec7b5e58a962e811a0ba3e2b9a3c055904d"
SUMMER = {"queries":"13cb6e26c5a52076c55479e38d16e6957fe3c9c0b33518eb68caadd54f2de116",
          "sources":"eb89c52203f8b5b7c8827b864dd8081224b37d5d4b5650c43907c42a82138783",
          "sides":"a7e922774e6b56b8278e3a33d7eebad5b9aec37b7da8f3ff5ed1985ac8fac9a2"}
HOURS = (6,12,24,48,168,None)
dt = datetime.fromisoformat


def book_status(book,market,left,right):
    if not book or market!="OU":
        return "NO_ARCHIVED_TRACK"
    assert (left["side"],right["side"])==("O","U") and line(left["handicap"])==line(right["handicap"])
    if line(left["handicap"])!=book["total"]:
        return "DIFFERENT_LINE"
    if (odds(left["american"]),odds(right["american"]))==(book["over"],book["under"]):
        return ep.EXACT
    return "LINE_ONLY"


def history(gid,cap,schedule,regime,last_end):
    game = schedule[gid]
    a,h = game["away_abbr"],game["home_abbr"]
    prior_games = [g for g in schedule.values() if g["season_label"]==game["season_label"] and g["date"]<game["date"]]
    team = [g for g in prior_games if {a,h}&{g["away_abbr"],g["home_abbr"]}]
    if team or regime!="previous_season" or cap<last_end:
        raise ValueError("Opening-game prior inputs not established")
    # Count games that a league-wide current-season rule would require separately.
    recent = [g["game_id"] for g in prior_games if g["game_id"][4:6]=="02"
              and dt(g["start_time_utc"])>=cap-timedelta(hours=24)]
    return " ".join(sorted(recent))


def paired(group,market):
    left,right = ("O","U") if market=="OU" else ("H","A")
    assert len(group)==2 and {r["side"] for r in group}=={left,right}
    assert len({(r["capture_utc"],r["book_event_id"],r["response_sha256"],r["market_id"]) for r in group})==1
    return tuple(next(r for r in group if r["side"]==s) for s in (left,right))


def supplement(sides,book,tracks,existing,schedule,last_end):
    groups = defaultdict(list)
    for side in sides:
        k = ep.selected.MARKETS[side["market"]][0]
        groups[side["game_id"],side["capture_utc"],k].append(side)
    assert len(groups)==24
    later = {(r["game_id"],r["market"]):r for r in existing if r["capture_utc"]=="20240830183136"}
    selected = {(r["game_id"],r["market"]):r for r in existing if r["edition"]=="selected"}
    regimes = {r["game_id"]:r["regime"] for r in prior.read("league_srs_clock")}
    result = []
    for (gid,stamp,k),group in sorted(groups.items()):
        a,b = paired(group,k)
        v = book.get(gid)
        orig,ref = later[gid,k],selected[gid,k]
        earlier = history(gid,utc(stamp),schedule,regimes[gid],last_end)
        row = dict(game_id=gid,market=k,capture_utc=stamp,event_id=a["book_event_id"],
                   response_sha256=a["response_sha256"],side=a["side"],other=b["side"],market_id=a["market_id"])
        for field in ("american","handicap","outcome_id","price_id"):
            row[field],row["other_"+field] = a[field],b[field]
        status = book_status(v,k,a,b)
        structural = int(line(tracks[gid,k+"_outcome"])==line(a["handicap"]))
        assert row["side"]==orig["side"]==ref["side"] and status==orig["price_contract"]
        assert structural==int(orig["contract_match"]) and orig["team_clock"]=="1"
        aug_ids,aug_terms = ep.compare(row,orig)
        sel_ids,sel_terms = ep.compare(row,ref)
        assert aug_terms=="SAME_TERMS"
        equal = ""
        if v:
            # Workbook O/P are in visitor/home order. Never assign a market based on equality.
            expected = (v["O"],v["P"])
            prices = (odds(a["american"]),odds(b["american"]))
            equal = "same" if expected==prices else "reverse" if expected==prices[::-1] else "neither"
        row.update(outcome_track_line=tracks[gid,k+"_outcome"],outcome_line_match=structural,
            original_row=v["row"] if v else "",op_vs_left_right=equal,workbook_contract=status,
            august30_id=aug_ids,august30_terms=aug_terms,selected_id=sel_ids,selected_terms=sel_terms,
            team_history="NO_PRIOR_IN_SEASON",strength_rule=regimes[gid],prior_dates_within_or_after_24h=earlier,
            prior_regular_end_bound=last_end.isoformat(),quote_source_time="UNKNOWN",issuance="UNVERIFIED",replay="BLOCKED")
        result.append(row)
    return result


def make_boards(schedule,old,added):
    first = {day:min(dt(g["start_time_utc"]) for g in games.values()) for day,games in schedule.items()}
    base = {(r["game_id"],r["capture_utc"],r["response_sha256"],r["event_id"]):r for r in old}
    assert len(base)==len(old)==264
    groups = defaultdict(list)
    for r in added:
        groups[r["game_id"],r["capture_utc"],r["response_sha256"],r["event_id"]].append(r)
    assert len(groups)==8 and not base.keys()&groups.keys()
    sides = ep.load("sides")+records(local(HERE/"summer_coupons_sides.csv",SUMMER["sides"]))
    bodies = defaultdict(list)
    for r in sides:
        bodies[ep.identity(r)].append(r)
    assert bodies.keys()==base.keys()|groups.keys()
    chosen = {g:e for g,t,h,e in base if base[g,t,h,e]["edition"]=="selected"}
    assert len(chosen)==218
    reuse = Counter(k[2] for k in bodies)
    ids = defaultdict(set)
    for g,t,h,e in bodies:
        ids[g].add(e)
    result = []
    for key,body in sorted(bodies.items()):
        gid,t,h,e = key
        b = body[0]
        day = b["league_date"]
        game = schedule[day][gid]
        start = dt(game["start_time_utc"])
        cap = utc(t)
        cutoff = first[day] if b["population"]=="complete_date" else start
        assert len(body)==6 and cap<dt(b["deadline"])==cutoff<=start
        assert len({(r["original_url"],r["request_utc"],r["retrieved_utc"]) for r in body})==1
        if key in base:
            r = base[key]
            assert r["edition"]==b["edition"] and r["replay"]=="BLOCKED"
            common = int(r["common_clock"])
            exact = r["price_candidate"]
        else:
            assert {r["market"] for r in groups[key]}=={"ML","PL","OU"}
            common = int(all(r["team_history"]=="NO_PRIOR_IN_SEASON" and r["strength_rule"]=="previous_season"
                             and dt(r["prior_regular_end_bound"])<=cap for r in groups[key]))
            exact = " ".join(r["market"] for r in groups[key] if common and r["workbook_contract"]==ep.EXACT)
        result.append(dict(game_id=gid,season=game["season_label"],date=day,away=b["away"],home=b["home"],
              population=b["population"],edition=b["edition"],capture_utc=t,response_sha256=h,event_id=e,
              event_ids_for_game=len(ids[gid]),different_selected_id=int(e!=chosen[gid]),boards_in_response=reuse[h],
              scheduled_utc=start.isoformat(),first_utc=first[day].isoformat(),cutoff_utc=cutoff.isoformat(),
              game_seconds=int((start-cap).total_seconds()),first_seconds=int((first[day]-cap).total_seconds()),
              common_clock=common,price_candidate=exact,forecast_issuance="UNVERIFIED",replay="BLOCKED"))
    return result


def inside(seconds,hours):
    return seconds>0 and (hours is None or seconds<=hours*3600)


def all_games(rows):
    return {r["game_id"] for r in rows}


def slate_matches(expected,rows,hours):
    sources = defaultdict(list)
    for r in rows:
        if inside(r["first_seconds"],hours):
            sources[r["capture_utc"],r["response_sha256"]].append(r)
    return {k:v for k,v in sources.items() if all_games(v)==set(expected) and len(v)==len(expected)}


def horizons(schedule,boards):
    daily = defaultdict(list)
    for r in boards:
        daily[r["date"]].append(r)
    by_date = []
    for day,rows in sorted(daily.items()):
        expected = schedule[day]
        for hours in HOURS:
            data = dict(season=rows[0]["season"],date=day,max_hours=hours or "any",scheduled=len(expected))
            for label,part in (("selected",[r for r in rows if r["edition"]=="selected"]),("any",rows)):
                use = [r for r in part if inside(r["game_seconds"],hours)]
                present = all_games(use)
                data[label+"_games"] = len(present)
                data[label+"_complete_dates"] = int(present==set(expected))
                data[label+"_clock_games"] = len(all_games([r for r in use if r["common_clock"]]))
                data[label+"_price_games"] = len(all_games([r for r in use if r["price_candidate"]]))
            full = slate_matches(expected,rows,hours)
            valid = [k for k,v in full.items() if all(r["common_clock"] for r in v)]
            data.update(single_responses=len(full),single_dates=int(bool(full)),single_games=len(expected) if full else 0,
                        single_clock_dates=int(bool(valid)),single_clock_games=len(expected) if valid else 0,
                        latest_complete=max(full)[1] if full else "",latest_clock=max(valid)[1] if valid else "")
            by_date.append(data)
    stats = []
    for season in ("2022-23","2023-24","2024-25","all"):
        for hours in HOURS:
            part = [r for r in by_date if season in ("all",r["season"]) and r["max_hours"]==(hours or "any")]
            assert len(part)==len({r["date"] for r in part})
            stats.append(dict(season=season,max_hours=hours or "any",
                **{k:sum(r[k] for r in part) for k in part[0] if k.endswith(("_games","_dates","_responses"))}))
    assert stats[-1]["selected_games"]==stats[-1]["any_games"]==218
    assert stats[-1]["single_dates"]==30 and stats[-1]["single_games"]==168
    return stats,by_date


def run(home):
    if not __debug__:
        raise RuntimeError("Require assertions")
    local(HERE.parents[1]/"decisions/2026-12-29-nhl-early-quote-protocol.md",PLAN)
    root = home/"Documents/ChatGPT/Gambling/outputs"
    audit = prior.reports(root)
    for key,pin in (("boards",inp.wc.CLOCK),("reports","0d8ba62f905819f8004812e0103165b9b63f570c003a89eabf16a973c6b6cbd8")):
        assert audit[key].encode()==local(HERE/("edition_24h_"+key+".csv"),pin)
    old = records(audit["boards"].encode())
    for name,table in zip(SUMMER,summer.run(root),strict=True):
        assert csv_report(table).encode()==local(HERE/("summer_coupons_"+name+".csv"),SUMMER[name])
    schedule = index()
    games = {k:g for day in schedule.values() for k,g in day.items()}
    latest,ends = inp.prior_reports(root,games)
    last_end = max(dt(r["end_minute_utc"]) for r in ends.values())+timedelta(minutes=1)
    book = inp.workbook(home/"Downloads/NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip")
    features,tracks = inp.prior_inputs(home,book,games)
    for r in features.values():
        r["previous_final_game"] = latest[r["source_team"]]
    extra = supplement(records(local(HERE/"summer_coupons_sides.csv",SUMMER["sides"])),book,tracks,
                       prior.read("edition_market_pairs"),games,last_end)
    boards = make_boards(schedule,old,extra)
    stats,days = horizons(schedule,boards)
    return dict(ends=list(ends.values()),rates=list(features.values()),cells=[dict(game_id=k,**v) for k,v in book.items()],
                markets=extra,boards=boards,summary=stats,dates=days)


if __name__=="__main__":
    for name,rows in run(Path.home()).items():
        write_once("early_quotes_"+name,csv_report(rows))
