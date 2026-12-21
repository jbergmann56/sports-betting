# Moneyline forecasts on two matched slates

December 21, 13:02 UTC, PR #80 base b79f0d9. Does the December 20 ranking persist when December 19 is included? Pair all four forecasters on each physical game. December 19 uses nine games from the recorded pre-start native run, same-date publisher captures, and official finals. December 20 uses the eight common games in the [prior replay](2026-12-21-nhl-dec20-native-external-ml.md). Ottawa–Chicago is the sole exclusion. The native December 19 run start precedes first puck; independent completion time is uncertified. The December 20 export was preserved before its first included start. Publisher and native forecasts were taken at different hours.

## Reproduction

Run the pinned December 20 report's Python block at b79f0d9, then append the following in the same interpreter. Each home ML observation is binary and each physical game enters once per model. The blob reader prints the source digests.

```python
dec20=scores
ext=json.loads(blob("66d9f2d","docs/research/results/2026-12-19-nhl-plan-a-expansion.json"))
last=json.loads(blob("66d9f2d","docs/research/results/2026-12-20-nhl-plan-a-80.json"))
pc19=ledger("puckcast_dec19_pregame_ml")
mo19=ledger("momentum_dec19_pregame_ml")
finalrows=list(csv.DictReader(io.StringIO(blob("608c2e8","docs/research/reproduction/nhl-2026-12-04/dec19_final_publisher_scores.csv").decode())))
final19={r["game_id"]:r for r in finalrows if r["publisher"]=="momentum"}
bygame={f["away"]+" @ "+f["home"]:g for g,f in final19.items()}
assert len(bygame)==9 and final19.keys()==pc19.keys()==mo19.keys()
p19=defaultdict(dict)
for r in ext["added_observations"]:
    if r["market"]=="ML":
        gid=bygame[r["game"]]
        f=final19[gid]
        assert r["date"]=="2026-12-19" and r["p_push"]==0 and r["model"] not in p19[gid]
        assert (r["away_goals"],r["home_goals"])==(int(f["away_goals"]),int(f["home_goals"]))
        p19[gid][r["model"]]=r["p_loss"]
gid=bygame["SJS @ VAN"]
assert gid=="2026020575" and gid not in p19
for key,r in last["appended"].items():
    market,model=key.split(" ",1)
    if market=="ML":
        assert r["p"][1]==0 and r["outcome"]==0 and int(final19[gid]["away_goals"])>int(final19[gid]["home_goals"])
        p19[gid][model]=r["p"][2]
dec19=defaultdict(list)
for g,f in final19.items():
    p=p19[g]
    assert p.keys()=={"Day-0 Champion","Week 8 Structural"}
    assert all(pc19[g][k]==mo19[g][k]==f[k] for k in ("away","home"))
    p.update(PuckCast=float(pc19[g]["p_home"]),MomentumNHL=float(mo19[g]["momentum_p_home"]),Neutral=.5)
    y=int(f["home_goals"])>int(f["away_goals"])
    for name,prob in p.items():
        dec19[name].append(((prob-y)**2,-math.log(prob if y else 1-prob)))
for name in dec19:
    assert len(dec19[name])==9 and len(dec20[name])==8
    print(name,[[round(statistics.mean(v),6) for v in zip(*panel)] for panel in
                (dec19[name],dec20[name],dec19[name]+dec20[name])])
```

| Model | Dec 19 Brier | Dec 20 Brier | Combined Brier | Combined log loss |
|---|---:|---:|---:|---:|
| MomentumNHL | .220570 | .214952 | .217926 | .626646 |
| PuckCast | .234814 | .203432 | .220046 | .630602 |
| Day-0 ML V1 (2026-10-25) | .232351 | .209435 | .221567 | .632836 |
| Week 8 Legacy SegmentChampion (research) | .241324 | .208639 | .225942 | .642599 |
| Neutral | .250000 | .250000 | .250000 | .693147 |

Day-0 led Week 8 overall but the daily ordering switched. Omitting one entire date, MomentumNHL minus Day-0 Brier ranges from −.011781 to +.005517 and PuckCast minus Day-0 from −.006003 to +.002463. Two adjacent dates provide no reliable between-week interval. The combined comparison is retrospective with fixed archived forecasts; no multiplicity-adjusted winner or production decision. Neither publisher provided a verified binary model identity. Next expand the paired comparison only after more pregame forecasts and official finals are available.

At 13:02:43 UTC PuckCast's current page still named Dec 20 (SHA-256 a43dc764e731b1c516cc240b064d334cfb54aab101f8e8a22809e15bf0ad38b9). December 21 official schedule response SHA-256 71474bf0ad5e24a6809d13fb5958677f7fa91ce81304d421b8285cb2ceadb96a. Five early PuckCast and five MomentumNHL records remain available. Both reproduction blocks executed and all 30 scoped tests passed using python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.
