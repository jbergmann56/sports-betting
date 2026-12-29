"""Conditional research evaluation of immutable admissions; no source authentication or promotion."""
from collections import Counter, defaultdict
from datetime import date, timedelta
import hashlib
import math
import random
from zoneinfo import ZoneInfo
import nba_prospective_admission as admission

FIRST=admission.FIRST
LAST=admission.LAST
ZONE=ZoneInfo("America/Chicago")
DRAWS=3000
SEED=2911
ENDPOINTS=("margin_mae","total_mae","total_rmse","brier","log_loss")
FINAL_FIELDS={"slate_date","away","home","physical_id","status","home_score","away_score",
              "source_sha256","accessed_at"}
RECEIPT_FIELDS={"identity","decision_sha256","locked_at","clock_evidence_sha256"}

def fingerprint(obj):
    return hashlib.sha256(admission.canonical(obj).encode()).hexdigest()

def finite(value):
    return not isinstance(value,bool) and isinstance(value,(int,float)) and math.isfinite(value)

def key(row):
    return admission.identity(row)

def lock_index(bundle, receipts, asof):
    if bundle.get("summary",{}).get("window_first")!=str(FIRST) or bundle["summary"].get("window_last")!=str(LAST):
        raise ValueError("changed window")
    if admission.has_outcomes_or_accounts(bundle):
        raise ValueError("outcomes or accounts embedded in admission lock")
    decisions={}
    for row in bundle["private_decisions"]:
        if row.get("outcome_status")!="PENDING":
            raise ValueError("admission outcome status changed")
        ident=tuple(row["identity"])
        if len(ident)!=3 or ident in decisions or row["status"] not in ("ADMITTED","REJECTED"):
            raise ValueError("invalid or duplicate decision")
        key(dict(zip(admission.IDENTITY,ident)))
        if not FIRST<=date.fromisoformat(ident[0])<=LAST:
            raise ValueError("outside decision window")
        decisions[ident]=row
    locks={}
    for receipt in receipts:
        if not isinstance(receipt,dict) or set(receipt)!=RECEIPT_FIELDS:
            raise ValueError("receipt fields")
        ident=tuple(receipt["identity"])
        if ident in locks or ident not in decisions:
            raise ValueError("duplicate or unknown receipt")
        if receipt["decision_sha256"]!=fingerprint(decisions[ident]) or not admission.digest(receipt["clock_evidence_sha256"]):
            raise ValueError("decision lock changed or clock evidence absent")
        at=admission.timestamp(receipt["locked_at"])
        if at>asof:
            raise ValueError("future lock")
        locks[ident]=at
    if set(locks)!=set(decisions):
        raise ValueError("missing decision receipt")
    return decisions,locks

def prediction(row):
    values=row.get("predictions")
    if not isinstance(values,dict) or set(values)!={"R3","R4"}:
        raise ValueError("missing paired normalized forecasts")
    result={}
    for label in ("R3","R4"):
        p=values[label]
        if not isinstance(p,dict) or set(p)!={"margin","total","p_home"}:
            raise ValueError("prediction fields")
        if not all(finite(v) for v in p.values()) or not 0<=p["p_home"]<=1:
            raise ValueError("prediction values")
        result[label]=dict(p)
    return result

def segments(row):
    stage="UNAVAILABLE"
    fatigue="UNAVAILABLE"
    features=row.get("segments",{})
    if not isinstance(features,dict):
        return stage,fatigue
    h,a=features.get("games_home"),features.get("games_away")
    if type(h) is int and type(a) is int and min(h,a)>=0:
        stage="BOTH_BELOW_20" if max(h,a)<20 else "BOTH_AT_LEAST_20" if min(h,a)>=20 else "MIXED"
    hb,ab=features.get("home_b2b"),features.get("away_b2b")
    if type(hb) is bool and type(ab) is bool:
        fatigue="EQUAL_B2B" if hb==ab else "UNEQUAL_B2B"
    return stage,fatigue

