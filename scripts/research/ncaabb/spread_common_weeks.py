"""M5d.3. Restrict both spread samples to the same post-opening positions."""
from pathlib import Path

import pandas as pd

from scripts.research.ncaabb import spread_book_validation as bv
from scripts.research.ncaabb import spread_calendar_validation as cv
from scripts.research.ncaabb.spread_price_mix import require

KEYS = ("effects", "omissions", "weekly", "coverage")


def positions(t):
    first = t.groupby("season").week.transform("min")
    pos = (t.week-first).dt.days // 7
    require(pos.eq(0).equals(t.opening) and pos.between(0, 21).all()
            and t.week.dt.weekday.eq(0).all(), "opening or calendar")
    return pos


def common_mask(t):
    pos = positions(t)
    current = t.eligible
    dk = current & t.spread_bookmaker.eq("draftkings")
    grid = pd.MultiIndex.from_product([range(2022, 2026), range(1, 22)],
                                      names=["season", "position"])
    counts = pd.DataFrame(dict(season=t.season, position=pos, all_books=current,
                               draftkings=dk)).groupby(["season", "position"]).sum()
    counts = counts.reindex(grid, fill_value=0)
    require(counts.all_books.sum() == current.sum() and counts.draftkings.sum() == dk.sum(),
            "unexpected season or opening membership")
    support = counts.groupby(level="position").min().ge(2).all(axis=1)
    require(support.any(), "no common positions")
    return pos.isin(support.index[support])


def summarize(t, prior):
    keep = common_mask(t)
    results = []
    for label, eligible, prefix in (
        ("all_books", t.eligible, "full"),
        ("draftkings", t.eligible & t.spread_bookmaker.eq("draftkings"), "change"),
    ):
        # The 23:00 estimates store both unrestricted comparisons on identical draws.
        ref = prior[["year", "term", prefix, prefix+"_lo", prefix+"_hi"]].copy()
        ref.columns = ["year", "term", "change", "change_lo", "change_hi"]
        frames = bv.summarize(t.assign(eligible=eligible), keep, ref)
        effects, omissions, weekly, coverage = frames
        weekly["position"] = weekly.groupby("season").cumcount()+1
        weekly["included"] = weekly.games.gt(0)
        require(weekly.groupby("position").included.nunique().eq(1).all()
                and weekly.loc[weekly.included, "games"].ge(2).all(), "partial support")
        coverage["excluded"] = coverage.all_games-coverage.games
        results.append([f.rename(columns={"all_games": "unrestricted_games"}).assign(sample=label)
                        for f in frames])
    return tuple(pd.concat(pair, ignore_index=True) for pair in zip(*results, strict=True))


def analyze(package, reference, repo=Path(".")):
    prior = bv.analyze(package, reference, repo)
    for name, frame in zip(KEYS, prior, strict=True):
        path = repo/"docs/research/implementations"/f"2026-12-27-ncaabb-23-{name}.csv"
        require(path.read_bytes() == frame.to_csv(index=False).encode(), "23:00 checkpoint")
    t, _, _ = cv.audit(package, reference)
    return summarize(t, prior[0])
