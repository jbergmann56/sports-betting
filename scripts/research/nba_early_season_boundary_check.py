"""Research-only synthetic replay of frozen NBA early-season feature state.

check() accepts source bytes, reads/writes no files, and never runs prediction,
market, account or output code. Only hash-pinned state/feature AST is evaluated.
"""
import ast
import collections
import datetime
import hashlib
import math
import statistics

PINS = {
    'r3': 'd416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e',
    'r4': '774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864',
}
COUNTS = (0, 1, 5, 10, 20, 25)
TOLERANCE = 1e-10


def _program(raw, model):
    if hashlib.sha256(raw).hexdigest() != PINS[model]:
        raise ValueError('Frozen core pin mismatch')
    tree = ast.parse(raw.decode('utf-8'))
    wanted = {'newteam', 'fallback', 'snapshot', 'makefeature'}
    definitions = [n for n in tree.body
                   if isinstance(n, ast.FunctionDef) and n.name in wanted]
    if {n.name for n in definitions} != wanted:
        raise ValueError('Missing frozen feature definitions')
    # The inspected, contiguous state block begins at bydate and ends before
    # predict(). No source imports, quote loop, prediction or write code runs.
    start = next(i for i, n in enumerate(tree.body)
                 if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'bydate'
                         for t in n.targets))
    stop = next(i for i, n in enumerate(tree.body)
                if isinstance(n, ast.FunctionDef) and n.name == 'predict')
    state = tree.body[start:stop]
    if len(state) != 3 or not isinstance(state[0], ast.Assign) or not all(
            isinstance(n, ast.For) for n in state[1:]):
        raise ValueError('Unexpected frozen history block')
    return compile(ast.Module(body=definitions + state, type_ignores=[]),
                   '<hash-pinned-frozen-state>', 'exec')


def _replay(program, history, target):
    if any(datetime.date.fromisoformat(g['date']) >= target for g in history):
        raise ValueError('History must precede target date')
    # newteam is needed before executing the history loop. The factory has the
    # same inspected state fields as the frozen newteam function; the compiled
    # definition replaces this callable before history is processed.
    namespace = {'collections': collections, 'datetime': datetime,
                 'statistics': statistics, 'hist': history,
                 'season': None, 'league_totals': []}
    namespace['teams'] = collections.defaultdict(lambda: namespace['newteam']())
    exec(program, namespace)
    return namespace['makefeature']('H', 'A', target)


def _history(n):
    out = []
    for i in range(3):
        out.append({'game_key': 'prior-' + str(i),
                    'date': str(datetime.date(2026, 4, 1) + datetime.timedelta(days=3*i)),
                    'season': '2025-26', 'home': 'H', 'away': 'A',
                    'home_score': 110, 'away_score': 105})
    for i in range(n):
        out.append({'game_key': 'current-' + str(i),
                    'date': str(datetime.date(2026, 10, 1) + datetime.timedelta(days=3*i)),
                    'season': '2026-27', 'home': 'H', 'away': 'A',
                    'home_score': 102, 'away_score': 100})
    return out, datetime.date(2026, 10, 1) + datetime.timedelta(days=3*n)


def _expected(n, model, cold=False, reset_observed=False):
    # Independent closed forms: prior margin H-A=10, current margin H-A=4.
    # EWMA recurrence alpha=.1, with R3 seeds +/-5 and R4 seeds zero.
    f = {'prior_margin_diff_home': 0. if cold else 10.,
         'cum_margin_diff_home': 0. if cold else (4. if n else (10. if model == 'r3' else 0.)),
         'ewma_margin_diff_home': 0. if cold else 4*(1-.9**n) + (10*.9**n if model == 'r3' else 0.),
         'margin5_diff_home': 0. if cold else (4. if n else 10.),
         'margin10_diff_home': 0. if cold else (4. if n else 10.),
         'rest_diff_home': 0., 'b2b_diff_home': 0.,
         'three4_diff_home': 0., 'four6_diff_home': 0.,
         'season_stage': float(n),
         'league_avg_total': 202. if n else 220.}
    for side in ('home', 'away'):
        rest = 3. if cold or (not n and model == 'r3') else (2. if n else 7.)
        f[side+'_rest'] = rest
        for k in ('b2b', '3in4', '4in6'):
            f[side+'_'+k] = 0.
        pf, pa = ((102., 100.) if side == 'home' else (100., 102.)) if n else (
            (110., 105.) if side == 'home' else (105., 110.))
        if cold:
            pf, pa = 112.4, 112.
        for window in (5, 10):
            f[side+'_pf'+str(window)] = pf
            f[side+'_pa'+str(window)] = pa
    if n == 0 and not cold and not reset_observed:
        # No new-season history row exists: the frozen loop has not reset.
        f.update(prior_margin_diff_home=0., cum_margin_diff_home=10.,
                 ewma_margin_diff_home=10*(1-.9**3), season_stage=3.,
                 league_avg_total=215., home_rest=7., away_rest=7.)
    elif reset_observed:
        # One neutral C-D result starts the league season; H/A remain at zero.
        f['league_avg_total'] = 200.
    return f


