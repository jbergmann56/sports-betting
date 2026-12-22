# Same-capture Grand Salami inputs for the reconstructed V13 margin model

December 22, 06:18 UTC. PR #80 base 7517924557fc08de6bda63d1f2b0d19cb99af447. All ten archived Bovada Grand Salami boards supplied paired, open main-market constituent moneylines for every scheduled game before the first league start. The audit reopens the raw coupon by SHA-256 and checks the event identity and both side identifiers. The [scope ledger](../reproduction/nhl-2026-12-04/grand_salami_archived_slate_scope.csv) supplies original URLs, capture instants, response digests and aggregate event IDs. Handicaps and aggregate market-side identifiers are in the [paired market ledger](../reproduction/nhl-2026-12-04/grand_salami_archived_market_sides.csv).

Of 88 constituent games, four belong to playoff boards and 44 belong to regular seasons used to estimate the [reconstructed V13 histograms](2026-12-22-nhl-nov14-margin-replay.md). Four later regular-season boards supply 40 inputs, all from 2024–25. The table counts constituent games by increasing away no-vig ML probability using the frozen .35, .45, .55 and .65 boundaries.

| Later board | Games | Counts across five bins |
|---|---:|---|
| 2024-10-09 | 5 | 0, 2, 1, 2, 0 |
| 2024-12-12 | 14 | 2, 4, 4, 4, 0 |
| 2024-12-27 | 8 | 1, 1, 2, 3, 1 |
| 2025-01-16 | 13 | 5, 3, 5, 0, 0 |

Only one of the 40 later inputs occupies the highest away-probability bin. These four dates were previously examined in the [archived spread study](2026-12-20-nhl-gs-direct-spread-probabilities.md). They permit a retrospective forecast comparison with the recorded spread market. They cannot supply an untouched promotion holdout. No outcomes were opened or statistical tests run here. Next replay the reconstructed distribution at those four actual thresholds and quantify its probability gap from the same-capture book.

For the prospective totals study, all five December 21 pairs preceded puck drop, including the four originally requested. The December 22 slate has 11 scheduled games. A dated NHL filename search of accessible Google Drive and a local native-file search found no December 22 pair this run. Keep all 11 pending.

## Reproduction

Use the repository root and the hash-pinned private raw response directory shown below. Verification passed 34 scoped NHL research tests and six Grand Salami tests using unittest discovery in scripts/research (test_nhl*.py) and tests (*salami*.py).

```python
from pathlib import Path
from collections import Counter
from decimal import Decimal
import sys
sys.path.insert(0, "scripts/research")
from recover_nhl_grand_salami_constituents import verified_groups, read_rows
cache = Path.home()/"Documents/ChatGPT/Gambling/outputs/NHL_WAYBACK_COUPON_RECOVERY"
members = read_rows("grand_salami_constituent_total_pairs.csv")
for board in read_rows("grand_salami_archived_slate_scope.csv"):
    events = {str(e["id"]):e for g in verified_groups(cache,board) for e in g["events"]}
    games = [r for r in members if r["response_sha256"] == board["response_sha256"]]
    assert {r["game_id"] for r in games} == set(board["scheduled_game_ids"].split("|"))
    assert len(games) == int(board["scheduled_games"])
    assert int(board["seconds_before_first_league_start"]) > 0
    bins = Counter()
    for row in games:
        event = events[row["game_event_id"]]
        assert event["description"] == row["matchup"] and not event["live"]
        market, = [m for group in event["displayGroups"] if group["description"]=="Game Lines"
                   for m in group["markets"] if m["description"]=="Moneyline" and m["status"]=="O"
                   and m["period"]["main"] and not m["period"]["live"] and m["period"]["description"] in ("Game","Match")]
        implied = {}
        for side in market["outcomes"]:
            price = side["price"]
            assert side["status"]=="O" and side["id"] and price["id"]
            n = Decimal(100 if price["american"]=="EVEN" else price["american"])
            implied[side["type"]] = 100/(100+n) if n>0 else -n/(100-n)
        assert len(market["outcomes"])==2 and set(implied)=={"A","H"}
        p = implied["A"]/sum(implied.values())
        bins[sum(p>=Decimal(t) for t in (".35",".45",".55",".65"))] += 1
    print(board["slate_date"],games[0]["season_phase"],len(games),[bins[i] for i in range(5)])
```
