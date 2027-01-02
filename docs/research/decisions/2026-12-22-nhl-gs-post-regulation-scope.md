# Which archived spread boards depend on the post-regulation scoring rule?

December 22 overnight run, base 06e9126a71021347a9ae4497c0ed5a23c0749551 on PR #80. The [four reconstructed V13 spreads](2026-12-22-nhl-v13-archived-spread-replay.md) are half-goal lines against integer margins. An exact spread push is impossible on a valid graded board. The aggregate moneyline tie-refund ambiguity therefore does not affect these spread thresholds. The definition of the goals counted can still affect the margin.

For each of the eight complete regular-season boards, match the exact official member set and replay each retained NHL body against the [per-game source digest](../reproduction/nhl-2026-12-04/gs_regular_member_completion_v2.csv). The final period descriptor and last-period classification agree on all 84. No winner, score or cover was extracted.

| Post-training date | Ended in regulation | Ended in overtime | Ended in shootout | Maximum margin change if all post-regulation goals excluded |
|---|---:|---:|---:|---:|
| 2024-10-09 | 4 | 1 | 0 | 1 |
| 2024-12-12 | 12 | 2 | 0 | 2 |
| 2024-12-27 | 7 | 1 | 0 | 1 |
| 2025-01-16 | 9 | 2 | 2 | 4 |

Each of the eight games tied after regulation can contribute one official goal to the eventual winner. Opposing contributions can cancel in the slate margin. The last column is an absolute upper bound per board, independent of which side won. If overtime is retained and only the shootout winner credit is disputed, the corresponding bounds are 0, 0, 0 and 2. Thus three boards are invariant under that narrower ambiguity. None can be labeled regulation-invariant from these bounds alone.

The [archived rules](2026-12-20-nhl-gs-historical-settlement-sources.md) support overtime and one shootout goal for general full-game hockey. A new search of the bookmaker domain found the printed official-time condition and a glossary definition for aggregate totals. Neither located page specifies a historical Home Goals versus Away Goals override. No new settlement evidence or prices were admitted. [Bookmaker event note](https://www.bovada.lv/sports/hockey/nhl/away-goals-home-goals-202612171900) and [glossary](https://www.bovada.lv/help/sports-faq/full-sports-glossary).

The period counts narrow the evidence needed before grading. Seek historical aggregate-specific terms or a bookmaker settlement example that distinguishes the conventions, particularly for the January 16 board. The price-only comparison remains valid. No outcome test, multiplicity decision or tier update applies. The dated original v0.1 registry remains outstanding. December 22 native forecast monitoring returned no dated NHL files in this run's accessible Drive search.

## Reproduction

Run from the repository root. Private raw files use the original retrieval timestamps and digests in the member ledger. Verification passed 34 scoped NHL research and six Grand Salami tests using unittest discovery in scripts/research (test_nhl*.py) and tests (*salami*.py).

```python
import csv, hashlib, json
from collections import Counter
from pathlib import Path

data = Path("docs/research/reproduction/nhl-2026-12-04")
cache = Path.home() / "Documents/ChatGPT/Gambling/outputs/NHL_GS_MEMBER_COMPLETION_20261220_1219"
with (data / "gs_regular_member_completion_v2.csv").open(newline="") as source:
    members = list(csv.DictReader(source))
with (data / "grand_salami_archived_slate_scope.csv").open(newline="") as source:
    boards = list(csv.DictReader(source))
for board in boards:
    rows = [r for r in members if r["book_event_id"] == board["book_event_id"]]
    if not rows:
        continue
    assert len(rows) == int(board["scheduled_games"])
    assert {r["game_id"] for r in rows} == set(board["scheduled_game_ids"].split("|"))
    types = Counter()
    for r in rows:
        body = (cache / (r["game_id"] + ".json")).read_bytes()
        assert hashlib.sha256(body).hexdigest() == r["response_sha256"]
        game = json.loads(body)
        assert str(game["id"]) == r["game_id"] and game["gameDate"] == board["slate_date"]
        assert game["gameState"] in ("FINAL","OFF") and game["gameType"] == 2
        period = game["periodDescriptor"]["periodType"]
        assert period in ("REG","OT","SO")
        assert period == game["gameOutcome"]["lastPeriodType"]
        types[period] += 1
    print(board["slate_date"], *(types[k] for k in ("REG","OT","SO")))
```