def _verify(actual, expected):
    if set(actual) - {'elo_diff_home'} != set(expected):
        raise AssertionError('Unexpected feature coverage')
    residuals = [abs(float(actual[k])-v) for k, v in expected.items()]
    if any(not math.isfinite(x) or x > TOLERANCE for x in residuals):
        raise AssertionError('Analytical feature mismatch')
    return len(residuals), max(residuals)


def check(sources):
    if set(sources) != set(PINS):
        raise ValueError('Both frozen cores are required')
    programs = {m: _program(sources[m], m) for m in PINS}
    rows, checks, maximum = [], 0, 0.
    initial_mismatches = {}
    for n in COUNTS:
        history, target = _history(n)
        features = {}
        for model in PINS:
            actual = _replay(programs[model], history, target)
            if n == 0:
                assumed = _expected(0, model, reset_observed=True)
                assumed['league_avg_total'] = 220.
                initial_mismatches[model] = {
                    k: {'forecast_date_reset_assumption': value, 'frozen_actual': actual[k]}
                    for k, value in assumed.items()
                    if abs(actual[k]-value) > TOLERANCE}
            count, residual = _verify(actual, _expected(n, model))
            checks += count
            maximum = max(maximum, residual)
            if actual != _replay(programs[model], history, target):
                raise AssertionError('Replay not deterministic')
            features[model] = actual
        gap = features['r3']['ewma_margin_diff_home']-features['r4']['ewma_margin_diff_home']
        if abs(gap-(10*.9**n if n else 0.)) > TOLERANCE:
            raise AssertionError('EWMA decay mismatch')
        rows.append({'current_games_per_team': n, 'synthetic_target_date': str(target),
                     'r3_cumulative_margin_difference': features['r3']['cum_margin_diff_home'],
                     'r4_cumulative_margin_difference': features['r4']['cum_margin_diff_home'],
                     'r3_ewma_margin_difference': features['r3']['ewma_margin_diff_home'],
                     'r4_ewma_margin_difference': features['r4']['ewma_margin_diff_home'],
                     'r3_minus_r4_ewma': gap,
                     'rolling5_and_10_margin_difference': features['r3']['margin5_diff_home'],
                     'r3_individual_rest': features['r3']['home_rest'],
                     'r4_individual_rest': features['r4']['home_rest']})
    triggered = {}
    history, _ = _history(0)
    history.append({'game_key': 'other-current-0', 'date': '2026-10-01',
                    'season': '2026-27', 'home': 'C', 'away': 'D',
                    'home_score': 101, 'away_score': 99})
    for model in PINS:
        actual = _replay(programs[model], history, datetime.date(2026, 10, 4))
        count, residual = _verify(actual, _expected(0, model, reset_observed=True))
        checks += count
        maximum = max(maximum, residual)
        if actual != _replay(programs[model], history, datetime.date(2026, 10, 4)):
            raise AssertionError('Triggered zero-game replay not deterministic')
        triggered[model] = {k: actual[k] for k in (
            'prior_margin_diff_home', 'cum_margin_diff_home',
            'ewma_margin_diff_home', 'season_stage', 'league_avg_total', 'home_rest')}
        count, residual = _verify(_replay(programs[model], [], datetime.date(2026,10,1)),
                                  _expected(0, model, cold=True))
        checks += count
        maximum = max(maximum, residual)
        try:
            _program(sources[model]+b'\n# tamper', model)
        except ValueError:
            pass
        else:
            raise AssertionError('Source tampering accepted')
        negative_history, target = _history(0)
        negative_history[-1] = dict(negative_history[-1], date=str(target))
        try:
            _replay(programs[model], negative_history, target)
        except ValueError:
            pass
        else:
            raise AssertionError('Same-day/future history accepted')
    return {'validation_class': 'SYNTHETIC_EARLY_SEASON_STATE_BOUNDARY',
            'source_sha256': PINS, 'tolerance': TOLERANCE,
            'paired_boundary_cases': 6, 'league_reset_zero_game_model_cases': 2,
            'cold_start_model_cases': 2,
            'features_tested_per_model_case': 27, 'feature_checks': checks,
            'maximum_absolute_feature_residual': maximum,
            'synthetic_unique_history_games': 29,
            'synthetic_history_rows_across_nested_cases': 83,
            'real_evaluation_games_added': 0, 'rows': rows,
            'zero_team_games_after_other_league_result': triggered,
            'initial_hypothesis_test': {
                'hypothesis': 'Forecast date alone resets season before league first result',
                'supported': False,
                'mismatched_model_feature_values': sum(map(len, initial_mismatches.values())),
                'mismatches': initial_mismatches,
                'interpretation': 'Frozen reset requires a new season label in history'},
            'tests': {'source_tamper_rejections': 2, 'chronology_rejections': 2,
                      'deterministic_model_case_repeats': 14,
                      'analytical_ewma_gap_checks': 6}, 'passed': True,
            'limitations': ['Synthetic functional correctness only',
                            'Elo is held to common frozen history but not analytically certified here',
                            'No real early-season accuracy, calibrated probabilities or returns',
                            'No proposed change to the frozen conventions']}
