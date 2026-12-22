# Combined historical quote replay against original bookmaker bytes

At PR #80 base db251cb813e33e4427867de37d8735c7c6c02e33, replay the selected v4 cohort, both alternate pre-slate boards and all three December 22 quote supplements in one pass. This audit distinguishes a physical game, an edition of its six-sided board, and a full bookmaker response that may contain multiple games. It uses no model output or game outcome.

| Input group | Distinct raw bodies | Gzip bodies | Verified side observations |
|---|---:|---:|---:|
| Original selection plus two earlier pre-slate boards | 33 | 26 | 1,230 |
| April 14 complete-slate supplement | 1 | 0 | 36 |
| January 10 and November 14 supplement | 2 | 2 | 78 |
| Early October-game editions | 2 | 2 | 48 |
| Total | 38 | 30 | 1,392 |

All 232 game editions contained one complete pair for each main full-game market. Across the 218 unique games, 208 have one edition, six have two and four have three. Use one observation per physical game for a single-horizon comparison; preserve the edition identity and original capture time for every paired price comparison. Full-date coverage remains 30/678. This confirms consistency of the available source records only. No new quote, freeze identity, performance estimate or tier was inferred.

## Reproduction

Use the pinned revision and pass the private Gambling/outputs directory as the argument. The reused verifier hashes retained bytes before decompression and checks event, market, outcome and price IDs, statuses, side orientation, time, handicap and American price against the raw body. The combined replay passed and all 34 scoped tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q.

```python
import csv, sys
from collections import defaultdict
from pathlib import Path
folder = Path("docs/research/reproduction/nhl-2026-12-04")
sys.path.insert(0, str(folder))
from wayback_v4_verify_raw import verify
cache = Path(sys.argv[1])
def read(name):
    with (folder / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))
groups = {}
original = read("wayback_v4_selected_sides.csv")
alternates = []
for a in read("wayback_first_start_alternates.csv"):
    subset = [r for r in read(a["source_file"])
              if r["capture_utc"] == a["alternate_capture_utc"]
              and all(r[k] == a[k] for k in ("game_id","book_event_id","original_url","response_sha256"))]
    assert len(subset) == 6
    alternates.extend(subset)
groups["NHL_WAYBACK_COUPON_RECOVERY"] = original + alternates
groups["NHL_FOUR_TARGET_CDX_20261222T051104Z"] = read("april14_2025_complete_bovada_sides.csv")
groups["NHL_HOCKEY_EXACT_20261222T051321Z"] = read("jan10_nov14_2024_bovada_sides.csv")
groups["NHL_MULTISPORT_RETRY_20261222T052214Z"] = read("october_2024_early_multisport_sides.csv")
boards = defaultdict(list)
for location, rows in groups.items():
    print(location, verify(cache / location, rows))
    for r in rows:
        k = tuple(r[field] for field in ("game_id","capture_utc","original_url","response_sha256","book_event_id"))
        boards[k].append((r["market"],r["side"]))
expected = {(m,s) for m,sides in (("Moneyline","AH"),("Puck Line","AH"),("Total","OU")) for s in sides}
assert all(len(v)==6 and set(v)==expected for v in boards.values())
per_game = defaultdict(int)
for k in boards: per_game[k[0]] += 1
from collections import Counter
print("Unique bodies, game editions, games, side observations:",len({k[3] for k in boards}),len(boards),len(per_game),sum(map(len,boards.values())))
print("Editions per game:",sorted(Counter(per_game.values()).items()))

```
