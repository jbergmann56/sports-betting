"""Descriptive follow-ups only. No segment routing or model changes."""
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.stats import poisson
import count_tie as tie
from count_forward import HERE, local, records, table
from november_linkage import pin, write_once
import original_v2_totals as v2

RATES = "1865832d7b45a90a635e6a71686bf4fb7218fc084d81cd9f5f3af853586ab0bc"
ARCHIVE = "fa1d3878bca82c87f28dd709c5e0e35d4c4ff00a23691a6b037463c8198f2c78"
CLOCKS = "c67a153e506cbf5f981b290a4da64c6e108863c1c8254812651c765d931bf42d"
MODEL = "e051d1665616c51e038a73cdc8a38f7c37c976bb4b73f3c8ab5d5aea71f90bfa"
SEGMENT = "daff0ce38266d27d0567b1f452c1cda53743c6739acc18e4bf21470206e28657"


def finish_check():
    rates = tie.inputs()
    old, models = tie.forecasts(rates)
    assert table(old).encode()==local(HERE/"count_tie_predictions.csv",ARCHIVE)
    goals,finish = tie.outcomes(rates)
    by = {r["game_id"]:int(r["year"]) for r in records(local(HERE/"short_history_rates.csv",RATES))}
    mask = np.array([by.get(r["game_id"],0) for r in rates])
    assert len(by)==np.sum(mask>0)==438
    mean,tied,_,mass = models["EXP"]
    out = []
    for label, subset in [("primary",mask>=2024)]+[(str(k),mask==k) for k in (2023,2024,2025)]:
        y,mode = goals[subset],finish[subset]
        p = poisson.sf(6,mean[subset])
        q = mass[subset,7:].sum(axis=1)
        over = y>=7
        reg = y-(mode!="REG").astype(int)
        assert np.all(reg[mode!="REG"]%2==0)
        assert sum(reg>=7)+sum((y==7)&(mode!="REG"))==sum(over)
        out.append(dict(group=label,games=len(y),OT=int(sum(mode=="OT")),SO=int(sum(mode=="SO")),
                        reg_over=int(sum(reg>=7)),OT_3_3=int(sum((y==7)&(mode=="OT"))),
                        SO_3_3=int(sum((y==7)&(mode=="SO"))),final_over=int(sum(over)),
                        actual=over.mean(),parent=p.mean(),tie_adjusted=q.mean(),
                        parent_brier=np.mean((p-over)**2),adjusted_brier=np.mean((q-over)**2),
                        actual_tied=np.mean(mode!="REG"),estimated_tied=np.mean(tied[subset])))
    return out


def prior_means(games):
    sums = defaultdict(Counter)
    for g in games:
        if g["game_type"]!="R":
            continue
        for s,t in (("home","away"),("away","home")):
            key = int(g["season_end"]),g[s+"_abbr"]
            sums[key].update(gf=int(g[s+"_goals"]),ga=int(g[t+"_goals"]),n=1)
    assert len(sums)==96 and all(v["n"]==82 for v in sums.values())
    return sums


def net(r, priors):
    values = {}
    sizes = []
    for s in ("home","away"):
        team = r[s+"_abbr"]
        total = priors[int(r["season_end"])-1,"ARI" if team=="UTA" else team]
        sizes.append(int(r[s+"_games_before"]))
        for metric in ("gf","ga"):
            actual = float(r[s+"_"+metric])
            assert abs(actual-total[metric]/total["n"])<1e-7
            values[s,metric] = r[s+"_"+metric+"_last10"]
    if min(sizes)==0:
        assert "" in values.values()
        return "EMPTY"
    current = (float(values["home","gf"])-float(values["home","ga"])
               -float(values["away","gf"])+float(values["away","ga"]))
    return ("SHORT" if min(sizes)<10 else "FULL")+(
        "_SAME" if abs(current-float(r["form_net_diff"]))<1e-7 else "_DIFFERENT")