def metrics(rows):
    if not rows:
        return None
    n=len(rows)
    observed=sum(r["home_win"] for r in rows)/n
    result={}
    for label in ("R3","R4"):
        margin=[]
        total=[]
        brier=[]
        logs=[]
        probs=[]
        bins=[[] for _ in range(10)]
        for row in rows:
            p=row["predictions"][label]
            margin.append(abs(p["margin"]-row["margin"]))
            total.append(p["total"]-row["total"])
            probability=p["p_home"]
            y=row["home_win"]
            probs.append(probability)
            brier.append((probability-y)**2)
            event_p=probability if y else 1-probability
            logs.append(-math.log(event_p) if event_p>0 else None)
            bins[min(9,int(probability*10))].append((probability,y))
        calibration=[]
        ece=0
        for i,items in enumerate(bins):
            count=len(items)
            mean_p=sum(x[0] for x in items)/count if count else None
            rate=sum(x[1] for x in items)/count if count else None
            if count:
                ece+=count/n*abs(mean_p-rate)
            calibration.append(dict(lower=i/10,upper=(i+1)/10,n=count,
                                    mean_p=mean_p,home_win_rate=rate))
        unbounded=sum(x is None for x in logs)
        result[label]=dict(n=n,margin_mae=sum(margin)/n,total_mae=sum(abs(x) for x in total)/n,
            total_rmse=math.sqrt(sum(x*x for x in total)/n),brier=sum(brier)/n,
            log_loss=None if unbounded else sum(logs)/n,unbounded_log_loss_games=unbounded,
            mean_p_home=sum(probs)/n,home_win_rate=observed,fixed_band_ece=ece,
            calibration=calibration)
    result["delta_R3_minus_R4"]={k:None if result["R3"][k] is None or result["R4"][k] is None
                              else result["R3"][k]-result["R4"][k] for k in ENDPOINTS}
    return result

def percentile(values,q):
    position=(len(values)-1)*q
    lower=int(position)
    upper=min(lower+1,len(values)-1)
    return values[lower]+(values[upper]-values[lower])*(position-lower)

def bootstrap(rows, unit):
    if unit not in ("week","date"):
        raise ValueError("cluster unit")
    groups=defaultdict(list)
    for row in rows:
        day=date.fromisoformat(row["identity"][0])
        cluster=day-timedelta(days=day.weekday()) if unit=="week" else day
        groups[str(cluster)].append(row)
    base=dict(unit=unit,clusters=len(groups),draws=DRAWS,seed=SEED)
    if len(groups)<2:
        return dict(base,status="INSUFFICIENT_CLUSTERS",intervals=None)
    # Resample paired losses, preserving each selected cluster's full game multiplicity.
    available=metrics(rows)["delta_R3_minus_R4"]
    values={k:[] for k in ENDPOINTS if available[k] is not None}
    rng=random.Random(SEED)
    ordered=[groups[k] for k in sorted(groups)]
    for _ in range(DRAWS):
        sample=[row for _ in range(len(ordered)) for row in rng.choice(ordered)]
        delta=metrics(sample)["delta_R3_minus_R4"]
        for endpoint in values:
            values[endpoint].append(delta[endpoint])
    intervals={}
    for endpoint in ENDPOINTS:
        if endpoint not in values:
            intervals[endpoint]=dict(interval=None,reason="UNBOUNDED_LOG_LOSS")
            continue
        samples=sorted(values[endpoint])
        intervals[endpoint]=dict(interval=[percentile(samples,.025),percentile(samples,.975)],reason=None)
    return dict(base,status="AVAILABLE",intervals=intervals,
        limitation="Few calendar-week clusters limit uncertainty resolution; no adjustment for prior model selection.")

