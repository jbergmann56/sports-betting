"""Reproduce the retrospective eight-date direct-line forecast comparison."""

import argparse
import csv
import math
import sys
import zipfile
from datetime import date
from pathlib import Path

from scipy.stats import poisson

from gambling.models.nhl import gs_lattice as lattice
from gambling.models.nhl import gs_v14_replay as v14

BOARD = Path(__file__).with_name("grand_salami_archived_total_line_comparison.csv")
BOARD_SHA = "9ce82abf2e4f06c9f7f147532531542c4b7caec51f00eb92869d19a3fddf0126"


def implied(price):
    odds = 100 if price == "EVEN" else int(price)
    return 100 / (100 + odds) if odds > 0 else -odds / (100 - odds)


def compare(package):
    history, _ = v14.load_verified(package)
    with zipfile.ZipFile(package) as archive:
        daily = v14.read_csv(archive.read("NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv"))
    sums = {date.fromisoformat(row["date"]): float(row["sum_individual_totals"])
            for row in daily if row["phase"] == "regular"}
    board = BOARD.read_bytes().replace(b"\r\n", b"\n")
    if v14.sha(board) != BOARD_SHA:
        raise ValueError("unexpected direct board snapshot")
    for row in v14.read_csv(board):
        if row["phase"] != "R":
            continue
        target = date.fromisoformat(row["slate_date"])
        cutoff = date(target.year - int(target.month < 7), 7, 1)
        train = [item for item in history if item[0] < cutoff]
        empirical = []
        for day, size, weight, residual in train:
            goals = sums[day] + residual
            if not goals.is_integer():
                raise ValueError("noninteger historical goals")
            empirical.append((size, sums[day], int(goals), weight))
        n = int(row["member_count"])
        line_sum = float(row["constituent_line_sum"])
        line = float(row["direct_total"])
        if line % 1 != 0.5:
            raise ValueError("this comparison is registered for half-goal contracts")
        old = v14.evaluate(train, n, line_sum, line)
        over = implied(row["over_price"])
        under = implied(row["under_price"])
        predictions = {"market_no_vig": (over / (over + under), under / (over + under), 0),
                       "V14_reference": (old["p_over"], old["p_under"], old["p_push"]),
                       "market_sum_Poisson": (poisson.sf(math.floor(line), line_sum),
                                              poisson.cdf(math.floor(line), line_sum), 0)}
        for method in ("split", "parity"):
            distribution = lattice.distribution(empirical, n, line_sum, method)
            predictions[method] = lattice.probabilities(distribution, line)
        for model, (over, under, push) in predictions.items():
            if min(over, under, push) < 0 or abs(over + under + push - 1) > 1e-12:
                raise ValueError("invalid probability mass")
            yield (target, row["aggregate_event_id"], model, len(train),
                   max(item[0] for item in train), n, line_sum, line,
                   f"{over:.9f}", f"{under:.9f}", f"{push:.9f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("date event_id model prior_regular_dates last_training_date games sum direct p_over p_under p_push".split())
    writer.writerows(compare(parser.parse_args().package))
