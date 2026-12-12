"""Read-only, named-date NCAABB away-moneyline probability diagnostics."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = ROOT / "data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip"
ARCHIVE_SHA = "a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1"
BOARD = "NCAABB_20261110_132610Z_UPDATE_CANONICAL_IMPORT.json"
RESULTS = "nov11_research/NOV10_FINAL_RESULTS_ESPN.csv"
RESULTS_SHA = "861d4c0e33aed6d439cc79c02314985acb95c912538200b851155641e8b276b0"
V4 = "NCAABB_V4_THROUGH2025"
V5 = "NCAABB_V5_PROSPECTIVE_SHADOW"
COHORTS = {
    "2026-11-09": {
        "board": "NCAABB_20261109_203707Z_UPDATE_CANONICAL_IMPORT.json",
        "board_sha": "72126778c9a077c997a85349653233c3b4bc0cbc602e359c6c905c187029b7a5",
        "results": "exports/official_game_results.csv",
        "results_sha": "a8819e6357e75ad34f2c035535ad6c461d6aa48c06cb7485b62d788db5ea721c",
        "boards": 34, "paired": 29,
    },
    "2026-11-10": {
        "board": BOARD, "board_sha": None,
        "results": RESULTS, "results_sha": RESULTS_SHA,
        "boards": 56, "paired": 51,
    },
}


def implied(american):
    odds = float(american)
    return 100 / (odds + 100) if odds > 0 else -odds / (100 - odds)


def iso(value):
    from datetime import datetime
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def audit(archive_path=ARCHIVE, date="2026-11-10"):
    config = COHORTS[date]
    if hashlib.sha256(archive_path.read_bytes()).hexdigest() != ARCHIVE_SHA:
        raise ValueError("archive checksum mismatch")
    with zipfile.ZipFile(archive_path) as z:
        if hashlib.sha256(z.read(config["results"])).hexdigest() != config["results_sha"]:
            raise ValueError("result checksum mismatch")
        board_bytes = z.read(config["board"])
        if config["board_sha"] and hashlib.sha256(board_bytes).hexdigest() != config["board_sha"]:
            raise ValueError("board checksum mismatch")
        batch = json.loads(board_bytes)
        results = {str(r["espn_game_id"]): r for r in csv.DictReader(io.StringIO(z.read(config["results"]).decode("utf-8-sig")))
                   if r["sport"] == "NCAABB" and r["game_date"] == date and r["status"] == "Final"}
    boards = {e["event_id"]: json.loads(e["raw_board_json"]) for e in batch["events"]}
    scores = {(r["event_id"], r["model_version"]): r for r in batch["model_scores"]
              if r["market"] == "Moneyline" and r["selection_side"] == "Away"}
    paired = []
    for event_id, board in boards.items():
        if not all((event_id, release) in scores for release in (V4, V5)):
            continue
        if board["moneyline_time_status"] != "Verified before scheduled tip":
            continue
        result = results.get(str(board["espn_game_id"]))
        if result is None or board["away_moneyline"] is None or board["home_moneyline"] is None:
            continue
        rows = [scores[event_id, release] for release in (V4, V5)]
        if not all(iso(r["quote_captured_utc"]) < iso(r["scored_at_utc"]) < iso(board["start_time_utc"]) for r in rows):
            raise ValueError("non-pregame score or quote")
        y = int(float(result["away_score"]) > float(result["home_score"]))
        if float(result["away_score"]) == float(result["home_score"]):
            raise ValueError("moneyline tie requires separate treatment")
        pa, ph = implied(board["away_moneyline"]), implied(board["home_moneyline"])
        paired.append((y, float(rows[0]["model_probability"]), float(rows[1]["model_probability"]), pa / (pa + ph)))
    if len(boards) != config["boards"] or len(paired) != config["paired"]:
        raise ValueError("named population or pairing coverage changed")
    out = {"date": date, "games": len(paired), "away_wins": sum(y for y, *_ in paired), "evidence_class": "ONE_DATE_RETROSPECTIVE"}
    for label, pos in ((V4, 1), (V5, 2), ("MARKET_NO_VIG", 3)):
        probabilities = [r[pos] for r in paired]
        if not all(0 < p < 1 for p in probabilities):
            raise ValueError("invalid probability")
        out[label] = {"mean_probability": sum(probabilities) / len(paired),
                      "brier": sum((p-r[0])**2 for p, r in zip(probabilities, paired)) / len(paired),
                      "log_loss": sum(-math.log(p if r[0] else 1-p) for p, r in zip(probabilities, paired)) / len(paired)}
    out["v5_minus_v4_brier"] = out[V5]["brier"] - out[V4]["brier"]
    return out


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True))
