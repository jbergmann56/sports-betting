"""Synthetic research-only contracts for physical game and CT calendar audits."""
from datetime import datetime, timezone
from itertools import combinations
from zoneinfo import ZoneInfo
import unittest

CT = ZoneInfo('America/Chicago')


def identity(row):
    sport, game = row['sport'], row['game_id']
    if not isinstance(sport, str) or not sport or sport != sport.strip():
        raise ValueError('invalid sport namespace')
    if not isinstance(game, str) or not game.isascii() or not game.isdecimal():
        raise ValueError('invalid physical game identity')
    return sport, game


def overlap(cohorts):
    sets = {name: {identity(row) for row in rows} for name, rows in cohorts.items()}
    return (sum(map(len, sets.values())), len(set().union(*sets.values())),
            {(a, b): len(sets[a] & sets[b]) for a, b in combinations(sorted(sets), 2)})


def calendar(rows):
    starts = {}
    for row in rows:
        key = identity(row)
        stamp = datetime.fromisoformat(row['kickoff'])
        if stamp.tzinfo is None or stamp.utcoffset() is None:
            raise ValueError('kickoff must have an offset')
        utc = stamp.astimezone(timezone.utc)
        if key in starts and starts[key] != utc:
            raise ValueError('conflicting kickoff for physical game')
        starts[key] = utc
    local = {key: stamp.astimezone(CT).date() for key, stamp in starts.items()}
    utc = {key: stamp.date() for key, stamp in starts.items()}
    return len(starts), len(set(utc.values())), len(set(local.values())), sum(utc[k] != local[k] for k in starts)


def row(game, kickoff='2026-12-27T23:00:00+00:00', sport='fixture'):
    return dict(sport=sport, game_id=game, kickoff=kickoff)


class CohortCalendarTests(unittest.TestCase):
    def test_all_pairwise_intersections_and_union(self):
        data = {'a': [row('1'), row('2'), row('2')], 'b': [row('2'), row('3')], 'c': [row('4')]}
        self.assertEqual(overlap(data), (5, 4, {('a', 'b'): 1, ('a', 'c'): 0, ('b', 'c'): 0}))

    def test_triple_overlap_counts_excess_appearances(self):
        self.assertEqual(overlap({k: [row('1')] for k in 'abc'}), (3, 1, {('a', 'b'): 1, ('a', 'c'): 1, ('b', 'c'): 1}))

    def test_sport_namespace(self):
        self.assertEqual(overlap({'a': [row('1', sport='a')], 'b': [row('1', sport='b')]}), (2, 2, {('a', 'b'): 0}))

    def test_empty(self):
        self.assertEqual(overlap({}), (0, 0, {}))
        self.assertEqual(calendar([]), (0, 0, 0, 0))

    def test_invalid_identity(self):
        for bad in ('', ' 1', '1.0', '１', None, 1):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                identity(row(bad))

    def test_midnight_utc_split(self):
        self.assertEqual(calendar([row('1'), row('2', '2026-12-28T01:00:00Z')]), (2, 2, 1, 1))

    def test_midnight_ct_boundary(self):
        self.assertEqual(calendar([row('1', '2026-12-28T05:59:59Z'), row('2', '2026-12-28T06:00:00Z')]), (2, 1, 2, 1))

    def test_summer_offset(self):
        self.assertEqual(calendar([row('1', '2026-07-01T04:59:59Z'), row('2', '2026-07-01T05:00:00Z')]), (2, 1, 2, 1))

    def test_fall_back_distinct_instants(self):
        self.assertEqual(calendar([row('1', '2026-11-01T01:30:00-05:00'), row('2', '2026-11-01T01:30:00-06:00')]), (2, 1, 1, 0))

    def test_equivalent_offset_dedup(self):
        self.assertEqual(calendar([row('1'), row('1', '2026-12-27T17:00:00-06:00')]), (1, 1, 1, 0))

    def test_conflicting_instant_rejected(self):
        with self.assertRaises(ValueError):
            calendar([row('1'), row('1', '2026-12-27T23:01:00Z')])

    def test_naive_rejected(self):
        with self.assertRaises(ValueError):
            calendar([row('1', '2026-12-27T23:00:00')])


if __name__ == '__main__':
    unittest.main(verbosity=2)
