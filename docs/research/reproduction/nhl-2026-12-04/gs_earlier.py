"""Prior-season Grand Salami margin replication. Historical development only."""
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile

import early_boards as early
import earlier_drive_fields as ed
import earlier_ml as em
import gap_edition as gap
import gs_one_year as yr
from gs_one_year import v, write_once, threadpool_limits

PLAN = "fbaabf80d5aa571750ec33a3c51ac3dbead629e58adc7b7e069209a79b1a29b4"
CHECKS = "0e7daf543145777b20e5660ac59a6bbd490087744e529a9d14ec6d39c5e9e65b"
PRIOR = {
    "gs_one_year_fits":"ad4cae596243bfea9624ec16295efcb2fa44b1599bd79b4f142fb631011e4950",
    "gs_one_year_excluded":"d12f410666c8668dc9eab398a139955b245d018d1c6aeec58f13d50a9ba220f5",
    "gs_one_year_dates":"fd264e386379a26de0dbc0081b3db34477c86c7fe34d7203758468a89e99964c",
    "gs_one_year_thresholds":"a0a40369c0ead8a59d8e0502233d0de6c42d10828e876294dac2694e89a5cb0d",
    "gs_one_year_tests":"8a43b3fc23e7499772efd52169a7d446c5599f5325e7305a32e31eb6935e7b74",
    "earlier_ml_derived":"7de1a2b7261312549e5b2457e2ed86e2ddfa841f48e50e4a702f9465a955224d",
    "earlier_ml_counts":"ed6eb94f2f04bdb068a1d6166870ff55fed2bcec5cf915d5c98fb6058680e4ce"
}
FLIP = "2021021211"
BOUNDARIES = {"2022020112","2022020116","2022020184","2022020463","2022020857","2023020678","2024020222"}
CUTS = tuple(Fraction(str(x)) for x in v.CUTS)


def assignment(r,derived=None):
    exact,_ = em.normalize(r["ml_away"],r["ml_home"])
    if derived is not None:
        assert not r["market_away_no_vig"] and derived["game_type"]=="R"
        assert Fraction(derived["away_fair_fraction"])==exact
        p = float(exact)
    else:
        p = float(r["market_away_no_vig"])
    assert abs(p-float(exact))<=5.01e-11
    stored,rational = v.bucket(p),bisect_right(CUTS,exact)
    if stored!=rational:
        a,h = (v.implied(float(r[k])) for k in ("ml_away","ml_home"))
        if r["game_id"] not in BOUNDARIES or (stored,rational,exact,p)!=(3,4,Fraction(13,20),1-h/(a+h)):
            raise ValueError("Unregistered cutoff discrepancy")
    return stored,rational,exact


def workbook(r,src,raw):
    n = int(Decimal(r["ml_source_row"]))
    q = src[n]
    assert str(int(q["game_id"]))==r["game_id"]
    assert (q["away"],q["home"],q["date"])==(r["away_abbr"],r["home_abbr"],r["date"])
    flip = q["reversed_orientation"]
    assert bool(flip)==(r["game_id"]==FLIP)
    for j,side in enumerate(("away","home")):
        column = ("c18_Away Odds","c19_Home Odds")[j]
        mapped = ("away","home")[j^flip]
        assert ed.normalized(raw[n][column])==ed.normalized(q["source_ml_"+side])==Decimal(r["ml_"+mapped])
        assert q[side+"_score"]==Decimal(r[mapped+"_goals"])
    return str(n),q["identity_status"]


