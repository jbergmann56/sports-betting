"""Research-only identity-aware replay adapter; original runners unchanged."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import Mock

LEGACY = dict(zip(('test_lineage_archive_audit.py', 'test_nested_source_audit.py',
    'redaction_collision_fixture.py', 'prospective_timestamp_fixture.py',
    'prospective_manifest_fixture.py', 'integrated_anchor_fixture.py',
    'evidence_sufficiency_20261219.mjs', 'exposure_risk_fixture_20261219.mjs',
    'offer_consistency_gate_20261219.mjs', 'proper_score_diagnostics_20261219.mjs',
    'historical_quote_record_join_20261220.mjs', 'paired_score_duplicate_blocks_20261220.mjs',
    'test_research_regression_runner.py', 'regression_extension_20261220.py'),
    (5, 6, 3, 7, 12, 10, 13, 18, 25, 20, 9, 15, 8, 7)))
NIGHT = dict(zip(('2026-12-25-parlay-snapshot-provenance-2200',
    '2026-12-25-parlay-snapshot-custody-2300', '2026-12-26-parlay-feature-availability-0000',
    '2026-12-26-parlay-joint-coherence-0100', '2026-12-26-parlay-ternary-coherence-0200',
    '2026-12-26-parlay-incident-tail-0300'), (8, 10, 13, 13, 13, 12)))
MAPS = {'legacy_fixtures_contracts': LEGACY, 'night_fixtures': NIGHT}

def checked_classify(payload, inventory, rc, classify):
    rows = payload.get('suites') if isinstance(payload, dict) else None
    if (not isinstance(rows, list) or len(rows) != len(inventory) or
            any(not isinstance(r, dict) or not isinstance(r.get('suite'), str) or
                type(r.get('expected')) is not int for r in rows) or
            {r['suite']: r['expected'] for r in rows} != inventory):
        return dict(status='error', reason='suite_identity_or_count_mismatch',
                    expected=sum(inventory.values()), verified_passed=0, counts=None, suites=[])
    return classify(payload, sum(inventory.values()), rc)

def load(root, name, pin):
    p = root / 'scripts/research/parlay' / name
    if any(x.is_symlink() for x in (root/'scripts', root/'scripts/research', p.parent, p)):
        raise ValueError('symlink')
    data = p.read_bytes()
    if hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest() != pin:
        raise ValueError('pin mismatch')
    spec = importlib.util.spec_from_file_location(p.stem, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def replay(root, spec, base, classify, launch=subprocess.run):
    label, name, pin, expected, mode = spec
    if mode != 'json':
        return base.replay(root, spec)
    row = dict(suite=label, expected=expected, verified_passed=0, status='blocked')
    try:
        if not base.pinned(root, name, pin):
            return dict(row, reason='missing_or_modified_entrypoint')
        inventory = MAPS[label]
        if sum(inventory.values()) != expected:
            raise ValueError('parent inventory mismatch')
        p = root / base.SCRIPTS / name
        argroot = p.parent if label == 'legacy_fixtures_contracts' else root
        env = {k:v for k,v in os.environ.items() if not k.startswith(('PYTHON','NODE_'))}
        result = launch([sys.executable,'-I','-B',str(p),'--root',str(argroot)],
                        cwd=p.parent, env=env, capture_output=True, text=True, timeout=1800)
        child = checked_classify(json.loads(result.stdout), inventory, result.returncode, classify)
        return dict(child, suite=label)
    except (OSError, ValueError, TypeError, AttributeError, KeyError, subprocess.TimeoutExpired) as exc:
        return dict(row, status='error', reason=type(exc).__name__)

def run(root, base, classify):
    rows = [replay(root, s, base, classify) for s in base.SPECS]
    expected = sum(s[3] for s in base.SPECS)
    verified = sum(r['verified_passed'] for r in rows)
    return dict(scope='synthetic_only', expected=expected, verified_passed=verified,
                success=verified == expected and all(r['status']=='passed' for r in rows), suites=rows)

class Tests(unittest.TestCase):
    def setUp(self):
        self.inventory = {'a':2,'b':3}
        self.payload = {'suites':[{'suite':'a','expected':2},{'suite':'b','expected':3}]}
        self.classify = Mock(return_value={'status':'blocked','verified_passed':2})
    def check(self):
        return checked_classify(self.payload,self.inventory,1,self.classify)
    def reject(self):
        self.assertEqual(self.check()['verified_passed'],0)
        self.classify.assert_not_called()
    def test_inventory(self):
        self.assertEqual((len(LEGACY),sum(LEGACY.values()),len(NIGHT),sum(NIGHT.values())),(14,158,6,69))
    def test_nonzero_delegated(self):
        self.assertEqual(self.check()['verified_passed'],2)
        self.classify.assert_called_once_with(self.payload,5,1)
    def test_reordered(self):
        self.payload['suites'].reverse(); self.assertEqual(self.check()['status'],'blocked')
    def test_substituted(self):
        self.payload['suites'][1]['suite']='c'; self.reject()
    def test_swapped_counts(self):
        self.payload['suites'][0]['expected']=3; self.payload['suites'][1]['expected']=2; self.reject()
    def test_duplicate(self):
        self.payload['suites'][1]['suite']='a'; self.reject()
    def test_missing(self):
        self.payload['suites'].pop(); self.reject()
    def test_boolean(self):
        self.payload['suites'][0]['expected']=True; self.reject()
    def test_malformed(self):
        self.payload=None; self.reject()

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=False)
    parser.add_argument('--self-test',action='store_true')
    args=parser.parse_args()
    if args.self_test:
        sys.exit(not unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests)).wasSuccessful())
    root=(args.root or Path(__file__).resolve().parents[3]).resolve()
    base=load(root,'replay_inventory_20261228.py','34133992b7f37c43f095f2a58285d97eae690278')
    classifier=load(root,'replay_child_status_20261228.py','0091032f8cf5ef36e1d1c9b7ba9c2f1dbeed0f7f')
    result=run(root,base,classifier.classify)
    print(json.dumps(result,indent=2)); sys.exit(not result['success'])
