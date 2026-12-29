"""Match dated public-facing summaries to archived model evidence. No inference or grading."""
import csv
import hashlib
import io
import json
import re
from collections import Counter
from datetime import datetime
from decimal import Decimal
from statistics import fmean
from zipfile import ZipFile

import oct27_authority as original

SOURCE = "976a229553309bc1046d5efc7d3f144ac0127c8e92425d4dc77e0da1a90b9512"
NAMES = dict(zip(("Columbus Blue Jackets", "Philadelphia Flyers", "Boston Bruins", "Carolina Hurricanes",
                  "Florida Panthers", "Winnipeg Jets", "Los Angeles Kings", "Chicago Blackhawks",
                  "Montreal Canadiens", "St. Louis Blues", "New Jersey Devils", "Dallas Stars",
                  "New York Islanders", "Nashville Predators", "Minnesota Wild", "Utah Mammoth",
                  "Ottawa Senators", "Vegas Golden Knights", "Vancouver Canucks", "Anaheim Ducks",
                  "Buffalo Sabres", "San Jose Sharks"),
                 "CBJ PHI BOS CAR FLA WPG LAK CHI MTL STL NJD DAL NYI NSH MIN UTA OTT VGK VAN ANA BUF SJS".split()))
MARKETS = ("ML", "PL", "OU")


def price(s):
    if s == "EVEN":
        return 100
    if not re.fullmatch(r"[+-]\d+", s) or abs(int(s)) < 100:
        raise ValueError("invalid archived price")
    return int(s)


def transcribed(text):
    # Isolate individual listings. Do not infer a matchup from an untitled trailing block.
    lines = [s.strip() for s in text.splitlines() if s.strip() and s.strip() not in ("Win", "Total")]
    if "10/28/2026" in lines:
        lines = lines[:lines.index("10/28/2026")]
    boards = {}
    missing = 0
    next_row = 0
    for i, line in enumerate(lines):
        if i < next_row or not re.fullmatch(r"[+-]1\.5", line) or i+9 >= len(lines):
            continue
        next_row = i + 10
        a, ap, h, hp, am, hm, over, op, under, up = lines[i:i+10]
        assert Decimal(a) == -Decimal(h)
        assert over.startswith("o ") and under.startswith("u ") and over[2:] == under[2:]
        if len(lines) < i+12:
            missing += 1
            continue
        away, home = [NAMES[x] for x in lines[i+10:i+12]]
        assert (away, home) not in boards
        boards[away, home] = {
            "ML": {(away, None, price(am)), (home, None, price(hm))},
            "PL": {(away, Decimal(a), price(ap)), (home, Decimal(h), price(hp))},
            "OU": {("Over", Decimal(over[2:]), price(op)), ("Under", Decimal(under[2:]), price(up))}}
    return boards, missing


def displayed(text):
    rows = {}
    for raw in text.replace("\\", "").replace("\u2212", "-").splitlines():
        if not re.match(r"^\| [A-Z]{3} @ [A-Z]{3} \|", raw):
            continue
        cols = [s.strip() for s in raw.strip("|").split("|")]
        assert len(cols) == 7
        game = tuple(cols[0].split(" @ "))
        for model, s in zip(("day0", "challenger"), (cols[1], cols[4])):
            parts = s.replace("(", "").replace(")", "").split()
            market = "ML" if len(parts) == 2 else "OU" if parts[0] in {"Over", "Under"} else "PL"
            k = game, market, model
            assert k not in rows
            rows[k] = (parts[0], None if len(parts) == 2 else Decimal(parts[1]), price(parts[-1]))
    return rows


def match(boards, display, received, published):
    if received >= published:
        raise ValueError("later quote cannot establish earlier display")
    return {key: term in boards[key[0]][key[1]] for key, term in display.items()}


