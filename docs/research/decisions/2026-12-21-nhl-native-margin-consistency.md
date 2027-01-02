# Moneyline and puck-line probability consistency on December 21

At 23:52 UTC, before both 00:00 UTC scheduled starts, compare the archived away win and away cover probabilities within Day-0 ML/PL V1 and Week 8 Structural (Legacy SegmentChampion research). Both markets use full-game outcomes. With away -1.5, winning by two or more is a subset of winning; the difference is the probability of winning by exactly one. With away +1.5, winning is a subset of covering; the difference is the probability of losing by exactly one. Inspect these identities once per physical game and model. This checks internal consistency on the quoted side only. The available line identifies one of the two one-goal margins per game.

| Away team | One-goal event | Day-0 implied probability | Week 8 implied probability |
|---|---|---:|---:|
| WSH | win by one | 23.60% | 28.40% |
| STL | lose by one | 23.68% | 25.28% |
| CBJ | lose by one | 21.20% | 22.24% |
| UTA | win by one | 21.28% | 24.60% |
| CAR | win by one | 24.50% | 24.61% |

All ten nested pairs satisfy the ordering and yield three nonnegative probabilities summing to one. Week 8 gives the specified margin more mass in all five games. Neither counterpart is an outcome benchmark. This deterministic diagnostic uses no results, training split, statistical tests or interval. Five games on one date cannot establish calibration, cross-game dependence or joint Kelly eligibility. No production decision follows.

Forecast source timestamp 16:04:29 UTC with December 21 exclusive feature cutoff. Git ledger SHA-256 b0a31662dae69995021bd18612700a0d4b2ffec0364bc14fe27f530e3c16c662. [Official scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?refresh=2343) captured at 23:52:22 UTC. Private snapshot Gambling/outputs/NHL_DEC21_STATUS_2343/score.json SHA-256 09e25e70f08a2445aec89e3e3410cfcc032640213f024115884cd4bbb0b52352. STL–FLA and CBJ–PHI had moved to PRE, UTA–VAN and CAR–VGK were FUT, and WSH–TOR remained OFF. All four later native Day-0 OU V1/V15 V6 pairs were preserved before puck drop. One of five starts and settlements reconciled. Next verify the actual start minutes for games 0586 and 0587.

Base c81997f. Run from the repository root. All ten pair checks and 32 scoped NHL tests passed (python -m unittest discover -s scripts/research -p "test_nhl*.py" -q).

```python
import json, hashlib
from pathlib import Path
p = Path("docs/research/results/2026-12-21-nhl-native-first-pairs.json")
print(hashlib.sha256(p.read_bytes()).hexdigest())
groups = {}
for row in json.loads(p.read_bytes())["rows"]:
    if row["market"] in ("ML", "PL"):
        key = (row["id"], row["model"])
        group = groups.setdefault(key, {})
        assert row["market"] not in group
        group[row["market"]] = row
assert len(groups) == 10
for (game, model), group in sorted(groups.items()):
    ml, pl = group["ML"], group["PL"]
    assert ml["match"] == pl["match"] and ml["scheduled_utc"] == pl["scheduled_utc"]
    away = ml["match"].split(" @ ")[0]
    assert ml["selection"] == away and pl["selection"] == f"{away} {pl['line']:+.1f}"
    assert abs(pl["line"]) == 1.5 and ml["win_push_loss"][1] == pl["win_push_loss"][1] == 0
    win = ml["win_push_loss"][0]
    cover = pl["win_push_loss"][0]
    masses = (cover, win-cover, 1-win) if pl["line"] < 0 else (win, cover-win, 1-cover)
    assert min(masses) >= 0 and abs(sum(masses)-1) < 1e-10
    print(game, model, pl["line"], round(100*masses[1], 3))
```
