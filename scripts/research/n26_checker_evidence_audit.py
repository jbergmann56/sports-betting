"""Read-only stored support, checker provenance and reported-scalar audit."""
import argparse
import ast
import csv
import hashlib
import io
import json
import math
from collections import Counter
from pathlib import Path


def digest(b): return hashlib.sha256(b).hexdigest()


def checked(path, pin):
    b = Path(path).read_bytes()
    if digest(b) != pin: raise ValueError('Hash mismatch')
    return b


def support_summary(model):
    rows = model['support']
    if model['release'] != 'NCAAFB_JOINT_ANALOG_P6_20261219_V1' or model['production'] != 'NO':
        raise ValueError('Wrong support identity')
    if any(len(r) != 7 or not all(math.isfinite(float(v)) for v in r[3:]) for r in rows):
        raise ValueError('Malformed tuple')
    keys = [tuple(r[:3]) for r in rows]
    if len(keys) != len(set(keys)): raise ValueError('Duplicate key')
    if len({r[2] for r in rows}) != len(rows): raise ValueError('Duplicate event')
    return dict(n=len(rows), by_year=dict(sorted(Counter(r[0] for r in rows).items())),
                ordered_keys_sha256=digest(json.dumps(keys, separators=(',', ':')).encode()),
                full_tuple_payload_recovered=True, feature_values_independently_rebuilt=False)


def reported_scalar_checks(results):
    out = []
    for year in ('2024', '2025', '2026'):
        r = results[year]
        values = [r[k] for k in ('gradient_norm', 'parameter_error_bound', 'max_metric_error')]
        if not all(math.isfinite(v) and v >= 0 for v in values): raise ValueError('Invalid scalar')
        if not math.isclose(r['gradient_norm']/25, r['parameter_error_bound'], rel_tol=1e-12, abs_tol=1e-20):
            raise ValueError('Norm/bound inconsistency')
        if r['parameter_error_bound'] >= 1e-6 or r['max_metric_error'] >= 1e-12:
            raise ValueError('Reported tolerance failure')
        out.append(dict(year=int(year), **r, reported_scalar_tolerances_pass=True, computation_replayed=False))
    return out


def coverage(rows):
    keys = [(int(r['year']), r['event'], r['market']) for r in rows]
    if len(keys) != len(set(keys)): raise ValueError('Duplicate market row')
    groups = {}
    for year in (2024,2025,2026):
        subset=[r for r in rows if int(r['year'])==year]
        by_event={r['event'] for r in subset}
        if any({r['market'] for r in subset if r['event']==event} != {'Moneyline','Spread','Total'} for event in by_event):
            raise ValueError('Missing/unknown market')
        groups[str(year)]=dict(targets=len(by_event), market_rows=len(subset))
    if sum(g['market_rows'] for g in groups.values()) != len(rows): raise ValueError('Unexpected season')
    return groups


def audit(checker, model, seasons, results):
    code=checked(checker,'020a84ba1f8616bf84c4776b9c9be4d68b8e91cd239f48bfc00b4dc12f69d73d')
    tree=ast.parse(code)
    imports=[n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
    support= support_summary(json.loads(checked(model,'916c190201ca7d639aaf1ab519c94ead071d2b24283e419aae3a8ec4beb2a461')))
    if support['n'] != 2851 or support['ordered_keys_sha256'] != '2a13da8036f994e586fc08c49ad7ff6f614fefd1be833dab8050f058ff59903a':
        raise ValueError('Stored support order differs from declared keys')
    stored=json.loads(checked(results,'d3fab7c2ee3da75bfe7d23ded5823a84d65234ed80a4f3fc47baac52fdfea66a'))
    csvbytes=checked(seasons,'9e5551b2a5fa31dbf6b328230c2bb3bab8c48dd4bfb7cd1d5d6300cfbcdde672')
    rows=list(csv.DictReader(io.StringIO(csvbytes.decode('utf-8-sig'))))
    groups=coverage(rows)
    for y,g in groups.items():
        if any(stored['results'][y][k]!=v for k,v in g.items()): raise ValueError('Reported coverage differs')
    thresholds=[n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,float) and n.value in (1e-6,1e-12)]
    return dict(night='2026-12-26',item='N26-2d',checker_sha256=digest(code),checker_bytes=len(code),
                checker_imports_p6_sample='scripts.research.ncaafb_p6' in imports,
                checker_imports_p7=any('ncaafb_p7' in (m or '') for m in imports),
                report_tolerance_constants_present_in_checker=bool(thresholds), checker_executed=False,
                model_bytes=Path(model).stat().st_size,support=support,
                season_tests=dict(bytes=len(csvbytes),rows=len(rows),coverage=groups),
                reported_scalar_checks=reported_scalar_checks(stored['results']),
                metrics_independently_replayed=False,original_p7_training_tuple_hashes_reproduced=False,
                independent_timing_verified=False)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('checker','model','seasons','results','output'):p.add_argument('--'+k,required=True)
    a=p.parse_args();r=audit(a.checker,a.model,a.seasons,a.results)
    Path(a.output).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
