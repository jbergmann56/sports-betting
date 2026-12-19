from pathlib import Path
import csv, hashlib, json, math, statistics, sys
root = Path(sys.argv[1])
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))
results_path = root / "NHL_BETSHEET_2026-12-18/run/scoring/native/run/asof/results.csv"
assert digest(results_path) == "e8b78ac5d1c762f8ed2b0319031d69c322ae7e152f59ca3bb369acd06307e1eb"
results = read_rows(results_path)
pairs = []
for day, count, manifest_hash in [
    ("15", 11, "c44c0840ec7f6f41a2c51b5aaee66159a5c27a706cd1cfcbdd27f9cc775791d2"),
    ("16", 4, "c0d6483d8aba08c3d1bd35005796252b89f8ec1d68abc8142aab6a753cd82437"),
]:
    date = "2026-12-" + day
    folder = root / "NHL_BETSHEET_2026-12-15_to_16" / ("scored-" + day)
    manifest = folder / "excel_delivery_manifest.json"
    assert digest(manifest) == manifest_hash
    inputs = json.loads(manifest.read_text())["inputs"]
    forecasts = []
    for filename, version in [
        ("v15_all.csv", "NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22"),
        ("day0_all.csv", "NHL-OU-DAY0-V1-2026-10-25"),
    ]:
        name = "native/run/scored/" + filename
        assert digest(folder / name) == inputs[name]
        print(date, filename, inputs[name])
        selected = {}
        for row in read_rows(folder / name):
            if (row["date"], row["market"], row["selection"], row["model_version"]) != (date, "OU", "Over", version):
                continue
            key = (row["game_id"], row["game"], float(row["line"]))
            assert key not in selected
            probs = tuple(float(row[col]) for col in ("model_p_win", "model_p_loss", "model_p_push"))
            assert all(0 <= p <= 1 for p in probs) and abs(sum(probs)-1) < 1e-8
            selected[key] = probs
        forecasts.append(selected)
    v15, day0 = forecasts
    assert v15.keys() == day0.keys() and len({key[0] for key in v15}) == len(v15) == count
    for key, probs in v15.items():
        _, matchup, line = key
        away, home = matchup.split(" @ ")
        [final] = [r for r in results if (r["date"], r["away"], r["home"]) == (date, away, home)]
        assert final["source"] == "https://api-web.nhle.com/v1/score/" + date
        goals = int(final["away_goals"]) + int(final["home_goals"])
        outcome = 0 if goals > line else 1 if goals < line else 2
        def scores(p):
            return (sum((prob - (i == outcome))**2 for i, prob in enumerate(p)), -math.log(p[outcome]), p[2], -math.log(p[outcome] / (1-p[2])) if outcome != 2 else None)
        pairs.append((day, outcome, scores(probs), scores(day0[key])))
for day in ("15", "16", "both"):
    subset = [row for row in pairs if day == "both" or row[0] == day]
    print(day, "counts", [sum(row[1] == i for row in subset) for i in range(3)])
    for model in (2, 3):
        print("Brier/log loss/push/nonpush conditional log loss", [round(statistics.mean(row[model][i] for row in subset), 6) for i in range(4)])
