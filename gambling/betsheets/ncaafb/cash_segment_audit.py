"""Read-only structural-key coverage audit; never attributes cash or changes a ledger."""
from collections import Counter, defaultdict

KEYS = ('model_version', 'market', 'segment')


def audit(rows):
    states = Counter()
    by_model = defaultdict(Counter)
    for row in rows:
        if row.get('production') != 'NO':
            raise ValueError('Unexpected scoring authority')
        key = tuple(str(row.get(k) or '').strip() for k in KEYS)
        if not key[0] or not key[1]:
            state = 'MISSING_MODEL_OR_MARKET'
        elif not key[2]:
            state = 'MISSING_STRUCTURAL_SEGMENT'
        else:
            state = 'KEY_PRESENT_NOT_VERIFIED'
        states[state] += 1
        by_model[key[0] or 'UNKNOWN'][state] += 1
    return {'records': sum(states.values()), 'states': dict(states),
            'by_model': {k: dict(v) for k,v in by_model.items()},
            'attribution_authorized': False}
