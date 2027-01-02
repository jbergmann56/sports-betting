"""M5d.5. Paired calendar draws on disjoint 2022 and 2023 spread samples."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_book_validation as bv
from scripts.research.ncaabb import spread_calendar_validation as cv
from scripts.research.ncaabb import spread_common_weeks as cw
from scripts.research.ncaabb import spread_transition_week as tw
from scripts.research.ncaabb.spread_price_mix import require

KEYS = ("effects", "omissions", "weekly", "coverage", "books")
GROUPS = ("all_books", "draftkings", "other")


def split(g):
    require(g.index.is_unique and g.spread_bookmaker.notna().all(), "ambiguous membership")
    dk = g.spread_bookmaker.eq("draftkings")
    require(dk.any() and (~dk).any(), "empty group")
    return g, g[dk], g[~dk]


def summarize(t, previous):
    matched = t.eligible & cw.common_mask(t) & t.season.isin([2022, 2023])
    selected = matched & t.model_week.gt(8)
    prior = previous[3].set_index(["sample", "season"])
    rng = np.random.default_rng(27052025)
    coverage, charts, samples, omissions = [], [], {}, []
    for year in (2022, 2023):
        v = t[t.season == year]
        groups = split(v[selected.loc[v.index]])
        draws = rng.integers(21, size=(10000, 21))
        grid = pd.DataFrame({"week": sorted(v.loc[~v.opening, "week"].unique()), "season": year})
        require(len(grid) == 21, "calendar grid")
        counts, values = {}, {}
        for name, g in zip(GROUPS, groups, strict=True):
            digest = sha256("\n".join(sorted(g.index)).encode()).hexdigest()
            if name != "other":
                require(digest == prior.loc[(name, year), "id_sha256"], "01:00 IDs")
            w = cv.weekly(v.assign(eligible=v.index.isin(g.index)))
            require(grid.week.equals(w.week), "week ordering")
            charts.append(w.assign(season=year, sample=name))
            n = w.games.to_numpy()
            grid[name] = n
            count = counts[name] = np.r_[n.sum(), n[draws].sum(axis=1), n.sum()-n]
            vals = values[name] = cv.samples(w, draws)
            require(np.isfinite(vals).all() and (count > 0).all(), "unsupported sample")
            coverage.append(dict(sample=name, season=year, games=len(g), covers=int(g.y.sum()),
                                 first=g.game_date.min(), last=g.game_date.max(),
                                 dates=g.game_date.nunique(), mean_p=g.v4.mean(),
                                 cover_rate=g.y.mean(), bias=g.v4.mean()-g.y.mean(),
                                 observed=g.model_week_source.eq("Observed source WEEK").sum(),
                                 active=(n > 0).sum(), min_draw=count[1:10001].min(),
                                 unsupported=(count[1:10001] == 0).sum(), complete=g.complete_price.sum(),
                                 min_lead=g.lead.min(), median_lead=g.lead.median(),
                                 max_lead=g.lead.max(), id_sha256=digest))
        require(grid.all_books.eq(grid.draftkings+grid.other).all(), "partition")
        cv.match(values["all_books"][:, 4],
                 sum(counts[k]*values[k][:, 4] for k in GROUPS[1:])/counts["all_books"])
        values["dk_minus_other"] = values["draftkings"]-values["other"]
        samples[year] = values
        omissions.append(grid)
    out = pd.concat(omissions, ignore_index=True)
    effects = []
    for name in samples[2022]:
        a, b = samples[2022][name], samples[2023][name]
        diff = bv.contrast(a, b)
        for j, term in enumerate(cv.TERMS):
            if name == "dk_minus_other" and term == "excess":
                continue
            row = dict(sample=name, term=term)
            for key, mat in [("baseline", a), ("later", b), ("change", diff)]:
                row[key], row[key+"_lo"], row[key+"_hi"] = bv.estimates(mat[:, j])
            if name in GROUPS[:2]:
                ref = previous[0]
                ref = ref[(ref["sample"] == name) & (ref.year == 2023) & (ref.term == term)]
                cv.match(ref[["change", "change_lo", "change_hi"]].to_numpy(), bv.estimates(diff[:, j]))
            omit = diff[10001:, j]
            out[name+"_"+term] = omit
            active = out[name if name in GROUPS else "all_books"].gt(0)
            effects.append(dict(**row, active=active.sum(), positive=(omit > 0).sum(),
                                negative=(omit < 0).sum(), omit_min=omit.min(), omit_max=omit.max()))
        if name in GROUPS:
            out[name+"_2023_excess"] = np.r_[np.repeat(b[0, 5], 21), b[10001:, 5]]
    mix = t[selected].groupby(["season", "spread_bookmaker"]).size().reset_index(name="games")
    return pd.DataFrame(effects), out, pd.concat(charts, ignore_index=True), pd.DataFrame(coverage), mix


def analyze(package, reference, repo=Path(".")):
    previous = tw.analyze(package, reference, repo)
    for key, frame in zip(cw.KEYS, previous, strict=True):
        path = repo/"docs/research/implementations"/f"2026-12-28-ncaabb-01-{key}.csv"
        require(path.read_bytes() == frame.to_csv(index=False).encode(), "01:00 checkpoint")
    t, _, _ = cv.audit(package, reference)
    return summarize(t, previous)
