"""M5d. Same calendar draws and archived predictions, one quote source."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_validation as cv
from scripts.research.ncaabb.spread_price_mix import require


def estimates(a):
    return [a[0], *np.quantile(a[1:10001], [.025, .975])]


def contrast(a, b):
    """Full, joint bootstrap, then one baseline or later week omitted."""
    return np.vstack([b[:10001]-a[:10001], b[0]-a[10001:], b[10001:]-a[0]])


def summarize(t, mask, opening):
    require(mask.index.equals(t.index) and not mask.isna().any(), "unaligned restriction")
    rng = np.random.default_rng(27052025)
    coverage, weeks, groups = [], {}, {}
    for year, v in t.groupby("season"):
        selected = v.eligible & mask.loc[v.index]
        h = v[selected]
        full = cv.weekly(v)
        sub = cv.weekly(v.assign(eligible=selected))
        require(len(sub) == 21 and sub.week.equals(full.week), "week mismatch")
        weeks[year] = sub.assign(season=year, all_games=full.games)
        ix = rng.integers(21, size=(10000, 21))
        # cv.samples rejects every empty or zero-variance draw, including omissions.
        a, b = cv.samples(full, ix), cv.samples(sub, ix)
        require(np.isfinite(b).all() and b.shape == (10022, 6), "incomplete draws")
        groups[year] = a, b
        counts = sub.games.to_numpy()[ix].sum(axis=1)
        coverage.append(dict(
            season=year, all_games=int(v.eligible.sum()), games=len(h), dates=h.game_date.nunique(),
            first=h.game_date.min(), last=h.game_date.max(), covers=int(h.y.sum()),
            mean_p=h.v4.mean(), cover_rate=h.y.mean(), bias=h.v4.mean()-h.y.mean(),
            observed=h.model_week_source.eq("Observed source WEEK").sum(),
            complete=h.complete_price.eq(True).sum(), active=sub.games.gt(0).sum(),
            empty=sub.games.eq(0).sum(), largest_week=sub.loc[sub.games.idxmax(), "week"],
            largest_n=sub.games.max(), min_draw=counts.min(), unsupported=(counts == 0).sum(),
            min_lead=h.lead.min(), median_lead=h.lead.median(), max_lead=h.lead.max(),
            id_sha256=sha256("\n".join(sorted(h.index)).encode()).hexdigest()))
    results, omissions = [], []
    a, b = groups[2022]
    for year in (2023, 2024, 2025):
        c, d = groups[year]
        full, sub = contrast(a, c), contrast(b, d)
        shift = sub-full
        out = pd.concat([weeks[2022], weeks[year]], ignore_index=True)[
            ["season", "week", "games", "all_games"]].copy()
        out[cv.TERMS] = sub[10001:]
        out[["shift_"+k for k in cv.TERMS]] = shift[10001:]
        out["year_excess"] = np.r_[np.repeat(d[0, 5], 21), d[10001:, 5]]
        omissions.append(out.assign(comparison=year))
        active = out.games.gt(0)
        for j, term in enumerate(cv.TERMS):
            row = dict(year=year, term=term)
            for label, values in [("baseline", b), ("later", d), ("full", full),
                                  ("change", sub), ("shift", shift)]:
                row[label], row[label+"_lo"], row[label+"_hi"] = estimates(values[:, j])
            prior = opening[(opening.year == year) & (opening.term == term)]
            cv.match(prior[["change", "change_lo", "change_hi"]].to_numpy(),
                     estimates(full[:, j]))
            omit = out[term]
            results.append(dict(**row, active=active.sum(), negatives=omit.lt(0).sum(),
                                positives=omit.gt(0).sum(), omit_min=omit.min(), omit_max=omit.max(),
                                shift_min=out["shift_"+term].min(), shift_max=out["shift_"+term].max()))
    return (pd.DataFrame(results), pd.concat(omissions, ignore_index=True),
            pd.concat(weeks.values(), ignore_index=True), pd.DataFrame(coverage))


def analyze(package, reference, repo=Path(".")):
    root = repo/"docs/research/implementations"
    opening = cv.analyze(package, reference, repo)
    for key, frame in zip(["effects", "omissions", "weekly", "coverage", "books"], opening, strict=True):
        require((root/f"2026-12-27-ncaabb-22-{key}.csv").read_bytes() ==
                frame.to_csv(index=False).encode(), "opening changed")
    t, _, _ = cv.audit(package, reference)
    result = summarize(t, t.spread_bookmaker.eq("draftkings"), opening[0])
    require(result[3].games.tolist() == [774, 287, 2895, 2947], "book coverage")
    return result
