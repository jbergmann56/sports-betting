# December 20 puck-line comparison and single-game sensitivity

At the December 21 22:13 UTC check, test whether Day-0's average away-side puck-line advantage on December 20 persists after omitting any single game. Pair NHL-PL-DAY0-V1-2026-10-25 with Week 8 Structural (Legacy SegmentChampion research) on the same signed line for each physical game. Eight games, one date; Ottawa at Chicago lacked a native forecast. The export was preserved at 13:55:25 UTC before the first included start at 18:00 UTC, using 575 finals through December 19. This retrospective diagnostic uses frozen forecasts with no fitting or untouched validation period.

Day-0 binary Brier was .260688, Week 8 .262193, and a constant 50% benchmark .250000. Week 8 beat Day-0 on three of eight games. Mean Week 8 minus Day-0 was +.001506. Dropping Philadelphia at Boston (0576) flipped the sign to −.002706; dropping game 0584 gave the upper endpoint +.005925. The omission range measures sensitivity to individual games. A between-date interval needs more dates. No multiplicity-adjusted ranking, price-relative inference or promotion follows.

Native cohort and official finals SHA-256 digests are e1891bb191b0b98efd0f436d1c586a571e53d1bb4b86b7b4524eda7d34d170e9 and 961d5f890d944c5d4a2c63fce221d9dcb5f69ebc780b6cdaf59035bf3687959c. Run the following from the repository root. The replay checks identity, line, final score and agreement with the archived three-state Brier for every native observation.

```python
import csv, io, json, hashlib, statistics as st, subprocess
def blob(ref, path):
    raw = subprocess.check_output(["git", "show", ref + ":" + path])
    print(hashlib.sha256(raw).hexdigest())
    return raw
d = json.loads(blob("d559a59", "docs/research/results/2026-12-21-nhl-plan-a-dec20.json"))
f = {r["game_id"]: r for r in csv.DictReader(io.StringIO(blob("608c2e8", "docs/research/reproduction/nhl-2026-12-04/dec20_official_finals.csv").decode()))}
paired = {}
for r in d["rows"]:
    if r["market"] != "PL":
        continue
    gid = "202602" + r["game_number"]
    game = f[gid]
    assert r["game"] == game["away"] + " @ " + game["home"]
    assert (r["away_goals"], r["home_goals"]) == (int(game["away_goals"]), int(game["home_goals"]))
    p, push, loss = r["probabilities_win_push_loss"]
    y = int(game["away_goals"]) + r["line"] > int(game["home_goals"])
    assert abs(r["line"]) == 1.5 and push == 0 and abs(p + loss - 1) < 1e-10
    brier = (p-y)**2
    assert abs(2*brier-r["brier_3way"]) < 1e-10
    group = paired.setdefault((gid, r["line"]), {})
    assert r["model"] not in group
    group[r["model"]] = brier
assert len(paired) == len({g for g,line in paired}) == 8
assert set(f)-{g for g,line in paired} == {"2026020577"}
a, b = "Day-0 Champion", "Week 8 Structural"
delta = [v[b]-v[a] for v in paired.values()]
print([st.mean(v[n] for v in paired.values()) for n in (a,b)])
print("difference", st.mean(delta), "challenger lower",sum(x<0 for x in delta))
loo = [st.mean(delta[:i]+delta[i+1:]) for i in range(len(delta))]
print("omit-one range", min(loo), max(loo), "IDs", list(paired)[loo.index(min(loo))], list(paired)[loo.index(max(loo))])
```

The [official December 21 scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?refresh=2213) retrieved at 22:13:16 UTC lists Washington–Toronto OFF and all four later games FUT. The archive contains five Day-0 OU V1/V15 V6 pairs, with one actual start and final reconciled. Raw capture Gambling/outputs/NHL_DEC21_STATUS_2213/score.json SHA-256 a2e9820168e63e1b43f2dfef31d46ac1a2cc6c6b60bb69e88833675ee89d8771. The December 21 outcomes were excluded from the historical comparison. Next extend paired puck-line evaluation across dates and reconcile actual starts for the 00:00 UTC games. Base 336eff0. The replay completed and all 32 scoped tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.
