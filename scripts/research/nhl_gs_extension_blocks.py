"""P2 structural sensitivity. Run from the directory with the two pinned inputs."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path

import openpyxl

if not __debug__:
    raise RuntimeError("Checks require assertions")
book = "NHL_DB_Gamble_Excel.xlsx"
games = "NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv"
pins = {book: "45bc1d96c10951493c0f2c221720e2009a1f801dd62720d18882c69313760526",
        games: "ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12"}
for file, digest in pins.items():
    assert sha256(Path(file).read_bytes()).hexdigest() == digest
schedule = defaultdict(dict)
with open(games, encoding="utf-8-sig", newline="") as f:
    for g in csv.DictReader(f):
        d = g["date"]
        if d > "2024-10-23" and g["game_type"] == "R":
            key = g["away_team"], g["home_team"]
            assert key not in schedule[d]
            assert g["day0_line_class"] == "inferred_model" and not g["total_source"] and not g["total_line"]
            schedule[d][key] = g["game_id"]
assert sum(map(len, schedule.values())) == 1205


def cells(cached):
    wb = openpyxl.load_workbook(book, read_only=True, data_only=cached)
    sheet = wb.worksheets[0]
    assert sheet.title == "NHL_DB_Gamble_Excel"
    rows = {i: (r[2], r[11], r[12], r[20]) for i, r in enumerate(sheet.values, 1)}
    wb.close()
    assert rows[1][1:] == ("Away", "Home", "Over Under")
    return rows


literal, cache = cells(False), cells(True)
occurrences = defaultdict(list)
headers, rows = {}, {}
blocks = []
seen = set()
for i, (date, away, home, line) in cache.items():
    d, key = str(date)[:10], (away, home)
    if d not in schedule:
        continue
    assert literal[i] == cache[i] and not any(str(x).startswith("=") for x in literal[i])
    if key == ("Away Goals", "Home Goals"):
        headers[i] = (d, line)
        continue
    if type(line) not in (int, float) or not 2 <= line <= 12:
        continue
    if i-1 not in rows or rows[i-1][0] != d or key in seen:
        blocks.append([])
        seen.clear()
    seen.add(key)
    blocks[-1].append(i)
    rows[i] = d, key, line
    if key in schedule[d]:
        occurrences[d, key].append(i)


def full(indices):
    d = rows[indices[0]][0]
    return (len(indices) == len(schedule[d]) and
            all(i in rows and rows[i][0] == d for i in indices) and
            {rows[i][1] for i in indices} == set(schedule[d]))


complete = [b for b in blocks if full(b)]
windows = [list(range(i, i+len(schedule[d]))) for i, (d, _, _) in rows.items()]
windows = [b for b in windows if full(b)]
assert all(b in windows for b in complete)
conflicts = []
multiplicity = Counter()
for d, teams in schedule.items():
    for key, gid in teams.items():
        hits = occurrences[d, key]
        multiplicity[len(hits)] += 1
        if len({rows[i][2] for i in hits}) > 1:
            conflicts.append(dict(date=d, game_id=gid, cells=[[i, rows[i][2]] for i in hits],
                                  full_block_rows=[i for i in hits if any(i in b for b in complete)],
                                  full_window_rows=[i for i in hits if any(i in b for b in windows)]))
assert multiplicity[0] == 794 and multiplicity[1] == 4 and len(conflicts) == 5


def summarize(parts):
    groups = defaultdict(list)
    for b in parts:
        groups[rows[b[0]][0]].append(b)
    counts = Counter()
    spans = {}
    for d, bs in sorted(groups.items()):
        vectors = {tuple(sorted(rows[i][1:] for i in b)) for b in bs}
        sums = sorted({sum(rows[i][2] for i in b) for b in bs})
        label = ("single" if len(bs) == 1 else "agree" if len(vectors) == 1
                 else "same_sum_only" if len(sums) == 1 else "different_sum")
        counts[label] += 1
        spans[d] = dict(ranges=[[b[0], b[-1]] for b in bs], sums=sums, status=label)
    return dict(count=len(parts), dates=len(groups), games=sum(len(schedule[d]) for d in groups),
                categories=dict(counts), spans=spans)


a, w = summarize(complete), summarize(windows)
adjacent = [i for i, (d, _) in headers.items()
            if any(b[0] == i+1 and rows[i+1][0] == d for b in complete)]
report = dict(inputs=pins, schedule=[min(schedule), max(schedule)], schedule_dates=len(schedule),
              matched_dates=len({d for (d, k), hits in occurrences.items() if hits}),
              matched_range=[min(d for (d,k), v in occurrences.items() if v),
                             max(d for (d,k), v in occurrences.items() if v)],
              matched_rows=sum(k*v for k,v in multiplicity.items()), multiplicity=dict(multiplicity),
              numeric_rows=len(rows), headers=len(headers), adjacent_header_rows=adjacent,
              blocks=len(blocks), complete=a, all_windows=w, conflicts=conflicts,
              raw_cache_mismatches=0, new_eligible=0, outcome_analysis=False)

# Separate post-selection sensitivity. Never replace the primary record.
import datetime
import math
import random
from statistics import mean
from scipy.stats import poisson

matched = "matched_dates.csv"
pins[matched] = "33b86b7ced7a279e000a1efd4f5f56a3fcfcb8c2ee4dbe9c6735b3d0ded10923"
assert sha256(Path(matched).read_bytes()).hexdigest() == pins[matched]
with open(matched, encoding="utf-8-sig", newline="") as f:
    dates = sorted(csv.DictReader(f), key=lambda r: r["date"])
assert len(dates) == len({r["date"] for r in dates}) == 78
affected = {r["date"] for r in dates} & {c["date"] for c in conflicts}
assert affected == {"2024-11-20"}
assert [d for d, x in w["spans"].items() if len(x["sums"]) > 1] == [
    "2024-11-15", "2024-11-20", "2024-11-24"]
assert w["spans"]["2024-11-20"]["sums"] == [29.5, 30]
assert all(r["price_eligibility"] == "BLOCKED" for r in dates)
assert [r["game_line_sum"] for r in dates if r["date"] in affected] == ["30.0"]
assert len(adjacent) == 8 and sum(multiplicity.values()) == 1205


def sensitivity(mode):
    hist, groups, shifts = [], defaultdict(list), {}
    for row in dates:
        d = row["date"]
        if d in affected and mode == "exclude":
            continue
        raw = 29.5 if d in affected and mode == "alternate" else float(row["game_line_sum"])
        line = float(row["stored_total"])
        if len(hist) >= 10:
            shift = math.floor(2*mean(hist) + .5)/2
            shifts[d] = shift
            y = int(row["actual_goals"])
            target = 0 if y > line else 1 if y < line else 2
            losses = []
            for mu in [raw, raw+shift]:
                probs = [poisson.sf(math.floor(line), mu), poisson.cdf(math.ceil(line)-1, mu),
                         poisson.pmf(line, mu) if line.is_integer() else 0.]
                assert abs(sum(probs)-1) < 1e-12
                losses.extend([float(1+sum(p*p for p in probs)-2*probs[target]), -math.log(probs[target])])
            groups[datetime.date.fromisoformat(d).isocalendar()[:2]].append(losses)
        hist.append(line-raw)
    rng = random.Random(20261218)
    clusters = list(groups.values())
    def contrast(blocks):
        items = [r for block in blocks for r in block]
        return [sum(x[j+2]-x[j] for x in items)/len(items) for j in (0, 1)]
    boot = [contrast(rng.choices(clusters, k=len(clusters))) for _ in range(20000)]
    return dict(n=len(shifts), weeks=len(groups), delta=contrast(clusters),
                means=list(map(mean, zip(*(r for block in clusters for r in block)))),
                interval=[[sorted(c)[i] for i in (499, 19499)] for c in zip(*boot)]), shifts


primary, initial = sensitivity("baseline")
assert all(abs(x-y)<5e-7 for x, y in zip(primary["delta"], [.002519, .002476]))
report["sensitivity_order"] = ["raw Brier", "raw log loss", "adjusted Brier", "adjusted log loss"]
report["sensitivity"] = {"baseline": primary}
for mode in ("alternate", "exclude"):
    scores, shifts = sensitivity(mode)
    scores["changed_shifts"] = [d for d in shifts if shifts[d] != initial[d]]
    report["sensitivity"][mode] = scores
report["outcome_analysis"] = "retrospective sensitivity only after block classification"
print(json.dumps(report, sort_keys=True, indent=2))
