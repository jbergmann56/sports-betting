"""Internal REV2 calibration consistency and cross-archive population diagnostics."""
import numpy as np

from scripts.research.nfl_phase6 import require


def pooled_mean(model):
    """Integrate the Jeffreys mixing prior with a Chebyshev rule and rising products."""
    groups = model["groups"]
    k = model["k"]
    require(k > 0 and set(groups) == {"W1-7", "W8+"}, "pooling specification")
    for field in ("n", "wins"):
        require(sum(g[field] for g in groups.values()) == model[field], "group counts")
    # The likelihood is a polynomial of degree n. N nodes integrate through 2N-1,
    # including the additional linear term in the first moment.
    size = model["n"] // 2 + 2
    mu = (1 + np.cos(np.pi * (np.arange(size) + .5) / size)) / 2
    log_weight = np.zeros_like(mu)
    for g in groups.values():
        require(0 <= g["wins"] <= g["n"], "invalid record")
        for w in range(g["wins"]):
            log_weight += np.log(k * mu + w)
        for loss in range(g["n"] - g["wins"]):
            log_weight += np.log(k * (1 - mu) + loss)
    weights = np.exp(log_weight - log_weight.max())
    return float(np.average(mu, weights=weights))


def posterior(model):
    mu = pooled_mean(model)
    nodes, weights = (np.asarray(model[key]) for key in ("mu_nodes", "mu_weights"))
    require(nodes.shape == weights.shape == (240,) and (weights >= 0).all()
            and abs(weights.sum() - 1) < 1e-10 and ((0 < nodes) & (nodes < 1)).all(), "grid")
    error = abs(mu - float(nodes @ weights))
    require(error < 1e-10, "posterior mismatch")
    return dict(error=error, means={key: (v["wins"] + model["k"] * mu) / (v["n"] + model["k"])
                                   for key, v in model["groups"].items()})


def early_labels(early, schedule):
    rows = early[early.season.between(2020, 2025)]
    require(not rows.duplicated(["game_id", "market"]).any(), "duplicate early selection")
    joined = rows.merge(schedule, on="game_id", validate="many_to_one", suffixes=("", "_game"))
    require(len(rows) == len(joined) and joined.week.between(1, 7).all()
            and joined.week.eq(joined.week_game).all() and joined.season.eq(joined.season_game).all()
            and joined.game_type.eq("REG").all(), "schedule identity")
    for r in joined.itertuples():
        if r.market == "Total":
            require(r.selection == "Under", "total side")
            margin = r.total_line - r.home_score - r.away_score
        else:
            require(r.market in ("Moneyline", "Spread") and r.selection in (r.home_team, r.away_team), "side")
            margin = r.home_score - r.away_score
            if r.market == "Spread":
                margin -= r.spread_line
            if r.selection == r.away_team:
                margin *= -1
        require(np.isfinite(margin) and ((margin == 0 and r.result == "P" and np.isnan(r.y))
                or (margin > 0 and r.result == "W" and r.y == 1)
                or (margin < 0 and r.result == "L" and r.y == 0)), "early label")
    return rows


def champion(config, early, schedule, sides):
    early = early_labels(early, schedule)
    late = sides[sides.season.between(2020, 2025)]
    require(late.week.ge(8).all(), "late period")
    masks = {"Moneyline": late.odds.ge(250) & late.odds.lt(400) & late.gap.lt(-5),
             "Spread": late.gap.ge(5) & late.gap.lt(7),
             "Total": late.selection.eq("Under") & late.gap.ge(4) & late.gap.lt(12)}
    result = {}
    for market, mask in masks.items():
        first = early[early.market == market]
        last = late[(late.market == market) & mask]
        require(last.game_id.is_unique, "duplicate late selection")
        counts = {}
        for label, sample in (("early", first), ("late", last)):
            counts[label] = [int(sample.y.count()), int(sample.y.sum())]
        for label in ("historical", "updated"):
            record = config[label + "_models"][market]
            counts[label] = [record["n"], record["wins"]]
            if market != "Moneyline":
                counts[label + "_pooling"] = posterior(record)
        counts["difference"] = [a+b-c for a, b, c in zip(counts["early"], counts["late"], counts["historical"])]
        result[market] = counts
    return dict(markets=result, checked_early=len(early), training_membership_verified=False)
