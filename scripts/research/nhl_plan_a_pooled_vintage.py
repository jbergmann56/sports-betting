"""A3 retrospective sensitivity from pinned scores and paired revision means."""
import hashlib
import json
import math
from pathlib import Path
from statistics import mean

if not __debug__:
    raise RuntimeError("Run with assertions")
root = Path(__file__).resolve().parents[2]
pins = {
    "docs/research/results/2026-12-19-nhl-plan-a-market-calibration.json": "85cf11e5a5684d6dd90e37e0ce556cf58bea087bf0cb397121f4e007d9adcd16",
    "docs/research/results/2026-12-19-nhl-plan-a-revision.json": "a6d0fb13ef958fcda8903afe72aae44c4e9816ce4c8cdad0ed6452132969dba2",
}


def read(path):
    raw = (root / path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == pins[path]
    return json.loads(raw)


def close(x, y):
    assert len(x) == len(y) and all(abs(a-b) < 1e-12 for a, b in zip(x, y))


data, rev = map(read, pins)
assert data["releases"] == rev["releases"]
assert rev["input_sha256"] == pins[next(iter(pins))]
manifest = [[r[k] for k in ("date", "game", "away_goals", "home_goals", "game_number")]
            for r in data["official_outcomes"]["games"]]
assert hashlib.sha256(json.dumps(manifest, separators=(",", ":")).encode()).hexdigest() == rev["outcome_sha256"]
games = {(d,g): (a,h,num) for d,g,a,h,num in manifest}
assert len(games) == 21 and len(data["observations"]) == 147
scores = {}
count = 0
for release in data["releases"]:
    market, model = release["market"], release["model"]
    key = market+" "+model
    pair = rev["comparisons"][key]
    overlap = set(pair["games"])
    expected = {g for d,g in games if d == "2026-12-12"} - set(rev["added"])
    if market == "OU":
        expected -= set(rev["totals_excluded"])
    assert expected == overlap and len(overlap) == pair["n"] == (9 if market == "OU" else 11)
    count += len(overlap)
    sample = {}
    for r in data["observations"]:
        if (r["market"], r["model"]) != (market, model):
            continue
        k = r["date"], r["game"]
        assert k not in sample and r["forecast_version"] == release["forecast_version"]
        a, h, num = games[k]
        assert (a,h,num) == (r["away_goals"], r["home_goals"], r["official_game_number"])
        assert r["selection"].split()[0] == ("Over" if market == "OU" else k[1].split()[0])
        margin = a+h-r["line"] if market == "OU" else a-h+(r["line"] or 0)
        y = 0 if margin > 0 else 1 if margin == 0 else 2
        assert r["outcome"] == ["win", "push", "loss"][y]
        p = [r["p_win"], r["p_push"], r["p_loss"]]
        assert min(p) >= 0 and abs(sum(p)-1) < 1e-12
        v = [sum((q-int(i == y))**2 for i,q in enumerate(p)), -math.log(p[y]), *p[:2]]
        close(v[:2], [r["brier_3way"], r["log_loss_3way"]])
        sample[k] = (v, y)
    assert sample.keys() == games.keys()
    shared = {k for k in sample if k[0] == "2026-12-12" and k[1] in overlap}
    close([mean(sample[k][0][j] for k in shared) for j in range(4)], pair["late"])
    for omit in ([False, True] if market == "OU" else [False]):
        use = {k for k, (_,y) in sample.items() if not omit or y != 1}
        n = len(use)
        assert n == 21-int(omit) and shared <= use
        if omit:
            assert sample.keys()-use == {("2026-12-13", "ANA @ TOR")}
        late = [mean(sample[k][0][j] for k in use) for j in range(4)]
        early = [(math.fsum(sample[k][0][j] for k in use-shared)+len(shared)*pair["early"][j])/n
                 for j in range(4)]
        close(early, [late[j]-len(shared)*pair["delta"][j]/n for j in range(4)])
        scores.setdefault("omit_push" if omit else "full", {})[key] = dict(
            n=n, swapped=len(shared), latest=late, early_mix=early,
            observed=[sum(sample[k][1] == j for k in use)/n for j in (0,1)])
assert count == 71
for table in scores.values():
    for key, r in table.items():
        base = table[key.split()[0]+" Day-0 Champion"]
        if r is not base:
            r["delta"] = {v: [r[v][j]-base[v][j] for j in range(2)] for v in ("latest","early_mix")}
print(json.dumps(dict(pins=pins, outcome_sha256=rev["outcome_sha256"], releases=data["releases"],
                      order=["Brier","log loss","mean win","mean push"], observed_order=["win","push"],
                      delta="minus Day-0, Brier and log loss", paired_rows=count, scores=scores),
                 sort_keys=True, indent=2, allow_nan=False))
