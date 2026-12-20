"""Ordinal totals scoring on the four dates with Git-pinned game-level forecasts."""
from collections import defaultdict
import hashlib
from itertools import product
import json
from statistics import mean, quantiles
import subprocess


def read(stem):
    path = f"docs/research/results/{stem}.json"
    raw = subprocess.check_output(["git", "show", f"66d9f2d:{path}"])
    print(path, hashlib.sha256(raw).hexdigest())
    return json.loads(raw)


def run():
    early = read("2026-12-19-nhl-plan-a-market-calibration")
    later = read("2026-12-19-nhl-plan-a-expansion")
    last = read("2026-12-20-nhl-plan-a-80")
    games = defaultdict(dict)
    contracts = {}

    def add(date, game, model, line, probs, outcome):
        key = date, game
        assert contracts.setdefault(key, (line, outcome)) == (line, outcome)
        assert model not in games[key] and min(probs) >= 0 and abs(sum(probs)-1) < 1e-10
        over, _, under = probs
        games[key][model] = ((over - (outcome == 0))**2 + (under - (outcome == 2))**2)/2

    for r in early["observations"] + later["added_observations"]:
        if r["market"] == "OU":
            margin = r["away_goals"] + r["home_goals"] - r["line"]
            add(r["date"], r["game"], r["model"], r["line"], [r["p_win"], r["p_push"], r["p_loss"]],
                0 if margin > 0 else 2 if margin < 0 else 1)
    for name, r in last["appended"].items():
        if name.startswith("OU "):
            add("2026-12-19", "SJS @ VAN", name[3:], r["line"], r["p"], r["outcome"])
    assert len(games) == 30 and all(len(v) == 3 for v in games.values())
    baseline = "Day-0 Champion"
    for model in [baseline, "Week 8 Structural", "V15 Conditional Count"]:
        blocks = defaultdict(list)
        for (date, _), scores in games.items():
            blocks[date].append(scores[model] - scores[baseline])
        assert sorted(map(len, blocks.values())) == [4, 4, 9, 13]
        draws = [mean(x for date in dates for x in blocks[date]) for dates in product(blocks, repeat=4)]
        q = quantiles(draws, n=40, method="inclusive")
        print(model, "mean RPS", mean(s[model] for s in games.values()), "delta by date",
              {d: round(mean(v), 6) for d,v in sorted(blocks.items())}, "interval", q[0], q[-1])


if __name__ == "__main__":
    run()
