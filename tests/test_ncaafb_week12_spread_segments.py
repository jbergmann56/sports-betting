import importlib.util
import math
from pathlib import Path
import sys
import unittest
scripts=Path(__file__).parents[1]/'scripts/research'
sys.path.insert(0,str(scripts))
try:
    spec=importlib.util.spec_from_file_location('segments',scripts/'ncaafb_week12_spread_segments.py')
    a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
finally:sys.path.pop(0)


def fixture(gid='g',line=3):
    f=dict(GameID=gid,EventID='b'+gid,Away='Example Away',Home='Example Home',KickoffCT='2026-11-21T15:00:00-06:00',
           AwaySpread=str(line),HigherSlopeSide='Away',ChampionSpreadTier='Pass',ChallengerSpreadTier='B provisional',
           ChampionSpreadP_Original='.49',ChallengerSpreadP_Original='.54',ResearchFreezeFeatureCutoff='Declared prior week')
    s=dict(game_id=gid,event_id='b'+gid,away=f['Away'],home=f['Home'],model_id=a.SHADOW,away_spread=str(line),
           p_away_cover='.56',p_push='.04' if float(line).is_integer() else '0',p_home_cover='.40' if float(line).is_integer() else '.44',
           market_expected_away_margin='-3',quote_captured_utc='2026-11-17T13:44:00+00:00',freeze_created_utc='2026-11-19T14:49:00+00:00')
    l=dict(game_id=gid,status='PRIMARY_VERIFIED',matchup='Example Away @ Example Home',game_date='2026-11-21',away_final=17,home_final=20)
    return f,s,l


def build(items=None):
    items=items or [fixture()]
    return a.make_rows([x[0] for x in items],[x[1] for x in items],{'model_id':a.SHADOW,'frozen_rows':len(items)},[x[2] for x in items],
                       lambda line,mu:[.5,.05,.45] if float(line).is_integer() else [.5,0,.5])


class SegmentTests(unittest.TestCase):
    def test_boundaries_and_absolute_line(self):
        for line,label in [(0,a.BINS[0]),(-3,a.BINS[0]),(3.5,a.BINS[1]),(-7,a.BINS[1]),(7.5,a.BINS[2]),(14,a.BINS[2]),(-14.5,a.BINS[3])]:
            self.assertEqual(a.spread_bin(line),label)

    def test_quarter_lines_rejected(self):
        with self.assertRaisesRegex(ValueError,'GRID'):a.spread_bin(3.25)

    def test_three_way_brier_scale_and_push_loss(self):
        self.assertAlmostEqual(a.scores([.6,.1,.3],0)['brier'],.26)
        self.assertAlmostEqual(a.scores([.6,.1,.3],1)['brier'],1.26)
        self.assertAlmostEqual(a.scores([.6,.1,.3],1)['logloss'],-math.log(.1))
        self.assertAlmostEqual(a.scores([.5,0,.5],0)['brier'],.5)

    def test_canonical_away_and_push_retained(self):
        r=build()[0]
        self.assertEqual(r['canonical_selection'],'AWAY')
        self.assertEqual(r['outcome'],'PUSH')
        self.assertEqual(r['line_type'],'INTEGER')
        self.assertEqual(r['original_champion_tier'],'Pass')
        self.assertEqual(r['source_strategy_selected_side'],'Away')
        self.assertEqual(r['original_tier_scope'],'ARCHIVED_SELECTED_STRATEGY_GAME_METADATA')
        self.assertFalse(r['wager_authorized'])

    def test_identity_or_verification_conflict(self):
        f,s,l=fixture();s['away']='Different'
        with self.assertRaisesRegex(ValueError,'IDENTITY'):build([(f,s,l)])
        f,s,l=fixture();l['status']='UNVERIFIED'
        with self.assertRaisesRegex(ValueError,'UNVERIFIED'):build([(f,s,l)])

    def test_duplicate_or_missing_game_rejected(self):
        f,s,l=fixture()
        with self.assertRaisesRegex(ValueError,'DUPLICATE'):build([(f,s,l),(f,s,l)])
        with self.assertRaisesRegex(ValueError,'COHORT'):a.make_rows([f],[s],{'model_id':a.SHADOW,'frozen_rows':1},[],lambda l,m:[.5,0,.5])

    def test_partitions_reconcile_and_do_not_double_games(self):
        rows=build([fixture('g1',3),fixture('g2',7.5)]);r=a.analyze(rows,100)
        self.assertEqual(sum(x['games'] for x in r['by_absolute_spread'].values()),2)
        self.assertEqual(sum(x['games'] for x in r['by_line_type'].values()),2)
        self.assertEqual(sum(x['games'] for v in r['cross_cells'].values() for x in v.values()),2)
        for metric in ('brier','logloss'):
            avg=sum(x['games']*x['paired_gain'][metric]['mean'] for x in r['by_absolute_spread'].values() if x['games'])/2
            self.assertAlmostEqual(avg,r['full_cohort']['paired_gain'][metric]['mean'])

    def test_empty_segments_are_null_not_zero_losses(self):
        r=a.summarize([],'empty',100)
        self.assertEqual(r['status'],'EMPTY_SEGMENT')
        self.assertIsNone(r['shadow'])
        self.assertIsNone(r['paired_gain'])

    def test_bootstrap_is_deterministic_and_paired(self):
        rows=build([fixture('g1',3),fixture('g2',7.5)])
        x=a.summarize(rows,'same',100);y=a.summarize(rows,'same',100)
        self.assertEqual(x,y)
        for metric in ('brier','logloss'):
            self.assertAlmostEqual(x['paired_gain'][metric]['mean'],x['market'][metric]-x['shadow'][metric])

    def test_invalid_vector_and_half_line_push_rejected(self):
        with self.assertRaises(ValueError):a.scores([.6,.2,.3],0)
        f,s,l=fixture(line=3.5);s.update(p_push='.04',p_home_cover='.40')
        with self.assertRaisesRegex(ValueError,'HALF_LINE_PUSH'):build([(f,s,l)])

    def test_duplicate_physical_analysis_rejected(self):
        r=build()[0]
        with self.assertRaisesRegex(ValueError,'PHYSICAL'):a.analyze([r,r],100)

    def test_single_game_empirical_interval_is_degenerate(self):
        r=a.summarize(build(),'one',100)
        for metric in ('brier','logloss'):
            lo,hi=r['paired_gain'][metric]['empirical_percentile_95_interval']
            self.assertAlmostEqual(lo,hi)
            self.assertAlmostEqual(lo,r['paired_gain'][metric]['mean'])


if __name__=='__main__':unittest.main()
