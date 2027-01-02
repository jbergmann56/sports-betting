"""M6e. Paired broader minus archived V4 on M6d's fixed and single-book samples."""
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_equal_book_sensitivity as book

ws = book.ws
KEYS = ("effects", "omissions", "support")
TERMS = ("gap", "within_cost", "between_cost", "within_sd_p", "within_correlation",
         "within_variance", "between_variance", "mean_alignment", "mean_square")


def checked(g):
    full = g.fallback_level.eq("full_segment")
    if (not g.index.is_unique or not g.broader.between(0, 1).all()
            or not (g.broader-g.v4).abs().gt(1e-12).equals(full)
            or not g.loc[full, "level"].eq("context_segment").all()
            or not g.loc[~full, "level"].eq(g.loc[~full, "fallback_level"]).all()):
        raise ValueError("unexpected routing or prediction change")
    # Remove only machine precision noise on unchanged rows.
    return g.assign(broader=g.broader.where(full, g.v4), changed=full)


def draw_weights(rng, season, year):
    draws = rng.integers(21, size=(10000, 21))
    counts = np.zeros((10000, 21), dtype=int)
    np.add.at(counts, (np.arange(10000)[:, None], draws), 1)
    leave = np.ones((42, 21))
    leave[season == year] -= np.eye(21)
    return np.vstack([np.ones(21), counts, leave])


def parts(g, grid, mult):
    both = [ws.split(book.weekly(g.assign(v4=g[k]), grid), mult) for k in ("v4", "broader")]
    # Independent changed-row attribution with original group denominators.
    shift = (g.broader-g.v4).where(g.changed, 0.)
    centered = g.y-g.y.groupby(g.week).transform("mean")
    t = pd.DataFrame(dict(n=1, b=shift*(g.broader+g.v4-2*g.y), w=-2*shift*centered))
    sums = mult @ t.groupby(g.week).sum().reindex(grid, fill_value=0).to_numpy()
    diff = both[1]-both[0]
    ws.match(sums[:, 1:]/sums[:, :1], np.column_stack([diff[:, 6], -2*diff[:, 0]]))
    return np.stack(both)


def values(a):
    metrics = ws.metrics(a)
    return np.column_stack([metrics[:, ws.TERMS.index(t)] if t != "mean_square" else a[:, 9]
                            for t in TERMS])


def summarize(eq, repo=Path(".")):
    g = checked(eq)
    ref, omitted, coverage = book.summarize(g, repo)
    ref = ref.set_index(["method", "term"])
    out = omitted[["season", "week", "equal_games"]].copy()
    rng = np.random.default_rng(27052025)
    annual, support = {}, []
    for year in (2022, 2023):
        grid = pd.to_datetime(out.loc[out.season == year, "week"])
        mult = draw_weights(rng, out.season, year)
        h = g[g.season == year]
        ws.match(h.changed.sum(), 1950 if year == 2023 else 0)
        dk = h.book.eq("draftkings")
        groups = dict(draftkings=h[dk], other=h[~dk], bovada=h[h.book.eq("bovada")])
        raw = {}
        for name, block in groups.items():
            raw[name] = parts(block, grid, mult)
            q = block[block.changed]
            support.append(dict(season=year, group=name, games=len(block), changed=len(q),
                                changed_covers=int(q.y.sum()), active_changed=q.week.nunique(),
                                abs_shift=(q.broader-q.v4).abs().mean(),
                                changed_v4=((q.v4-q.y)**2).mean(),
                                changed_broader=((q.broader-q.y)**2).mean(),
                                unchanged=len(block)-len(q)))
        fixed = ws.WEIGHTS[0]*raw["draftkings"]+ws.WEIGHTS[1]*raw["other"]
        for method, arr in (("fixed", fixed), ("bovada", raw["bovada"])):
            v, b = map(values, arr)
            annual[year, method] = dict(v4=v, broader=b, paired=b-v)

    rows = []
    for method in ("fixed", "bovada"):
        for model, a in annual[2022, method].items():
            b = annual[2023, method][model]
            delta = b-a
            if not np.isfinite(delta).all():
                raise ValueError("unsupported replicate")
            if model == "paired":
                ws.match(a, 0)
            for j, term in enumerate(TERMS):
                r = dict(method=method, model=model, term=term)
                for key, x in (("baseline", a), ("later", b), ("change", delta)):
                    r[key] = x[0, j]
                    r[key+"_lo"], r[key+"_hi"] = np.percentile(x[1:10001, j], [2.5, 97.5])
                leave = delta[10001:, j]
                if model == "v4" and term in book.TERMS:
                    for k in list(r)[3:]:
                        ws.match(r[k], ref.loc[(method, term), k])
                    ws.match(leave, omitted[method+"_"+term])
                out["_".join([method, model, term])] = leave
                rows.append(dict(**r, negative=int((leave < 0).sum()), positive=int((leave > 0).sum()),
                                 omit_min=leave.min(), omit_max=leave.max()))
    return pd.DataFrame(rows), out, pd.DataFrame(support)


def analyze(package, repo=Path(".")):
    return summarize(book.cohort(package), repo)
