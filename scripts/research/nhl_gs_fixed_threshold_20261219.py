"""P3/P4 December 18 night. Run from the directory of the pinned private files."""
import csv
import datetime
import hashlib
import json
import math
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl
from scipy.stats import poisson

if not __debug__:
    raise RuntimeError("Assertions required")

pins = {
    "NHL_DB_Gamble91.xlsx": "4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159",
    "NHL_DB_Gamble_Excel.xlsx": "45bc1d96c10951493c0f2c221720e2009a1f801dd62720d18882c69313760526",
    "NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv": "ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12",
    "manual_rows.csv": "fbd1c3d57a5d11b03b230a4ca19c952a5d982ebab34c861c5436bab5e7a29ac5",
    "matched_dates.csv": "33b86b7ced7a279e000a1efd4f5f56a3fcfcb8c2ee4dbe9c6735b3d0ded10923",
    "OBSERVED_PRICE_ALL_CONTROLS.csv": "4b6119a04f2b4129b4fda4e3511d5c5b3dc9b083ed5368cf2d52c42a28be8b15"
}
for file, digest in pins.items():
    assert hashlib.sha256(Path(file).read_bytes()).hexdigest() == digest


def read(name):
    with open(name, encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


v = list(read("NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv"))
assert len(v) == len({g["game_id"] for g in v}) == 6551
controls = {r["game_id"] for r in read("OBSERVED_PRICE_ALL_CONTROLS.csv") if r["market"] == "OU"}
cut = "2024-10-23"
assert len(controls) == 1635
assert max(g["date"] for g in v if g["game_id"] in controls) == cut
post = [g for g in v if g["date"] > cut and g["game_type"] == "R"]
assert not controls.intersection(g["game_id"] for g in post)
assert all(g["day0_line_class"] == "inferred_model" and not g["total_line"]
           and not g["total_source"] for g in post)
report = dict(inputs=pins, later_regular=len(post), inferred=len(post), eligible=0,
              range=[min(g["date"] for g in post), max(g["date"] for g in post)])
schedule = defaultdict(list)
for g in v:
    schedule[g["date"]].append(g)
books = {}
for source, name in zip(("original", "extension"), list(pins)[:2]):
    book = openpyxl.load_workbook(name, read_only=True, data_only=True)
    rows = book.worksheets[0].values
    header = next(rows)
    t, k = header.index("Away"), header.index("Over Under")
    books[source] = [(str(r[2])[:10], r[t:t+2], r[k]) for r in rows]
    book.close()
manual = list(read("manual_rows.csv"))
assert len(manual) == 159
dates = sorted(read("matched_dates.csv"), key=lambda r: r["date"])
assert len(dates) == len({r["date"] for r in dates}) == 78
history, test = [], []
for row in dates:
    d = row["date"]
    games = schedule[d]
    assert row["date_rows"] == "1" and row["price_eligibility"] == "BLOCKED"
    assert sum(r["date"] == d for r in manual) == 1
    assert len(games) == int(row["games"])
    assert Counter(row["game_ids"].split("|")) == Counter(g["game_id"] for g in games)
    assert all(g["game_type"] == "R" and g["result_source"] == "NHL API via SportsDataverse"
               for g in games)
    i = int(row["row"]) - 2
    source = books[row["source"]]
    line = float(row["stored_total"])
    assert source[i] == (d, ("Away Goals", "Home Goals"), line)
    block = source[i+1:i+1+len(games)]
    assert all(x[0] == d and 2 <= x[2] <= 12 for x in block)
    assert Counter(x[1] for x in block) == Counter((g["away_team"], g["home_team"]) for g in games)
    raw = sum(x[2] for x in block)
    assert raw == float(row["game_line_sum"])
    if len(history) >= 10:
        shift = math.floor(2 * statistics.mean(history) + .5) / 2
        test.append((d, games, raw, raw + shift, line, int(row["actual_goals"])))
    history.append(line - raw)
assert len(test) == 68 and sum(len(r[1]) for r in test) == 509


def vector(mu, line):
    assert line * 2 == int(2 * line)
    p = [float(poisson.sf(math.floor(line), mu)),
         float(poisson.cdf(math.ceil(line)-1, mu)),
         float(poisson.pmf(line, mu)) if line.is_integer() else 0.]
    assert abs(sum(p)-1) < 1e-12 and min(p) >= 0
    assert abs(p[1] - sum(math.exp(-mu)*mu**i/math.factorial(i)
                          for i in range(math.ceil(line)))) < 1e-12
    return p


scores = []
weeks = defaultdict(list)
seasons = defaultdict(list)
for d, games, raw, adjusted, line, y in test:
    assert sum(int(g["away_goals"]) + int(g["home_goals"]) for g in games) == y
    obs = [int(y > line), int(y < line), int(y == line)]
    pair = []
    for mu in (raw, adjusted):
        p = vector(mu, line)
        pair.extend([sum((a-b)**2 for a,b in zip(p, obs)), -math.log(p[obs.index(1)]), *p])
    scores.append(pair + obs)
    delta = [pair[i+5]-pair[i] for i in range(2)]
    weeks[datetime.date.fromisoformat(d).isocalendar()[:2]].append(delta)
    seasons[games[0]["season_end"]].append(delta)
assert len(weeks) == 31
rng = random.Random(20261218)
blocks = list(weeks.values())
draws = []
for _ in range(20000):
    sample = [x for week in rng.choices(blocks, k=len(blocks)) for x in week]
    draws.append([sum(col)/len(sample) for col in zip(*sample)])
means = list(map(statistics.mean, zip(*scores)))
report.update(dates=len(test), games=509, weeks=len(weeks), coverage=[test[0][0], test[-1][0]],
              integer_lines=sum(x[4].is_integer() for x in test),
              order=["Brier", "log_loss", "Over", "Under", "Push"],
              raw=means[:5], adjusted=means[5:10], counts=list(map(sum, list(zip(*scores))[10:])),
              delta=[means[i+5]-means[i] for i in range(2)],
              intervals=[[sorted(col)[i] for i in (499,19499)] for col in zip(*draws)],
              season_n_delta={s:[len(a), *map(statistics.mean, zip(*a))] for s,a in seasons.items()})
# Separate source inventory only. Never backfill the V13 holdout.
report["inventory"] = {}
for label, book_rows in books.items():
    lines = defaultdict(list)
    for d, teams, value in book_rows:
        if d > cut and type(value) in (int, float) and 2 <= value <= 12:
            lines[d, *teams].append(value)
    unique = []
    repeats = 0
    agreeing = []
    for g in post:
        values = lines[g["date"], g["away_team"], g["home_team"]]
        if len(values) == 1:
            unique.append(values[0])
        elif len(values) > 1:
            repeats += 1
            if len(set(values)) == 1:
                agreeing.append(values[0])
    report["inventory"][label] = dict(single=len(unique), multiple=repeats,
                                      repeated_agree=dict(Counter(agreeing)),
                                      repeated_conflict=repeats-len(agreeing),
                                      missing=len(post)-len(unique)-repeats,
                                      single_cached_lines=dict(Counter(unique)))
print(json.dumps(report, sort_keys=True, indent=2))
