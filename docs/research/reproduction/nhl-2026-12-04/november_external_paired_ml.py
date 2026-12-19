import csv, hashlib, io, math, statistics, sys, zipfile
from pathlib import Path
directory, results_path = map(Path, sys.argv[1:])
def sha(data):
    return hashlib.sha256(data).hexdigest()
original = directory / "NHL_FOUR_MODEL_BENCHMARK_PACKAGE_2026-11-17.zip"
update = directory / "NHL_FOUR_MODEL_BENCHMARK_UPDATED_2026-11-18.zip"
assert sha(original.read_bytes()) == "c3ed7bf45765d96fcec202672df3366e93814d9c41f4f65f915777c204a9f0be"
assert sha(update.read_bytes()) == "1f934868ef4ab81caf0c7ca85833be61516af2356f9c93584c5db5af33b7c152"
assert sha(results_path.read_bytes()) == "e8b78ac5d1c762f8ed2b0319031d69c322ae7e152f59ca3bb369acd06307e1eb"
def csv_rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
with zipfile.ZipFile(original) as z, zipfile.ZipFile(update) as u:
    assert u.read(original.name) == original.read_bytes()
    forecasts = csv_rows(z.read("NHL_EXTERNAL_BASELINES_2026-11-17/model_prediction_ledger.csv"))
    published = csv_rows(z.read("NHL_EXTERNAL_BASELINES_2026-11-17/external_forecasts_archived.csv"))
    graded = csv_rows(u.read("Nov18_Update/graded_model_prediction_ledger.csv"))
results = csv_rows(results_path.read_bytes())
for date, model, count in [("2026-11-14","MomentumNHL (pure unblended)",14),
                           ("2026-11-17","PuckCast v2.0 live",11)]:
    games = [r for r in results if r["date"] == date]
    assert len({(r["away"],r["home"]) for r in games}) == len(games) == count
    losses = []
    for game in games:
        matchup = game["away"]+"@"+game["home"]
        win = int(game["home_goals"]) > int(game["away_goals"])
        scores = []
        for name in (model, "Day-0 Champion"):
            def matches(row):
                return (row["date"],row["game"],row["model"]) == (date,matchup,name)
            [r] = [r for r in forecasts if matches(r)]
            [g] = [g for g in graded if matches(g)]
            p = float(r["p_home"])
            assert abs(p-float(g["p_home"])) < 1e-12 and float(g["actual_home_win"]) == win
            if name == model:
                [ext] = [r for r in published if matches(r)]
                assert abs(float(ext["p_home"])-p) < 1e-12
            scores.extend(((p-win)**2,-math.log(p if win else 1-p)))
        losses.append(scores)
    deltas = [s[1]-s[3] for s in losses]
    omitted = [(sum(deltas)-d)/(count-1) for d in deltas]
    print(date,model,count,[round(statistics.mean(vals),6) for vals in zip(*losses)],
          "leave-one-game log-loss difference",round(min(omitted),6),round(max(omitted),6))

# Reproduce November 14's totals transformation from the archived publisher mean.
momentum = "MomentumNHL (pure unblended)"
totals = {model: [] for model in (momentum, "Day-0 Champion", "V15 Challenger")}
max_error = 0.0
for final in (r for r in results if r["date"] == "2026-11-14"):
    game = final["away"] + "@" + final["home"]
    goals = int(final["away_goals"]) + int(final["home_goals"])
    def same_game(row):
        return row["date"] == final["date"] and row["game"] == game
    [ext] = [r for r in published if same_game(r) and r["model"] == momentum]
    mean = float(ext["expected_goals"])
    reference_line = None
    for model, scores in totals.items():
        [row] = [r for r in forecasts if same_game(r) and r["model"] == model]
        line = float(row["market_total_line"])
        if reference_line is None:
            reference_line = line
        assert line == reference_line
        probs = [float(row[key]) for key in ("p_over", "p_under", "p_push")]
        assert all(0 <= v <= 1 for v in probs) and abs(sum(probs)-1) < 1e-9
        if model == momentum:
            def mass(k):
                return math.exp(-mean) * mean**k / math.factorial(k)
            under = sum(mass(k) for k in range(math.ceil(line)))
            push = mass(int(line)) if line.is_integer() else 0.0
            reconstructed = [1-under-push, under, push]
            max_error = max(max_error, *(abs(a-b) for a,b in zip(reconstructed,probs)))
            assert max_error < 1e-12
        outcome = 2 if goals == line else int(goals < line)
        scores.append((game, outcome, sum((p-(i == outcome))**2 for i,p in enumerate(probs)),
                       -math.log(probs[outcome])))
print("maximum Poisson probability difference", max_error)
for model, scores in totals.items():
    assert len({r[0] for r in scores}) == len(scores) == 14
    print(model, "over/under/push", [sum(r[1] == i for r in scores) for i in range(3)],
          "Brier/log loss", [statistics.mean(r[i] for r in scores) for i in (2, 3)])
    if model != momentum:
        diffs = [a[3]-b[3] for a,b in zip(totals[momentum],scores)]
        omitted = [(sum(diffs)-d)/(len(diffs)-1) for d in diffs]
        print("derived minus comparator log loss, omitted-game range", min(omitted), max(omitted))

display = csv_rows(Path(__file__).with_name("nov17_pregame_display.csv").read_bytes())
for printed in display:
    [row] = [r for r in forecasts if (r["date"], r["game"], r["model"]) ==
             ("2026-11-17", printed["game"], printed["model"])]
    if printed["side"] == "away":
        probability = 1 - float(row["p_home"])
    else:
        assert float(printed["line"]) == float(row["market_total_line"])
        probability = float(row["p_" + printed["side"]])
    assert f"{100 * probability:.2f}" == printed["display_percent"], printed
print("Pregame displayed probabilities matched:", len(display))
