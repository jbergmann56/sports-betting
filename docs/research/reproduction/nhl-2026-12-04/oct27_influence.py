"""Replay the 14 archived comparisons first. No odds, scoring changes or retrospective enrollment."""
import ast
from collections import Counter
from datetime import datetime
from io import BytesIO
from itertools import product
import json
from math import isclose, isfinite
from pathlib import Path
from statistics import mean
import sys
from zipfile import ZipFile

import feature_vintage as vintage
import october_cohort as oc
from november_linkage import pin, write_once

HERE = Path(__file__).resolve().parent
PLAN = "ec23018b2d4fa1b4e61bf64121282031357f80a12409453690757f6819559171"
STALE = "2026020190"
DATES = ("2026-10-27","2026-10-28")
MARKETS = ("ML","PL","OU")
METRICS = ("brier","log")
PINS = {
    "october_cohort_games":"103e35ef5a983284d88e315ff65f6bd1e0cd1e4dbfc9a02757c99e2cb348f087",
    "october_cohort_scores":"ad8ebd61c363e88292c2ee4d46bf7c365f7a708b93dca979a3e40127b68054a0",
    "feature_vintage_comparison":"9cce319e846cfbd40e929be0131382afeb20109a3f0fa05c5da78dc367a327a0",
    "feature_vintage_history":"3e717d0eb13924970a2f731cc429b7274dc2011dcbd054350f85221a222dea64",
    "oct27_display_crosswalk":"d68c71b4045db14efd410e76aef01bd1217e020346aa175d46faeb7324c844c0"
}


def checked(name):
    return pin((HERE/(name+".csv")).read_text(encoding="utf8").encode(),PINS[name])


def replay(root):
    if not __debug__:
        raise RuntimeError("assertions required")
    pin((HERE/"../../decisions/2026-12-29-nhl-oct27-influence-protocol.md").read_text(encoding="utf8").encode(),PLAN)
    rows = oc.audit(root)
    assert oc.render(rows).encode()==checked("october_cohort_games")
    assert oc.render(oc.summaries(rows)).encode()==checked("october_cohort_scores")
    return rows


def unique(rows,make_key):
    index = {make_key(r):r for r in rows}
    if len(index)!=len(rows):
        raise ValueError("duplicate evidence key")
    return index


def source_rows(prior,inner,features):
    # Compare archived numbers to one another. No recalculation of probabilities.
    raw = json.loads(inner.read("sources/ORIGINAL_SCORED_LEDGER.json"))
    ledger = unique([r for r in raw if r["model_role"]=="CHAMPION" or r["model"]==oc.V15],
                    lambda r:(str(r["game_id"]),r["market"],r["selection"],r["model"]))
    joint = unique(oc.read_csv(inner.read("sources/JOINT_60_CONTRACTS.csv")),
                   lambda r:(r["game"],r["market"],r["selection"]))
    points = unique(oc.read_csv(inner.read("sources/JOINT_10_GAME_PROBABILITIES.csv")),lambda r:r["game"])
    assert len(ledger)==80 and len(joint)==60 and len(points)==10
    assert set(points)==set(features)
    for name,p in points.items():
        assert p["v15_frozen_full_goal_mean"]==features[name]["mean_goals"]
    counts = Counter()
    for r in prior:
        game,m,sel,model = r["game"],r["market"],r["selection"],r["preserved_model_id"]
        if model==oc.JOINT[27]:
            token = sel.split()[0]
            orig = joint.pop((game,m,token))
            assert orig["model"]==model and float(orig["line"])==float(r["line"])
            p,q = float(orig["model_p"]),float(orig["p_push"])
            if m in ("ML","PL"):
                a,h = game.split("@")
                assert token in (a,h)
                side = "home" if token==h else "away"
                field = "ml" if m=="ML" else "minus15" if float(r["line"])<0 else "plus15"
                assert abs(float(points[game]["candidate_"+side+"_"+field])-p)<1e-12
        else:
            orig = ledger.pop((r["game_id"],m,sel,model))
            assert orig["game"].replace(" ","")==game and orig["line"]==r["line"]
            p,q = orig["model_p_win"],orig["model_p_push"]
        assert p==r["p_win"] and q==r["p_push"]
        counts[model,m]+=1
    assert not joint and not ledger
    return counts


def revised_inputs(code,older,updated):
    # Read literals only. The old script and its dependencies are never executed.
    tree = ast.parse(code)
    node, = [n for n in tree.body if isinstance(n,ast.Assign) and
             any(isinstance(t,ast.Name) and t.id=="OFFICIAL_COMPLETED_OCT26" for t in n.targets)]
    extra = ast.literal_eval(node.value)
    assert len(extra)==3 and all(r["date"]=="2026-10-26" for r in extra)
    records = oc.read_csv(older)
    for r in extra:
        r["total_goals"] = r["away_goals"]+r["home_goals"]
        r["home_goal_margin"] = r["home_goals"]-r["away_goals"]
    if oc.render(records+extra).encode()!=updated:
        raise ValueError("revision differs from subsequent receipt")


