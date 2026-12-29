"""Reproduce the December 14–18 NHL individual-game diagnostic from pinned inputs."""
import csv
import itertools
import math
from statistics import mean, pstdev, pvariance

MARKETS = ("ML", "PL", "OU")
MODELS = ("Day0", "Week8")


def _market_scores(rows, market):
    estimates = {
        "n": len(rows),
        "means": [mean(row["loss"][i] for row in rows) for i in range(2)],
        "delta": mean(row["loss"][1] - row["loss"][0] for row in rows),
        "week8_lower": sum(row["loss"][1] < row["loss"][0] - 1e-12 for row in rows),
        "identical": sum(abs(row["loss"][1] - row["loss"][0]) <= 1e-12 for row in rows),
    }
    if market == "OU":
        estimates["pushes"] = sum(row["push"] for row in rows)
        return estimates
    outcomes = [row["event"] for row in rows]
    estimates.update(events=sum(outcomes), observed=mean(outcomes))
    for index, model in enumerate(MODELS):
        predictions = [row["p"][index] for row in rows]
        pairs = list(zip(predictions, outcomes))
        residuals = [forecast - outcome for forecast, outcome in pairs]
        wins = [forecast for forecast, outcome in pairs if outcome]
        losses = [forecast for forecast, outcome in pairs if not outcome]
        auc = None
        if wins and losses:
            auc = mean(
                0.5 if abs(win - loss) <= 1e-12 else int(win > loss)
                for win, loss in itertools.product(wins, losses)
            )
        bias = mean(residuals)
        variance = pvariance(residuals)
        assert abs(estimates["means"][index] - variance - bias**2) < 1e-12
        estimates[model] = {
            "auc": auc,
            "ll": mean(-math.log(forecast if outcome else 1 - forecast) for forecast, outcome in pairs),
            "bias": bias,
            "bias_sq": bias**2,
            "residual_variance": variance,
        }
    return estimates


def _quantile(values, probability):
    ordered = sorted(values)
    index = (len(ordered) - 1) * probability
    lo, hi = math.floor(index), math.ceil(index)
    return ordered[lo] + (index - lo) * (ordered[hi] - ordered[lo])


def compare_december14_18(three_market_csv, totals_csv, scoreboard_by_date):
    """Return summaries for matched retrospective forecasts, with no live inputs."""
    fixture = list(csv.DictReader(three_market_csv.splitlines()))
    outcomes = list(csv.DictReader(totals_csv.splitlines()))
    totals = {row["game_id"]: row for row in outcomes}
    official = {
        row[0]: (date, row)
        for date, slate in scoreboard_by_date.items()
        for row in slate
    }
    assert len(fixture) == 105 and len(totals) == len(outcomes) == 35
    assert len(official) == sum(map(len, scoreboard_by_date.values())) == 36

    joined = {}
    for source in fixture:
        game_id, market = source["game_id"], source["market"]
        date, (_, away, home, start, schedule_state, state, away_score, home_score, _) = official[game_id]
        assert schedule_state == "OK" and state == "OFF"
        total = away_score + home_score
        assert date == source["date"] == totals[game_id]["league_date"]
        assert total == int(totals[game_id]["final_goals"])

        line = float(source["line"])
        losses = [float(source[key]) for key in ("day0_loss", "week8_loss")]
        row = dict(line=line, loss=losses, week8_sha256=source["week8_source_sha256"])
        game = joined.setdefault(game_id, dict(date=date, actual=[away_score, home_score],
                                              sides=[away, home], scheduled_utc=start, rows={}))
        assert market in MARKETS and market not in game["rows"]
        if market == "OU":
            assert line == float(totals[game_id]["total_line"])
            assert abs(losses[0] - float(totals[game_id]["day0_rps"])) < 1e-12
            row.update(push=total == line, v15_rps=float(totals[game_id]["v15_rps"]))
        else:
            signed_margin = away_score - home_score + line
            assert (line == 0 if market == "ML" else abs(line) == 1.5)
            assert signed_margin != 0
            outcome = int(signed_margin > 0)
            probabilities = [outcome + (1 - 2 * outcome) * math.sqrt(loss) for loss in losses]
            assert all(0 < forecast < 1 for forecast in probabilities)
            assert all(abs((forecast - outcome)**2 - loss) < 1e-12
                       for forecast, loss in zip(probabilities, losses))
            row.update(event=outcome, p=probabilities)
        game["rows"][market] = row
    assert set(joined) == set(totals)
    assert all(set(game["rows"]) == set(MARKETS) for game in joined.values())

    dates = sorted(scoreboard_by_date)
    assert len(dates) == 5
    groups = [[game for game in joined.values() if game["date"] == date] for date in dates]

    def summarize(games):
        return {market: _market_scores([game["rows"][market] for game in games], market)
                for market in MARKETS}

    overall = summarize(joined.values())
    daily = dict(zip(dates, map(summarize, groups)))
    omit = {}
    for date in dates:
        results = summarize([game for game in joined.values() if game["date"] != date])
        omit[date] = {market: stats["delta"] for market, stats in results.items()}

    daily_sums = [
        [daily[date][m]["delta"] * len(group) for m in MARKETS]
        for date, group in zip(dates, groups)
    ]
    draws = []
    for sequence in itertools.product(range(len(dates)), repeat=len(dates)):
        count = sum(len(groups[i]) for i in sequence)
        draws.append([sum(daily_sums[i][k] for i in sequence) / count for k in range(len(MARKETS))])
    draw_columns = list(zip(*draws))
    differences = [overall[market]["delta"] for market in MARKETS]
    draw_sd = [pstdev(column) for column in draw_columns]
    max_deviation = [
        max(abs(estimate - point) / sd for estimate, point, sd in zip(row, differences, draw_sd))
        for row in draws
    ]
    multiplier = _quantile(max_deviation, 0.95)
    return {
        "overall": overall,
        "dates": daily,
        "leave_date": omit,
        "marginal": {m: [_quantile(c, 0.025), _quantile(c, 0.975)]
                     for m, c in zip(MARKETS, draw_columns)},
        "simultaneous": {m: [d - multiplier * sd, d + multiplier * sd]
                         for m, d, sd in zip(MARKETS, differences, draw_sd)},
        "paired_bootstrap_draws": len(draws),
        "day_order": dates,
        "draw_sd": draw_sd,
        "q": multiplier,
        "source_records": joined,
    }
