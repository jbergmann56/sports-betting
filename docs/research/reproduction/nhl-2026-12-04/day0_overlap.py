"""Audit saved Day-0 training labels against all archived Bovada observations. No scoring."""
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import count_v6_training as v6
import day0_forward
import edition_blocks
from count_forward import HERE,local,records,table
from edition_24h import read
from october_cohort import ARCHIVE,FORWARD

BENCH = "c3ed7bf45765d96fcec202672df3366e93814d9c41f4f65f915777c204a9f0be"
ROLL = "c6fadc43611f616b348b8e03983606901cca043d66277f045c00da50ba978e91"
PARAMS = "32461fb1adf0e3dfa8ede4e2109522f6b00465bd7f2c94b8bc2a181c28e42437"
PHASE = "8be20b9c854cf8875435135127431c04189823a3f9569f8b5ce71629cf95f0ba"
MEMBERS = "08954589653d7414a358795cf9f2d0552289aae981506017a08cd447aaac640b"
LABEL = "day0_first_slate_2026_10_27/DAY0_2026_27_FROZEN_SEGMENT_PARAMETERS.json"
STATES = ("NO_CONTROL","LINE_DIFFERS","BOTH_PRICES_DIFFER","ONE_PRICE_EQUAL","BOTH_PRICES_EQUAL")
SIDES = {"ML":("home","away"),"PL":("home","away"),"OU":("over","under")}


def archived(root,downloads):
    outer = v6.checked((downloads/"NHL_FOUR_MODEL_BENCHMARK_PACKAGE_2026-11-17.zip").read_bytes(),BENCH)
    with ZipFile(BytesIO(outer)) as z:
        body = v6.checked(z.read("NHL_EXTERNAL_BASELINES_2026-11-17/inputs/nhl_models/"
                                 "NHL_DAY0_PRODUCTION_ROLLOUT_OCT27_2026_10_26.zip"),ROLL)
    with ZipFile(BytesIO(body)) as z:
        params = v6.checked(z.read("nhl_rebuild/"+LABEL),PARAMS)
        implementation = z.read("nhl_rebuild/day0_production.py")
        data = {k:v6.checked(z.read("nhl_rebuild/day0_recovered/expanded/"+k),h)
                for k,h in day0_forward.PINS.items()}
    with ZipFile(BytesIO(v6.checked((root/ARCHIVE).read_bytes(),FORWARD))) as z:
        assert params==z.read(LABEL)
        v6.checked(z.read("nhl_upgrade_2026_10_28/phase2_results_final/FITTED_PARAMETERS_RESEARCH.json"),PHASE)
    p = json.loads(params)
    v6.checked(implementation,p["implementation_sha256"])
    assert p["model"]=="NHL_DAY0_THREE_MARKET_K200_PRIOR_THROUGH_2025"
    controls = records(v6.checked(data["OBSERVED_PRICE_ALL_CONTROLS.csv"],p["controls_sha256"]))
    counts = Counter("|".join(r[k] for k in ("market","side","segment")) for r in controls)
    assert len(counts)==22 and counts=={k:v["training_quotes"] for k,v in p["coefficients"].items()}
    assert max(int(r["year"]) for r in controls)==p["max_training_season_end"]==2025
    return controls,records(data["CHRONOLOGICAL_DAY0_PREDICTIONS.csv"])


def side_keys(rows):
    result = {}
    for r in rows:
        k = r["game_id"],r["market"],r["side"]
        assert k not in result and r["side"] in SIDES[r["market"]]
        result[k] = tuple(r[c] for c in ("year","date","away","home","odds","book_source","segment"))
    return result


def pairs(controls,predictions):
    full = side_keys(controls)
    test = side_keys(predictions)
    assert len(full)==20470 and len(test)==9236
    assert test=={k:v for k,v in full.items() if int(v[0])>=2023}
    by_pair = defaultdict(dict)
    for (game,market,side),values in full.items():
        by_pair[game,market][side] = values
    for (_,m),pair in by_pair.items():
        assert set(pair)==set(SIDES[m])
        a,b = pair.values()
        assert a[:4]==b[:4] and a[5]==b[5]
    return by_pair


