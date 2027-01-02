"""M6d. Paired share and single-book sensitivity of M6c using frozen forecasts."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_components as ec
from scripts.research.ncaabb import spread_equal_week_split as ws

dm = ec.dm
KEYS = ("effects", "omissions", "coverage")
TERMS = ("within_cost", "between_cost", "within_minus_between", "within_correlation",
         "within_sd_p", "gap")
METHODS = ("fixed", "observed", "bovada", "draftkings")


def cohort(package):
    x, _ = dm.verified(package)
    games = dm.m4d.ph.cohort(package, x)
    current = games[games.phase == "current"]
    t, _, _ = dm.cv.audit(package, current)
    h = t[t.eligible & dm.cw.common_mask(t) & t.model_week.gt(8) & t.season.le(2023)]
    g = current.loc[h.index]
    dm.losses(g)
    ws.match((h.actual_away_margin + h.away_spread > 0).astype(float), g.y)
    if len(g) != 5173 or not g.book.equals(h.spread_bookmaker) or not g.week.equals(h.week):
        raise ValueError("price link")
    return g[g.equal].assign(inferred=h.model_week_source.ne("Observed source WEEK"))


def mix(first, second, n1, n2):
    if np.any(n1 <= 0) or np.any(n2 <= 0):
        raise ValueError("unsupported source")
    share = (n1/(n1+n2))[:, None]
    return first*share + second*(1-share)


def weekly(g, grid):
    x, z = g.v4-.5, g.y-.5
    frame = pd.DataFrame(dict(n=1, x=x, z=z, xx=x*x, xz=x*z, loss=(x-z)**2))
    a = frame.groupby(g.week).sum().reindex(grid, fill_value=0).to_numpy()
    ws.match(a[:, 0].sum(), len(g))
    return a


def summarize(eq, repo=Path(".")):
    if len(eq) != 4123 or not eq.index.is_unique or not eq.equal.all():
        raise ValueError("population")
    reference, deleted = ws.analyze(repo)
    root = repo/"docs/research/implementations"
    observed = pd.read_csv(root/"2026-12-28-ncaabb-06-omissions.csv")
    out = deleted[["season", "week", "equal_games"]].copy()
    if not observed[["season", "week"]].equals(out[["season", "week"]]):
        raise ValueError("baseline calendar")
    rng = np.random.default_rng(27052025)
    annual, coverage = {}, []
    for i, year in enumerate((2022, 2023)):
        h = eq[eq.season == year]
        if sha256("\n".join(sorted(h.index)).encode()).hexdigest() != ec.IDS[year]:
            raise ValueError("membership")
        grid = pd.to_datetime(out.loc[out.season == year, "week"])
        draws = rng.integers(21, size=(10000, 21))
        boot = np.stack([np.bincount(row, minlength=21) for row in draws])
        omitted = np.ones((42, 21))
        omitted[out.season == year] -= np.eye(21)
        mult = np.vstack([np.ones(21), boot, omitted])
        dk = h.book.eq("draftkings")
        groups = {"draftkings": h[dk], "other": h[~dk], "bovada": h[h.book.eq("bovada")]}
        ws.match([len(g) for g in groups.values()], [(405, 1253, 1230), (139, 2326, 2322)][i])
        parts, counts = {}, {}
        for key, g in groups.items():
            a = weekly(g, grid)
            parts[key] = ws.split(a, mult)
            counts[key] = mult @ a[:, 0]
            coverage.append(dict(season=year, group=key, games=len(g), covers=int(g.y.sum()),
                                 active=g.week.nunique(), inferred=int(g.inferred.sum()),
                                 first=g.game_date.min(), last=g.game_date.max(),
                                 min_lead=g.lead.min(), max_lead=g.lead.max(),
                                 global_rule=int(g.fallback_level.eq("Global").sum()),
                                 min_draw=int(counts[key][1:10001].min()),
                                 id_sha256=sha256("\n".join(sorted(g.index)).encode()).hexdigest()))
        d, o = parts["draftkings"], parts["other"]
        parts["fixed"] = d*ws.WEIGHTS[0]+o*ws.WEIGHTS[1]
        parts["observed"] = mix(d, o, counts["draftkings"], counts["other"])
        selected = [ws.TERMS.index(k) for k in TERMS]
        values = annual[year] = {k: ws.metrics(parts[k])[:, selected] for k in METHODS}
        for key in METHODS[1:]:
            values[key+"_minus_fixed"] = values[key]-values["fixed"]
    rows = []
    for method, a in annual[2022].items():
        b = annual[2023][method]
        change = b-a
        if not np.isfinite(change).all():
            raise ValueError("incomplete support")
        for j, term in enumerate(TERMS):
            row = dict(method=method, term=term)
            for key, v in (("baseline", a), ("later", b), ("change", change)):
                row[key] = v[0, j]
                row[key+"_lo"], row[key+"_hi"] = np.percentile(v[1:10001, j], [2.5, 97.5])
            leave = change[10001:, j]
            col = method+"_"+term
            out[col] = leave
            if method in ("fixed", "draftkings"):
                group = "fixed" if method == "fixed" else "dk_equal"
                ref = reference[(reference.group == group) & (reference.term == term)].iloc[0]
                for name in list(row)[2:]:
                    ws.match(row[name], ref[name])
                ws.match(leave, deleted[group+"_"+term])
            if method == "observed" and term == "gap":
                ws.match(leave, observed.equal_observed_gap)
            rows.append(dict(**row, positive=int((leave > 0).sum()), negative=int((leave < 0).sum()),
                             omit_min=leave.min(), omit_max=leave.max()))
    return pd.DataFrame(rows), out, pd.DataFrame(coverage)


def analyze(package, repo=Path(".")):
    return summarize(cohort(package), repo)
