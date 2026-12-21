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


def moneyline_inputs(rows, schedule, anchor):
    """Independently recover the two-way market baseline and decisive outcome."""
    sample = rows[rows.y.notna()]
    data = sample.merge(schedule, on="game_id", suffixes=("", "_game"), validate="one_to_one")
    require(len(data) == len(sample) and len(data) > 0 and data.game_type.eq("REG").all()
            and data.season.eq(data.season_game).all() and data.week.eq(data.week_game).all(), "ML identity")
    away = data.selection == data.away_team
    require((away | (data.selection == data.home_team)).all(), "ML side")
    dog = np.where(away, data.away_moneyline, data.home_moneyline)
    other = np.where(away, data.home_moneyline, data.away_moneyline)
    require(((250 <= dog) & (dog < 400) & (other <= -100) & np.isfinite(other)).all()
            and np.array_equal(dog, data.odds), "ML odds")
    implied = 100 / (100 + dog)
    market = implied / (implied + other / (other - 100))
    require(np.allclose(market, data[anchor], rtol=0, atol=1e-12), "ML anchor")
    margin = np.where(away, data.away_score - data.home_score, data.home_score - data.away_score)
    require(np.isfinite(margin).all() and (margin != 0).all()
            and np.array_equal(margin > 0, data.y), "ML label")
    return market, data.y.to_numpy()


def phase_residual(model, market, outcomes, sign):
    """Half sum/difference of the two penalized score equations at stored parameters."""
    require(model["method"] == "ML market offset by season" and sign in (-1, 1), "ML method")
    a, b = model["alpha"], model["phase_contrast"]
    p = 1 / (1 + ((1 - market) / market) * np.exp(-a - sign*b))
    require(np.isfinite(p).all() and ((0 < p) & (p < 1)).all(), "ML offset")
    residual = (p - outcomes).sum() + (a / 2.25 + sign*b) / 2
    return dict(residual=float(residual), minimum=float(p.min()), maximum=float(p.max()))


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
        if market == "Moneyline":
            before = moneyline_inputs(first, schedule, "market_novig_dog")
            after = moneyline_inputs(last, schedule, "anchor")
            counts["historical_early"] = phase_residual(config["historical_models"][market], *before, 1)
            counts["historical_late"] = phase_residual(config["historical_models"][market], *after, -1)
            # October additions are not present. Check only the late sample for consistency.
            counts["updated_late"] = phase_residual(config["updated_models"][market], *after, -1)
        result[market] = counts
    return dict(markets=result, checked_early=len(early), training_membership_verified=False)