def provenance(root,rows):
    files, stamps, prior, later = oc.freeze(root)
    fixtures = {d:oc.official(root,d,stamps[d]) for d in (27,28)}
    stale, = [r for r in oc.read_csv(checked("feature_vintage_comparison")) if r["timing"]=="STALE_INPUT"]
    assert (stale["game_id"],stale["game"],stale["changed_count"])==(STALE,"LAK@CHI","10")
    folder = root/vintage.CACHE/"recovered"
    history = {int(r["games"]):pin((folder/("CURRENT_SEASON_RESULTS_THROUGH_OCT"+r["last_date"][-2:]+".csv")).read_bytes(),r["sha256"])
               for r in oc.read_csv(checked("feature_vintage_history"))}
    revised = pin(files["score_revised.py"],"56c51cfdf32f1cc7024fa8231ce4c74311739f33c5d846cb3282dd3d0ab4032f")
    revised_inputs(revised,history[184],history[187])
    assert history[198]==files["CURRENT_SEASON_RESULTS_THROUGH_OCT27.csv"]
    inputs = json.loads(files["SCORING_MANIFEST.json"])["input_sha256"]
    assert inputs["results_history"]==oc.digest(history[198])
    assert inputs["day0_engine"]==oc.digest(files["day0_production.py"])
    assert inputs["day0_coefficients"]==oc.digest(files["DAY0_2026_27_FROZEN_SEGMENT_PARAMETERS.json"])
    assert inputs["joint_engine"]==oc.JOINT_ENGINE
    with ZipFile(BytesIO(files["NHL_PROSPECTIVE_FREEZE_2026_10_27_DAY0_V15_JOINT.zip"])) as inner:
        original = json.loads(inner.read("sources/ORIGINAL_SCORING_MANIFEST.json"))
        assert original["history_sha256"]==oc.digest(history[184])
        assert original["day0_frozen_sha256"]==inputs["day0_coefficients"]
        assert original["v15_model_sha256"]==inputs["v15_model"]==oc.COUNT
        joint = json.loads(inner.read("sources/JOINT_MODEL_MANIFEST.json"))
        assert inner.read("sources/JOINT_10_GAME_PROBABILITIES.csv")==files["OCT27_FROZEN_V15_JOINT_SCORE_CANDIDATES.csv"]
        f = pin((folder/"OCT27_matchup_feature_audit.csv").read_bytes(),joint["sha256"]["matchup_feature_audit.csv"])
        features = unique(oc.read_csv(f),lambda r:r["game"])
        counts = source_rows(prior,inner,features)
    assert len(counts)==7 and set(counts.values())=={20}
    msg = pin((root/"NHL_OCT27_DELIVERY_20261229T0801Z/messages.json").read_bytes(),"976a229553309bc1046d5efc7d3f144ac0127c8e92425d4dc77e0da1a90b9512")
    messages = {r["id"][:8]:r for r in json.loads(msg)}
    assert stamps[27]<messages["29955d16"]["start"]<messages["04b38503"]["end"]
    assert datetime.fromisoformat(messages["04b38503"]["end"])<min(datetime.fromisoformat(t[2]) for t in fixtures[27].values())
    displayed = oc.read_csv(checked("oct27_display_crosswalk"))
    assert len(displayed)==len(unique(displayed,lambda r:(r["game_id"],r["market"],r["display_column"])))==66
    assert all(r["enrollment"]=="BLOCKED_NO_BOOK_RECEIPT" for r in displayed)
    names = {gid:"@".join(pair) for mapping in fixtures.values() for pair,(gid,_,_) in mapping.items()}
    assert len(names)==15
    original_ids = {r["game_id"] for r in prior}
    revision = {r["game_id"] for r in displayed}
    assert revision=={r[0] for r in fixtures[27].values()} and revision-original_ids=={"2026020198"}
    assert {r["game_id"] for r in rows}==set(names)-{"2026020198"}
    return names,[dict(game_id=gid,game=names[gid],oct27_ten=int(gid in original_ids),
                       oct27_later_display=int(gid in revision),oct28=int(gid not in revision),
                       comparison_included=int(gid in original_ids or gid not in revision),
                       original_team_inputs="STALE" if gid==STALE else "NO_TEAM_CHANGE" if gid in original_ids
                       else "ABSENT_FROM_TEN" if gid in revision else "HISTORY_THROUGH_OCT27",
                       later_issuance="UNVERIFIED" if gid in revision else "NOT_APPLICABLE")
                  for gid in sorted(names)]


