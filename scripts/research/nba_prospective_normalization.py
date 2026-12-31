"""Read-only research normalization of pinned frozen forecast/feature CSV bytes before admission."""
from copy import deepcopy
import csv
import hashlib
import io
import math
from datetime import date
import nba_prospective_admission as a

FEATURE_HEADERS=["Date","Game","Away","Home","Model_Home_Margin","Predicted_Total","Structural_Home_Win_P","Release","f_away_3in4","f_away_4in6","f_away_b2b","f_away_pa10","f_away_pa5","f_away_pf10","f_away_pf5","f_away_rest","f_b2b_diff_home","f_cum_margin_diff_home","f_elo_diff_home","f_ewma_margin_diff_home","f_four6_diff_home","f_home_3in4","f_home_4in6","f_home_b2b","f_home_pa10","f_home_pa5","f_home_pf10","f_home_pf5","f_home_rest","f_league_avg_total","f_margin10_diff_home","f_margin5_diff_home","f_prior_margin_diff_home","f_rest_diff_home","f_season_stage","f_three4_diff_home"]
FORECAST_HEADERS=["Date","Game","Away","Home","Market","Selection","Odds","Tier","Model_P","EV","Full_Kelly","Adjusted_Kelly","Edge_Metric","Edge_Type","Reason","Model_Home_Margin","Predicted_Total","Structural_Home_Win_P","Market_Away_Spread","Market_Total","Selected_NoVig_ML_P","Away_B2B","Home_B2B","Posterior_95_Low","Posterior_95_High","Posterior_P_Positive_EV","Model_Health","Validation","Quote_Source","Release","Frozen_UTC","Sizing_Status","Adjusted_Kelly_Status","Result"]
FILES=("features_R3","features_R4","forecasts_R3","forecasts_R4")
COLUMNS={"margin":"Model_Home_Margin","total":"Predicted_Total","p_home":"Structural_Home_Win_P"}
MARKETS={"Moneyline","Spread","Total"}
SOURCE_MARKETS={"margin":"Spread","total":"Total","p_home":"Moneyline"}

def fail(ok,message):
    if not ok:raise ValueError(message)

def num(value):
    fail(not isinstance(value,bool),"boolean numeric value")
    try:n=float(value)
    except (ValueError,TypeError):raise ValueError("numeric value")
    fail(math.isfinite(n),"nonfinite number")
    return n

def flag(value):
    n=num(value);fail(n in (0,1),"B2B domain")
    return bool(n)

def identity(row):
    key=(row.get("Date"),row.get("Away"),row.get("Home"))
    fail(all(isinstance(v,str) and v.strip()==v and v for v in key),"CSV identity")
    fail(date.fromisoformat(key[0]).isoformat()==key[0] and key[1]!=key[2],"CSV date/teams")
    fail(row.get("Game")==key[1]+" @ "+key[2],"game label")
    return key

def parse(blob,expected,headers):
    fail(isinstance(blob,bytes) and a.digest(expected),"bytes and pin required")
    fail(hashlib.sha256(blob).hexdigest()==expected,"source-byte hash mismatch")
    reader=csv.reader(io.StringIO(blob.decode("utf-8-sig")))
    try:head=next(reader)
    except StopIteration:raise ValueError("empty CSV")
    fail(len(head)==len(set(head)) and head==headers,"unsupported/duplicate headers")
    out=[]
    for fields in reader:
        fail(len(fields)==len(head),"CSV row width")
        out.append(dict(zip(head,fields)))
    return out

