"""Match native and delivered Week 8 contracts before paired outcome scoring."""
import math


def paired_contracts(week8, display, day0, results, date):
    paired = []
    for row in week8:
        market = row["family"]
        if market not in ("PL", "OU"):
            continue
        away, home = row["matchup"].split(" @ ")
        line = float(row["handicap"])
        side = row["selection"]
        label = f"{side} {line:+g}" if market == "PL" else side
        [shown] = [s for s in display if (s["game"], s["market"], s["selection"]) ==
                   (row["matchup"], market, label)]
        assert float(shown["line"]) == line and shown["forecast_version"] == row["model"]
        native = tuple(float(row["probability_" + field]) for field in ("win", "lose", "push"))
        assert abs(native[0] - float(shown["p_win"])) < 1e-12
        assert abs(native[2] - float(shown["p_push"])) < 1e-12
        opposite = away if side == home else home
        if market == "OU":
            opposite = "Over" if side == "Under" else "Under"
        [other] = [s for s in week8 if (s["event_id"], s["family"], s["selection"]) ==
                   (row["event_id"], market, opposite)]
        assert float(other["handicap"]) == (-line if market == "PL" else line)
        assert abs(native[1] - float(other["probability_win"])) < 1e-12
        assert abs(native[2] - float(other["probability_push"])) < 1e-12
        if side != (home if market == "PL" else "Over"):
            continue
        [ref] = [s for s in day0 if (s["game_id"], s["date"], s["market"], s["selection"], s["model"]) ==
                 (row["event_id"], date, market, label, f"NHL-{market}-DAY0-V1-2026-10-25")]
        assert float(ref["line"]) == line
        baseline = tuple(float(ref["model_p_" + field]) for field in ("win", "loss", "push"))
        [final] = [s for s in results if (s["date"], s["away"], s["home"]) == (date, away, home)]
        assert final["source"] == "https://api-web.nhle.com/v1/score/" + date
        h, a = int(final["home_goals"]), int(final["away_goals"])
        margin = h - a + line if market == "PL" else h + a - line
        outcome = 2 if margin == 0 else int(margin < 0)
        metrics = []
        for vector in (native, baseline):
            assert abs(sum(vector)-1) < 1e-8 and all(0 <= p <= 1 for p in vector)
            if not line.is_integer():
                assert vector[2] == 0
            metrics.extend((sum((p - (i == outcome))**2 for i, p in enumerate(vector)),
                            -math.log(vector[outcome])))
        paired.append((date, row["event_id"], market, outcome, *metrics))
    return paired
