"""Guard game identity when closing the registered individual NHL totals studies."""

from nhl_plan_a_windows_20261221 import evaluate


def evaluate_adjudicated(rows, *, through, coverage_closed, ordered):
    """Score adjudicated research rows after validating canonical NHL game IDs.

    The caller verifies timing, snapshot identity, coverage and final disposition.
    Resolve duplicate physical games upstream using the registered enrollment rule.
    """
    normalized = []
    seen = set()
    for row in rows:
        raw_id = row["game_id"]
        if type(raw_id) not in (int, str):
            raise ValueError("NHL game_id must be a ten-digit integer or string")
        game_id = str(raw_id)
        if len(game_id) != 10 or game_id[0] == "0" or not (
            game_id.isascii() and game_id.isdecimal()
        ):
            raise ValueError("NHL game_id must be a ten-digit integer or string")
        if game_id in seen:
            raise ValueError(f"Duplicate physical NHL game {game_id}; adjudicate receipts first")
        seen.add(game_id)
        normalized.append({**row, "game_id": game_id})

    return evaluate(
        normalized,
        through=through,
        coverage_closed=coverage_closed,
        ordered=ordered,
    )
