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