def evaluate(bundle, candidates, finals, receipts, asof_at, final_window=False):
    """Inputs are private, independently authenticated elsewhere. Output includes private join records."""
    asof=admission.timestamp(asof_at)
    decisions,locks=lock_index(bundle,receipts,asof)
    admitted={k:d for k,d in decisions.items() if d["status"]=="ADMITTED"}
    chosen={}
    physical={}
    for row in candidates:
        ident=key(row)
        if ident not in admitted or ident in chosen:
            raise ValueError("unexpected or duplicate selected source")
        d=admitted[ident]
        if row.get("run_id")!=d.get("source_run") or fingerprint(row)!=d.get("source_record_sha256"):
            raise ValueError("selected source changed")
        if admission.reasons(row):
            raise ValueError("admitted source gate inconsistent")
        # Forecasts are validated before any final scores are inspected.
        pred=prediction(row)
        pid=row["physical_id"]
        if pid in physical and physical[pid]!=ident:
            raise ValueError("selected physical identity collision")
        physical[pid]=ident
        chosen[ident]=(row,pred)
    observations=defaultdict(list)
    for row in finals:
        if not isinstance(row,dict) or set(row)!=FINAL_FIELDS:
            raise ValueError("official-final fields")
        ident=key(row)
        if ident not in admitted:
            raise ValueError("outcome supplied for unadmitted identity")
        accessed=admission.timestamp(row["accessed_at"])
        if not locks[ident]<accessed<=asof:
            raise ValueError("outcome access before admission lock or after report")
        if not admission.digest(row["source_sha256"]):
            raise ValueError("official-final source digest")
        observations[ident].append(row)
    joined=[]
    graded=[]
    statuses=Counter()
    exact_duplicates=0
    for ident,d in sorted(admitted.items()):
        status=None
        if ident not in chosen:
            status="MISSING_LOCKED_SOURCE"
        elif not observations[ident]:
            status="PENDING_FINAL"
        else:
            selected,pred=chosen[ident]
            rows=observations[ident]
            distinct={}
            for row in rows:
                token=fingerprint(row)
                exact_duplicates+=token in distinct
                distinct[token]=row
            rows=list(distinct.values())
            if any(row["physical_id"]!=selected["physical_id"] for row in rows):
                status="CONFLICTING_PHYSICAL_ID"
            elif any(row["status"] not in ("FINAL","PENDING") for row in rows):
                status="INVALID_FINAL"
            else:
                final=[r for r in rows if r["status"]=="FINAL"]
                if any(type(r["home_score"]) is not int or type(r["away_score"]) is not int
                       or min(r["home_score"],r["away_score"])<0 or r["home_score"]==r["away_score"] for r in final):
                    status="INVALID_FINAL"
                elif len({(r["home_score"],r["away_score"]) for r in final})>1:
                    status="CONFLICTING_FINAL"
                elif not final:
                    status="PENDING_FINAL"
                else:
                    outcome=final[0]
                    stage,fatigue=segments(selected)
                    h,a=outcome["home_score"],outcome["away_score"]
                    graded.append(dict(identity=ident,source_run=d["source_run"],predictions=pred,
                        margin=h-a,total=h+a,home_win=int(h>a),stage=stage,fatigue=fatigue))
                    status="GRADED"
        statuses[status]+=1
        joined.append(dict(identity=ident,source_run=d["source_run"],status=status))
    overall=metrics(graded)
    diagnostic={}
    for field in ("stage","fatigue"):
        labels=sorted({r[field] for r in graded})
        diagnostic[field]={label:metrics([r for r in graded if r[field]==label]) for label in labels}
    uncertainty=dict(status="DEFERRED_FIXED_WINDOW_CLOSE",week=None,date=None)
    decision="DESCRIPTIVE_ONLY"
    if final_window:
        if asof.astimezone(ZONE).date()<=LAST:
            raise ValueError("fixed window has not closed")
        if len(graded)!=len(admitted) or not admitted:
            uncertainty["status"]="INCOMPLETE_ADMITTED_COHORT"
            decision="INCOMPLETE_NO_PRIMARY_CONCLUSION"
        else:
            uncertainty=dict(status="FIXED_WINDOW",week=bootstrap(graded,"week"),date=bootstrap(graded,"date"))
            week=uncertainty["week"]
            if week["status"]!="AVAILABLE":
                decision="INSUFFICIENT_CLUSTERS"
            else:
                low,high=week["intervals"]["margin_mae"]["interval"]
                decision=("R3_LOWER_MARGIN_ERROR_WITHIN_ADMITTED_SAMPLE" if high<0 else
                          "R4_LOWER_MARGIN_ERROR_WITHIN_ADMITTED_SAMPLE" if low>0 else "INCONCLUSIVE")
    return dict(summary=dict(locked_decisions=len(decisions),locked_admitted=len(admitted),
            locked_rejected=len(decisions)-len(admitted),graded_games=len(graded),
            ungraded_games=len(admitted)-len(graded),join_statuses=dict(sorted(statuses.items())),
            final_records_supplied=len(finals),exact_duplicate_final_records=exact_duplicates,
            selection_conflicts=len(bundle.get("selection_conflicts",[])),
            window_first=str(FIRST),window_last=str(LAST),asof_at=asof.isoformat()),
        metrics=overall,segments=diagnostic,uncertainty=uncertainty,decision=decision,
        source_authentication="EXTERNAL_REQUIRED",untouched_status="NOT_CERTIFIED_BY_EVALUATOR",
        authorization="RESEARCH_ONLY_NO_PROMOTION",private_join_records=joined,
        limitation="Receipt hashes and supplied clocks are consistency checks, not independent source/time authentication. Complete candidate/slate coverage must be audited separately.")
