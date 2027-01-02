"""M5d.4. Exclude stored week 8 from each fixed midnight sample."""
from hashlib import sha256
from pathlib import Path

import pandas as pd

from scripts.research.ncaabb import spread_book_validation as bv
from scripts.research.ncaabb import spread_calendar_validation as cv
from scripts.research.ncaabb import spread_common_weeks as cw
from scripts.research.ncaabb.spread_price_mix import require


def keep_after_boundary(week):
    require(week.ge(8).fillna(False).all(), "missing or prior week in current sample")
    return week.ne(8)


def summarize(t, midnight):
    matched = t.eligible & cw.common_mask(t)
    after = keep_after_boundary(t.loc[matched, "model_week"]).reindex(t.index, fill_value=False)
    results = []
    for label, eligible in (("all_books", matched),
                            ("draftkings", matched & t.spread_bookmaker.eq("draftkings"))):
        ref = midnight[0][midnight[0]["sample"] == label]
        base = midnight[3][midnight[3]["sample"] == label].set_index("season")
        frames = bv.summarize(t.assign(eligible=eligible), after, ref)
        effects, omissions, weekly, coverage = frames
        weekly["position"] = weekly.groupby("season").cumcount()+1
        weekly["removed"] = weekly.all_games-weekly.games
        require(weekly.all_games.gt(0).equals(weekly.position.between(9, 20)),
                "midnight grid changed")
        for i, row in coverage.iterrows():
            full = t[eligible & t.season.eq(row.season)]
            prior = base.loc[row.season]
            require(sha256("\n".join(sorted(full.index)).encode()).hexdigest() == prior.id_sha256,
                    "midnight membership")
            removed = full[full.model_week == 8]
            require(len(removed) + row.games == prior.games and len(removed) > 0,
                    "boundary accounting")
            brier = (removed.v4-removed.y).pow(2).mean()
            made = full[full.model_week != 8]
            rest = (made.v4-made.y).pow(2).mean()
            total = (full.v4-full.y).pow(2).mean()
            cv.match(rest-total, len(removed)/len(full)*(rest-brier))
            coverage.loc[i, "removed"] = len(removed)
            coverage.loc[i, "removed_observed"] = removed.model_week_source.eq("Observed source WEEK").sum()
            coverage.loc[i, "removed_covers"] = removed.y.sum()
            coverage.loc[i, "removed_brier"] = brier
            coverage.loc[i, "midnight_brier"] = total
            coverage.loc[i, "retained_brier"] = rest
            coverage.loc[i, "level_shift"] = rest-total
        for name in ("removed", "removed_observed", "removed_covers"):
            coverage[name] = coverage[name].astype(int)
        levels = coverage.set_index("season").level_shift
        br = effects[effects.term == "brier"].set_index("year")
        cv.match(br["shift"], levels.loc[br.index]-levels.loc[2022])
        results.append([f.rename(columns={"all_games": "midnight_games"}).assign(sample=label)
                        for f in frames])
    return tuple(pd.concat(pair, ignore_index=True) for pair in zip(*results, strict=True))


def analyze(package, reference, repo=Path(".")):
    midnight = cw.analyze(package, reference, repo)
    for key, frame in zip(cw.KEYS, midnight, strict=True):
        path = repo/"docs/research/implementations"/f"2026-12-28-ncaabb-00-{key}.csv"
        require(path.read_bytes() == frame.to_csv(index=False).encode(), "midnight checkpoint")
    t, _, _ = cv.audit(package, reference)
    return summarize(t, midnight)
