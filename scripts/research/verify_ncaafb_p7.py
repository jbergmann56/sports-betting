"""A scalar check on the archived P6 support, independent of the fitting and pricing paths."""
import csv
import hashlib
import json
import math


def check(p6, folder):
    model = (p6 / "model.json").read_bytes()
    if hashlib.sha256(model).hexdigest() != "916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461":
        raise ValueError("Incorrect model")
    support = json.loads(model)["support"]
    with (p6 / "research.csv").open(encoding="utf-8-sig") as f:
        original = {r["quote_id"]: r for r in csv.DictReader(f) if r["status"] == "SCORED_EV"}
    params = json.loads((folder / "calibration.json").read_bytes())["2026"]
    if set(params["train_years"]) != {2023, 2024, 2025}:
        raise ValueError("Wrong season split")
    b = params["beta"]
    checks = 0
    with (folder / "forward.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            prev = original.pop(r["quote_id"])
            for k in ("event_id", "espn_id", "market", "line", "side", "odds", "quote_as_of_utc",
                      "start_utc", "outcome_id", "raw_sha256"):
                if prev[k] != r[k]:
                    raise ValueError("Changed evidence")
            s, t = float(prev["strength_diff"]), float(prev["expected_points_input"])
            for bandwidth in (5, 7.5, 10):
                squares, total_weight = 0., 0.
                raw, cal = [0., 0., 0.], [0., 0., 0.]
                for _, _, _, x, y, margin, total in support:
                    weight = 0.
                    for sign in (1, -1):
                        w = math.exp(-((s-sign*x)**2 + (t-y)**2)/(2*bandwidth**2))
                        weight += w
                        m, z = sign*margin, total-55
                        tilt = (b[0]*s*m/300 + b[1]*(t-55)*z/200 + b[2]*z/20
                                + b[3]*m*m/400 + b[4]*z*z/400)
                        line = float(r["line"] or 0)
                        score = {"Away": m+line, "Home": -m+line, "Over": total-line,
                                 "Under": line-total}[r["side"]]
                        i = 0 if score > 0 else 1 if score < 0 else 2
                        raw[i] += w
                        cal[i] += w * math.exp(tilt)
                    total_weight += weight
                    squares += weight**2
                if total_weight**2 >= 30*squares:
                    break
            else:
                raise ValueError("No support")
            for name, weights in (("raw", raw), ("cal", cal)):
                win, loss, push = [v / sum(weights) for v in weights]
                price = float(r["odds"])
                multiple = price/100 if price > 0 else -100/price
                ev = multiple*win-loss
                full = max(0, ev/((win+loss)*multiple))
                for col, value in zip(("p_win", "p_loss", "p_push", "ev", "full_kelly", "adjusted_kelly"),
                                      (win, loss, push, ev, full, 0)):
                    if not math.isclose(float(r[name+"_"+col]), value, abs_tol=1e-10):
                        raise ValueError((col, r["quote_id"]))
            checks += 1
    if original or checks != 204:
        raise ValueError("Incomplete paired observation")
    return checks
