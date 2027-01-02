from pathlib import Path
import csv, hashlib, json, math, statistics, sys
root = Path(sys.argv[1])
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))
ledger = root/"NHL_BETSHEET_2026-12-18/run/scoring/native/run/asof/results.csv"
assert digest(ledger) == "e8b78ac5d1c762f8ed2b0319031d69c322ae7e152f59ca3bb369acd06307e1eb"
results = rows(ledger)
games = []
paired_scores = []
line_65 = []
for folder, manifest_sha, count in [
    ("NHL-Dec03-04/final03","3217c71dcec11be845fc267e2536a192c6c1f52b71138a2af48474db06caf111",12),
    ("NHL-Dec03-04/final04","72c467bf08cdde61b892ca0b7b7bdaa7d182bf0f207a7c4775518730f45a730d",4),
    ("NHL-Dec05/Snapshot-20261205-1009/final05","938ec688bbc71df04590fd236c34d94723137ee772d9a16f5cab948f6ce00de3",12),
    ("NHL_BETSHEET_2026-12-15_to_16/scored-15","c44c0840ec7f6f41a2c51b5aaee66159a5c27a706cd1cfcbdd27f9cc775791d2",11),
    ("NHL_BETSHEET_2026-12-15_to_16/scored-16","c0d6483d8aba08c3d1bd35005796252b89f8ec1d68abc8142aab6a753cd82437",4),
]:
    day = "2026-12-" + folder[-2:]
    manifest = root/folder/"excel_delivery_manifest.json"
    assert digest(manifest) == manifest_sha
    sources = json.loads(manifest.read_text(encoding="utf-8-sig"))["inputs"]
    models = []
    for file, version in [("day0_all.csv","NHL-OU-DAY0-V1-2026-10-25"),
                          ("v15_all.csv","NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22")]:
        name = "native/run/scored/" + file
        path = root/folder/name
        assert digest(path) == sources[name]
        selected = {}
        for r in rows(path):
            if (r["model_version"],r["market"],r["selection"],r["date"]) != (version,"OU","Over",day):
                continue
            key = (r["game_id"], r["game"],float(r["line"]))
            assert key not in selected
            probs = [float(r[k]) for k in ("model_p_win","model_p_loss","model_p_push")]
            assert all(0<=p<=1 for p in probs) and abs(sum(probs)-1)<1e-8
            selected[key] = probs
        models.append(selected)
    day0,v15 = models
    assert day0.keys()==v15.keys() and len(day0)==count
    for key,p in day0.items():
        game_id,matchup,line = key
        away,home = matchup.split(" @ ")
        [r] = [r for r in results if (r["date"],r["away"],r["home"])==(day,away,home)]
        assert r["source"] == "https://api-web.nhle.com/v1/score/"+day and (2*line).is_integer()
        total = int(r["home_goals"]) + int(r["away_goals"])
        if line == 6.5:
            line_65.append((day, total > line, p[0], v15[key][0]))
        push = total == line
        games.append((game_id, day, line, p[2], v15[key][2], push))
        outcome = 2 if push else int(total < line)
        for version, vector in (("Day-0", p), ("V15", v15[key])):
            brier = sum((prob - int(i == outcome)) ** 2 for i, prob in enumerate(vector))
            loss = -math.log(vector[outcome])
            directional = None if push else -math.log(vector[outcome] / (1 - vector[2]))
            paired_scores.append((day, version, brier, loss, directional))
assert len(set(g[0] for g in games)) == len(games) == 43
for week in ("early","later","all"):
    for integer in (True,False):
        group = [g for g in games if g[2].is_integer()==integer and
                 (week=="all" or (week=="early")== (g[1]<"2026-12-10"))]
        print(week, integer, len(group), sum(g[5] for g in group))
        for i in (3,4):
            print("mean / binary Brier / positive count",statistics.mean(g[i] for g in group),
                  statistics.mean((g[i]-g[5])**2 for g in group),sum(g[i]>0 for g in group))

for label, start, end in [
    ("Dec 3-5", "2026-12-03", "2026-12-05"),
    ("Dec 15-16", "2026-12-15", "2026-12-16"),
    ("Both weeks", "2026-12-03", "2026-12-16"),
]:
    for model in ("Day-0", "V15"):
        subset = [r for r in paired_scores if start <= r[0] <= end and r[1] == model]
        directional = [r[4] for r in subset if r[4] is not None]
        print(label, model, "games / Brier / log loss / nonpush games / conditional log loss",
              len(subset), statistics.mean(r[2] for r in subset),
              statistics.mean(r[3] for r in subset), len(directional), statistics.mean(directional))

    line_group = [r for r in line_65 if start <= r[0] <= end]
    print(label, "6.5 goals: games / Overs / mean Day-0 and V15 Over / binary Briers",
          len(line_group), sum(r[1] for r in line_group),
          [statistics.mean(r[i] for r in line_group) for i in (2, 3)],
          [statistics.mean((r[i]-r[1])**2 for r in line_group) for i in (2, 3)])