def price_linkage(by,clocks):
    """Compare original price rows and timed contracts. No rules or directional filters."""
    pairs = records(local(HERE/"edition_market_pairs.csv",
        "c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb"))
    timed = {(r["game_id"],r["capture"],r["response"]):r for r in clocks}
    assert len(timed)==264
    out = []
    for r in pairs:
        i,market = r["game_id"],r["market"]
        clock = timed[i,r["capture_utc"],r["response_sha256"]]
        phase = by[i,"OU_outcome"]["phase"]
        if (market,phase) not in (("PL","Weeks 1-7"),("OU","Week 8+ regular")):
            continue
        assert clock["event"]==r["event_id"] and clock["edition"]==r["edition"]
        p = by.get((i,market+"_price"))
        check = "NO_ARCHIVED_TRACK"
        if p is not None:
            assert market=="PL" and r["side"]=="H" and r["other"]=="A" and p["phase"]==phase
            assert float(r["handicap"])==-float(r["other_handicap"])
            if float(r["handicap"])!=float(p["line"]):
                check = "DIFFERENT_LINE"
            elif (float(r["american"]),float(r["other_american"]))==(float(p["home_price"]),float(p["away_price"])):
                check = "LINE_AND_BOTH_PRICES_MATCH"
            else:
                check = "LINE_ONLY"
        assert r["price_contract"]==check
        out.append(dict(game_id=i,date=r["date"],phase=phase,market=market,edition=r["edition"],
                        capture=r["capture_utc"],response=r["response_sha256"],book_event=r["event_id"],
                        book_market=r["market_id"],side=r["side"],line=r["handicap"],
                        first_price=r["american"],second_price=r["other_american"],
                        quote_one=r["price_id"],quote_two=r["other_price_id"],
                        earlier_source_row=p["pl_source_row"] if p else "",earlier_line=p["line"] if p else "",
                        earlier_home=p["home_price"] if p else "",earlier_away=p["away_price"] if p else "",
                        status=check,issuance=r["forecast_issuance"],replay=r["replay"]))
    return out


def trace(root,dl):
    m,_,_,preds = v2.archive(root,dl)
    with ZipFile(dl/"NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip") as z:
        src = pin(z.read("nhl_validation/model_nhl.py"),MODEL)
        seg = pin(z.read("nhl_validation/segment_nhl.py"),SEGMENT)
    assert b"early=week.between(1,7)" in src and b"np.where(early,prior_gf" in src
    assert b"h['forecast_gap']=h.total_forecast-h.line" in seg
    fields = set(preds[0])
    assert not any("blend" in s.lower() or "net10" in s.lower() for s in fields)
    priors = prior_means([g for g in m if int(g["season_end"]) in (2022,2023,2024)])
    clocks = records(local(HERE/"opener_clocks.csv",CLOCKS))
    snapshots = Counter(r["game_id"] for r in clocks)
    chosen = {r["game_id"]:r for r in clocks if r["edition"]=="selected"}
    assert len(chosen)==len(snapshots)==218 and len(clocks)==264
    by = {(r["game_id"],r["track"]):r for r in preds}
    assert len(by)==len(preds)
    out = []
    for (i,t),r in sorted(by.items()):
        if t!="PL_outcome":
            continue
        ou = by[i,"OU_outcome"]
        early = r["early"]=="1"
        assert (r["phase"]=="Weeks 1-7")==early and ou["phase"]==r["phase"]
        assert r["form_net_diff"]==ou["form_net_diff"]
        check = float(r["home_gf"])-float(r["home_ga"])-float(r["away_gf"])+float(r["away_ga"])
        assert abs(check-float(r["form_net_diff"]))<1e-7
        for rec in (ou,by.get((i,"OU_price"))):
            if rec is None:
                continue
            assert abs(float(rec["total_forecast"])-float(rec["line"])-float(rec["forecast_gap"]))<1e-7
            assert rec["total_forecast"]==ou["total_forecast"]
        if (i,"PL_price") in by:
            assert r["form_net_diff"]==by[i,"PL_price"]["form_net_diff"]
        out.append(dict(game_id=i,year=r["season_end"],date=r["date"],phase=r["phase"],
                        original_early_net_check=net(r,priors) if early else "",
                        original_PL_price=int((i,"PL_price") in by),original_OU_price=int((i,"OU_price") in by),
                        retained_editions=snapshots[i],v01_dispatch="MISSING",issuance="UNVERIFIED"))
    assert len(out)==4198 and sum(r["retained_editions"] for r in out)==264
    return out,price_linkage(by,clocks)


def run(root,dl):
    if not __debug__:
        raise RuntimeError("Assertions required")
    terms,prices = trace(root,dl)
    ends = finish_check()
    write_once("short_history_lineage",table(terms))
    write_once("short_history_finishes",table(ends))
    write_once("short_history_prices",table(prices))


if __name__=="__main__":
    run(Path.home()/"Documents/ChatGPT/Gambling/outputs",Path.home()/"Downloads")