def check_betus(downloads, first, report):
    with ZipFile(downloads/original.PACKAGE) as z, original.archive(
            z, original.ROLLOUT, "c6fadc43611f616b348b8e03983606901cca043d66277f045c00da50ba978e91") as inner:
        def read(name):
            return json.loads(original.member(inner, original.FIRST+"merged/"+name))
        pairs = read("2026_10_27_TOTALS_HEAD_TO_HEAD.json")
        integrity = read("ROLLOUT_INTEGRITY_AUDIT.json")
        manifest = read("2026_10_27_MERGE_MANIFEST.json")
    assert "BetUS" in first and "BetUS" in report and len(pairs) == 20
    assert "10 of 11" in first and manifest["quoted_games"] == 10
    assert manifest["quoted_market_sides"] == 60 and "# 60" in first and "# 20" in first
    gap = fmean(abs(p["day0_p"]-p["v15_p"]) for p in pairs)
    assert abs(gap-manifest["mean_absolute_p_diff"]) < 1e-12 and f"{gap*100:.2f} percentage points" in first
    for name, label in (("day0", "Day-0 production champion"), ("v15", "V15 Conditional Count challenger")):
        n = sum(bool(p[name+"_positive_ev"]) for p in pairs)
        assert f"| {label} | {n} | Research only |" in first
    assert integrity["passed"] == 35 and "35 integrity checks passed" in report
    for row, title in (("BOS @ CAR", "Boston @ Carolina"), ("MTL @ STL", "Montreal @ St. Louis")):
        p, = [p for p in pairs if p["game"] == row and p["selection"] == "Over"]
        fields = f"| {title} | Over {p['line']:.1f} | {p['american_odds']} | {p['day0_p']:.2%} | {p['day0_ev']:+.2%} |"
        assert fields in report.replace("\\", "").replace("\u2212", "-")


def run(downloads, messages):
    raw = original.source.checked(messages.read_bytes(), SOURCE)
    records = json.loads(raw)
    docs = {m["id"][:8]: m for m in records}
    assert len(docs) == len(records) == 15
    archive = original.audit(downloads)
    games = list(csv.DictReader(io.StringIO(archive["oct27_contract_status.csv"])))
    official = {(g["away"], g["home"]): g for g in games}
    first = min(datetime.fromisoformat(g["start_utc"]) for g in games)
    refs = []
    for m in records:
        stamp = datetime.fromisoformat(m["start" if m["type"] == "userMessage" else "end"])
        if stamp.date().isoformat() < "2026-10-29":
            assert stamp < first
        refs.append(dict(message_id=m["id"], role=m["type"], turn_start=m["start"], turn_end=m["end"],
                         text_sha256=hashlib.sha256(m["s"].encode()).hexdigest(),
                         timing="BEFORE_FIRST_START" if stamp < first else "LATER_METHOD_EVIDENCE"))
    check_betus(downloads, docs["489df0a6"]["s"], docs["80d2759d"]["s"])
    morning, missing = transcribed(docs["a5b4df2e"]["s"])
    early, bad = transcribed(docs["29955d16"]["s"])
    late, bad2 = transcribed(docs["d11c2296"]["s"])
    assert len(morning) == 10 and missing == 1 and not bad and not bad2
    assert set(morning) == set(official)-{("BUF", "SJS")} and set(early) == set(late) == set(official)
    assert all("10/17/2026" in docs[k]["s"] for k in ("29955d16", "d11c2296"))
    message = docs["04b38503"]
    display = displayed(message["s"])
    assert len(display) == 66
    assert docs["29955d16"]["end"] < message["start"] < message["end"] < docs["d11c2296"]["start"]
    checks = match(early, display, docs["29955d16"]["start"], message["end"])
    rows = []
    for (game, market, model), term in sorted(display.items()):
        rows.append(dict(game_id=official[game]["game_id"], away=game[0], home=game[1],
                         market=market, display_column=model, morning_named=int(game in morning),
                         morning_agrees=int(term in morning[game][market]) if game in morning else None,
                         pre_display_agrees=int(checks[game, market, model]),
                         later_agrees=int(term in late[game][market]),
                         pair_changed_later=int(early[game][market] != late[game][market]),
                         enrollment="BLOCKED_NO_BOOK_RECEIPT"))
    assert Counter(r["market"] for r in rows) == {m: 22 for m in MARKETS}
    return {"oct27_message_evidence.csv": original.csv_report(refs),
            "oct27_display_crosswalk.csv": original.csv_report(rows)}
