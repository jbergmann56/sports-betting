"""Review the recovered spread audit without editing or inferring any original quote."""
import csv
import hashlib
import io
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal as D

MASTER = "fc48c764f8bd6e1f2643b0cd3189c1de3ece5cce4653d9f4c3b58e08ffa6a4ee"
ARCHIVE = "6db100c8a33a88803edae171a3883ca082625770e418f1f10ef52d9cddd1cf88"
ORIENTATION = "9c5cf28a781857aecb83b4d3992c3ec61f4d6f985ec88486ad212c623294ec44"
CLEAN = "c420d8a18df5849a11beae0d43cb84f0410dac15a648f503e64dc0ef7ccbb935"
TEAMS = dict(zip(
    ("Arizona|Atlanta|Baltimore|Buffalo|Carolina|Chicago|Cincinnati|Cleveland|"
     "Dallas|Denver|Detroit|Green Bay|Houston|Indianapolis|Jacksonville|Kansas City|"
     "LA Chargers|LA Rams|Las Vegas|Miami|Minnesota|NY Giants|NY Jets|New England|"
     "New Orleans|Philadelphia|Pittsburgh|San Francisco|Seattle|Tampa Bay|Tennessee|Washington").split("|"),
    ("ARI ATL BAL BUF CAR CHI CIN CLE DAL DEN DET GB HOU IND JAX KC LAC LA LV MIA MIN "
     "NYG NYJ NE NO PHI PIT SF SEA TB TEN WAS").split(), strict=True))
BANDS = (0, 1, 2, 3, 4, 5, 7, 10)


def require(ok):
    if not ok:
        raise ValueError("Source or population mismatch")


def source(path, sha):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == sha)
    return data


def rows(data):
    return csv.DictReader(io.StringIO(data.decode("utf-8-sig")))


def grade(x):
    return "W" if x > 0 else "L" if x < 0 else "P"


def review(master, archive, orientation, clean):
    with zipfile.ZipFile(io.BytesIO(source(archive, ARCHIVE))) as z:
        games = [g for g in rows(z.read("data/games.csv"))
                 if g["season"] == "2024" and g["game_type"] == "REG"]
    scores = {(int(g["week"]), g["away_team"], g["home_team"]):
              (D(g["away_score"]), D(g["home_score"])) for g in games}
    require(len(scores) == len(games) == 272)
    groups = defaultdict(list)
    for g in rows(source(master, MASTER)):
        if g["year"] == "2024":
            require(g["Season Phase"] == "REG")
            key = (int(g["week"]), TEAMS[g["Away"]], TEAMS[g["Home"]])
            groups[key].append(g)
    require(sum(map(len, groups.values())) == 470 and len(groups) == 235)
    a = [g for g in rows(source(orientation, ORIENTATION)) if g["Period"] == "2024"]
    c = [g for g in rows(source(clean, CLEAN)) if g["Sample"] == "2024"]
    require(len(a) == 8 and a[5]["Band"] == "5-7" and len(c) == 1)
    def record(g):
        return [int(g[x]) for x in ("W", "L", "P")]
    result = dict(reported_wlp=[record(a[5]), record(c[0])],
                  reported_counts=[int(g["Bets"]) for g in a])
    counts = Counter()
    for key, observations in groups.items():
        require(all(len({g[f] for g in observations}) == 1 for f in
                    ("Away SRS", "Home SRS", "Away Score", "Home Score", "Game Key")))
        g = observations[0]
        require(bool(g["Away Score"]) == bool(g["Home Score"]))
        counts["alternate_lines"] += len({D(x["Away Line"]) for x in observations}) > 1
        if key not in scores:
            counts["unmatched"] += 1
            counts["unmatched_blank"] += not g["Home Score"]
        elif not g["Home Score"]:
            counts["missing_scores"] += 1
        elif (D(g["Away Score"]), D(g["Home Score"])) == scores[key]:
            counts["agree"] += 1
        else:
            counts["disagree"] += 1
            a_score, h_score = scores[key]
            counts["same_margin"] += D(g["Home Score"]) - D(g["Away Score"]) == h_score - a_score
    result["keys"] = dict(counts)
    def evaluate(pos):
        bands = Counter()
        selected = {}
        for key, observations in groups.items():
            g = observations[pos]
            line = D(g["Away Line"])
            gap = D(g["Home SRS"]) - D(g["Away SRS"]) + D("1.5") - line
            band = max(b for b in BANDS if b <= abs(gap))
            bands[band] += 1
            if band != 5:
                continue
            sign = 1 if gap > 0 else -1
            away, home = scores[key]
            checked = grade(sign * (home - away - line))
            legacy = grade(-sign * D(g["DIFF VS SPREAD"]))
            direct = grade(sign * (D(g["Home Score"]) - D(g["Away Score"]) - line)) if g["Home Score"] else "?"
            selected[key] = (checked, legacy, direct, line, sign)
        return selected, dict(bands=[bands[b] for b in BANDS],
                              archive=dict(Counter(x[0] for x in selected.values())),
                              derived=dict(Counter(x[1] for x in selected.values())),
                              recorded=dict(Counter(x[2] for x in selected.values())),
                              missing_regrade=dict(Counter(x[0] for x in selected.values() if x[2]=="?")),
                              grade_changes=sum(x[1]!=x[0] for x in selected.values()))
    first, result["first"] = evaluate(0)
    last, result["last"] = evaluate(-1)
    shared = first.keys() & last.keys()
    result["shared_selections"] = len(shared)
    result["same_side_and_line"] = sum(first[k][3:] == last[k][3:] for k in shared)
    # All possible choices of one distinct recorded line per key. Merge
    # identical count states, retaining multiplicity. No claim of likelihood.
    paths = Counter({(0,) * 11: 1})
    for key, observations in groups.items():
        g = observations[0]
        changes = []
        for line in {D(x["Away Line"]) for x in observations}:
            gap = D(g["Home SRS"]) - D(g["Away SRS"]) + D("1.5") - line
            band = max(b for b in BANDS if b <= abs(gap))
            change = [0] * 11
            change[BANDS.index(band)] = 1
            if band == 5:
                away, home = scores[key]
                outcome = grade((home-away-line) * (1 if gap > 0 else -1))
                change[8 + "WLP".index(outcome)] = 1
            changes.append(change)
        new = Counter()
        for state, n in paths.items():
            for change in changes:
                new[tuple(a+b for a,b in zip(state, change, strict=True))] += n
        paths = new
    target = tuple(result["reported_counts"])
    summary = Counter(clean=0, clean_all_bands=0)
    cases = set()
    for state, n in paths.items():
        summary["all"] += n
        summary["all_bands"] += n * (state[:8] == target)
        if state[5] == 40:
            summary["forty"] += n
            cases.add(state[8:])
        for label, record_ in zip(("orientation","clean"), result["reported_wlp"], strict=True):
            if tuple(record_) == state[8:]:
                summary[label] += n
                summary[label+"_all_bands"] += n * (state[:8] == target)
    result["line_choices"] = dict(summary)
    result["possible_wlp_at_40"] = sorted(cases)
    return result
