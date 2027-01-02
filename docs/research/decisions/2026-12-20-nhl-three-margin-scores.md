# Three-outcome winning margins from archived ML and PL forecasts

December 20, 01:01 UTC. Open PR #80 base 504b36e03012552ef354a82c8f83717713f65cda. The December 19 prospective publisher slate remained at three official finals, five live and one future. This run extends the [nesting check](2026-12-19-nhl-ml-pl-nesting.md) to score the full margin distribution jointly. For the team at −1.5, the three cells are outright loss, win by one and win by two or more. Their probabilities are one minus win probability, win probability minus cover probability, and cover probability. These events partition the outcomes exactly. Each physical game contributes one three-category score per model.

| Fixed window | Loss / win by one / win by two or more | Week 8 / Day-0 summed Brier | Week 8 / Day-0 natural-log loss |
|---|---|---|---|
| Dec 3–5 | 6 / 5 / 17 | .621199 / .640537 | 1.026479 / 1.053531 |
| Dec 15–16 | 9 / 2 / 4 | .570691 / .567273 | .957090 / .956736 |
| Combined | 15 / 7 / 21 | .603580 / .614980 | 1.002273 / 1.019765 |

Week 8 led on both pooled metrics. Dropping one whole calendar week gives Week 8 minus Day-0 Brier differences from −.019338 to +.003418 and log-loss differences from −.027052 to +.000354. The ranking changes across the two weeks, which cannot support a dependable week-cluster interval. A uniform three-category benchmark has Brier 2/3 and log loss ln(3). It supplies a scale reference only. All 86 vectors summed to one with strictly positive probabilities. The 43 games were previously examined. No fitting, multiplicity-adjusted test, untouched holdout, verified quote-relative result or release decision. Preserve current authority. Next validate jointly timestamped ML and PL forecasts on independent dates.

## Reproduction

Append the snippet below to the [pinned nesting analysis](2026-12-19-nhl-ml-pl-nesting.md) at 0f926ae and run with the private Gambling outputs directory. The driver pins five manifests, the Week 8 Legacy SegmentChampion package SHA-256 88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0 and the NHL outcomes ledger through December 17 (SHA-256 e8b78ac5d1c762f8ed2b0319031d69c322ae7e152f59ca3bb369acd06307e1eb). Day-0 uses the archived NHL-ML-DAY0-V1-2026-10-25 and NHL-PL-DAY0-V1-2026-10-25 forecasts. Exact pregame completion times remain unverified. All 30 scoped tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously recorded wider-suite exceptions remain open.

```python
scored = []
for day,gid,market,outcome,_,wl,_,dl in audit["contract_scores"]:
    if market != "PL": continue
    _,_,home_won,wm,dm = ml[gid]
    laying_home = lines[gid] == -1.5
    won = home_won if laying_home else not home_won
    covered = (outcome==0) if laying_home else (outcome==1)
    assert not covered or won
    y = 2 if covered else int(won)
    metrics = []
    for pm,loss in ((wm,wl),(dm,dl)):
        home_cover = math.exp(-loss) if outcome==0 else 1-math.exp(-loss)
        win = pm if laying_home else 1-pm
        cover = home_cover if laying_home else 1-home_cover
        v = (1-win,win-cover,cover)
        assert min(v)>0 and abs(sum(v)-1)<1e-12
        metrics.extend((sum((p-(i==y))**2 for i,p in enumerate(v)),-math.log(v[y])))
    scored.append((day,y,*metrics))
for g in ([r for r in scored if r[0]<"2026-12-10"],[r for r in scored if r[0]>"2026-12-10"],scored):
    print(len(g),[sum(r[1]==i for r in g) for i in range(3)],
          [round(mean(r[i] for r in g),6) for i in range(2,6)])
```
