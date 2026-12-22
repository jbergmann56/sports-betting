"""Read-only, post-freeze NCAAFB context audit. No price, eligibility or forecast writes."""

from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
from statistics import mean
import sys

STUDY = "9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17"
PHASE7 = "c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b"
SNAPSHOT = "ca8dd3ebddb4ea6404129527f9d53299deb46cacd5c2b5c2e26ee9de0101d6c5"
ALIASES = {"Appalachian State": "App State", "Middle Tennessee State": "Middle Tennessee",
           "Miami Ohio": "Miami (OH)", "UL Lafayette": "Louisiana", "Pittsburgh": "Pitt",
           "Central Florida": "UCF"}
CHECKS = {
    "UTSA": ("utsa", "School named Jess Loepp interim coach for bowl"),
    "Louisiana Tech": ("latech", "School named Dan Sharp interim coach for bowl"),
    "Western Michigan": ("wm", "School lists Walt Bell as interim coach"),
    "Baylor": ("bay", "School reports Joe Klanderman already served during regular season"),
    "New Mexico": ("nm", "School announced successor Sonny Cumbie. Bowl assignment unverified"),
    "Middle Tennessee": ("middle", "Starting QB reported out in preview. Secondary report"),
    "Memphis": ("memphis", "Conflicting statements in same report. QB participation unresolved"),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def verified(path, expected):
    require(digest(path) == expected, "Evidence mismatch " + path.name)
    return json.loads(path.read_bytes())


def ledger(path, manifest):
    require(digest(path) == manifest[path.name], "Ledger mismatch")
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def snapshot(folder):
    files = sorted(folder.iterdir())
    require(hashlib.sha256("".join(map(digest, files)).encode()).hexdigest() == SNAPSHOT, "Snapshot mismatch")
    sources = {}
    for p in files:
        if p.suffix == ".json":
            meta = json.loads(p.read_bytes())
            require(digest(p.with_suffix(".html")) == meta["sha256"], "Changed page")
            sources[p.stem] = meta
    return sources


def team(name):
    clean = re.sub(r"\s*\(#\d+\)\s*$", "", name).strip()
    return ALIASES.get(clean, clean)


def classify(position, status):
    # OC also denotes an offensive center on an injury report.
    if status.startswith("Hired by ") or status == "Fired":
        require(position in {"HC", "OC", "DC", "STC", "OC/QB coach"}, "Unknown coach role")
        return "head_coach" if position == "HC" else "assistant"
    if status.startswith("Opt-out ("):
        return "opt_out"
    return {"Transfer portal": "portal", "Injured": "injury", "Suspended": "suspension"}[status]


def parse(path):
    from bs4 import BeautifulSoup
    doc = BeautifulSoup(path.read_bytes(), "html.parser")
    matched, pair = {}, None
    for heading in doc.select("h3"):
        label = heading.get_text(" ", strip=True)
        if ": " in label and " vs. " in label:
            pair = label.split(": ", 1)[1].split(" vs. ")
        if not label.endswith(" opt-outs, injuries & transfers"):
            continue
        name = label.split(" opt-outs,")[0]
        require(pair and name in pair and len(pair) == 2 and name not in matched, "Team mapping " + name)
        table = heading.find_next(["table", "h3", "h2"])
        require(table and table.name == "table", "Missing table")
        counts, seen = Counter(), set()
        for tr in table.select("tr"):
            cells = [c.get_text(" ", strip=True) for c in tr.select("td")]
            if not cells or cells[0] == "None reported":
                continue
            require(len(cells) == 4 and cells[0] not in seen, "Malformed or duplicate entry " + name)
            seen.add(cells[0])
            position = cells[0].rsplit(", ", 1)[1]
            category = classify(position, cells[1])
            counts[category] += 1
            if position == "QB":
                counts["qb_flag"] += 1
                if category == "portal":
                    counts["qb_portal"] += 1
        matched[name] = (set(pair), counts)
    return matched


def context(rows, tracker, sources, sealed):
    teams, games = [], []
    for r in rows:
        away, home = map(team, r["matchup"].split(" @ "))
        gap = float(r["active_win"]) - float(r["book_win"])
        games.append(dict(espn_id=r["espn_id"], matchup=r["matchup"], kickoff=r["start_utc"],
                          active_minus_market_pp=100*gap, absolute_gap_pp=100*abs(gap)))
        for name in (away, home):
            pair, flags = tracker[name]
            require(pair == {away, home}, "Opponent mismatch " + name)
            tag, notes = CHECKS.get(name, ("", "Participation not independently verified"))
            for key in filter(None, ("tracker", tag)):
                require(datetime.fromisoformat(sealed) < datetime.fromisoformat(sources[key]["observed"])
                        < datetime.fromisoformat(r["start_utc"]), "Wrong evidence window")
            fields = ("portal", "opt_out", "injury", "suspension", "head_coach", "assistant", "qb_flag", "qb_portal")
            teams.append(dict(espn_id=r["espn_id"], team=name, matchup=r["matchup"],
                              **{f: flags[f] for f in fields}, context=notes,
                              source=sources["tracker"]["url"], crosscheck=sources[tag]["url"] if tag else "",
                              use="POST_FREEZE_CONTEXT_ONLY"))
    require(len({t["team"] for t in teams}) == len(teams) == 62, "Incomplete team coverage")
    return teams, sorted(games, key=lambda r: -r["absolute_gap_pp"])


def calibration(rows):
    result = {}
    for name in ("active", "strength", "r1", "book"):
        p = [float(r[name + "_win"]) for r in rows]
        actual = [int(float(r["margin"]) > 0) for r in rows]
        errors = [a-b for a, b in zip(p, actual)]
        result[name] = dict(n=len(p), brier=mean(x*x for x in errors), predicted=mean(p),
                            observed=mean(actual), calibration_bias=mean(errors),
                            log_loss=-mean(math.log(a if b else 1-a) for a, b in zip(p, actual)))
    return result


def run(root, out):
    study = root / "postseason_w8_active_20261220_v1"
    lock = root / "phase7_20261219/commitment"
    s = verified(study / "receipt.json", STUDY)
    p = verified(lock / "lock.json", PHASE7)
    require(s["phase7_lock"] == PHASE7 and s["production"] == p["production"] == "NO", "Study scope")
    rows = ledger(study / "forward.csv", s["files"])
    seven = ledger(lock / "forward.csv", p["hashes"])
    roster = {a["espn_id"]: a for a in seven}
    require(len(seven) == 204 and len(roster) == 34 and len(rows) == len({a["espn_id"] for a in rows}) == 31,
            "Changed roster size")
    for a in rows:
        require(all(a[k] == roster[a["espn_id"]][k] for k in ("start_utc", "away_id", "home_id")), "Alignment")
    history = ledger(study / "december.csv", s["files"])
    require(len({r["espn_id"] for r in history}) == len(history) == 8
            and not set(roster).intersection(r["espn_id"] for r in history), "Outcome overlap")
    folder = root / "postseason_context_20261220/sources"
    sources = snapshot(folder)
    teams, games = context(rows, parse(folder / "tracker.html"), sources, s["sealed"])
    report = dict(checked=datetime.now(timezone.utc).isoformat(), script=digest(Path(__file__)),
                  scope="Post-freeze context, no refit or causal inference", production="NO", study=STUDY,
                  phase7=PHASE7, sources=sources, snapshot=SNAPSHOT, verified_common_games=len(games),
                  retrospective_only=calibration(history),
                  mean_gap_pp=mean(g["absolute_gap_pp"] for g in games),
                  above_ten_pp=sum(g["absolute_gap_pp"] >= 10 for g in games),
                  team_flags={k: sum(t[k] > 0 for t in teams) for k in
                              ("portal", "opt_out", "injury", "suspension", "head_coach", "assistant", "qb_flag", "qb_portal")})
    out.mkdir(exist_ok=False)
    for name, records in (("team_context.csv", teams), ("market_gaps.csv", games)):
        with (out / name).open("x", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
    report["files"] = {p.name: digest(p) for p in out.iterdir()}
    with (out / "report.json").open("x", encoding="utf8") as f:
        json.dump(report, f, indent=2, allow_nan=False)
    return report


if __name__ == "__main__":
    data = Path(os.environ["NCAAFB_DATA"]) / "daily/NCAAFB"
    dest = Path(sys.argv[1]).resolve()
    require(not dest.is_relative_to(data.parents[1]) or dest.parent == data / "postseason_context_20261220",
            "Write outside frozen evidence")
    print(run(data, dest)["team_flags"])
