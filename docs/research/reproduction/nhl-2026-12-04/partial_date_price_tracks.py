"""Link mismatched historical structural contracts to source-pinned price tracks."""
import csv
import hashlib
import io
import json
import sys
import zipfile
from decimal import Decimal
from pathlib import Path

from partial_date_forecast_contracts import ROOT, read


def price(value):
    return Decimal(100) if value == "EVEN" else Decimal(value)


def rows(package):
    pins = json.loads((ROOT.parent.parent / "results/2026-12-22-nhl-segment-archive-identity.json").read_text())
    assert hashlib.sha256(package.read_bytes()).hexdigest() == pins["package_sha256"]
    member, = [n for n in pins["members"] if "WALK_FORWARD_SEGMENT_PREDICTIONS" in n]
    with zipfile.ZipFile(package) as archive:
        data = archive.read(member)
    assert hashlib.sha256(data).hexdigest() == pins["members"][member]
    contracts = [r for r in read("partial_date_forecast_contracts.csv") if r["contract_match"] == "0"]
    keys = {(r["game_id"], r["track"].replace("_outcome", "_price")) for r in contracts}
    assert len(keys) == len(contracts) == 56
    forecasts = {}
    for r in csv.DictReader(io.StringIO(data.decode("utf-8-sig"))):
        key = r["game_id"], r["track"]
        if key in keys:
            assert key not in forecasts
            forecasts[key] = r
    schedule = {r["game_id"]: r for r in read("historical_market_recovery_index.csv")}
    fields = ("game_id", "capture_utc", "response_sha256", "market_id")
    quotes = {}
    for r in read("historical_market_reference_all_editions.csv"):
        key = tuple(r[k] for k in fields)
        assert key not in quotes
        quotes[key] = r
    for c in contracts:
        game = c["game_id"]
        track = c["track"].replace("_outcome", "_price")
        q = quotes[tuple(c[k] for k in fields)]
        first, second = ("H", "A") if track == "PL_price" else ("O", "U")
        sides = {q["side" + i]: i for i in ("1", "2")}
        assert set(sides) == {first, second} and c["book_line"] == q["line" + sides[first]]
        odds = [q["american" + sides[s]] for s in (first, second)]
        status = "NO_PRICE_FORECAST"
        info = [""] * 6
        f = forecasts.get((game, track))
        if f:
            assert all(f[k] == schedule[game][k] for k in ("date", "home_abbr", "away_abbr"))
            assert 0 <= float(f["SegmentChampion_probability"]) <= 1
            prefix = "pl" if track == "PL_price" else "total"
            info = [f[k] for k in ("line", "home_price", "away_price", prefix + "_source",
                                    prefix + "_source_row", prefix + "_snapshot")]
            if Decimal(info[0]) != Decimal(c["book_line"]):
                status = "DIFFERENT_LINE"
            elif [price(x) for x in odds] == [price(x) for x in info[1:3]]:
                status = "LINE_AND_BOTH_PRICES_MATCH"
            else:
                status = "LINE_ONLY"
        yield [game, track, first, c["book_line"], *odds, *info, status,
               c["capture_utc"], c["market_id"], c["response_sha256"]]


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("game_id track side book_line book_price opposite_book_price forecast_line forecast_price opposite_forecast_price source source_row source_snapshot status capture_utc market_id response_sha256".split())
    writer.writerows(rows(Path(sys.argv[1])))
