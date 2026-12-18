"""Describe existing season-forward totals predictions by historical line provenance."""
import argparse
import csv
import hashlib
import io
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import mean

import numpy as np

MODELS = ("Market-sum Poisson proxy", "Integer split", "Parity matched", "V14 residual reference")


def read(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("input digest mismatch")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=None)))


def paired_interval(rows):
    """Resample occupied ISO weeks within season and retain equal weight per slate."""
    blocks = defaultdict(lambda: defaultdict(list))
    for r in rows:
        blocks[r["season"]][r["week"]].append(r["delta"])
    rng = np.random.default_rng(20261218)
    totals = np.zeros(10000)
    counts = np.zeros(10000)
    for season in sorted(blocks):
        weeks = [blocks[season][week] for week in sorted(blocks[season])]
        draws = rng.integers(len(weeks), size=(10000, len(weeks)))
        totals += np.array([sum(w) for w in weeks])[draws].sum(axis=1)
        counts += np.array([len(w) for w in weeks])[draws].sum(axis=1)
    return np.quantile(totals/counts, [.025, .975])


def analyze(forecasts, lineage):
    history = read(lineage, "e32ba0a8d2c3bb1bafb1d97cbe988b625069880906a18aa16e7609a7397187fe")
    sources = {r["date"]: r for r in history}
    if len(sources) != len(history):
        raise ValueError("duplicate lineage date")
    panels = defaultdict(dict)
    for r in read(forecasts, "c0fa3861841fc17ef721c69195840d29a1caf11b569ee6919f3a1c7cb9f71091"):
        panel = panels[r["date"]]
        if r["model"] in panel:
            raise ValueError("duplicate forecast")
        panel[r["model"]] = r
    if len(panels) != 728:
        raise ValueError("unexpected coverage")
    groups = defaultdict(list)
    for day, panel in sorted(panels.items()):
        if set(panel) != set(MODELS):
            raise ValueError("incomplete comparator set")
        src = sources[day]
        games = int(src["games"])
        inferred = int(src["inferred"])
        if sum(int(src[k]) for k in ("workbook", "other_observed", "inferred")) != games:
            raise ValueError("inconsistent provenance counts")
        group = "observed" if inferred == 0 else "inferred" if inferred == games else "mixed"
        ref = panel[MODELS[0]]
        season = ref["season"]
        for model, r in panel.items():
            if int(r["games"]) != games or any(r[k] != ref[k] for k in ("line","actual","season")):
                raise ValueError("unpaired contract")
            obs = dict(season=season, week=date.fromisoformat(day).isocalendar()[:2], games=games,
                       brier=float(r["brier"]), logloss=float(r["logloss"]),
                       delta=float(r["brier"])-float(ref["brier"]))
            for key in (season, "all"):
                groups[key,group,model].append(obs)
    for (season, group, model), rows in sorted(groups.items()):
        interval = ("","")
        if season=="all" and model=="Integer split":
            interval = tuple(f"{v:.6f}" for v in paired_interval(rows))
        yield (season,group,model,len(rows),len({r["week"] for r in rows}),sum(r["games"] for r in rows),
               *(f"{mean(r[k] for r in rows):.6f}" for k in ("brier","logloss","delta")), *interval)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("forecasts",type=Path)
    p.add_argument("lineage",type=Path)
    args=p.parse_args()
    writer=csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow("season_end,line_provenance,model,dates,weeks,games,brier,logloss,brier_minus_poisson,paired_lo,paired_hi".split(","))
    writer.writerows(analyze(args.forecasts,args.lineage))
