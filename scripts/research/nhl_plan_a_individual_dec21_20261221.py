"""A3.11/12. A fixed checkpoint of the December 21 slate, no interim totals tests."""
import csv
import hashlib
import json
import math
from collections import Counter
from datetime import datetime
from pathlib import Path
from statistics import mean

PIN = '21a5dd1e36f8e7c96a5e83d965ad638986827429'
FILES = {
    '2026-12-21-nhl-native-first-pairs.json': '111b1042cb74951109b93f6b0607e4971dd5e28f230804c64cf48616b25b7733',
    'dec21_native_totals_schedule.csv': '7e1ecff2f75fa9bf352850d1911ad80cc9d8c7e348b8f50b4c027a53a27e380e',
    'puckcast_dec21_gameday_ml.csv': 'a5c303a2f9f59d6401dc2279528ecbee6cda27517e1d4871c9f5ebd50fbd4509',
    'puckcast_dec21_early_ml.csv': 'a5c303a2f9f59d6401dc2279528ecbee6cda27517e1d4871c9f5ebd50fbd4509',
    'momentum_dec21_pregame.csv': '577f63cd060af6d6a9c26ffca6179a096cd0a2343c9f2ed08c4d44f4231982be',
}
SOURCE = '90c858de79148190e878cc695bb3679001449281733b08b6a19c960da17c7ad6'
START = dict(zip(map(str, range(2026020585, 2026020590)), [
    '2026-12-21T19:08:00Z', '2026-12-22T00:09:00Z', '2026-12-22T00:08:00Z',
    '2026-12-22T02:12:00Z', '2026-12-22T03:08:00Z']))
# Scores in away/home order. Strictly limited to linked official decisions at PIN.
FINALS = {'2026020585': ('WSH @ TOR', 3, 0, 'FINAL'),
          '2026020586': ('STL @ FLA', 7, 5, 'FINAL'),
          '2026020587': ('CBJ @ PHI', 4, 3, 'FINAL')}
LEAD = 'Legacy SegmentChampion (research)'
V15 = 'NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22'


def check(ok, label):
    if not ok:
        raise ValueError(label)


def inputs(folder):
    files = []
    for name, sha in FILES.items():
        data = (Path(folder) / name).read_bytes()
        check(hashlib.sha256(data).hexdigest() == sha, name)
        files.append(json.loads(data) if name.endswith('.json')
                     else list(csv.DictReader(data.decode().splitlines())))
    native, games, pc, early, momentum = files
    check(pc == early, 'publisher edition mismatch')
    return native, games, pc, momentum


def summarize(group):
    out = {}
    for model in group[0]['forecasts']:
        result = {}
        for index, metric in enumerate(('binary_brier', 'log_loss')):
            def loss(r, key):
                p = r['forecasts'][key]
                prob = p if r['event'] else 1-p
                return (1-prob)**2 if index == 0 else -math.log(prob)
            values = [loss(r, model) for r in group]
            differences = [v-loss(r, 'week8') for v, r in zip(values, group)]
            omitted = [mean(val for j, val in enumerate(differences) if j != i)
                       for i in range(len(group))]
            result[metric] = dict(value=mean(values), delta_vs_week8=mean(differences),
                                  omit_one=[min(omitted), max(omitted)])
        out[model] = result
    return out


def evaluate(native, games, pc, momentum, finals=FINALS):
    stamp = datetime.fromisoformat(native['source']['timestamp'])
    check(native['source']['sha256'] == SOURCE and native['cutoff_exclusive'] == '2026-12-21'
          and native['prior_finals'] == 584 and native['source']['timestamp']
          == '2026-12-21T16:04:29.373357Z', 'snapshot')
    check(set(finals) == set(FINALS), 'fixed disposition set')
    for collection in (games, pc, momentum):
        check(Counter(r['game_id'] for r in collection) == Counter(START.keys()), 'schedule')
    check(len(native['rows']) == 35, 'coverage')
    pairs, events = [], {'ML': [], 'PL': []}
    for g in games:
        code, away, home = g['game_id'], g['away'], g['home']
        name = away+' @ '+home
        start = datetime.fromisoformat(START[code])
        check(stamp < datetime.fromisoformat(g['scheduled_start_utc']) <= start, 'late')
        external = {}
        for publisher, rows, time in [('PuckCast', pc, '15:08'), ('MomentumNHL', momentum, '08:00')]:
            r, = [r for r in rows if r['game_id'] == code]
            check((r['away'], r['home'], r['start_utc']) == (away, home, g['scheduled_start_utc'])
                  and datetime.fromisoformat('2026-12-21T'+time+':00Z') < start, 'publisher')
            p = float(r['p_away'])
            check(0 < p < 1 and abs(p+float(r['p_home'])-1) < 1e-10, 'publisher vector')
            external[publisher] = p
        if code in finals:
            match, a, h, status = finals[code]
            check(match == name and status == 'FINAL' and a != h and min(a, h) >= 0
                  and finals[code] == FINALS[code], 'unverified final')
        for market in ('ML', 'PL', 'OU'):
            day = 'NHL-'+market+'-DAY0-V1-2026-10-25'
            releases = {day, LEAD, V15} if market == 'OU' else {day, LEAD}
            group = [r for r in native['rows'] if r['id'] == code and r['market'] == market]
            check(Counter(r['release'] for r in group) == Counter(releases), 'pair uniqueness')
            line = group[0]['line']
            check((market == 'OU' and line == (6 if code == '2026020587' else 6.5))
                  or (market == 'ML' and line is None)
                  or (market == 'PL' and line in (1.5, -1.5)), 'line')
            selection = {'ML': away, 'PL': f'{away} {line:+}' if line else '', 'OU': 'Over'}[market]
            for r in group:
                check((r['match'], r['selection'], r['scheduled_utc'], r['line'])
                      == (name, selection, g['scheduled_start_utc'], line), 'identity')
                v = r['win_push_loss']
                check(len(v) == 3 and all(0 <= x <= 1 for x in v) and abs(sum(v)-1) < 1e-10
                      and (v[1] > 0) == (market == 'OU' and line == 6), 'vector')
            if market == 'OU':
                pairs.append(dict(game_id=code, game=name, actual_start_minute=START[code],
                                  total=line, push_possible=(line == 6),
                                  final_away_home=[a,h] if code in finals else None))
            elif code in finals:
                by = {r['release']: r['win_push_loss'][0] for r in group}
                forecasts = dict(week8=by[LEAD], day0=by[day])
                if market == 'ML':
                    forecasts.update(external)
                events[market].append(dict(game_id=code, event=a-h+(line or 0)>0,
                                           selection=selection, forecasts=forecasts))
    return dict(source_commit=PIN, sha256=FILES, snapshot=SOURCE, pairs=pairs, events=events,
                scores={k: summarize(v) for k,v in events.items()})
