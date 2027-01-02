"""Run from the directory of the two private archives. Prints research aggregates."""
import csv
from datetime import datetime
from hashlib import sha256
import io
import json
import math
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

if not __debug__:
    raise RuntimeError("Assertions required")
source = Path(__file__).resolve().parents[2] / "docs/research/results/2026-12-19-nhl-plan-a-market-calibration.json"
digest = sha256(source.read_bytes()).hexdigest()
assert digest == "85cf11e5a5684d6dd90e37e0ce556cf58bea087bf0cb397121f4e007d9adcd16"
data = json.loads(source.read_bytes())
date = "2026-12-12"
official = data["official_outcomes"]
manifest = [[g[k] for k in ("date", "game", "away_goals", "home_goals", "game_number")]
            for g in official["games"]]
assert sha256(json.dumps(manifest, separators=(",", ":")).encode()).hexdigest() == official["manifest_sha256"]
games = {g["game"]: g for g in official["games"] if g["date"] == date}
models = {(r["market"], r["model"]): r["forecast_version"] for r in data["releases"]}
latest = {(r["game"], r["market"], r["model"]): r for r in data["observations"] if r["date"] == date}
runs = data["source_records"][:2]
runs[0] = {k: runs[0][k] for k in ("archive", "archive_sha256")}
runs[0]["member_sha256"] = {
    "daily_receipt.json": "6c67298277ca2e361827eb55a000637e93e008108417247bbaf17fc3025f9ad0",
    "run/scored/all_scored.csv": "ef8faca563800b7b8cacdb7621ca2913b7961b431971e075184fc0d7a92a7a3c",
    "run/scored/pregame_features.csv": "8a833e8471d93852e170603ada7a107b29a986e66c3d21921b231c215b182c98",
}
forecasts, features = [], []
for j, run in enumerate(runs):
    pins = run["member_sha256"]
    pins["run/scored/v15_features.csv"] = [
        "f6a1889685a52ea7060dc79858863e692b28a830c165c8b2172060236b68df19",
        "918dacee55f69266ceb9855180ba6255a37ba2a49ba05980862544045d575077"][j]
    archive = Path(run["archive"])
    assert sha256(archive.read_bytes()).hexdigest() == run["archive_sha256"]
    with ZipFile(archive) as z:
        files = {k: z.read(date + "/" + k) for k in pins}
    assert all(sha256(files[k]).hexdigest() == pins[k] for k in pins)
    receipt = json.loads(files["daily_receipt.json"])
    assert receipt["date"] == date and receipt["intake"]["observed_utc"] is None

    def records(name):
        return list(csv.DictReader(io.StringIO(files["run/scored/"+name+".csv"].decode("utf-8-sig"))))

    pre = records("pregame_features")
    names = {r["away"]+" @ "+r["home"] for r in pre}
    assert len(names) == len(pre) == [11, 13][j] and names <= games.keys()
    for r in pre:
        assert r["date"] == r["feature_cutoff_exclusive"] == date
        assert all("2026-10-01" <= r[s+"_history_through"] < receipt["started_utc"][:10]
                   for s in ("home", "away"))
    v = {r["game"].split(":")[-1].replace("@", " @ "): r for r in records("v15_features")}
    assert v.keys() == names
    features.append(v)
    table = {}
    for r in records("all_scored"):
        game, market, model = r["game"], r["market"], r["model"]
        if (market, model) not in models:
            continue
        assert game in names and r["forecast_version"] == models[market, model]
        if r["selection"].split()[0] != ("Over" if market == "OU" else game.split()[0]):
            continue
        key = game, market, model
        assert key not in table
        p, q = float(r["p_win"]), float(r["p_push"])
        assert 0 <= p <= 1-q <= 1
        line = float(r["line"] or 0)
        if market == "OU":
            assert line == float(v[game]["market_total_line"])
        table[key] = ((r["start_utc"], r["selection"], line), (p, q, 1-p-q))
        if j:
            assert p == latest[key]["p_win"] and q == latest[key]["p_push"]
            assert line == (latest[key]["line"] or 0)
    assert len(table) == len(names)*7
    start = min(datetime.fromisoformat(a[0]) for a, b in table.values())
    lead = (start-datetime.fromisoformat(receipt["started_utc"])).total_seconds()/60
    assert lead > 0
    run.update(date=date, run_started_utc=receipt["started_utc"], lead_minutes=lead,
               quote_status=receipt["quote_status"], latest_history=max(
                   r[s+"_history_through"] for r in pre for s in ("home", "away")))
    forecasts.append(table)

early, late = forecasts
assert early.keys() <= late.keys()
moved = sorted({g for (g,m,t), (key,p) in early.items() if key != late[g,m,t][0]})
assert moved == ["EDM @ OTT", "PIT @ TBL"]
report = dict(input_sha256=digest, outcome_sha256=official["manifest_sha256"], runs=runs,
              releases=data["releases"], added=sorted(features[1].keys()-features[0].keys()),
              totals_excluded=moved, comparisons={}, v15_changed_fields={})
for field in next(iter(features[0].values())):
    n = sum(features[0][g][field] != features[1][g][field] for g in features[0] if g not in moved)
    if n:
        report["v15_changed_fields"][field] = n


def scores(p, y):
    return (sum((v-int(i == y))**2 for i, v in enumerate(p)), -math.log(p[y]), p[0], p[1])


for market, model in models:
    pairs = []
    for key in sorted(early):
        game, m, t = key
        if (m, t) != (market, model) or early[key][0] != late[key][0]:
            continue
        line = early[key][0][2]
        a, h = games[game]["away_goals"], games[game]["home_goals"]
        margin = a+h-line if m == "OU" else a-h+line
        y = 0 if margin > 0 else 2 if margin < 0 else 1
        assert latest[key]["outcome"] == ["win", "push", "loss"][y]
        for table in forecasts:
            assert table[key][0] == table[game, m, "Day-0 Champion"][0]
        pairs.append((game, y, scores(early[key][1], y), scores(late[key][1], y)))
    assert len(pairs) == (9 if market == "OU" else 11)
    delta = [[b[i]-a[i] for _, _, a, b in pairs] for i in range(4)]
    omit = [[mean(d[:i]+d[i+1:]) for i in range(len(d))] for d in delta[:2]]
    report["comparisons"][market+" "+model] = dict(
        games=[g for g, *_ in pairs], n=len(pairs), wins=sum(y == 0 for _, y, *_ in pairs),
        pushes=sum(y == 1 for _, y, *_ in pairs),
        changed=sum(max(abs(x), abs(y)) > 1e-12 for x,y in zip(*delta[2:])),
        early=list(map(mean, zip(*(r[2] for r in pairs)))),
        late=list(map(mean, zip(*(r[3] for r in pairs)))),
        delta=list(map(mean, delta)), omit_one_ranges=[[min(d), max(d)] for d in omit])
report["order"] = ["Brier", "log loss", "mean win", "mean push"]
print(json.dumps(report, sort_keys=True, indent=2, allow_nan=False))
