"""Retrospective physical-scenario dependence audit; no fit or allocation."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

from research.nfl.evaluate_target_projection import EXPECTED
from research.nfl.target_projection import project_targets
from research.nfl.physical_scenarios import build_physical_scenarios
from research.nfl.scenario_dependence import joint_scores, impossible_spread_ml_mass

FAMILIES={"calibration":"NFL_CALIBRATION_V2","market":"NFL_MARKET_ADJUSTED_V1",
          "market_only":"NFL_MARKET_ONLY_V1"}
MARKETS=("Spread","Moneyline","Total")
PAIRS=((0,1),(0,2),(1,2))


def audit(root, reference):
    root=Path(root)
    def verify():
        for name,digest in EXPECTED.items():
            if hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest:
                raise ValueError("SOURCE_HASH_MISMATCH "+name)
    verify()
    spec=importlib.util.spec_from_file_location("archived_nfl_scenarios",root/"nfl_calibration_v2.py")
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    raw=pd.read_csv(root/"results/WALK_FORWARD_ALL_CONTRACTS.csv")
    features=pd.read_csv(root/"results/PREGAME_FEATURES.csv")
    fits=json.loads((root/"results/OUTER_FITS.json").read_text())
    selected=raw[raw.model.isin(FAMILIES.values())&raw.side.isin(["Home","Over"])]
    if selected.duplicated(["model","game_id","market"]).any():
        raise ValueError("DUPLICATE_ARCHIVED_CONTRACT")
    ids={f:set(selected.loc[selected.model==name,"game_id"]) for f,name in FAMILIES.items()}
    if any(len(s)!=974 or s!=ids["market"] for s in ids.values()):
        raise ValueError("POPULATION_MISMATCH")
    pair_rows=[];marginal_rows=[];counts={f:0 for f in FAMILIES}
    max_marginal_error=0.;max_physical_impossible_mass=0.;state_counts=[]
    for fit in fits:
        family=fit["fit"]["family"]
        if family not in FAMILIES:continue
        year=fit["outer_season"]
        train=features[(features.season<year)&features.actual_margin.notna()]
        test=features[(features.season==year)&features.game_id.isin(ids[family])]
        if len(train)!=fit["training_games"]:
            raise ValueError("TRAINING_COUNT_MISMATCH")
        tm=fit["tie_estimate"];tie=(tm["ties"]+.5)/(tm["games"]+1)
        dist=m.JointDistribution(train,fit["fit"],fit["bandwidth"],tie)
        margins,totals=m.point_predict(test,fit["fit"])
        targets=m.probability_predict(test,fit["probability_fit"])
        for i,row in enumerate(test.itertuples()):
            ym,yt,prior,_=dist.weights(margins[i],totals[i])
            projected=project_targets(ym,yt,prior,home_spread=-row.market_margin,
                                      total_line=row.market_total,
                                      targets=[targets[k][i] for k in MARKETS])
            weights=projected["weights"]
            source=selected[(selected.model==FAMILIES[family])&(selected.game_id==row.game_id)].set_index("market")
            if len(source)!=3:raise ValueError("MARKET_COVERAGE_MISMATCH")
            contracts=[]
            for market,side,line in [("Spread","Home",-row.market_margin),("Moneyline","Home",None),
                                     ("Total","Over",row.market_total)]:
                old=source.loc[market]
                if old.side!=side or (line is not None and old.line!=line):
                    raise ValueError("ARCHIVED_LINE_SIDE_MISMATCH")
                contracts.append(dict(contract_id=market,game_id=row.game_id,market=market,
                                      side=side,line=line,odds=float(old.odds)))
            bundle=build_physical_scenarios(
                run_id=family+"-"+str(year)+"-"+row.game_id,
                games={row.game_id:[(int((t+d)//2),int((t-d)//2),float(p)) for d,t,p in zip(ym,yt,weights)]},
                contracts=contracts,candidate_ids=list(MARKETS),
                existing_positions=[])  # explicit zero only for dependence diagnostics
            inputs=bundle["optimizer_inputs"];sids=inputs["scenario_ids"]
            p=np.array([inputs["probabilities_by_scenario"][s] for s in sids])
            returns=np.array([[inputs["returns_by_scenario"][s][k] for k in MARKETS] for s in sids])
            values=np.sign(returns)
            covariance=returns.T@(p[:,None]*returns)-np.outer(p@returns,p@returns)
            variance=np.diag(covariance)
            observed=[int(source.loc[k].result) for k in MARKETS]
            for j,c in enumerate(contracts):
                direct=m.settlement_values(ym,yt,c["market"],c["side"],c["line"])
                expected=np.array([weights[direct>0].sum(),weights[direct==0].sum(),weights[direct<0].sum()])
                actual=np.array([p[values[:,j]>0].sum(),p[values[:,j]==0].sum(),p[values[:,j]<0].sum()])
                max_marginal_error=max(max_marginal_error,float(abs(expected-actual).max()))
                index=0 if observed[j]>0 else 1 if observed[j]==0 else 2
                marginal_rows.append(dict(family=family,market=c["market"],
                                         logloss=-float(np.log(max(actual[index],1e-9)))))
            for a,b in PAIRS:
                table=np.zeros((3,3))
                ia=np.where(values[:,a]>0,0,np.where(values[:,a]==0,1,2))
                ib=np.where(values[:,b]>0,0,np.where(values[:,b]==0,1,2))
                np.add.at(table,(ia,ib),p)
                result=joint_scores(table,(observed[a],observed[b]))
                impossible=None
                if (a,b)==(0,1):
                    independent=np.outer(table.sum(axis=1),table.sum(axis=0))
                    impossible,possible=impossible_spread_ml_mass(-row.market_margin,independent)
                    max_physical_impossible_mass=max(max_physical_impossible_mass,float(table[~possible].sum()))
                correlation=float(covariance[a,b]/np.sqrt(variance[a]*variance[b])) if variance[a]*variance[b]>0 else None
                pair_rows.append(dict(family=family,pair=MARKETS[a]+" / "+MARKETS[b],
                                      game_id=row.game_id,season=row.season,week=row.week,
                                      return_correlation=correlation,impossible_independent_mass=impossible,
                                      **result))
            state_counts.append(bundle["joint_states"]);counts[family]+=1
        print("evaluated",family,year,len(test),flush=True)
    if counts!={f:974 for f in FAMILIES}:raise ValueError("FINAL_POPULATION_MISMATCH")
    if max_marginal_error>1e-10 or max_physical_impossible_mass>1e-12:
        raise ValueError("PHYSICAL_MARGINAL_INVARIANT_FAILED")
    marginal=pd.DataFrame(marginal_rows)
    max_reference_error=0.
    expected_reference={(f,market) for f in FAMILIES for market in MARKETS}
    projected_reference=[x for x in reference["metrics"] if x["stage"]=="projected"]
    if (len(projected_reference)!=9 or
            {(x["family"],x["market"]) for x in projected_reference}!=expected_reference):
        raise ValueError("REFERENCE_METRIC_COVERAGE_MISMATCH")
    for old in reference["metrics"]:
        if old["stage"]!="projected":continue
        current=marginal[(marginal.family==old["family"])&(marginal.market==old["market"])]
        if len(current)!=974:raise ValueError("REFERENCE_POPULATION_MISMATCH")
        max_reference_error=max(max_reference_error,abs(current.logloss.mean()-old["logloss"]))
    if max_reference_error>1e-12:raise ValueError("PRIOR_MARGINAL_METRIC_MISMATCH")
    data=pd.DataFrame(pair_rows);summary=[]
    for (family,pair),g in data.groupby(["family","pair"]):
        blocks=g.groupby(["season","week"]).agg(
            loss_sum=("logloss_delta","sum"),brier_sum=("brier9_delta","sum"),
            count=("logloss_delta","count"))
        rng=np.random.default_rng(20261204)
        indices=rng.integers(0,len(blocks),(2000,len(blocks)))
        sampled=blocks.to_numpy()[indices]
        draws=sampled[:,:,:2].sum(axis=1)/sampled[:,:,2].sum(axis=1)[:,None]
        summary.append(dict(
            family=family,pair=pair,games=len(g),season_week_blocks=len(blocks),
            mean_joint_logloss=float(g.joint_logloss.mean()),
            mean_independent_logloss=float(g.independent_logloss.mean()),
            mean_logloss_delta=float(g.logloss_delta.mean()),
            logloss_delta_ci95=np.quantile(draws[:,0],[.025,.975]).tolist(),
            mean_brier9_delta=float(g.brier9_delta.mean()),
            brier9_delta_ci95=np.quantile(draws[:,1],[.025,.975]).tolist(),
            mean_total_variation=float(g.total_variation.mean()),
            mean_return_correlation=float(g.return_correlation.mean()),
            mean_impossible_independent_mass=(float(g.impossible_independent_mass.mean())
                                              if g.impossible_independent_mass.notna().any() else None),
            floor_sensitivity={str(floor):float((-np.log(np.maximum(g.joint_observed_probability,floor))+
                                                      np.log(np.maximum(g.independent_observed_probability,floor))).mean())
                               for floor in (1e-6,1e-9,1e-12)},
            floor_strata={str(flag):dict(rows=int((g.floor_applied==flag).sum()),
                                       population_mean_delta_contribution=float(g.loc[g.floor_applied==flag,"logloss_delta"].sum()/len(g)),
                                       stratum_mean_delta=(float(g.loc[g.floor_applied==flag,"logloss_delta"].mean())
                                                           if (g.floor_applied==flag).any() else None))
                          for flag in (False,True)},
            joint_observed_zero_rows=int(g.joint_observed_zero.sum()),
            independent_observed_zero_rows=int(g.independent_observed_zero.sum()),
            floor_applied_rows=int(g.floor_applied.sum())))
    seasons=[]
    for (family,pair,season),g in data.groupby(["family","pair","season"]):
        seasons.append(dict(family=family,pair=pair,season=int(season),games=len(g),
                            mean_logloss_delta=float(g.logloss_delta.mean())))
    verify()
    return dict(
        experiment_id="NFL_PHYSICAL_SCENARIO_DEPENDENCE_20261204",
        projection_id="NFL_TARGET_PROJECTION_FIXED_PUSH_V1_RESEARCH_20261204",
        source_sha256=EXPECTED,unique_games=974,branch_game_cases=sum(counts.values()),
        pair_cases=len(data),branch_game_counts=counts,
        min_physical_states=min(state_counts),max_physical_states=max(state_counts),
        max_marginal_probability_error=max_marginal_error,
        max_prior_marginal_logloss_error=float(max_reference_error),
        max_physically_impossible_mass=max_physical_impossible_mass,
        summary=summary,season_summary=seasons,
        bootstrap_replicates=2000,probability_floor=1e-9,
        negative_delta_favors="physical joint distribution",multiplicity_adjusted=False,
        source_bytes_unchanged=True,models_refitted=0,prospective_games_added=0,
        original_forecasts_changed=False,real_allocations_computed=0,
        actual_cash_pnl_computed=False,production_authority=False,
        limitations=[
            "Previously inspected retrospective cohort with possibly closing lines and revised features.",
            "Same-game dependence diagnostic; no prospective or cross-game dependence validation.",
            "Independence comparator holds all marginals fixed; joint-score gains are not new single-market alpha.",
            "Exploratory season-week bootstrap excludes model refit/selection uncertainty.",
            "Zero existing exposure is an explicit diagnostic assumption, not observed account holdings.",
            "No validated joint posterior uncertainty, account exposure integration or optimizer adoption."])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_root");parser.add_argument("reference_results");parser.add_argument("output")
    args=parser.parse_args()
    result=audit(args.source_root,json.loads(Path(args.reference_results).read_text()))
    with open(args.output,"x",encoding="utf-8") as f:
        json.dump(result,f,indent=2,allow_nan=False);f.write("\n")
    print(json.dumps({k:result[k] for k in ("unique_games","branch_game_cases","pair_cases",
                    "max_marginal_probability_error","max_prior_marginal_logloss_error","summary")},indent=2))
