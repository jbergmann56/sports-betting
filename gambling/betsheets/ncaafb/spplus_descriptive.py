"""Attach descriptive SP+ forecasts and isolated retrospective ML EV estimates."""
from datetime import datetime
from math import isfinite
from zoneinfo import ZoneInfo
from gambling.scoring.pricing import net_multiple
from .spplus_normalize import normalize

FIELDS = ("published_spplus_status", "published_spplus_board_second_probability",
          "published_spplus_board_second_margin", "published_spplus_winner",
          "published_spplus_source", "published_spplus_kickoff",
          "published_spplus_ml_ev_research", "published_spplus_ml_ev_status")

def attach_published(rows, sources=None, aliases=None):
    """Sources are optional raw published forecasts in normalize() input format.
    Only exact team/time matches with a source reference are exposed.
    No timestamp authentication or scoring authority is implied.
    """
    sources = list(sources or ())
    output = []
    for row in rows:
        fields = dict.fromkeys(FIELDS)
        fields["published_spplus_status"] = "NO_PUBLISHED_MATCH"
        fields["published_spplus_ml_ev_status"] = "NO_PUBLISHED_MATCH"
        matches = []
        try:
            away, home = row["matchup"].split(" @ ")
            tip = datetime.strptime(row["tip"], "%Y-%m-%d %H:%M CT")
            target = dict(away=away, home=home, game_id=row.get("game_id"),
                          kickoff=tip.replace(tzinfo=ZoneInfo("America/Chicago")).isoformat())
        except (KeyError, ValueError, TypeError, AttributeError):
            fields["published_spplus_status"] = "INVALID_LEDGER_IDENTITY"
        else:
            for source in sources:
                try:
                    n = normalize(source, target, aliases)
                    if not isinstance(n["source_reference"], str) or not n["source_reference"].strip():
                        continue
                    matches.append(n)
                except (KeyError, ValueError, TypeError, AttributeError, OverflowError):
                    continue
            if len(matches) == 1:
                n = matches[0]
                fields.update(published_spplus_status="NORMALIZED_UNVERIFIED",
                              published_spplus_board_second_probability=n["board_second_win_probability"],
                              published_spplus_board_second_margin=n["board_second_projected_margin"],
                              published_spplus_winner=n["source_winner"],
                              published_spplus_source=n["source_reference"],
                              published_spplus_kickoff=n["source_kickoff"])
                fields["published_spplus_ml_ev_status"] = "UNSUPPORTED_MARKET"
                if row.get("market") == "Moneyline":
                    fields["published_spplus_ml_ev_status"] = "INVALID_PRICE_OR_SIDE"
                    try:
                        odds = float(row.get("odds"))
                    except (TypeError, ValueError):
                        odds = None
                    if (odds is not None and isfinite(odds) and abs(odds) >= 100
                            and odds == int(odds) and row.get("side") in ("Home", "Away")):
                        prob = (n["board_second_win_probability"] if row["side"] == "Home"
                                else 1 - n["board_second_win_probability"])
                        fields["published_spplus_ml_ev_research"] = prob * net_multiple(odds) - (1 - prob)
                        fields["published_spplus_ml_ev_status"] = "RETROSPECTIVE_UNVERIFIED"
            elif len(matches) > 1:
                fields["published_spplus_status"] = "AMBIGUOUS_PUBLISHED_MATCH"
                fields["published_spplus_ml_ev_status"] = "AMBIGUOUS_PUBLISHED_MATCH"
        output.append(dict(row) | fields)
    return output
