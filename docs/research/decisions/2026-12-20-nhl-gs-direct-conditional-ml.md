# Direct aggregate moneyline comparison conditional on a decisive slate

December 20, 10:18 UTC. Open PR #80 base 6a830d2c8d54c3fedfd1cd7b8464d1c8005ba1fa. The prior run enrolled December 20 external goal projections. This run extends the [direct spread comparison](2026-12-20-nhl-gs-direct-spread-probabilities.md) to the paired Home Goals / Away Goals moneylines in the same retained bookmaker responses.

For each original pooled and structural SRS home-margin forecast, retain its modeled tie mass and compare home/(home+away) to the normalized two-sided book probabilities. This comparison assumes a tie-refund convention; the two quoted sides alone cannot verify the book's historical settlement rules. No tied-slate probability is inferred from these quotes.

| Date | Book home share | Pooled conditional home | SRS conditional home | SRS tie |
|---|---:|---:|---:|---:|
| 2023-11-28 | .574644 | .612012 | .614379 | .048146 |
| 2023-12-07 | .591195 | .626487 | .655044 | .040790 |
| 2024-01-11 | .614035 | .626487 | .648364 | .041055 |
| 2024-01-16 | .704433 | .601004 | .684985 | .050391 |
| 2024-10-09 | .532468 | .581678 | .521116 | .070091 |
| 2024-12-12 | .636588 | .631535 | .701645 | .036887 |
| 2024-12-27 | .452462 | .601499 | .525576 | .055404 |
| 2025-01-16 | .751913 | .627105 | .750604 | .035275 |

Mean absolute gap was 6.46 percentage points for pooled and 3.85 for structural SRS. Four dates per season. Structural minus pooled gap averaged −0.78 points for season-end 2024 and −4.43 for 2025. Omitting each whole date/week in turn gave differences of −3.84 to −1.21 points. These descriptive ranges condition on the eight observed boards. Both methods used only preceding seasons to fit parameters and the same scheduled games and signed home side for each comparison. The two playoff boards were excluded. No target outcomes, hypothesis tests, independent holdout, price-relative returns or model authorization entered this pass. Keep the challenger designation. Verify historical settlement rules before interpreting the direct market as a calibration target or grading outcomes.

## Reproduction

Run the following from the repository root with the original V13/V14 source CSV directory. The setup at 2464ccb verifies the source SHA-256 hashes and recreates the archived model inputs. Quote ledger rows are from the public same-response scope and side ledgers pinned at the research base. They retain capture times, source URL, response digest and quote identities. The snippet reproduces the eight pairs and uncertainty diagnostics. All 30 scoped research tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously recorded wider-suite exceptions remain open.

```python
import subprocess
s=subprocess.check_output(["git","show","2464ccb:docs/research/decisions/2026-12-20-nhl-gs-direct-spread-probabilities.md"]).decode()
setup=s.split(chr(96)*3+"python\n")[1].split("results=[]")[0]
exec(setup)
results=[]
for board in table(repo/"grand_salami_archived_total_line_comparison.csv"):
    if board["phase"]!="R":continue
    d=board["slate_date"]; eid=board["aggregate_event_id"]
    yr=int(d[:4])+int(int(d[5:7])>=7)
    [capture]=[x for x in scope if x["book_event_id"]==eid]
    assert capture["scope_status"]=="SCHEDULE_AND_COUPON_AGREE" and int(capture["seconds_before_first_league_start"])>0
    assert set(capture["scheduled_game_ids"].split("|"))=={r["game_id"] for r in ident if r["date"]==d}
    pair=[r for r in sides if r["book_event_id"]==eid and r["market"]=="Moneyline" and r["capture_utc"]==capture["capture_utc"]]
    assert len(pair)==2 and len({r["market_id"] for r in pair})==1
    [h]=[r for r in pair if r["side"]=="H" and r["description"]=="Home Goals"]
    [z]=[r for r in pair if r["side"]=="A" and r["description"]=="Away Goals"]
    hp,ap=implied(h["american"]),implied(z["american"])
    book=hp/(hp+ap)
    estimates=[]
    for flag in (False,True):
        away,tie,home=m.probs(m.fit([r for r in rows if r["year"]<yr],flag),ledger[yr,d])
        assert abs(away+tie+home-1)<1e-10
        estimates.extend((home/(home+away),tie))
    results.append((d,book,*estimates))
assert len(results)==8
for r in results:print(r[0],*[round(x,6) for x in r[1:]])
delta=[abs(r[4]-r[1])-abs(r[2]-r[1]) for r in results]
print("gaps",*[mean(abs(r[k]-r[1]) for r in results) for k in (2,4)])
print("season and leave-one-date",mean(delta[:4]),mean(delta[4:]),min(mean(delta[:i]+delta[i+1:]) for i in range(8)),max(mean(delta[:i]+delta[i+1:]) for i in range(8)))
```