def games(home,supplement):
    dl = home/"Downloads"
    recovered = home/"Documents/ChatGPT/Gambling/outputs/NHL_RESEARCH_20261205_RECOVERED"
    games = v.load(dl,recovered)
    later = {r["game_id"]:r for r in games}
    w = early.source(dl)
    src,raw = [{r["source_row"]:r for r in w[k]} for k in ("source","raw")]
    with ZipFile(dl/"NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as z:
        closing = gap.archive(z)
    with ZipFile(recovered/"NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip") as z:
        obs = v.indexed(z,v.OBS,"model_observation_id")
        script = z.read("reconstruction_scripts/integrate_sbr_direct_moneylines.py")
        assert b'"selected_away_no_vig": 1.0 - selected_home_no_vig' in script
    extra = {r["game_id"]:r for r in supplement if r["game_type"]=="R"}
    assert len(extra)==6 and all("SEA" in (r["away"],r["home"]) for r in extra.values())
    audit,review = [],[]
    for r in v.records(v.source.checked((dl/"NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv").read_bytes(),em.CSV)):
        y,i = r["season_end"],r["game_id"]
        if y not in ("2021","2022","2023","2024","2025") or r["game_type"]!="R":
            continue
        if i in later:
            g = later[i]
        else:
            assert y in ("2021","2022") and r["validation_role"]=="development"
            a,h = [int(Decimal(r[s+"_goals"])) for s in ("away","home")]
            g = dict(game_id=i,date=r["date"],season_end=y,away_goals=a,home_goals=h,margin=h-a,
                     status="TRAIN" if r["ml_eligible"]=="1" else "BLOCKED_MISSING_ML",role="development")
            games.append(g)
        if g["status"]=="BLOCKED_MISSING_ML":
            continue
        g["derived"] = i in extra
        stored,rational,exact = assignment(r,extra.get(i))
        assert g.get("bucket",stored)==stored
        g.update(bucket=stored,rational=rational)
        if stored!=rational:
            entry = obs[r["ml_direct_observation_id"]]
            assert entry["game_id"]==i and entry["away_no_vig"]==r["market_away_no_vig"]
            review.append(dict(game_id=i,date=r["date"],stored=r["market_away_no_vig"],exact=str(exact),
                               original_bin=stored,diagnostic_bin=rational,observation=r["ml_direct_observation_id"]))
        if i in later:
            continue
        if r["ml_source"]=="Workbook":
            ref,check = workbook(r,src,raw)
        elif "unspecified" in r["ml_source"]:
            (n,s,alias), = closing[r["date"],r["away_abbr"],r["home_abbr"]]
            for side in ("away","home"):
                assert Decimal(str(s[side+"_close_ml"]))==Decimal(r["ml_"+side])
                assert Decimal(str(s[side+"_final"]))==Decimal(r[side+"_goals"])
            ref,check = str(n),"closing_alias" if alias else "closing"
        else:
            ref,check = r["ml_direct_observation_id"],"direct"
            assert i=="2021020682" and r["ml_direct_selected_book"]=="draftkings"
            v.verify_selection(r,obs[ref])
            assert v.select_book([o for o in obs.values() if o["game_id"]==i])==("draftkings",False)
        audit.append(dict(game_id=i,date=g["date"],source=r["ml_source"],snapshot=r["ml_snapshot"],
                          reference=ref,mapping=check,derived=g["derived"],bucket=stored))
    assert len(games)==6116 and len(audit)==2178 and sum(r["derived"] for r in audit)==6
    assert {r["game_id"] for r in review}==BOUNDARIES and len(review)==7
    return sorted(games,key=lambda r:(r["date"],r["game_id"])),audit,review


def variant(game,mode):
    r = game.copy()
    if r["status"]!="BLOCKED_MISSING_ML":
        if mode=="rational":
            r["bucket"] = r["rational"]
        if (mode=="without_six" and r["derived"]) or (mode=="without_reversal" and r["game_id"]==FLIP):
            r["status"] = "BLOCKED_MISSING_ML"
    return r


def fold(games,year,mode):
    train,slates = [],defaultdict(list)
    for g in games:
        r = variant(g,mode)
        if r["season_end"]==year:
            slates[r["date"]].append(r)
        elif int(r["season_end"])==int(year)-1 and r["status"]=="TRAIN":
            train.append(r)
    assert sum(map(len,slates.values()))==1312
    cutoff = max(r["date"] for r in train)
    bins,pool,hist,size = yr.fit(train,year)
    rows,excluded = [],[]
    for day,group in sorted(slates.items()):
        missing = yr.verify_day(group,year,cutoff)
        if missing:
            excluded.append(dict(year=year,mode=mode,date=day,games=len(group),excluded_ids=" ".join(missing)))
            continue
        d = date.fromisoformat(day)
        actual = sum(g["margin"] for g in group)
        row = dict(year=year,mode=mode,date=day,week=str(d-timedelta(days=d.weekday())),games=len(group),
                   margin=actual,training_end=cutoff,source_role=group[0]["role"])
        for tag in ("one","pooled"):
            scores,probs = yr.predict(group,actual,bins,pool,hist,tag=="one")
            row.update({tag+"_"+m:scores[m] for m in yr.METRICS})
            for line,p in zip(yr.h.LINES,probs,strict=True):
                row[f"{tag}_{line}"] = p
        rows.append(row)
    fit = dict(year=year,mode=mode,train=len(train),bins=" ".join(map(str,size)),cutoff=cutoff,
               first=rows[0]["date"],last=rows[-1]["date"],dates=len(rows),games=sum(r["games"] for r in rows),
               ties=sum(r["margin"]==0 for r in rows))
    if mode in ("stored","rational"):
        expected = {"2022":(866,189,1312),"2023":(1312,177,1299),**yr.SIZES}
        assert (len(train),len(rows),fit["games"])==expected[year]
        assert {r["date"] for r in excluded}=={"2022":set(),"2023":{"2022-12-17"},**yr.EXCLUDE}[year]
    return fit,rows,excluded


def run(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    for name,digest in (("protocol",PLAN),("checks",CHECKS)):
        v.local(v.HERE.parents[1]/f"decisions/2026-12-29-nhl-gs-earlier-{name}.md",digest)
    prior = yr.run(home)
    earlier = em.run(home)
    for (name,digest),rows in zip(PRIOR.items(),prior+earlier,strict=True):
        assert v.csv_report(rows).encode()==v.local(v.HERE/(name+".csv"),digest)
    data,audit,review = games(home,earlier[0])
    fits,days,tests,checks,excluded = [],[],[],[],[]
    with threadpool_limits(limits=1):
        for y in ("2022","2023","2024","2025"):
            modes = ["stored","rational"]
            if y in ("2022","2023"):
                modes.extend(["without_six","without_reversal"])
            for mode in modes:
                fit,rows,missing = fold(data,y,mode)
                if y in ("2024","2025") and mode=="stored":
                    ref = [r for r in prior[2] if r["year"]==y]
                    for a,b in zip(rows,ref,strict=True):
                        assert all(a[k]==b[k] for k in a if k!="mode")
                fits.append(fit)
                excluded.extend(missing)
                days.extend(rows)
                for m in yr.METRICS:
                    if mode=="stored" and y in ("2022","2023"):
                        tests.append(yr.compare(rows,"pooled",m))
                    sub = [r for r in rows if m!="decisive_log" or r["margin"]!=0]
                    checks.append(dict(year=y,mode=mode,metric=m,n=len(sub),
                        difference=yr.fmean(r["one_"+m]-r["pooled_"+m] for r in sub)))
    assert len(tests)==6 and all(r["status"]=="OK" for r in tests)
    adjusted = v.holm({i:r["p"] for i,r in enumerate(tests)})
    for i,r in enumerate(tests):
        r["holm"] = adjusted[i]
    return audit,review,fits,excluded,days,tests,checks


if __name__=="__main__":
    for name,rows in zip(("audit","review","fits","excluded","dates","tests","checks"),run(Path.home()),strict=True):
        write_once("gs_earlier_"+name,v.csv_report(rows))