def validate(rows):
    index = unique(rows,lambda r:(r["game_id"],r["market"]))
    games = {r["game_id"] for r in rows}
    if len(games)!=14 or set(index)!={(g,m) for g in games for m in MARKETS} or STALE not in games:
        raise ValueError("need original matched market set")
    for g in games:
        if len({index[g,m]["date"] for m in MARKETS})!=1:
            raise ValueError("split game")
    if Counter(r["date"] for r in rows)!={DATES[0]:30,DATES[1]:12}:
        raise ValueError("unexpected date mix")
    for r in rows:
        for metric in METRICS:
            a,b,x = (r[k] for k in ("baseline_"+metric,"challenger_"+metric,metric+"_gain"))
            if not all(map(isfinite,(a,b,x))) or min(a,b)<0 or abs(a-b-x)>1e-12:
                raise ValueError("inconsistent loss")
    return sorted(games)


def date_flip(gains,weights):
    if len(gains)!=2 or len(weights)!=2 or min(weights)<=0 or not all(map(isfinite,gains)):
        raise ValueError("expected two dates")
    null = [abs(sum(s*w*g for s,w,g in zip(signs,weights,gains,strict=True)))
            for signs in product((-1,1),repeat=2)]
    p = sum(v>=null[0]-1e-14 for v in null)/4
    return p,min(1.,6*p)


def summarize(rows,metric,omit=""):
    members = [r for r in rows if r["game_id"]!=omit]
    groups = [[r for r in members if r["date"]==d] for d in DATES]
    counts = list(map(len,groups))
    if not min(counts) or sum(counts)!=len(members):
        raise ValueError("missing day")
    gains = [mean(r[metric+"_gain"] for r in g) for g in groups]
    out = {}
    for mode,group in zip(("oct27","oct28","pooled","equal_date"),groups+[members,members],strict=True):
        if mode=="equal_date":
            a,b = (mean(mean(r[role+"_"+metric] for r in g) for g in groups)
                   for role in ("baseline","challenger"))
        else:
            a,b = (mean(r[role+"_"+metric] for r in group) for role in ("baseline","challenger"))
        p,q = date_flip(gains,counts if mode=="pooled" else [1,1]) if mode in ("pooled","equal_date") else ("","")
        out[mode] = dict(n=len(group),pushes=sum(int(r["push"]) for r in group),
                         day0=a,alternative=b,gain=a-b,date_sign_p=p,bonferroni_six=q)
    return out


def flip(x,y):
    return int(x*y<0)


def compare(rows,names):
    games = validate(rows)
    summary,loo,stale = [],[],[]
    for market,metric in product(MARKETS,METRICS):
        sample = [r for r in rows if r["market"]==market]
        meta = dict(market=market,metric=metric)
        base = summarize(sample,metric)
        without = {g:summarize(sample,metric,g) for g in games}
        for label,stats in (("original",base),("omit_LAK_CHI",without[STALE])):
            for weighting,r in stats.items():
                summary.append(dict(**meta,sample=label,weighting=weighting,**r))
        for mode in ("pooled","equal_date"):
            original = base[mode]["gain"]
            changes = {g:t[mode]["gain"]-original for g,t in without.items()}
            for g,change in changes.items():
                deleted = without[g][mode]
                rank = 1+sum(abs(x)>abs(change)+1e-14 for x in changes.values())
                loo.append(dict(**meta,weighting=mode,excluded=g,matchup=names[g],remaining=deleted["n"],
                                pushes=deleted["pushes"],gain=deleted["gain"],change=change,
                                abs_change_rank=rank,reversal=flip(original,deleted["gain"])))
                if g==STALE:
                    reduced = [x[mode]["gain"] for x in without.values()]
                    stale.append(dict(**meta,weighting=mode,original=original,without_stale=deleted["gain"],
                                      change=change,rank=rank,stale_reversal=flip(original,deleted["gain"]),
                                      minimum=min(reduced),maximum=max(reduced),
                                      reversals=sum(flip(original,v) for v in reduced)))
    return summary,loo,stale


def audit(root):
    rows = replay(root)
    names,coverage = provenance(root,rows)
    summary,loo,stale = compare(rows,names)
    reference = {(r["market"],r["metric"]):r for r in oc.summaries(rows)}
    for s in summary:
        if s["sample"]=="original":
            old = reference[s["market"],s["metric"]]
            key = dict(pooled="gain",equal_date="date_balanced_gain",oct27="oct27_gain",oct28="oct28_gain")
            assert isclose(s["gain"],old[key[s["weighting"]]],abs_tol=1e-12)
    assert (len(summary),len(loo),len(stale))==(48,168,12)
    return {k:oc.render(v) for k,v in dict(coverage=coverage,summary=summary,omissions=loo,impact=stale).items()}


if __name__=="__main__":
    for name,body in audit(Path(sys.argv[1])).items():
        if "--save" in sys.argv:
            write_once("oct27_influence_"+name,body)
        else:
            print(name,oc.digest(body.encode()))
