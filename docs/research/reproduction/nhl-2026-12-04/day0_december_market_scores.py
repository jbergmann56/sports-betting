from pathlib import Path
import csv, hashlib, math, statistics, sys
from collections import Counter
root = Path(sys.argv[1])
def read(path, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))
results = read(root/"NHL_BETSHEET_2026-12-17/run/scoring/native/run/asof/results.csv",
               "4d4043cc71197cc8a9bacc32e948207c8f8804afdb570ee1c6175c0913a60b9c")
cohort = []
coverage = Counter()
for day, folder, digest in [
    ("03", "NHL-Dec03-04", "7ae1a13869147df1fc6461f01830ba41ab157ed78b9840c62bab87bc6e4edbc6"),
    ("04", "NHL-Dec03-04", "3891c46a3735fd984d99876911e7222b3f28920651080186e112bc89232d62f8"),
    ("05", "NHL-Dec05/Snapshot-20261205-1009", "5ae037f23cf252f8d82039f3013e5aac912079542ae4d1237dcbabf521dd0e27"),
]:
    rows = read(root/folder/f"final{day}/native/run/scored/day0_all.csv", digest)
    for r in rows:
        m = r["market"]
        if m not in ("OU", "PL"):
            continue
        away, home = r["game"].split(" @ ")
        if r["selection"] != "Over" and not (m == "PL" and r["selection"].split()[0] == home):
            continue
        coverage[(day, r["model"], bool(r["model_p_win"]))] += 1
        if r["model"] != f"NHL-{m}-DAY0-V1-2026-10-25":
            continue
        date = f"2026-12-{day}"
        assert r["date"] == date
        [result] = [s for s in results if (s["date"], s["away"], s["home"]) == (date, away, home)]
        h, a = int(result["home_goals"]), int(result["away_goals"])
        line = float(r["line"])
        margin = h-a+line if m == "PL" else h+a-line
        outcome = 0 if margin > 0 else 1 if margin < 0 else 2
        p = [float(r[k]) for k in ("model_p_win","model_p_loss","model_p_push")]
        assert all(0 <= v <= 1 for v in p) and abs(sum(p)-1) < 1e-8
        base = [(1-p[2])/2, (1-p[2])/2, p[2]]
        def brier(v):
            return sum((x-(i==outcome))**2 for i,x in enumerate(v))
        cohort.append((day,m,r["game_id"],outcome,p[2],brier(p),brier(base),-math.log(p[outcome]),-math.log(base[outcome])))
assert len(cohort) == len(set((x[1], x[2]) for x in cohort)) == 56
print(coverage)
for market in ("PL","OU"):
    for omit in ("none","03","04","05"):
        sample = [x for x in cohort if x[1]==market and x[0]!=omit]
        print(market,omit,len(sample),Counter(x[3] for x in sample),*[round(statistics.mean(x[i] for x in sample),6) for i in range(4,9)])
