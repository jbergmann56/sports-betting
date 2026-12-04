import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from openpyxl import load_workbook

root = Path(__file__).resolve().parent
master = root / "NHL_DB_CLEAN_REBUILT_2025.xlsx"
book = load_workbook(master, read_only=True, data_only=True)
digest = hashlib.sha256(master.read_bytes()).hexdigest()
with (root / "official_results.csv").open(newline="", encoding="utf-8") as file:
    results = list(csv.DictReader(file))
games = {}
values = book["NHL_Games"].values
header = next(values)
for row_number, values_row in enumerate(values, 2):
    row = dict(zip(header, values_row))
    game_id = str(row["game id"])
    assert game_id not in games and game_id.isdigit()
    games[game_id] = (row_number, row)

counts = Counter()
audit = []
fields = ("ml away", "ml home", "total line", "ml source",
          "ml snapshot", "total source", "total snapshot")
assert set(games) == {r["nhl_game_id"] for r in results}
for result in results:
    row_number, row = games[result["nhl_game_id"]]
    season = int(result["season"][4:])
    flags = []
    for key, official in (
        ("date", result["date"]),
        ("away abbr", result["away"]),
        ("home abbr", result["home"]),
        ("away goals", int(result["away_goals"])),
        ("home goals", int(result["home_goals"])),
    ):
        original = row[key]
        if key == "date" and original is not None:
            original = original.date().isoformat()
        if original != official:
            kind = "missing" if original is None else "conflict"
            flags.append(f"{kind} {key}")
            counts[season, f"{kind} {key}"] += 1
            if result["date"] < "2023-01-01":
                counts["pre2023", f"{kind} {key}"] += 1
    counts[season, "games"] += 1
    counts[season, "paired_ml_cells"] += row["ml away"] is not None and row["ml home"] is not None
    counts[season, "total_line_cells"] += row["total line"] is not None
    audit.append(dict(
        **result, workbook_sha256=digest, workbook_sheet="NHL_Games",
        workbook_row=row_number, result_audit="; ".join(flags) or "MATCH",
        **{key.replace(" ", "_"): row[key] for key in fields},
        ml_status="BLOCKED", pl_status="BLOCKED", ou_status="BLOCKED",
        market_reason="NO_VERIFIED_PAIRED_PREGAME_BOOKMAKER_QUOTE",
    ))
assert len(audit) == 6551
assert sum(r["date"] < "2023-01-01" for r in audit) == 2937
for name, rows in (
    ("historical_gap_audit.csv", audit),
    ("target_market_slate.csv", [r for r in audit if int(r["season"][4:]) >= 2023]),
):
    with (root / name).open("x", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
print(json.dumps({str(scope): {k: v for (s, k), v in counts.items() if s == scope}
                  for scope in dict.fromkeys(s for s, _ in counts)}, indent=2))
