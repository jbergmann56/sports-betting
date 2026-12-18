"""Reproduce the outcome-blind V3 versus archived Bovada moneyline comparison."""
import argparse
import csv
import hashlib
import io
import struct
import zlib
from decimal import Decimal
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"
MEMBER = "NHL_ML_WALK_FORWARD_PREDICTIONS_2022_2025.csv"


def read_rows(name):
    with (DATA / name).open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def normalized(value):
    return Decimal(100) if value.upper() == "EVEN" else Decimal(value)


def implied(value):
    odds = normalized(value)
    if abs(odds) < 100:
        raise ValueError(f"Invalid American odds {value}")
    return -odds / (100 - odds) if odds < 0 else 100 / (100 + odds)


def home_share(away, home):
    return implied(home) / (implied(away) + implied(home))


def verify(archive):
    body = archive.read_bytes()
    member, = [r for r in read_rows("v3_partial_archive_member_index.csv") if r["member"] == MEMBER]
    offset = int(member["offset"])
    name_length, extra_length = struct.unpack_from("<HH", body, offset + 26)
    start = offset + 30 + name_length + extra_length
    raw = zlib.decompress(body[start:start + int(member["compressed_size"])], -15)
    if hashlib.sha256(raw).hexdigest() != member["sha256"]:
        raise ValueError("V3 forecast member digest mismatch")
    forecasts = {}
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        if row["game_id"] in forecasts:
            raise ValueError("Duplicate V3 game ID")
        forecasts[row["game_id"]] = row
    pairs = {}
    for name in ("wayback_pregame_boards_v1.csv", "wayback_jan16_verified_sides.csv"):
        for row in read_rows(name):
            if row["market"] == "Moneyline":
                pairs.setdefault(row["game_id"], {})[row["side"]] = row
    audit = read_rows("wayback_v2_v3_ml_price_comparison.csv")
    if sorted(r["game_id"] for r in audit) != sorted(pairs):
        raise ValueError("Game coverage differs")
    for row in audit:
        game = row["game_id"]
        away, home = (pairs[game][side] for side in ("A", "H"))
        expected = [away["season"], away["capture_utc"], away["book_event_id"]]
        forecast = forecasts.get(game)
        if forecast is None:
            expected.extend([""] * 5)
        else:
            prices = forecast["ml_away"], forecast["ml_home"]
            book = away["american"], home["american"]
            matched = sum(normalized(x) == normalized(y) for x, y in zip(prices, book))
            gap = 100 * (home_share(*prices) - home_share(*book))
            expected.extend([forecast["ml_direct_observation_id"], forecast["ml_direct_selected_book"],
                             forecast["ml_direct_selected_snapshot_type"], str(matched), f"{gap:.8f}"])
        fields = ("season", "capture_utc", "bovada_event_id", "v3_observation_id", "v3_book",
                  "v3_snapshot_type", "matching_sides", "v3_minus_bovada_home_no_vig_pp")
        if [row[key] for key in fields] != expected:
            raise ValueError(f"Comparison differs for {game}")
    print(f"Verified {len(audit)} comparisons against the original V3 member and frozen Bovada boards.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    verify(parser.parse_args().archive)