def seasonal(u,old,season,controls):
    ids = set(u.game_id.astype(str))
    saved = {r["game_id"] for r in records(local(HERE/"count_v6_fit_membership.csv",MEMBERS))
             if r["seasonal_candidate"]=="1"}
    assert len(ids)==2621 and ids==saved=={r["game_id"] for r in controls if r["market"]=="ML"
                                               and r["year"] in ("2023","2024")}
    fits = [f for f in old["pl"] if f["model"]=="PL_C3_PREGAME_CONTEXT"]
    assert len(fits)==2 and all(f["training_seasons"]==[2023,2024] for f in fits)
    s = fits[0]["scaling"]
    assert s==fits[1]["scaling"]
    assert s["mu_center"]==old["totals"][1]["scaling"]["mu_center"]==season["fits"][1]["scaling"]["mu_center"]
    def recent(n):
        return (u[f"home_gf_last{n}"]-u[f"home_ga_last{n}"])-(u[f"away_gf_last{n}"]-u[f"away_ga_last{n}"])
    def check(source,series,target,expected):
        assert len(series)==len(ids) and not series.isna().any()
        a,b = s[target]
        if target=="mu_center":
            a += 6
        mu,sd = series.mean(),series.std(ddof=0)
        ok = max(abs(mu-a),abs(sd-b))<1e-10
        assert ok==expected
        return dict(source=source,field=target,n=len(series),mean=mu,sd=sd,stored_mean=a,stored_sd=b,
                    both_match=int(ok))
    return [check("signed_home_strength",2*u.market_home_no_vig-1,"market_strength",True),
            check("b2b_difference_then_fill",(u.home_back_to_back-u.away_back_to_back).fillna(0),"b2b_home_diff",True),
            check("b2b_fill_then_difference",u.home_back_to_back.fillna(0)-u.away_back_to_back.fillna(0),"b2b_home_diff",False),
            check("recent_net_5",recent(5).fillna(0),"recent_net_home_diff",True),
            check("recent_net_10",recent(10).fillna(0),"recent_net_home_diff",False),
            check("day0_structural_total_forecast",u.day0_structural_total_forecast,"mu_center",False)]


def state(q,h,pair):
    m = q["market"]
    side,other = ("O","U") if m=="OU" else ("H","A")
    assert (q["side"],q["other"])==(side,other)
    if not pair:
        return "NO_CONTROL"
    assert h.game_type=="R"
    a,b = (pair[s] for s in SIDES[m])
    assert a[:4]==(str(h.season_end),q["date"],q["away"],q["home"])
    if m=="ML":
        assert not q["handicap"] and not q["other_handicap"]
    else:
        expected = (h.total_line,h.total_line) if m=="OU" else (-h.pl_away,h.pl_away)
        if (float(q["handicap"]),float(q["other_handicap"]))!=expected:
            return "LINE_DIFFERS"
    def value(price):
        return 100 if price=="EVEN" else float(price)
    same = int(value(q["american"])==float(a[4]))+int(value(q["other_american"])==float(b[4]))
    return STATES[2+same]


def overlap(rows,by_pair,master,ids):
    games = {str(h.game_id):h for h in master.itertuples()}
    exposed = {gid for gid,m in by_pair}
    assert len(games)==6551 and len(exposed)==6111
    out = []
    for r in rows:
        gid,m = r["game_id"],r["market"]
        h = games[gid]
        assert (r["season"],r["date"],r["away"],r["home"],r["role"])==(
            h.season_label,h.date,h.away_abbr,h.home_abbr,h.validation_role)
        assert r["forecast_issuance"]=="UNVERIFIED" and r["registry_v01"]=="MISSING" and r["replay"]=="BLOCKED"
        pair = by_pair.get((gid,m))
        out.append(dict(game_id=gid,date=r["date"],season=r["season"],role=r["role"],kind=h.game_type,
            market=m,edition=r["edition"],capture_utc=r["capture_utc"],response_sha256=r["response_sha256"],
            event_id=r["event_id"],market_id=r["market_id"],price_id=r["price_id"],other_price_id=r["other_price_id"],
            rollout_game=int(gid in exposed),rollout_and_fold_market=int(bool(pair)),seasonal_candidate=int(gid in ids),
            control_source=pair[SIDES[m][0]][5] if pair else "",terms=state(r,h,pair),
            verified_same_receipt=0,issuance="UNVERIFIED",replay="BLOCKED"))
    summary = []
    for s in ("2022-23","2023-24","2024-25"):
        for m in SIDES:
            for edition in ("selected","earlier"):
                group = [r for r in out if (r["season"],r["market"])==(s,m)
                         and (r["edition"]=="selected")== (edition=="selected")]
                if not group:
                    continue
                counts = Counter(r["terms"] for r in group)
                assert sum(counts[k] for k in STATES)==len(group)
                summary.append(dict(season=s,market=m,edition=edition,observations=len(group),
                    games=len({r["game_id"] for r in group}),rollout_games=len({r["game_id"] for r in group if r["rollout_game"]}),
                    seasonal_games=len({r["game_id"] for r in group if r["seasonal_candidate"]}),
                    **{k:counts[k] for k in STATES}))
    assert len(out)==sum(r["observations"] for r in summary)==792
    return out,summary


def reports(root,downloads):
    if not __debug__:
        raise RuntimeError("Assertions required")
    controls,predictions = archived(root,downloads)
    master,games,labels,_,old,season = v6.inputs(root)
    u = v6.reconcile(master,games,labels)
    checks = seasonal(u,old,season,controls)
    for k,v in edition_blocks.reports(root).items():
        assert (HERE/f"edition_blocks_{k}.csv").read_text(encoding="utf8")==v
    out,summary = overlap(read("edition_market_pairs"),pairs(controls,predictions),master,set(u.game_id.astype(str)))
    return dict(context=table(checks),observations=table(out),summary=table(summary))


if __name__=="__main__":
    for k,body in reports(Path(sys.argv[1]),Path(sys.argv[2])).items():
        p = HERE/f"day0_overlap_{k}.csv"
        if p.exists():
            assert p.read_text(encoding="utf8")==body
        else:
            with p.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(p.name,sha256(body.encode()).hexdigest())
