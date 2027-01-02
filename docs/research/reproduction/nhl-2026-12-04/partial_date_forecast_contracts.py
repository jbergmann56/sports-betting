"""Replay structural target and team-history checks for the partial-date cohort."""
import argparse
import csv
import hashlib
import io
import json
import sys
import zipfile
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TRACKS = {"Moneyline": "ML_outcome", "Puck Line": "PL_outcome", "Total": "OU_outcome"}


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def audit(package, excluded_complete_dates=False):
    pins = json.loads((ROOT.parent.parent / "results/2026-12-22-nhl-segment-archive-identity.json").read_text())
    assert hashlib.sha256(package.read_bytes()).hexdigest() == pins["package_sha256"]
    member = next(n for n in pins["members"] if "WALK_FORWARD_SEGMENT_PREDICTIONS" in n)
    with zipfile.ZipFile(package) as archive:
        data = archive.read(member)
    assert hashlib.sha256(data).hexdigest() == pins["members"][member]
    if excluded_complete_dates:
        passing_dates = {r["league_date"] for r in read("complete_slate_structural_contracts.csv")}
        quotes = [r for r in read("historical_complete_slate_market_pairs_v2.csv")
                  if r["league_date"] not in passing_dates]
        cohort = {r["game_id"]: r for r in quotes}
        assert len(cohort) == 33 and len(quotes) == 99
    else:
        cohort = {r["game_id"]: r for r in read("partial_date_quote_timing.csv")}
        quotes = read("historical_market_reference_all_editions.csv")
    schedule = {r["game_id"]: r for r in read("historical_market_recovery_index.csv")}
    predictions = {}
    for row in csv.DictReader(io.StringIO(data.decode("utf-8-sig"))):
        key = row["game_id"], row["track"]
        if key[0] in cohort and key[1] in TRACKS.values():
            assert key not in predictions
            predictions[key] = row
    editions = defaultdict(lambda: defaultdict(list))
    for row in quotes:
        game = row["game_id"]
        if game in cohort:
            capture = datetime.strptime(row["capture_utc"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            if excluded_complete_dates:
                assert capture < datetime.fromisoformat(row["first_scheduled_utc"])
            if capture < datetime.fromisoformat(cohort[game]["game_start_utc"]):
                editions[game][capture, row["original_url"], row["response_sha256"], row["book_event_id"]].append(row)
    clocks = defaultdict(list)
    for row in read("all_editions_previous_game_clock.csv"):
        clocks[row["game_id"], row["capture_utc"], row["response_sha256"]].append(row)
    for game in sorted(cohort):
        available = editions[game]
        latest = max(key[0] for key in available)
        key, = [key for key in available if key[0] == latest]
        markets = available[key]
        assert sorted(r["market"] for r in markets) == sorted(TRACKS)
        for quote in sorted(markets, key=lambda r: r["market"]):
            market = quote["market"]
            pred = predictions[game, TRACKS[market]]
            for field in ("date", "home_abbr", "away_abbr"):
                assert pred[field] == schedule[game][field]
            assert 0 <= float(pred["SegmentChampion_probability"]) <= 1
            side = "O" if market == "Total" else "H"
            idx, = [i for i in ("1", "2") if quote["side" + i] == side]
            book, target = quote["line" + idx], pred["line"]
            match = (not book and not target) if market == "Moneyline" else Decimal(book) == Decimal(target)
            history = clocks[game, quote["capture_utc"], quote["response_sha256"]]
            assert sorted(h["side"] for h in history) == ["away", "home"]
            assert all(h["team"] == schedule[game][h["side"] + "_abbr"] for h in history)
            clock = {h["side"]: h["timing"] for h in history}
            yield [game, TRACKS[market], side, book, target, int(match), clock["away"], clock["home"],
                   quote["capture_utc"], quote["response_sha256"], quote["market_id"]]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("package", type=Path)
    parser.add_argument("--excluded-complete-dates", action="store_true")
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("game_id track side book_line forecast_line contract_match away_clock home_clock capture_utc response_sha256 market_id".split())
    writer.writerows(audit(args.package, args.excluded_complete_dates))
