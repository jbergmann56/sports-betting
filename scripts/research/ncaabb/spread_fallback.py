"""P4. Descriptive attribution using archived V4 spread fallback levels."""
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd

from scripts.research.ncaabb.spread_probability import forecasts, require

LEVELS = ["Global", "core_segment", "context_segment", "full_segment"]


def records(package):
    x, _, d = forecasts(package)
    cols = ("game_id game_date season market selected_model p_positive selected_side selected_probability "
            "result latest_evidence_season fallback_level evidence_segment effective_n raw_n").split()
    with zipfile.ZipFile(package) as z:
        ledger = pd.read_csv(z.open("NCAABB_V4_WALK_FORWARD_SCORING.csv"), dtype={"game_id": str},
                             usecols=cols+LEVELS[1:], low_memory=False)
    s = ledger[ledger.market.eq("Spread")].set_index("game_id").sort_index()
    h = d[d.season.ge(2022)].sort_index()
    require(s[["game_date", "season"]].equals(h[["game_date", "season"]]), "game keys")
    away = s.selected_side.eq("Away")
    require(s.selected_side.isin(["Home", "Away"]).all() and
            np.allclose(np.where(away, s.p_positive, 1-s.p_positive),
                        s.selected_probability, rtol=0, atol=1e-12), "side probability")
    result = np.where(h.pushed, "Push", np.where(away.eq(h.y.eq(1)), "Win", "Loss"))
    require(s.result.eq(result).all(), "side result")
    require(s.selected_model.eq("Segment_Rule").all() and s.fallback_level.isin(LEVELS).all()
            and s.latest_evidence_season.lt(s.season).all(), "route or evidence chronology")
    for key, part in s.groupby("fallback_level"):
        require(part.evidence_segment.eq(key if key == "Global" else part[key]).all(), "segment key")
    require(s.effective_n.ge(100).all() and (s.effective_n <= s.raw_n+1e-9).all(), "support")
    g = x.join(s[["fallback_level", "evidence_segment", "effective_n", "raw_n"]],
               validate="one_to_one")
    require(len(g) == 21197 and g.fallback_level.notna().all(), "P1 membership")
    g["center"] = g.groupby("season").v4.transform("mean")
    g["loss"] = (g.v4-g.y)**2 - (g.center-g.y)**2
    return g


def pair_days(g):
    rows = []
    for (season, date), block in g.groupby(["season", "game_date"]):
        pos, neg = block[block.y.eq(1)], block[block.y.eq(0)]
        n = len(pos)*len(neg)
        if not n:
            continue
        diff = pos.v4.to_numpy()[:, None]-neg.v4.to_numpy()
        a, b = pos.fallback_level.to_numpy()[:, None], neg.fallback_level.to_numpy()
        for category in LEVELS + ["different"]:
            mask = (a != b) if category == "different" else ((a == category) & (b == category))
            values = diff[mask]
            wins, ties = int((values > 0).sum()), int((values == 0).sum())
            rows.append(dict(season=season, date=date, category=category, games=len(block),
                             pairs=len(values), wins=wins, ties=ties,
                             weighted_delta=len(block)*(wins+ties/2-len(values)/2)/n))
    return pd.DataFrame(rows)


def analyze(package, repo=Path(".")):
    g = records(package)
    days = pair_days(g)
    folder = repo/"docs/research/implementations"
    p2, p3 = [pd.read_csv(folder/f"2026-12-20-ncaabb-{i:02}-spread.csv", index_col="sample")
              for i in [1, 2]]
    scores, pairs = [], []
    for label, t in [("all", g), *[(str(k), v) for k, v in g.groupby("season")]]:
        bins = t.loss.groupby([t.game_date, t.fallback_level]).sum().unstack(fill_value=0)[LEVELS]
        totals = t.groupby("game_date").size().to_numpy()
        rng = np.random.default_rng(27052025)
        draws = []
        for _ in range(100):
            idx = rng.integers(len(bins), size=(100, len(bins)))
            draws.append(bins.to_numpy()[idx].sum(axis=1)/totals[idx].sum(axis=1)[:, None])
        lo, hi = np.quantile(np.vstack(draws), [0.025, 0.975], axis=0)
        for j, level in enumerate(LEVELS):
            u = t[t.fallback_level.eq(level)]
            scores.append(dict(sample=label, level=level, games=len(u), share=len(u)/len(t),
                               season_keys=u.groupby("season").evidence_segment.nunique().sum(),
                               distinct_p=u.v4.nunique(), total_distinct_p=t.v4.nunique(),
                               raw_median=u.raw_n.median(), effective_min=u.effective_n.min(),
                               effective_median=u.effective_n.median(), effective_max=u.effective_n.max(),
                               brier=((u.v4-u.y)**2).mean(), within=u.loss.mean(),
                               contribution=u.loss.sum()/len(t), low=lo[j], high=hi[j]))
        require(len(t) == p2.loc[label, "games"] and
                abs(sum(v["contribution"] for v in scores[-4:])-p2.loc[label, "within"]) < 1e-12,
                "P2 Brier")
        scope = days[days.season.isin(t.season.unique())]
        games = scope.drop_duplicates("date").games.sum()
        for key, u in scope.groupby("category"):
            n = u.pairs.sum()
            pairs.append(dict(sample=label, category=key, pairs=n, concordant=u.wins.sum(),
                              tied=u.ties.sum(), tie_rate=u.ties.sum()/n if n else np.nan,
                              pair_auc=(u.wins.sum()+0.5*u.ties.sum())/n if n else np.nan,
                              daily_auc_delta=u.weighted_delta.sum()/games))
        ref = p3.loc[label]
        require(games == ref.games and scope.date.nunique() == ref.dates and
                all(sum(v[k] for v in pairs[-5:]) == ref[k] for k in ["pairs", "concordant", "tied"])
                and abs(0.5+sum(v["daily_auc_delta"] for v in pairs[-5:])-ref.game_auc) < 1e-12,
                "P3 pairs and ranking")
    return pd.DataFrame(scores), pd.DataFrame(pairs)
