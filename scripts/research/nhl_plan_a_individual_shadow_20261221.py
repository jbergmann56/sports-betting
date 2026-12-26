"""Read-only A4 forecast diagnostic. No parameter updates or sizing."""
import hashlib
import json
import math
from collections import Counter
from datetime import datetime
from pathlib import Path
from statistics import mean

import numpy as np

BASE = Path(__file__).resolve().parents[2] / 'docs/research/results'
PANEL = BASE / '2026-12-21-nhl-plan-a-individual-shadow-panel.json'
PIN = 'b06724870c0ca4e9947879abe1d1720169b0b7ef92c04d3d1459569ce5c129e1'
H, A = np.indices((24, 24))
DAYS = {'2026-10-29': 11, '2026-10-30': 3, '2026-10-31': 10}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read_panel():
    raw = PANEL.read_bytes()
    check(hashlib.sha256(raw).hexdigest() == PIN, 'input digest')
    return json.loads(raw)


def validate(data):
    games = data['games']
    freeze = data['freeze']
    check(freeze['posterior_input_date_cutoff'] == '2026-10-28'
          and data['fit']['fit_games'] == 14 and data['fit']['prior_scale'] == 1
          and freeze['adjusted_kelly_certified'] is False, 'release')
    check(Counter(g['date'] for g in games) == DAYS, 'coverage')
    seen, issued = set(), Counter()
    for g in games:
        key = g['date'], g['game']
        check(key not in seen, 'repeated game')
        seen.add(key)
        d = data['dates'][g['date']]
        start = datetime.fromisoformat(g['start'])
        first = datetime.fromisoformat(d['first'])
        check(datetime.fromisoformat(d['registered']) < first <= start
              and datetime.fromisoformat(freeze['registered_at_utc']) < first
              and d['max_side_error'] < 3e-6, 'chronology or parity')
        away, home = g['game'].split('@')
        a, h = g['final']
        check(all(type(v) is int and 0 <= v < 24 for v in (a, h)) and a != h, 'final')
        check(set(g['markets']) == {'ML', 'PL', 'OU'}, 'market coverage')
        for market, t in g['markets'].items():
            side, line = t['side'], t['line']
            check((market == 'ML' and side == home and line == 0)
                  or (market == 'PL' and side in (home+' -1.5', away+' -1.5') and line == -1.5)
                  or (market == 'OU' and side == 'Under' and line in (5.5, 6, 6.5, 7)), 'identity')
            if 'issued' in t:
                check(g['date'] == '2026-10-29', 'retrospective label')
                issued[market] += 1
            for name in ('day0', 'anchor', 'issued'):
                if name == 'issued' and name not in t:
                    continue
                win, push = t[name]
                check(0 < win < 1 and push >= 0 and win + push < 1
                      and (push > 0) == (market == 'OU' and line % 1 == 0), 'probability')
    check(issued == {'PL': 10, 'OU': 4}, 'selected coverage')


def reference(g, d):
    """Original 0..22 regulation grid, plus one OT or empty-net goal."""
    def pmf(lam):
        return np.array([math.exp(-lam)*lam**i/math.factorial(i) for i in range(23)])
    reg = np.outer(pmf(g['reg_home']), pmf(g['reg_away']))
    result = np.zeros((24, 24))
    for (h, a), p in np.ndenumerate(reg / reg.sum()):
        if h == a:
            result[h+1, a] += p*g['tie_home']
            result[h, a+1] += p*(1-g['tie_home'])
        elif abs(h-a) == 1:
            chance = d['en_home' if h > a else 'en_away']
            result[h+(h > a), a+(a > h)] += p*chance
            result[h, a] += p*(1-chance)
        else:
            result[h, a] += p
    check(abs(result.sum()-1) < 1e-12 and abs(((H+A)*result).sum()-g['mu']) < 3e-6, 'mean')
    return result


def nodes(fit, order):
    x, w = np.polynomial.hermite_e.hermegauss(order)
    grid = np.stack(np.meshgrid(x, x, x, indexing='ij'), axis=-1).reshape(-1, 3)
    mass = np.einsum('i,j,k->ijk', w, w, w).ravel()
    return grid @ np.linalg.cholesky(fit['covariance']).T + fit['map'], mass/mass.sum()


