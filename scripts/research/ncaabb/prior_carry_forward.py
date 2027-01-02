"""Compare archived team-side rating fields to the November 1 golden prior."""
import csv
import hashlib
import json
import math
import sqlite3
import zipfile

from .paired_ml_projection import ARCHIVE_SHA, COHORTS, SQLITE_MEMBER, SQLITE_SHA


def compare_prior(archive_path, prior_path):
    """Return aggregate counts only. Include every board event in each named capture."""
    def verify(data, expected):
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("Source digest mismatch")

    verify(archive_path.read_bytes(), ARCHIVE_SHA)
    verify(prior_path.read_bytes(), "e1e3cc4dbef8a08b30154e0d68069df1a3ea9966854ecd9808e00889acb16efa")
    with prior_path.open(encoding="utf8", newline="") as source:
        ratings = {row["team_id"]: row for row in csv.DictReader(source)}
    with zipfile.ZipFile(archive_path) as archive:
        database = archive.read(SQLITE_MEMBER)
    verify(database, SQLITE_SHA)
    connection = sqlite3.connect(":memory:")
    report = {}
    try:
        connection.deserialize(database)
        connection.execute("PRAGMA query_only=ON")
        for day, batch, expected_events, _ in COHORTS:
            records = connection.execute(
                "SELECT event_id, raw_board_json FROM events WHERE sport='NCAABB' AND batch_id=?", (batch,)
            ).fetchall()
            if len(records) != expected_events or len({key for key, _ in records}) != expected_events:
                raise ValueError("Unexpected cohort membership")
            differences = []
            copied = slope_present = 0
            for _, raw in records:
                row = json.loads(raw)
                if row["game_date"] != day:
                    raise ValueError("Unexpected board date")
                for side in ("away", "home"):
                    reference = ratings[str(row[side + "_id"])]
                    slope_present += row[side + "_srs_slope_28d"] is not None
                    for field in ("srs", "osrs", "def_allowance"):
                        prior = float(row[f"{side}_prior_{field}"])
                        error = abs(prior - float(reference[field]))
                        if not math.isfinite(error):
                            raise ValueError("Nonfinite prior comparison")
                        differences.append(error)
                        copied += row[f"{side}_{field}_pregame"] == prior
            report[day] = dict(events=len(records), cells=len(differences),
                               within_tolerance=sum(d <= 1e-9 for d in differences),
                               max_error=max(differences), equal_pregame=copied,
                               slope_present=slope_present)
    finally:
        connection.close()
    return report