def normalize(candidate,blobs,team_counts=None):
    fail(isinstance(candidate,dict) and not a.has_outcomes_or_accounts(candidate),"candidate contamination")
    fail(not any(k in candidate for k in ("predictions","segments","normalization","locked_at","decision_sha256")),"already normalized or locked")
    key=a.identity(candidate)
    fail(a.FIRST<=date.fromisoformat(key[0])<=a.LAST,"target window")
    fail(candidate.get("releases")==a.RELEASES and candidate.get("fingerprints")==a.FINGERPRINTS,"frozen identity")
    fail(candidate.get("physical") is True and candidate.get("live") is False and isinstance(candidate.get("physical_id"),str) and candidate["physical_id"].strip(),"physical identity")
    fail(isinstance(blobs,dict) and set(blobs)==set(FILES),"source file set")
    evidence=candidate.get("evidence",{})
    rows={name:parse(blobs[name],evidence.get(name),FEATURE_HEADERS if name.startswith("features") else FORECAST_HEADERS) for name in FILES}
    grouped={}
    for name,items in rows.items():
        by={}
        for row in items:
            k=identity(row)
            label="R3" if name.endswith("R3") else "R4"
            fail(row["Release"]==a.RELEASES[label],"CSV release")
            if name.startswith("forecasts"):
                # Preserve original bytes/pins; accept only the exact unresolved producer sentinel.
                fail(row["Result"].strip()=="" or row["Result"]=="PENDING","outcome-contaminated forecast")
            by.setdefault(k,[]).append(row)
        grouped[name]=by
    sets=[set(v) for v in grouped.values()]
    fail(all(s==sets[0] for s in sets) and key in sets[0],"unpaired or missing game")
    for k in sets[0]:
        fail(all(len(grouped["features_"+label][k])==1 for label in ("R3","R4")),"duplicate features")
        for label in ("R3","R4"):
            forecast=grouped["forecasts_"+label][k]
            fail(len(forecast)==3 and {r["Market"] for r in forecast}==MARKETS,"missing/duplicate/unsupported markets")
    predictions={}
    common_b2b=None
    for label in ("R3","R4"):
        feature=grouped["features_"+label][key][0]
        forecast=grouped["forecasts_"+label][key]
        for column in FEATURE_HEADERS:
            if column.startswith("f_"):num(feature[column])
        values={}
        for target,column in COLUMNS.items():
            observed=[num(r[column]) for r in (feature,*forecast)]
            fail(all(abs(v-observed[0])<1e-8 for v in observed),"structural prediction disagreement")
            if target=="p_home":fail(0<=observed[0]<=1,"home probability domain")
            canonical_row=next(r for r in forecast if r["Market"]==SOURCE_MARKETS[target])
            values[target]=num(canonical_row[column])
        predictions[label]=values
        b2b=(flag(feature["f_home_b2b"]),flag(feature["f_away_b2b"]))
        fail(all((flag(r["Home_B2B"]),flag(r["Away_B2B"]))==b2b for r in forecast),"forecast B2B mismatch")
        fail(common_b2b is None or common_b2b==b2b,"paired B2B mismatch")
        common_b2b=b2b
        times=[a.timestamp(r["Frozen_UTC"]) for r in forecast]
        fail(min(times)>=a.timestamp(candidate["started"]) and
             max(times)==a.timestamp(candidate["freeze_"+label]) and
             max(times)<=a.timestamp(candidate["registered_"+label]),"forecast freeze provenance")
    segments=dict(home_b2b=common_b2b[0],away_b2b=common_b2b[1],games_home=None,games_away=None)
    counts_provenance=None
    if team_counts is not None:
        fail(isinstance(team_counts,dict) and set(team_counts)=={"identity","history_sha256","games_home","games_away","audit_sha256"},"team-count evidence fields")
        fail(tuple(team_counts["identity"])==key and a.digest(team_counts["audit_sha256"]) and
             team_counts["history_sha256"]==evidence.get("history") and a.digest(team_counts["history_sha256"]),"team-count provenance")
        fail(all(type(team_counts[k]) is int and team_counts[k]>=0 for k in ("games_home","games_away")),"team-count values")
        average=(team_counts["games_home"]+team_counts["games_away"])/2
        fail(all(abs(num(grouped["features_"+label][key][0]["f_season_stage"])-average)<1e-8 for label in ("R3","R4")),"team counts disagree with feature average")
        segments.update({k:team_counts[k] for k in ("games_home","games_away")})
        counts_provenance=deepcopy(team_counts)
    result=deepcopy(candidate)
    result.update(predictions=predictions,segments=segments,normalization=dict(protocol="NBA_PAIRED_CSV_V1",
        source_sha256={k:evidence[k] for k in FILES},games_in_files=len(sets[0]),
        team_counts=counts_provenance,prediction_source_markets=dict(SOURCE_MARKETS),stage_average_not_used=True,upstream_authentication="EXTERNAL_REQUIRED"))
    return result