def integrate(g, base, beta):
    features = np.stack((H > A, abs(H-A) >= 2, (H+A-g['mu'])/math.sqrt(g['mu'])), axis=-1)
    prob = np.exp(beta @ features.reshape(-1, 3).T)*base.ravel()
    return prob/prob.sum(axis=1, keepdims=True)


def difference(market, t, home, h, a):
    if market == 'OU':
        return t['line']-h-a
    return (h-a if t['side'].split()[0] == home else a-h)+t['line']


def score(pair, outcome):
    win, push = pair
    p = (win, push, 1-win-push)
    return (sum((v-(i == outcome))**2 for i, v in enumerate(p)), -math.log(p[outcome]))


def compare(rows, model):
    names = ('day0', 'anchor', model)
    losses = [{n: score(r[n], r['y']) for n in names} for r in rows]
    out = dict(games=len(rows), wins=sum(r['y'] == 0 for r in rows),
               pushes=sum(r['y'] == 1 for r in rows),
               mean_win={n: mean(r[n][0] for r in rows) for n in names})
    if all(r['market'] == 'OU' for r in rows):
        # Sum of the two contributions equals the three-state log loss.
        out['push_log'] = {n: mean(-math.log(r[n][1] if r['y'] == 1 else 1-r[n][1])
                                   for r in rows) for n in names}
        out['direction_contribution'] = {
            n: mean(0 if r['y'] == 1 else score(r[n], r['y'])[1]+math.log(1-r[n][1])
                    for r in rows) for n in names}
    for i, metric in enumerate(('brier', 'log_loss')):
        delta = [s[model][i]-s['anchor'][i] for s in losses]
        omit = [mean(x for j, x in enumerate(delta) if j != k) for k in range(len(rows))]
        stats = {n: mean(s[n][i] for s in losses) for n in names}
        stats.update(delta=mean(delta), omit_game=[min(omit), max(omit)])
        if len(set(r['date'] for r in rows)) > 1:
            stats['omit_date'] = {d: mean(v for r, v in zip(rows, delta) if r['date'] != d)
                                  for d in sorted(set(r['date'] for r in rows))}
        out[metric] = stats
    return out


def analyze(data, order=11):
    validate(data)
    beta, weights = nodes(data['fit'], order)
    rows, errors, slates = [], [], {}
    for g in data['games']:
        a, h = g['final']
        base = reference(g, data)
        conditional = integrate(g, base, beta)
        marginal = (weights @ conditional).reshape(24, 24)
        slate = slates.setdefault(g['date'], [])
        slate.append((base[h, a], marginal[h, a], conditional[:, h*24+a]))
        for market, t in g['markets'].items():
            home = g['game'].split('@')[1]
            grid = difference(market, t, home, H, A)
            margin = difference(market, t, home, h, a)
            check(np.max(np.abs([base[grid > 0].sum()-t['anchor'][0],
                                 base[grid == 0].sum()-t['anchor'][1]])) < 3e-6, 'anchor')
            integrated = [float(marginal[grid > 0].sum()), float(marginal[grid == 0].sum())]
            if 'issued' in t:
                errors.append(abs(integrated[0]-t['issued'][0]))
            rows.append(dict(t, date=g['date'], market=market, integrated=integrated,
                             y=0 if margin > 0 else 1 if margin == 0 else 2))
    out = dict(panel_sha256=PIN, order=order, games=len(data['games']),
               selected_games=sum(any('issued' in x for x in g['markets'].values())
                                  for g in data['games']),
               mean_abs_simulation_gap=mean(errors), max_abs_simulation_gap=max(errors),
               issued={}, retrospective={}, exact_scores={})
    for m in ('PL', 'OU', 'ML'):
        group = [r for r in rows if r['market'] == m]
        issued = [r for r in group if 'issued' in r]
        if issued:
            out['issued'][m] = compare(issued, 'issued')
            out['retrospective']['selected_'+m] = compare(issued, 'integrated')
        out['retrospective'][m] = compare(group, 'integrated')
        if m == 'OU':
            for line in sorted(set(r['line'] for r in group)):
                cell = [r for r in group if r['line'] == line]
                out['retrospective'][str(line)] = compare(cell, 'integrated') if len(cell)>1 else dict(games=1)
    for date, group in slates.items():
        anchor, marginal, conditionals = zip(*group)
        out['exact_scores'][date] = dict(games=len(group), anchor=-sum(map(math.log, anchor)),
            independent=-sum(map(math.log, marginal)),
            shared=-math.log(weights @ np.prod(conditionals, axis=0)))
    return out
