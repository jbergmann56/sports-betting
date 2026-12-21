# Puck-line comparison across December 19 and 20

At 22:43 UTC on December 21, add nine December 19 games to the [eight-game December 20 comparison](2026-12-21-nhl-dec20-puck-line-sensitivity.md). Compare the same away-side signed line and official result per game. Day-0 PL V1 (2026-10-25) and Week 8 Legacy SegmentChampion (research) are frozen. Lower binary Brier is better.

| Date | Games | Day-0 | Week 8 | Week 8 minus Day-0 |
|---|---:|---:|---:|---:|
| December 19 | 9 | .198329 | .187883 | -.010446 |
| December 20 | 8 | .260688 | .262193 | +.001506 |
| Pooled | 17 | .227674 | .222852 | -.004822 |

Both beat the constant 50% benchmark (.250000) in the pooled sample. Dropping either date leaves differences ranging from -.010446 to +.001506. Thus the pooled Week 8 advantage changes sign across dates. No reliable week-level interval with two adjacent dates, no fitting, search or multiple-comparison winner. The December 19 run began before play but independent completion timing remains uncertified. December 20 was preserved before first included puck drop with inputs through December 19. Ottawa–Chicago lacked a native pair on December 20. This retrospective sensitivity check cannot support promotion, market-relative EV or cash P&L.

## Reproduction

At base c6d5b41 run the previous report's Python block followed by the block below. The pinned blob reader emits all five source digests. December 19 native input SHA-256 prefixes are 0b52ebcd3cae and ae2fc84ea2a3; the finals digest begins ae5ba2309106. The replay checks scores, identity, signed lines, unique game counts and the supplemental game's archived Brier.

```python
dec20 = paired.copy()
base = "docs/research/results/"
observations = json.loads(blob("66d9f2d", base+"2026-12-19-nhl-plan-a-expansion.json"))["added_observations"]
last = json.loads(blob("66d9f2d", base+"2026-12-20-nhl-plan-a-80.json"))["appended"]
raw = blob("608c2e8", "docs/research/reproduction/nhl-2026-12-04/dec19_final_publisher_scores.csv")
finals = {r["away"]+" @ "+r["home"]:r for r in csv.DictReader(io.StringIO(raw.decode())) if r["publisher"]=="momentum"}
dec19 = {}
def add(game, model, line, p, push):
    f = finals[game]
    assert abs(line)==1.5 and push==0 and 0<p<1
    covered = int(f["away_goals"])+line > int(f["home_goals"])
    group = dec19.setdefault((f["game_id"],line),{})
    assert model not in group
    group[model]=(p-covered)**2
for r in observations:
    if r["market"]=="PL":
        f = finals[r["game"]]
        assert (r["away_goals"],r["home_goals"]) == (int(f["away_goals"]),int(f["home_goals"]))
        assert r["date"]=="2026-12-19"
        add(r["game"],r["model"],r["line"],r["p_win"],r["p_push"])
for model in (a,b):
    r=last["PL "+model]
    assert finals["SJS @ VAN"]["game_id"]=="2026020575"
    add("SJS @ VAN",model,r["line"],*r["p"][:2])
    assert abs(2*dec19[("2026020575",r["line"])][model]-r["score"][0])<1e-10
assert len(dec19)==len({g for g,line in dec19})==len(finals)==9
assert all(set(v)=={a,b} for v in dec19.values())
for panel in [list(dec19.values()),list(dec20.values()),[*dec19.values(),*dec20.values()]]:
    print(len(panel),*[st.mean(v[m] for v in panel) for m in (a,b)],st.mean(v[b]-v[a] for v in panel))
```

At 22:43:18 UTC the [official scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?refresh=2243) listed Washington–Toronto OFF and all four later games FUT. Five native Day-0 OU V1/V15 V6 pairs remain preserved, one settled. Private raw capture Gambling/outputs/NHL_DEC21_STATUS_2243/score.json, SHA-256 da2b05b97d08760798d3ccd976c855c0cc444fa02fd216d70ef75c9b564c3e3b. No December 21 observation enters this comparison. Next check actual starts for the two 00:00 UTC games and accumulate more independently timestamped slates. Both replay blocks executed and all 32 scoped tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.
