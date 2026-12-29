"""Retrospective fixed-probability sensitivity to archived outcome labels."""
import ast
import hashlib
import io
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from scripts.research.ncaafb_october_score_links import parse, match
from scripts.research.ncaafb_repaired_label_coverage import index, resolve, number
from scripts.research.ncaafb_score_provenance import bind_overlay, overlay_score, key
from scripts.research.ncaafb_remaining_forecasts import normalize, select_event


def validate_probability(row, source):
    p, ev = number(row["prob"]), number(row["ev"])
    if p is None or ev is None or not 0 < p < 1:
        return "invalid_probability"
    side = row["side"]
    if side not in ("Away", "Home"):
        return "invalid_side"
    line = float(row["Away Line"]) * (1 if side == "Away" else -1)
    if number(row["Team line"]) != line:
        return "selected_line_conflict"
    odds = {number(r[side + " Line Odds"]) for r in source}
    if len(odds) != 1 or None in odds or 0 in odds:
        return "ambiguous_or_missing_price"
    price = odds.pop()
    payout = price / 100 if price > 0 else 100 / abs(price)
    if abs((p * payout - (1 - p)) - ev) > 1e-9:
        return "EV_probability_price_conflict"
    return "supported_scalar"


def summarize(rows):
    by_game = defaultdict(list)
    for key_, p, old, new in rows:
        by_game[key_].append(((p-old)**2, (p-new)**2))
    means = np.array([np.mean(v, axis=0) for v in by_game.values()])
    rng = np.random.default_rng(20261229)
    delta = means[:,1] - means[:,0]
    samples = [float(np.mean(rng.choice(delta, len(delta), replace=True))) for _ in range(5000)]
    return {"records": len(rows), "game_keys": len(by_game),
            "game_equal_Brier_old": float(means[:,0].mean()), "game_equal_Brier_repaired": float(means[:,1].mean()),
            "delta": float(delta.mean()), "descriptive_game_bootstrap_95": np.quantile(samples,[.025,.975]).tolist(),
            "changed_records": sum(old != new for _,p,old,new in rows)}


def main(root):
    hashes = {}
    def data(path):
        b = path.read_bytes();hashes[path.name] = hashlib.sha256(b).hexdigest();return b
    base = root / "recovered/Gambling"
    old = parse(data(base / "NCAAFB_DB_CLEAN_2025_SCORES_UPDATED.csv"))
    final = parse(data(base / "NCAAFB_DB_MASTER_FINAL_AUDITED_2026.csv"))
    with ZipFile(io.BytesIO(data(root / "overlay/NCAAFB_HISTORICAL_FIXTURE_RECONCILIATION_20261118.zip"))) as z:
        links = bind_overlay(parse(z.read("inputs/02-NCAAFB_DB_CLEAN-3-.csv")),old,parse(z.read("output/SOURCE_ROW_FINAL_SCORE_CROSSWALK.csv")))
        b=z.read("sources/sdv2024.csv")
        pins=json.loads(z.read("output/SOURCE_HASHES.json"))
        if hashlib.sha256(b).hexdigest()!=pins["sources/sdv2024.csv"]:
            raise ValueError("source pin")
        pool=parse(b)
        tree=ast.parse(z.read("reconcile.py").decode())
        aliases=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="ALIASES" for t in n.targets))
    with ZipFile(io.BytesIO(data(root / "overlay/Gambling/NCAAFB_LATE_SEASON_CALIBRATION_RECONCILIATION_20261023.zip"))) as z:
        table,audit,features=[parse(z.read(n)) for n in ("recovered_2024_scores_sources.csv","game_grade_audit.csv","source_features.csv")]
    oi,fi=index(old),index(final)
    pi=defaultdict(list)
    for s in pool:pi[(s["season"],normalize(s["away_team"],aliases),normalize(s["home_team"],aliases))].append(s)
    seen=set();counts=Counter();metrics=defaultdict(list);tiers=Counter()
    for phase,years in (("EARLY",("2022","2024")),("LATE",("2021","2022","2024"))):
        forecasts=parse(data(base / f"FINAL_{phase}_PROSPECTIVE_AUDIT.csv"))
        for r in forecasts:
            sig=tuple(r[k] for k in ("game_key","side","Away Line","prob","return"))
            if r["test_year"] not in years or sig in seen:continue
            seen.add(sig);counts["distinct_forecasts"]+=1
            source=[s for s in oi[r["game_key"]] if number(s["Away Line"])==number(r["Away Line"])]
            state,pair=resolve(oi,r);tier="stored_original_scores"
            if state!="unique":state,pair=resolve(fi,r);tier="later_master"
            if pair is None:state,pair=overlay_score(old,r,links);tier="fixture_overlay"
            if pair is None:state,pair=match(r,table,audit,features);tier="October_audit"
            if pair is None and r["game_key"]=="2024|15|UTSA|Army" and float(r["Away Line"])==7:
                pair=(24.,29.);tier="primary_original_line"
            if pair is None:
                state,pair=select_event(pi[(r["test_year"],normalize(r["Away"],aliases),normalize(r["Home"],aliases))],{s["Date"] for s in source});tier="saved_event_pool"
            if pair is None:counts["unlinked"]+=1;continue
            tiers[tier]+=1
            margin=(pair[0]-pair[1]+float(r["Away Line"]))*(1 if r["side"]=="Away" else -1)
            if margin==0:counts["push_excluded"]+=1;continue
            status=validate_probability(r,source)
            if status!="supported_scalar":counts[status]+=1;continue
            oldgrade=number(r["return"])
            if oldgrade is None or oldgrade==0:counts["nonbinary_original"]+=1;continue
            counts["included"]+=1
            metrics[phase.lower()+"_"+r["test_year"]].append((r["game_key"],float(r["prob"]),int(oldgrade>0),int(margin>0)))
    return {"sha256":hashes,"counts":dict(counts),"outcome_tiers_before_metric_exclusions":dict(tiers),
            "cells":{k:summarize(v) for k,v in metrics.items()},"all":summarize([r for v in metrics.values() for r in v]),
            "bootstrap_seed":20261229,"bootstrap_replicates":5000,
            "interpretation":"Selected-side scalar verified by archived line/EV/price identity; no calibrated-probability or pregame certification"}


if __name__=="__main__":
    print(json.dumps(main(Path(sys.argv[1])),indent=2,sort_keys=True))

