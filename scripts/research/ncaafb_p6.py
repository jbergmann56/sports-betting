"""Phase 6 research only. Symmetric discrete analog distribution of final scores."""
import csv
import hashlib
import json
import math
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

from gambling.models.base import SCORED, ScoreRow
from gambling.scoring.pricing import price

VERSION = "NCAAFB_JOINT_ANALOG_P6_20261219_V1"
PIN = json.loads(Path(__file__).with_name("ncaafb_p6_inputs.json").read_bytes())
MODEL_SHA = "916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461"
TRAIN = (2015, 2016, 2017, 2018, 2019, 2021, 2022)
TEST = (2023, 2024, 2025)
SIDES = {"Moneyline": ("Away", "Home"), "Spread": ("Away", "Home"), "Total": ("Over", "Under")}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path, digest=None):
    if digest and sha(path) != digest:
        raise ValueError(f"Bad input digest {path}")
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def stamp(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if not t.tzinfo:
        raise ValueError("Missing timezone")
    return t


def ratings(games, cutoff):
    """Regress margin on team indicators with a fixed non-neutral field adjustment."""
    totals = defaultdict(list)
    ix = {t: i for i, t in enumerate(sorted({r[k] for r in games for k in ("a", "h")}))}
    x = np.zeros((len(games) + 1, len(ix)))
    y = np.zeros(len(x))
    x[-1] = 1
    for i, r in enumerate(games):
        if (r["completed"] != "True" or r["neutral_site"] not in ("True", "False")
                or stamp(r["start_date"]) + timedelta(hours=24) > cutoff):
            raise ValueError("Incomplete, late or invalid training game")
        a, h = r["a"], r["h"]
        ap, hp = float(r["away_points"]), float(r["home_points"])
        if not all(math.isfinite(s) and s >= 0 for s in (ap, hp)) or a == h or ap == hp:
            raise ValueError("Invalid final score")
        x[i, ix[a]], x[i, ix[h]] = 1, -1
        y[i] = ap - hp + (2.5 if r["neutral_site"] == "False" else 0)
        for team in (a, h):
            totals[team].append(ap + hp)
    beta, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank != len(ix):
        raise ValueError("Disconnected schedule")
    return {t: (beta[i], np.mean(totals[t])) for t, i in ix.items() if len(totals[t]) >= 3}


def inputs(table, a, h, neutral):
    if a not in table or h not in table or a == h or type(neutral) is not bool:
        raise ValueError("Missing team history or venue")
    strength = table[a][0] - table[h][0] - (0 if neutral else 2.5)
    points = (table[a][1] + table[h][1]) / 2
    return round(float(strength), 6), round(float(points), 6)


def sample(folder, train):
    source = "training.csv" if train else "holdout.csv"
    finals = {r["id"]: r for r in read(folder / source, PIN[source])}
    for year in TRAIN if train else TEST:
        name = f"schedule_{year}.csv"
        schedule = read(folder / name, PIN[name])
        for week in range(8, 17):
            target = [r for r in schedule if int(r["week"]) == week]
            if not target:
                continue
            cutoff = min(stamp(r["start_date"]) for r in target)
            prior = [r for r in schedule if int(r["week"]) < week and
                     stamp(r["start_date"]) + timedelta(hours=24) <= cutoff]
            table = ratings(prior, cutoff)
            for r in target:
                if r["neutral_site"] not in ("True", "False"):
                    raise ValueError("Venue unknown")
                s, t = inputs(table, r["a"], r["h"], r["neutral_site"] == "True")
                if week == 16:
                    game = finals.pop(r["game_id"])
                    if int(game["year"]) != year or r["away_points"] or r["home_points"]:
                        raise ValueError("Postseason target leakage")
                    margin, total = int(game["margin"]), int(game["total"])
                else:
                    ap, hp = int(float(r["away_points"])), int(float(r["home_points"]))
                    margin, total = ap - hp, ap + hp
                if not margin or abs(margin) > total or (margin + total) % 2:
                    raise ValueError("Invalid game")
                yield year, week, r["game_id"], s, t, margin, total
    if finals:
        raise ValueError("Unmatched results")


def freeze(folder):
    rows = list(sample(folder, True))
    return json.dumps(dict(release=VERSION, production="NO", bandwidth=[5, 5],
                           scales=[1, 1.5, 2], min_games=30,
                           support=rows), separators=(",", ":")).encode()


class Model:
    def __init__(self, blob):
        if hashlib.sha256(blob).hexdigest() != MODEL_SHA:
            raise ValueError("Unrecognized research release")
        p = json.loads(blob)
        self.bw = p["bandwidth"]
        self.scales, self.minimum = p["scales"], p["min_games"]
        data = np.array([r[3:] for r in p["support"]], dtype=float)
        # Both orders represent a single physical game. Reflect margin and strength together.
        self.strength, self.points, self.margin, self.total = np.vstack(
            [data, data * [-1, 1, -1, 1]]).T

    def weights(self, strength, points):
        d = ((self.strength - strength) / self.bw[0]) ** 2 + ((self.points - points) / self.bw[1]) ** 2
        for scale in self.scales:
            w = np.exp(-0.5 * d / scale**2)
            if not np.isfinite(w.sum()) or w.sum() <= 0:
                continue
            w /= w.sum()
            ess = 1 / np.square(w.reshape(2, -1).sum(axis=0)).sum()
            if ess >= self.minimum:
                return w, float(ess)
        raise ValueError("Insufficient effective sample")

    def probability(self, weights, market, side, line):
        if market not in SIDES or side not in SIDES[market]:
            raise ValueError("Unknown contract")
        if market == "Moneyline":
            if line is not None:
                raise ValueError("Unexpected line")
            edge = self.margin
        else:
            if line is None or not math.isfinite(line) or not float(line * 2).is_integer():
                raise ValueError("Invalid line")
            if market == "Total":
                edge = self.total - line
            else:
                edge = self.margin
        if side in ("Under", "Home"):
            edge = -edge
        if market == "Spread":
            edge = edge + line
        win, push, loss = (float(weights[x].sum()) for x in (edge > 0, edge == 0, edge < 0))
        possible = line is not None and float(line).is_integer() and line != 0
        if min(win, loss) <= 0 or (possible and push <= 0) or not math.isclose(win + push + loss, 1):
            raise ValueError("Unsupported tail or push")
        return win, push, loss


def priced(prob, odds, quote_id):
    if not quote_id or not math.isfinite(odds) or abs(odds) < 100:
        raise ValueError("Invalid quote")
    win, push, loss = prob
    return price(ScoreRow(VERSION, quote_id, SCORED, p_win=win, p_push=push, p_loss=loss), odds)
