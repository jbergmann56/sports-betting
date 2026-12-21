"""Read-only research audit of retrieved original source/summary text.

No source execution, fitting, predictions, database or filesystem access.
"""
import ast
import csv
import hashlib
import io
import json
import math

METRICS = ('ml_brier', 'ml_logloss', 'spread_mae', 'spread_rmse',
           'total_mae', 'total_rmse')


def audit(texts):
    required = {'engine', 'config', 'fold_metrics', 'fold_diagnostic'}
    if set(texts) != required:
        raise ValueError('Exactly four source texts required')
    tree = ast.parse(texts['engine'])
    literals = {}
    for n in tree.body:
        if isinstance(n, ast.Assign):
            for target in n.targets:
                if isinstance(target, ast.Name) and target.id in ('SEASONS', 'OUT_FIELDS'):
                    literals[target.id] = ast.literal_eval(n.value)
    seasons = literals['SEASONS']
    calls = sorted({n.func.attr for n in ast.walk(tree)
                    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)})
    functions = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
    config = json.loads(texts['config'])
    references = {int(r['season']): r for r in config['fold_metrics']}
    rows = list(csv.DictReader(io.StringIO(texts['fold_metrics'])))
    diagnostics = list(csv.DictReader(io.StringIO(texts['fold_diagnostic'])))
    if len(rows) != 30 or len(diagnostics) != 5 or len(references) != 5:
        raise ValueError('Unexpected summary population')
    indexed = {}
    reference_residual = delta_residual = rounded_residual = 0.
    for r in rows:
        key = int(r['season_start']), r['metric']
        if key in indexed or key[0] not in references or key[1] not in METRICS:
            raise ValueError('Duplicate/unknown fold key')
        ref = float(r['original_walk_forward'])
        recon = float(r['frozen_coefficient_reconstruction'])
        delta = float(r['difference'])
        if not all(math.isfinite(v) for v in (ref, recon, delta)):
            raise ValueError('Nonfinite metric')
        if int(r['games']) != references[key[0]]['n']:
            raise ValueError('Fold population mismatch')
        reference_residual = max(reference_residual, abs(ref-references[key[0]][key[1]]))
        delta_residual = max(delta_residual, abs((recon-ref)-delta))
        if 'NOT direct parity' not in r['methodology']:
            raise ValueError('Missing methodological distinction')
        indexed[key] = dict(n=int(r['games']), reference=ref, reconstruction=recon)
    if set(indexed) != {(y, m) for y in references for m in METRICS}:
        raise ValueError('Missing metric key')
    seen = set()
    for r in diagnostics:
        y = int(r['season'].split('/')[0])
        if y in seen or y not in references:
            raise ValueError('Duplicate/unknown diagnostic season')
        seen.add(y)
        if int(r['n']) != references[y]['n'] or int(r['reference_n']) != references[y]['n']:
            raise ValueError('Diagnostic population mismatch')
        if r['same_game_count'] != 'True' or 'NOT parity test' not in r['comparison_type']:
            raise ValueError('Diagnostic methodology mismatch')
        for m in METRICS:
            item = indexed[y, m]
            rounded_residual = max(rounded_residual,
                abs(float(r['ref_'+m])-item['reference']),
                abs(float(r['recon_'+m])-item['reconstruction']),
                abs(float(r['delta_'+m])-(item['reconstruction']-item['reference'])))
    if reference_residual > 1e-12 or delta_residual > 1e-12 or rounded_residual > 2e-6:
        raise ValueError('Summary arithmetic/reference mismatch')
    population = sum(r['n'] for r in references.values())
    if population != config['authority']['chronological_oos_games']:
        raise ValueError('Authority population mismatch')
    comparisons = {}
    for m in METRICS:
        values = {}
        for role in ('reference', 'reconstruction'):
            terms = [(indexed[y, m]['n'], indexed[y, m][role]) for y in references]
            values[role] = (math.sqrt(sum(n*v*v for n,v in terms)/population)
                            if m.endswith('rmse') else sum(n*v for n,v in terms)/population)
        values['reconstruction_minus_reference'] = values['reconstruction']-values['reference']
        comparisons[m] = values
    aggregate_residual = max(abs(comparisons[m]['reference']-
        config['models']['moneyline_structural']['oos'][m]) for m in METRICS)
    if aggregate_residual > 1e-12:
        raise ValueError('Aggregate reference mismatch')
    return {
        'evidence_class': 'REPORTED_HISTORICAL_SUMMARY_CONSISTENCY',
        'retrieved_text_sha256': {k: hashlib.sha256(v.encode()).hexdigest() for k,v in texts.items()},
        'hash_scope': 'Normalized retrieved text; not authenticated original binary bytes',
        'engine': {'lines': len(texts['engine'].splitlines()),
                   'season_labels': [v['label'] for v in seasons.values()],
                   'declared_raw_rows': sum(v['raw_rows'] for v in seasons.values()),
                   'declared_unique_games': sum(v['unique_games'] for v in seasons.values()),
                   'declared_training_games': sum(v['unique_games'] for v in seasons.values() if v['training']),
                   'declared_validation_games': sum(v['unique_games'] for v in seasons.values() if v['validation']),
                   'output_field_count': len(literals['OUT_FIELDS']),
                   'functions': functions, 'attribute_call_names': calls,
                   'fit_attribute_calls': sum(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in ('fit','fit_transform','partial_fit') for n in ast.walk(tree)),
                   'role': 'Historical canonical data/feature builder, not original coefficient fitting/export record'},
        'summary_checks': {'metric_rows':len(rows),'diagnostic_rows':len(diagnostics),
                           'folds':len(references),'reported_game_count':population,
                           'aggregate_reference_max_residual':aggregate_residual,
                           'reference_max_residual':reference_residual,
                           'difference_arithmetic_max_residual':delta_residual,
                           'rounded_diagnostic_max_residual':rounded_residual},
        'reported_summary_comparison': comparisons,
        'original_fit_selection_timestamp_recovered': False,
        'real_games_added': 0, 'new_oos_admissions': 0,
        'decision': 'Research only; final-coefficient retrospective summaries do not reproduce fold-specific models',
        'passed': True}


def validate(texts):
    result = audit(texts)
    if result != audit(texts):
        raise AssertionError('Nondeterministic summary')
    negative = {}
    for name in ('wrong_count', 'wrong_metric', 'duplicate_key', 'nonfinite',
                 'missing_source', 'wrong_aggregate'):
        bad = dict(texts)
        if name == 'wrong_count':
            bad['fold_metrics'] = bad['fold_metrics'].replace('2019,1143', '2019,1144', 1)
        elif name == 'wrong_metric':
            bad['fold_metrics'] = bad['fold_metrics'].replace('0.2229635935274447', '0.1229635935274447', 1)
        elif name == 'duplicate_key':
            bad['fold_metrics'] = bad['fold_metrics'].replace('2019,1143,ml_logloss', '2019,1143,ml_brier', 1)
        elif name == 'nonfinite':
            bad['fold_metrics'] = bad['fold_metrics'].replace('0.2291231955065249', 'nan', 1)
        elif name == 'missing_source':
            del bad['engine']
        else:
            cfg = json.loads(bad['config'])
            cfg['models']['moneyline_structural']['oos']['ml_brier'] += .01
            bad['config'] = json.dumps(cfg)
        try:
            audit(bad)
        except ValueError:
            negative[name] = 'rejected'
        else:
            raise AssertionError('Negative case accepted: '+name)
    result['tests'] = {'deterministic_repeat': True, 'negative_cases': negative}
    return result
