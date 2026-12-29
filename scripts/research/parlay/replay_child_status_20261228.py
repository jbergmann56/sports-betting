"""Research-only classification of pinned runner JSON results; no empirical credit."""
import unittest

STATES = ('passed', 'blocked', 'failed', 'error')


def classify(payload, expected, returncode):
    """Preserve child suite reasons; reject inconsistent summaries, not partial work."""
    def invalid(reason):
        return dict(status='error', reason=reason, verified_passed=0,
                    expected=expected, counts=None, suites=[])
    if type(expected) is not int or expected <= 0 or type(returncode) is not int:
        return invalid('invalid_invocation')
    if not isinstance(payload, dict) or payload.get('scope') != 'synthetic_only':
        return invalid('invalid_scope')
    if type(payload.get('expected')) is not int or payload['expected'] != expected:
        return invalid('invalid_expected')
    rows = payload.get('suites')
    if not isinstance(rows, list) or not rows:
        return invalid('missing_suites')
    counts = dict.fromkeys(STATES, 0)
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            return invalid('invalid_suite')
        name, size, n, state = (row.get(k) for k in ('suite','expected','verified_passed','status'))
        if (not isinstance(name, str) or not name or name in seen or
                type(size) is not int or size <= 0 or type(n) is not int or
                state not in STATES or n != (size if state == 'passed' else 0)):
            return invalid('invalid_suite')
        seen.add(name)
        counts[state] += size
    passed = counts['passed']
    success = passed == expected
    if (sum(counts.values()) != expected or type(payload.get('verified_passed')) is not int
            or payload['verified_passed'] != passed or payload.get('success') is not success
            or (returncode == 0) != success):
        return invalid('inconsistent_summary_or_exit')
    for state in STATES:
        key = state + '_suite_cases'
        if key in payload and (type(payload[key]) is not int or payload[key] != counts[state]):
            return invalid('inconsistent_status_counts')
    status = next(s for s in ('error','failed','blocked','passed') if counts[s])
    return dict(status=status, reason=None if success else 'child_suite_status',
                expected=expected, verified_passed=passed, counts=counts, suites=rows)


class ContractTests(unittest.TestCase):
    def payload(self, states):
        rows = [dict(suite=str(i),expected=2,verified_passed=2 if s=='passed' else 0,
                     status=s,reason=None if s=='passed' else 'fixture_reason') for i,s in enumerate(states)]
        return dict(scope='synthetic_only',expected=len(rows)*2,
                    verified_passed=sum(r['verified_passed'] for r in rows),
                    success=all(s=='passed' for s in states),suites=rows)

    def test_complete(self):
        self.assertEqual(classify(self.payload(['passed']),2,0)['status'],'passed')
    def test_blocked(self):
        r=classify(self.payload(['blocked']),2,1)
        self.assertEqual((r['status'],r['counts']['blocked'],r['suites'][0]['reason']),('blocked',2,'fixture_reason'))
    def test_mixed(self):
        r=classify(self.payload(['passed','blocked','failed','error']),8,1)
        self.assertEqual((r['status'],r['verified_passed'],r['counts']),('error',2,dict.fromkeys(STATES,2)))
    def test_failed(self):
        self.assertEqual(classify(self.payload(['failed','blocked']),4,1)['status'],'failed')
    def test_duplicate(self):
        p=self.payload(['passed','passed']); p['suites'][1]['suite']='0'
        self.assertEqual(classify(p,4,0)['verified_passed'],0)
    def test_bad_exit(self):
        self.assertEqual(classify(self.payload(['blocked']),2,0)['status'],'error')
    def test_false_pass(self):
        self.assertEqual(classify(self.payload(['passed']),2,1)['verified_passed'],0)
    def test_boolean(self):
        p=self.payload(['passed']); p['verified_passed']=True
        self.assertEqual(classify(p,2,0)['status'],'error')
    def test_nonpassing_credit(self):
        p=self.payload(['failed']); p['suites'][0]['verified_passed']=1
        self.assertEqual(classify(p,2,1)['status'],'error')
    def test_count_disagreement(self):
        p=self.payload(['blocked']); p['blocked_suite_cases']=0
        self.assertEqual(classify(p,2,1)['status'],'error')


if __name__ == '__main__':
    unittest.main(verbosity=2)
