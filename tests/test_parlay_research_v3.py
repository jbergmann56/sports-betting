"""CI smoke tests for public, nonwagering parlay methodology fixtures.

This shim lets the existing `python -m unittest discover -s tests -v` exercise
research-only tests without importing research code into the production scorer.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
V1 = REPO_ROOT/'research/parlays/v1/original_assets/parlay_core'
V2 = REPO_ROOT/'research/parlays/v2'
V3 = REPO_ROOT/'research/parlays/v3'

def load_module(path, alias):
    spec=importlib.util.spec_from_file_location(alias, path)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

class ParlaySourceInvariants(unittest.TestCase):
    def test_frozen_v1_ledger(self):
        ledger=V1/'PARLAY_FORWARD_OBSERVATIONS_V1_20261110.jsonl'
        fixture=json.loads((V3/'NOV10_DEPENDENCE_FIXTURE.json').read_text())
        raw=ledger.read_bytes()
        self.assertEqual(fixture['source_ledger_sha256'], hashlib.sha256(raw).hexdigest())
        rows=[json.loads(line) for line in raw.splitlines() if line]
        self.assertEqual((6,15,20),tuple(sum(row['leg_count']==n for row in rows) for n in (1,2,3)))
        self.assertTrue(all(row['real_stake'] is None for row in rows))
    def test_v2_settlement_overlay(self):
        overlay=[json.loads(line) for line in (V2/'NOV10_SETTLEMENT_OVERLAY_V2.jsonl').read_text().splitlines() if line]
        self.assertEqual(41,len(overlay))
        self.assertEqual(1,sum(x['grade']=='WIN' for x in overlay))
        self.assertEqual(35,sum(x['ticket_type']=='parlay' and x['grade']=='LOSS' for x in overlay))
        self.assertTrue(all(x['scope']=='SHADOW_BACKTEST_NOT_ACTUAL_WAGERS' for x in overlay))
    def test_original_v2_sha256_manifest(self):
        manifest=(V2/'SHA256SUMS.txt').read_text()
        rows=[line.split(None,1) for line in manifest.splitlines() if line.strip()]
        self.assertEqual(7,len(rows))
        for expected, relative in rows:
            source=V2/relative.strip()
            self.assertTrue(source.is_file(), str(source))
            self.assertEqual(expected,hashlib.sha256(source.read_bytes()).hexdigest(),str(source))
    def test_original_v1_historical_audit_sha256(self):
        fixture=json.loads((V3/'NOV10_DEPENDENCE_FIXTURE.json').read_text())
        original=V1.parent/'validation_and_score_sheets/NOV10_BONUS_PARLAY_QUOTE_AUDIT.json'
        self.assertEqual(fixture['source_audit_sha256'], hashlib.sha256(original.read_bytes()).hexdigest())
    def test_push_and_dependence_regressions(self):
        v2=load_module(V2/'parlay_settlement_replay_v2.py','parlay_settlement_replay_v2_ci')
        self.assertEqual(('WIN',2.2),v2.grade_parlay(['P','W'],[1.9,2.2]))
        v3=load_module(V3/'dependence_sensitivity_v3.py','dependence_sensitivity_v3_ci')
        fixture=json.loads((V3/'NOV10_DEPENDENCE_FIXTURE.json').read_text())
        r=v3.weighted_independent_common_rank(fixture)
        self.assertAlmostEqual(0.11174666942395982,r['weights'][0]['p_all_35_parlays_loss'],10)
        self.assertAlmostEqual(0.44955456,r['weights'][-1]['p_all_35_parlays_loss'],10)

if __name__=='__main__': unittest.main()
