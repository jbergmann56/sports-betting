"""Score the independently preserved Dec. 20 NHL Plan A cohort.

Research only.  The input may contain private pricing/account fields; this
reader deliberately emits only probability forecasts, release identities,
chronology, official outcomes, and proper-score diagnostics.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from math import fsum, log
from pathlib import Path
from random import Random
from statistics import fmean

SOURCE_SHA256 = "1a769229851dd560602973bb02cf755a6e1b6d900c5e718a87625242b43fe927"
PRESERVED_UTC = "2026-12-20T13:55:25.918674+00:00"
FIRST_START_UTC = "2026-12-20T18:00:00+00:00"
SEED = 20261220

OUTCOMES = {
    "PHI @ BOS": (4, 1, "0576"),
    "TBL @ DET": (1, 4, "0578"),
    "LAK @ BUF": (2, 5, "0579"),
    "DAL @ WPG": (5, 3, "0580"),
    "NSH @ NJD": (3, 2, "0581"),
    "NYR @ NYI": (3, 4, "0582"),
    "ANA @ EDM": (2, 3, "0583"),
    "SEA @ COL": (4, 5, "0584"),
}

RELEASES = {
    "ML Day-0 Champion": "NHL-ML-DAY0-V1-2026-10-25",
    "PL Day-0 Champion": "NHL-PL-DAY0-V1-2026-10-25",
    "OU Day-0 Champion": "NHL-OU-DAY0-V1-2026-10-25",
    "ML Week 8 Structural": "Legacy SegmentChampion (research)",
    "PL Week 8 Structural": "Legacy SegmentChampion (research)",
    "OU Week 8 Structural": "Legacy SegmentChampion (research)",
    "OU V15 Conditional Count": "NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22",
}

PRIOR_SCORES = {
    "ML Day-0 Champion": (0.4239623849997585, 0.6140274063262612),
    "ML Week 8 Structural": (0.41561698102950145, 0.6047391779632203),
    "PL Day-0 Champion": (0.4833325868624657, 0.6761669249340116),
    "PL Week 8 Structural": (0.4765107835015849, 0.6694004437598854),
    "OU Day-0 Champion": (0.5583335668763086, 0.8690807391911697),
    "OU Week 8 Structural": (0.5553940727309826, 0.8460956279626075),
    "OU V15 Conditional Count": (0.5584692683629242, 0.8488649027971661),
}

PRIOR_GAMES_BY_DATE = {
    "2026-12-02": 3, "2026-12-03": 12, "2026-12-04": 4,
    "2026-12-05": 12, "2026-12-06": 6, "2026-12-07": 3,
    "2026-12-08": 10, "2026-12-11": 4, "2026-12-12": 13,
    "2026-12-13": 4, "2026-12-19": 8,
}

# Prior aggregate and leave-one-date-out paired deltas, Brier then log loss.
PRIOR_DELTAS = {
    "ML Week 8 Structural": {
        "delta": (-0.008345403970257233, -0.00928822836304049),
        "omit": {
            "2026-12-02": (-0.008692453964832899, -0.009672530324464038),
            "2026-12-03": (-0.005175263983065893, -0.005908915397638376),
            "2026-12-04": (-0.00904397766780746, -0.010070411037643473),
            "2026-12-05": (-0.005266952442993582, -0.005911145317869034),
            "2026-12-06": (-0.009373951739620552, -0.010370810024033094),
            "2026-12-07": (-0.007218751014325734, -0.007921441480026764),
            "2026-12-08": (-0.010429776597733009, -0.011601732606151407),
            "2026-12-11": (-0.009596227656397283, -0.01070424118411359),
            "2026-12-12": (-0.006422807969890126, -0.007070790537721715),
            "2026-12-13": (-0.00843700300870105, -0.009559161300517365),
            "2026-12-19": (-0.011677984760307292, -0.01286491147750476),
        },
    },
    "PL Week 8 Structural": {
        "delta": (-0.006821803360880924, -0.006766481174126029),
        "omit": {
            "2026-12-02": (-0.007366550395110909, -0.007343035992205278),
            "2026-12-03": (-0.006462599630810715, -0.00620627124666493),
            "2026-12-04": (-0.006218024803423286, -0.006135040628110977),
            "2026-12-05": (-0.005012377455407733, -0.004885951116024948),
            "2026-12-06": (-0.00638872582369686, -0.0063128152066968864),
            "2026-12-07": (-0.007292445822572194, -0.007331443943236062),
            "2026-12-08": (-0.008409292981542499, -0.008480716534685379),
            "2026-12-11": (-0.005608322565237823, -0.005493122460366935),
            "2026-12-12": (-0.008173640089427921, -0.008276774248884573),
            "2026-12-13": (-0.008984682394476282, -0.00908415632940871),
            "2026-12-19": (-0.0050382136680088814, -0.004781693386630041),
        },
    },
    "OU Week 8 Structural": {
        "delta": (-0.0029394941453259604, -0.022985111228562675),
        "omit": {
            "2026-12-02": (-0.005213915396671949, -0.027162215382006763),
            "2026-12-03": (-0.004126729291931089, -0.027187016948167716),
            "2026-12-04": (-0.00273152205445246, -0.02454937621943146),
            "2026-12-05": (-0.0021377660799830815, -0.024607666368658417),
            "2026-12-06": (-0.0009958992820027948, -0.020112357392697153),
            "2026-12-07": (-0.005330003310819855, -0.0266250279132509),
            "2026-12-08": (0.0031875575889871856, -0.017811654397281027),
            "2026-12-11": (-0.0038988612531589864, -0.0262107118985885),
            "2026-12-12": (-0.00975089367010819, -0.038145160575052614),
            "2026-12-13": (-0.00005039382772709173, -0.00037270372815036216),
            "2026-12-19": (-0.0014381892488965417, -0.021795557603723814),
        },
    },
    "OU V15 Conditional Count": {
        "delta": (0.00013570148661564557, -0.020215836394003567),
        "omit": {
            "2026-12-02": (0.00016539427903144495, -0.021959739091010868),
            "2026-12-03": (0.0021206447656787622, -0.020709111998023253),
            "2026-12-04": (-0.0010881189091363791, -0.02293600224809144),
            "2026-12-05": (-0.0049575315152182295, -0.02792926910379206),
            "2026-12-06": (0.00036973817587483953, -0.01920019789424067),
            "2026-12-07": (-0.000021963138064971456, -0.021670582501057682),
            "2026-12-08": (-0.006018542870512914, -0.02818848743843097),
            "2026-12-11": (0.0008324428915043635, -0.021533432370051914),
            "2026-12-12": (0.003678827366700253, -0.023884524479530385),
            "2026-12-13": (0.0036425060081704554, 0.00230289834519828),
            "2026-12-19": (0.0025420021616635114, -0.01840557430920837),
        },
    },
}

PRIOR_CONDITIONAL = {
    # Binary one-component Brier values were reported to six decimals.
    "OU Day-0 Champion": (0.247892, 0.6889359997247614),
    "OU Week 8 Structural": (0.248465, 0.6901362930725835),
    "OU V15 Conditional Count": (0.249748, 0.6925669851996272),
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def score(p: tuple[float, float, float], outcome: int) -> tuple[float, float]:
    require(len(p) == 3 and min(p) >= 0 and abs(fsum(p) - 1) < 1e-12, "probability triplet")
    require(p[outcome] > 0, "zero observed probability")
    return fsum((q - int(i == outcome)) ** 2 for i, q in enumerate(p)), -log(p[outcome])


def model_name(row: dict) -> str:
    return "Day-0 Champion" if row["model"] == "Day-0" else row["model"]


def canonical(row: dict, away: str) -> bool:
    if row["market"] == "OU":
        return row["selection"] == "Over"
    if row["market"] == "PL":
        return row["selection"].startswith(away + " ")
    return row["selection"] == away


def outcome_for(row: dict, away_goals: int, home_goals: int) -> int:
    if row["market"] == "ML":
        value = away_goals - home_goals
    elif row["market"] == "PL":
        value = away_goals + float(row["line"]) - home_goals
    else:
        value = away_goals + home_goals - float(row["line"])
    return 0 if value > 0 else 1 if value == 0 else 2


def reconstructed_date_sums(comparison: str, metric: int) -> dict[str, float]:
    prior = PRIOR_DELTAS[comparison]
    total = 80 * prior["delta"][metric]
    return {
        date: total - (80 - n) * prior["omit"][date][metric]
        for date, n in PRIOR_GAMES_BY_DATE.items()
    }


def uncertainty(comparison: str, current_rows: list[dict]) -> dict:
    dates = dict(PRIOR_GAMES_BY_DATE)
    dates["2026-12-20"] = 8
    result = {}
    for metric, idx in (("brier", 0), ("log_loss", 1)):
        sums = reconstructed_date_sums(comparison, idx)
        sums["2026-12-20"] = fsum(r[metric + "_delta"] for r in current_rows)
        all_dates = sorted(dates)
        total = fsum(sums.values())
        mean = total / sum(dates.values())
        rng = Random(SEED + idx)
        draws = []
        for _ in range(10000):
            sample = rng.choices(all_dates, k=len(all_dates))
            draws.append(fsum(sums[d] for d in sample) / sum(dates[d] for d in sample))
        draws.sort()
        omit = [(total - sums[d]) / (sum(dates.values()) - dates[d]) for d in all_dates]
        result[metric] = {
            "delta": mean,
            "nominal95": [draws[249], draws[9749]],
            "leave_one_date_out_range": [min(omit), max(omit)],
            "clusters": len(all_dates),
            "replicates": 10000,
        }
    return result


def analyze(path: Path) -> dict:
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == SOURCE_SHA256, "source hash")
    source = json.loads(raw)
    require(source["info"]["date"] == "2026-12-20", "date")
    require(source["info"]["history"].endswith("No same-day games."), "feature chronology")
    require(len(source["board"]) == 8 and len(source["all_rows"]) == 144, "source counts")

    board_games = {f'{g["away"]} @ {g["home"]}': g for g in source["board"]}
    require(set(board_games) == set(OUTCOMES), "game identity")
    require(min(g["start_utc"] for g in source["board"]) == FIRST_START_UTC.replace("+00:00", "Z"), "first start")

    rows = []
    seen = set()
    for row in source["all_rows"]:
        away, _ = row["game"].split(" @ ")
        if not canonical(row, away) or row["p_win"] is None:
            continue
        name = model_name(row)
        key = (row["game"], row["market"], name)
        require(key not in seen, "duplicate canonical forecast")
        seen.add(key)
        release_key = f'{row["market"]} {name}'
        require(row["release"] == RELEASES[release_key], "release identity")
        away_goals, home_goals, game_number = OUTCOMES[row["game"]]
        p = (float(row["p_win"]), float(row["p_push"]), 1 - float(row["p_win"]) - float(row["p_push"]))
        outcome = outcome_for(row, away_goals, home_goals)
        brier, log_loss = score(p, outcome)
        rows.append({
            "game": row["game"], "game_number": game_number, "market": row["market"],
            "model": name, "release": row["release"], "line": row["line"],
            "probabilities_win_push_loss": p, "outcome": ("win", "push", "loss")[outcome],
            "away_goals": away_goals, "home_goals": home_goals,
            "brier_3way": brier, "log_loss_3way": log_loss,
            "official_url": f"https://www.nhl.com/scores/htmlreports/20262027/GS020{game_number}.HTM",
        })
    require(len(rows) == 56, "supported canonical rows")

    current = {}
    augmented = {}
    for key in RELEASES:
        market, name = key.split(" ", 1)
        block = [r for r in rows if r["market"] == market and r["model"] == name]
        require(len(block) == 8, "model-market coverage")
        current[key] = {
            "n": 8,
            "brier_3way": fmean(r["brier_3way"] for r in block),
            "log_loss_3way": fmean(r["log_loss_3way"] for r in block),
        }
        prior = PRIOR_SCORES[key]
        augmented[key] = {
            "n": 88,
            "brier_3way": (80 * prior[0] + 8 * current[key]["brier_3way"]) / 88,
            "log_loss_3way": (80 * prior[1] + 8 * current[key]["log_loss_3way"]) / 88,
        }

    comparisons = {}
    for challenger in PRIOR_DELTAS:
        market = challenger.split(" ", 1)[0]
        baseline = f"{market} Day-0 Champion"
        challenge_rows = [r for r in rows if f'{r["market"]} {r["model"]}' == challenger]
        base_by_game = {r["game"]: r for r in rows if f'{r["market"]} {r["model"]}' == baseline}
        paired = []
        for row in challenge_rows:
            base = base_by_game[row["game"]]
            paired.append({
                "game": row["game"],
                "brier_delta": row["brier_3way"] - base["brier_3way"],
                "log_loss_delta": row["log_loss_3way"] - base["log_loss_3way"],
            })
        comparisons[challenger] = {
            "baseline": baseline,
            "current_date": {
                "n": 8,
                "brier_delta": fmean(r["brier_delta"] for r in paired),
                "log_loss_delta": fmean(r["log_loss_delta"] for r in paired),
            },
            "augmented": uncertainty(challenger, paired),
        }

    conditional = {}
    for name in ("Day-0 Champion", "Week 8 Structural", "V15 Conditional Count"):
        key = f"OU {name}"
        block = [r for r in rows if r["market"] == "OU" and r["model"] == name]
        require(all(r["outcome"] != "push" for r in block), "unexpected total push")
        losses = []
        for row in block:
            p_over, p_push, p_under = row["probabilities_win_push_loss"]
            q = p_over / (1 - p_push)
            y = int(row["outcome"] == "win")
            losses.append(((q - y) ** 2, -log(q if y else 1 - q)))
        cur = (fmean(x[0] for x in losses), fmean(x[1] for x in losses))
        old = PRIOR_CONDITIONAL[key]
        conditional[key] = {
            "current_n": 8, "current_binary_brier": cur[0], "current_log_loss": cur[1],
            "augmented_n": 82,
            "augmented_binary_brier": (74 * old[0] + 8 * cur[0]) / 82,
            "augmented_log_loss": (74 * old[1] + 8 * cur[1]) / 82,
            "prior_binary_brier_precision": "six decimals",
        }

    preserved = datetime.fromisoformat(PRESERVED_UTC)
    first = datetime.fromisoformat(FIRST_START_UTC)
    line_counts = {}
    for row in rows:
        if row["market"] == "OU" and row["model"] == "Day-0 Champion":
            k = str(row["line"])
            line_counts.setdefault(k, {"n": 0, "over": 0, "push": 0, "under": 0})
            line_counts[k]["n"] += 1
            outcome_key = {"win": "over", "push": "push", "loss": "under"}[row["outcome"]]
            line_counts[k][outcome_key] += 1

    return {
        "analysis_id": "nhl-plan-a-dec20-20261221",
        "classification": "independently preserved pregame cohort; prospective probability forecast evidence",
        "authority_effect": "none",
        "source": {
            "filename": path.name, "sha256": SOURCE_SHA256,
            "library_id": "libfile_1ef66cf79bb48191a38fa481d12d70ac",
            "preserved_utc": PRESERVED_UTC, "first_start_utc": FIRST_START_UTC,
            "lead_seconds": (first - preserved).total_seconds(),
            "history_cutoff": source["info"]["history"],
            "input_rows": 144, "supported_rows": 112, "canonical_scored_rows": 56,
            "private_fields_excluded": True,
        },
        "population": {
            "date": "2026-12-20", "games": 8, "markets": ["ML", "PL", "OU"],
            "included": sorted(OUTCOMES),
            "excluded": ["OTT @ CHI: absent from preserved export", "prices/EV/returns/account/cash", "unsupported V15 ML/PL"],
            "total_outcomes_over_push_under": [4, 0, 4],
            "totals_by_line": line_counts,
        },
        "releases": RELEASES,
        "official_outcomes": [
            {"game": game, "away_goals": vals[0], "home_goals": vals[1], "game_number": vals[2],
             "url": f"https://www.nhl.com/scores/htmlreports/20262027/GS020{vals[2]}.HTM"}
            for game, vals in OUTCOMES.items()
        ],
        "method": {
            "proper_scores": "mean summed three-state Brier and natural log loss; away-side canonical ML/PL and Over canonical OU",
            "conditional_totals": "push-normalized Over probability on decided totals; binary one-component Brier and log loss",
            "uncertainty": "paired whole-date bootstrap, 12 clusters, 10000 draws; historical date sums reconstructed exactly from prior aggregate and leave-one-date-out deltas",
            "baseline": "frozen 80-game, 11-date Plan A comparison",
        },
        "current_scores": current,
        "augmented_scores": augmented,
        "comparisons": comparisons,
        "conditional_totals": conditional,
        "rows": rows,
        "limitations": [
            "Only one new date and eight games; current-date movements can be noisy.",
            "The source export has saved-input-unverified prices, which are excluded from this analysis.",
            "The prior conditional Brier baseline was available only to six decimals.",
            "No PuckCast or MomentumNHL comparison is made because matched verified forecast provenance is unavailable.",
            "No pricing, return, CLV, tier, Kelly, cash-P&L, promotion, or production claim is supported.",
        ],
        "decision": "Advance A3.10 with the eligible Dec. 20 cohort; retain frozen authorities and keep Plan A active.",
    }

