"""Compare published preview cards with October workbook terms. No enrollment."""
import csv
import hashlib
import io
import json
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup

from partial_date_forecast_contracts import ROOT, read
from structural_totals_replay import MASTER

DATES = {"2024-10-14", "2024-10-15", "2024-10-23"}
ALIASES = {"LAK": "LA", "NJD": "NJ", "TBL": "TB", "SJS": "SJ"}
PROB = r"[\d.]+% [\d.]+% "
PRICE = r"([+-]\d+)"


def published_time(value):
    local = datetime.strptime(value, "%B %d, %Y, %I:%M %p ET")
    return local.replace(tzinfo=ZoneInfo("America/New_York")).astimezone(timezone.utc)


def parse_card(body, game):
    soup = BeautifulSoup(body, "html.parser")
    match_id, = set(re.findall(r"NHL_2024_\d+_[A-Z]+_[A-Z]+", str(soup)))
    for code, key in zip(match_id.split("_")[-2:], ("home_abbr", "away_abbr")):
        team = game[key]
        assert code == ALIASES.get(team, team)
    text = soup.get_text(" ", strip=True)
    article = published_time(re.search(r"Updated: (.*?) \| First published:", text)[1])
    card = published_time(re.search(r"Last updated: (.*?) Moneyline", text)[1])
    assert card.astimezone(ZoneInfo("America/New_York")).date().isoformat() == game["date"]
    table, = [t for t in soup.select("table") if "Bet Type" in t.get_text()]
    _, away, home = [c.get_text(" ", strip=True) for c in table.select("tr")[0].select("th,td")]
    a, h = re.escape(away), re.escape(home)
    sides = f"{a} {PROB}{PRICE} {h} {PROB}{PRICE}"
    ml = re.search("Moneyline predictions and odds Selection Probability chart Win % Odds " + sides, text)
    pl = re.search(f"({a}|{h}) ([+-]1[.]5) Puck Line Puck Line predictions and odds Selection Probability chart Win % Odds " + sides, text)
    total = re.search(r"Win % Odds Over ([\d.]+) " + PROB + PRICE + r" Under ([\d.]+) " + PROB + PRICE, text)
    assert ml and pl and total and total[1] == total[3]
    handicap = float(pl[2]) if pl[1] == away else -float(pl[2])
    return dict(publisher_id=match_id, article_utc=article.isoformat(), card_utc=card.isoformat(),
                ml_away=int(ml[1]), ml_home=int(ml[2]), pl_away=handicap,
                pl_price_away=int(pl[3]), pl_price_home=int(pl[4]), total_line=float(total[1]),
                over_price=int(total[2]), under_price=int(total[4]))


def audit(folder, package):
    pins = json.loads((ROOT.parents[1] / "results/2026-12-22-nhl-segment-archive-identity.json").read_text())
    assert hashlib.sha256(package.read_bytes()).hexdigest() == pins["package_sha256"]
    with zipfile.ZipFile(package) as archive:
        with io.TextIOWrapper(archive.open(MASTER), encoding="utf-8-sig") as stream:
            master = {r["game_id"]: r for r in csv.DictReader(stream) if r["date"] in DATES}
    schedule = [r for r in read("historical_market_recovery_index.csv") if r["date"] in DATES]
    assert len(schedule) == len(master) == 16
    for game in schedule:
        gid = game["game_id"]
        row = master[gid]
        assert all(row[k] == game[k] for k in ("date", "away_abbr", "home_abbr"))
        body = (folder / (gid + ".html")).read_bytes()
        receipt = json.loads((folder / (gid + ".html.receipt.json")).read_text())
        assert receipt["status"] == 200 and hashlib.sha256(body).hexdigest() == receipt["sha256"]
        card = parse_card(body, game)
        start = datetime.fromisoformat(game["start_time_utc"])
        comparison = {}
        for market, fields in (("ml", ("ml_away", "ml_home")),
                               ("pl", ("pl_away", "pl_price_away", "pl_price_home")),
                               ("total", ("total_line", "over_price", "under_price"))):
            if market == "total":
                eligible = row["over_roi_eligible"] == row["under_roi_eligible"] == "1"
            else:
                eligible = row[market + "_eligible"] == "1"
            status = "NO_WORKBOOK_PAIR"
            if eligible:
                status = "EXACT" if all(float(row[k]) == card[k] for k in fields) else "DIFFERENT"
                if market != "ml" and float(row[fields[0]]) != card[fields[0]]:
                    status = "LINE_DIFFERS"
            comparison[market + "_comparison"] = status
        yield dict(game_id=gid, away=game["away_abbr"], home=game["home_abbr"], date=game["date"],
                   start_utc=game["start_time_utc"], **card,
                   card_before_start=int(datetime.fromisoformat(card["card_utc"]) < start),
                   article_before_start=int(datetime.fromisoformat(card["article_utc"]) < start),
                   **comparison, source_url=receipt["url"], received_utc=receipt["received"],
                   sha256=receipt["sha256"], status="SECONDARY_ONLY")


if __name__ == "__main__":
    rows = list(audit(*map(Path, sys.argv[1:])))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
