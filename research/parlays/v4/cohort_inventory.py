"""Inventory candidate research cohorts from a read-only authority export."""
import argparse
from collections import defaultdict
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sqlite3


CANDIDATES = """
SELECT substr(e.start_utc, 1, 10) AS slate_utc, q.sport, q.game_key,
       q.quote_id, q.quote_cohort_id, o.result, s.score_id, s.release_id
FROM market_quotes AS q
JOIN events AS e USING (batch_id, sport, event_id, game_key, quote_cohort_id)
LEFT JOIN quote_outcomes AS o USING (quote_id, game_key)
LEFT JOIN model_scores AS s
  ON s.quote_id = q.quote_id AND s.game_key = q.game_key
  AND s.batch_id = q.batch_id AND s.sport = q.sport AND s.event_id = q.event_id
  AND s.quote_cohort_id = q.quote_cohort_id AND s.market = q.market
  AND s.selection_side = q.side AND s.quoted_odds = q.odds_american
  AND s.quoted_line IS q.line
  AND julianday(s.quote_captured_utc) = julianday(q.quote_captured_utc)
  AND julianday(q.quote_captured_utc) <= julianday(s.scored_at_utc)
  AND julianday(s.scored_at_utc) < julianday(e.start_utc)
  AND s.scored_time_provenance NOT IN ('NOT_RECORDED', 'OUTPUT_FILE_MODIFICATION_TIMESTAMP')
  AND s.model_probability BETWEEN 0 AND 1
WHERE e.physical_game = 1 AND e.pregame_quote = 1
  AND q.market IN ('Moneyline', 'Spread', 'Total') AND q.period IN ('Full game', 'Game')
  AND q.quote_status IN ('OFFERED_PREGAME', 'OPEN')
  AND abs(q.odds_american) >= 100
  AND julianday(q.quote_captured_utc) < julianday(e.start_utc)
  AND substr(e.start_utc, 1, 10) NOT IN ('2026-11-10', '2026-11-11')
"""


def inventory(connection):
    days = defaultdict(lambda: defaultdict(set))
    for day, sport, game, quote, cohort, result, score, release in connection.execute(CANDIDATES):
        group = days[day, sport]
        group["games"].add(game)
        group["cohorts"].add(cohort)
        group["quote_sides"].add(quote)
        if result in {"WIN", "PUSH", "LOSS"}:
            group["graded_quote_sides"].add(quote)
            group["graded_games"].add(game)
            if score is not None:
                group["pregame_score_links"].add(score)
                group["pregame_scored_games"].add(game)
                if release:
                    group["direct_release_links"].add(score)
    fields = ("games", "cohorts", "quote_sides", "graded_quote_sides", "graded_games",
              "pregame_score_links", "pregame_scored_games", "direct_release_links")
    return [
        {"slate_utc": day, "sport": sport, **{key: len(groups[key]) for key in fields}}
        for (day, sport), groups in sorted(days.items())
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, help="Stable SQLite export, with no pending WAL writes")
    args = parser.parse_args()
    database = args.database.resolve()
    started = datetime.now(timezone.utc)
    with database.open("rb") as source:
        digest = sha256()
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    with closing(sqlite3.connect(database.as_uri() + "?mode=ro&immutable=1", uri=True)) as connection:
        migrations = list(connection.execute(
            "SELECT version, name, sha256 FROM schema_migrations ORDER BY version"
        ))
        rows = inventory(connection)
    print(json.dumps({
        "schema_version": 1,
        "snapshot_sha256": digest.hexdigest(),
        "schema_migrations": migrations,
        "started_utc": started.isoformat(),
        "finished_utc": datetime.now(timezone.utc).isoformat(),
        "coverage": rows,
        "status": "RESEARCH_ONLY",
    }, indent=2))


if __name__ == "__main__":
    main()
