"""Post-freeze eligibility conditions. An aggregate screen cannot certify original evidence."""
from datetime import datetime, timedelta


def eligible(r):
    def valid_text(x):
        return isinstance(x, str) and bool(x.strip())
    def ids(x):
        return isinstance(x, (tuple,list)) and bool(x) and all(map(valid_text,x)) and len(x)==len(set(x))
    try:
        train, test = r['train'], r['test']
        if not (ids(train) and ids(test) and r['game'] in test and not set(train).intersection(test)):
            return False, False
        if not (r['verified'] is True and all(valid_text(r[k]) and r[k]==r['expected'][k]
               for k in ('source','config','R3','R4'))):
            return False, False
        def clock(k):
            d = datetime.fromisoformat(r[k])
            if d.utcoffset() is None:
                raise ValueError
            return d
        first, last = sorted((clock('freeze3'),clock('freeze4')))
        if not (clock('training_end') <= clock('fit') <= clock('selection') < first
                and clock('selection') < clock('first_test_tip') <= clock('tip')
                and clock('result_available') <= clock('features') <= first
                and last <= clock('completed') < clock('tip')
                and timedelta(0) <= first-clock('result_available') <= timedelta(days=7)):
            return False, False
    except (TypeError, ValueError, KeyError, AttributeError):
        return False, False
    try:
        market = r['authentic_quote'] is True and clock('quote') <= first and r['executable'] is True
        return True, market
    except (TypeError, ValueError, KeyError, AttributeError):
        return True, False


def controls():
    expected = {k:k for k in ('source','config','R3','R4')}
    def t(h):
        return f"2026-12-15T{h:02d}:00:00Z"
    r = dict(**expected, expected=expected, verified=True, train=['a'], test=['b'], game='b',
             training_end=t(1), fit=t(2), selection=t(3), first_test_tip=t(16), tip=t(16),
             result_available=t(7), features=t(8), quote=t(9), freeze3=t(10), freeze4=t(11),
             completed=t(12), authentic_quote=True, executable=True)
    bad = [dict(train=[]),dict(train=['b']),dict(train=['a','a']),dict(test=['x']),
           dict(game='a'),dict(train=['']),dict(source='different'),dict(config=''),
           dict(R4='wrong'),dict(R3='wrong'),dict(verified=False),dict(selection=t(10)),
           dict(fit=t(4)),dict(training_end=t(6)),dict(features=t(12)),
           dict(result_available=t(9)),dict(result_available='2026-12-01T00:00:00Z'),
           dict(completed=t(10)),dict(completed=t(16)),dict(freeze3=t(17)),
           dict(tip='2026-12-15T18:00'),dict(first_test_tip=t(3)),dict(features=None)]
    price = [dict(quote=t(11)),dict(quote=None),dict(authentic_quote=False),dict(executable=False)]
    cases = [(r,(True,True))] + [(r|b,(False,False)) for b in bad] + [(r|b,(True,False)) for b in price]
    if not all(eligible(x)==y for x,y in cases):
        raise ValueError("gate regression")
    return dict(positive=1, structural_rejections=len(bad), market_only_rejections=len(price))
