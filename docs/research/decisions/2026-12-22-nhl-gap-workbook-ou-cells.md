# Original source labels for missing Over prices

December 22 overnight run, PR #80 base 2d851e6ac2166dffe4f36d8d6c1daf9150f0b05f. Of the [1,005 original missing Over prices](2026-12-22-nhl-gap-pl-publisher.md), 990 cite SportsbookReview archive via flancast90 with an unspecified book (942 in season-end 2021 and 48 in 2022). Nine have an empty source label and six explicitly cite Workbook. A newly recovered Bovada observation could establish separately observed market coverage. The archive label alone cannot establish that Bovada supplied the original price.

For the six Workbook records, follow the game total_source_row into the normalized and raw arrays of the original audit bundle. Match each game's official ID, date, ordered teams, source identity and exact total. Each has exactly one normalized source row in the payload. All six raw c21_OU Odds cells are null; both normalized prices and both exported prices are also null. Five lines were 5.0 and one was 5.5. These are source-level absences in this archived edition. Re-parsing the cells cannot recover the twelve missing side prices.

| Game ID | Source row | Total |
|---|---:|---:|
| 2020030325 | 487 | 5.0 |
| 2020030326 | 488 | 5.0 |
| 2020030411 | 490 | 5.0 |
| 2020030412 | 491 | 5.5 |
| 2020030413 | 492 | 5.0 |
| 2020030414 | 493 | 5.0 |

Zero original fills. The next source for these six games would be an independently preserved earlier workbook edition with the odds cells populated. For the larger 990-game group, prioritize original side labels, bookmaker identity and capture evidence. The dated v0.1 segment registry remains outstanding. No outcome, forecast probability, training split or selection test enters this source audit. The current accessible Drive dated-filename check returned no December 22 NHL export; the eleven native pairs remain pending.

## Reproduction

Run from the repository root with the original private downloads. Verification passed 34 scoped NHL research tests and four pre-2023 coverage tests with unittest discovery in scripts/research (test_nhl*.py) and tests (*pre2023*.py).

```python
import csv, hashlib, json, zipfile
from collections import Counter
from pathlib import Path

downloads = Path.home() / "Downloads"
gap = downloads / "NHL_PRE2023_MARKET_GAP_AUDIT.csv"
assert hashlib.sha256(gap.read_bytes()).hexdigest() == "e6599ac39b42d1ee48f526929fcc63e9f25acbb34a5dd97fc227feed4a40cb03"
with gap.open(encoding="utf-8-sig", newline="") as source:
    missing = [r for r in csv.DictReader(source) if "over_price" in r["missing_fields"].split(";")]
print(Counter(r["total_source"] for r in missing))
with zipfile.ZipFile(downloads / "NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as archive:
    body = archive.read("data/workbook_payload.json")
assert hashlib.sha256(body).hexdigest() == "d636be8a99598493515b1a760ceef6d1628061828ed575dd4bcafc3f3a8e721b"
payload = json.loads(body)
games = {int(g["game_id"]): g for g in payload["games"]}
raw = {int(r["source_row"]): r for r in payload["raw"]}
assert len(raw) == len(payload["raw"])
for r in missing:
    if r["total_source"] != "Workbook":
        continue
    gid = int(r["game_id"])
    g = games[gid]
    rows = [s for s in payload["source"] if s["game_id"] and int(s["game_id"]) == gid]
    s, = rows
    ordinal = int(g["total_source_row"])
    assert int(s["source_row"]) == ordinal
    assert (s["date"],s["away"],s["home"],s["identity_status"]) == (r["date"],r["away_abbr"],r["home_abbr"],"exact")
    cell = raw[ordinal]
    assert cell["c20_Over Under"] == s["source_total"] == g["total_line"] == float(r["total_line"])
    assert cell["c21_OU Odds"] is None
    assert all(x is None for x in (s["source_over_price"],s["source_under_price"],g["over_price"],g["under_price"]))
    print(gid, ordinal, g["total_line"])
```
