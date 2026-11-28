import unittest
from copy import deepcopy
from gambling.betsheets.nhl import pasted_board as pb, run_paste as rp

DATE='2026-11-28'
GAME='''11/28/2026
3:08 PM
-1.5
+235
+1.5
-285
-112
-108
o 6.5
-103
u 6.5
-117
Montreal Canadiens
Vegas Golden Knights
+ 178
'''
GS='''iSpread
+4.5
-110
-4.5
-110
Win
+220
-270
Total
o 82.5
-120
u 82.5
EVEN
Away Goals
Home Goals
+ 3
NHL Grand Salami - 11/28/26 - All games must go official time
'''
SCHEDULE={'date_ct':DATE,'full_slate_attested':True,'source':'synthetic archived fixture',
          'games':[{'away':'MTL','home':'VGK','start_utc':'2026-11-28T21:00:00Z','state':'PRE'}]}

class PasteTests(unittest.TestCase):
    def parse(self,text=GS+GAME,sch=SCHEDULE):
        return pb.parse(text.encode(),DATE,sch)

    def test_exact_prices_and_grand_salami(self):
        b,s=self.parse(GS+GAME+'American Odds\n')
        self.assertEqual(b[0]['quote_away']['ml_price'],-112)
        self.assertEqual(b[0]['quote_home']['pl_price'],-285)
        self.assertEqual(b[0]['quote_home']['total_side'],'U')
        self.assertEqual(b[0]['start_utc'],'2026-11-28T21:00:00Z')
        self.assertEqual(b[0]['book_start_utc'],'2026-11-28T21:08:00Z')
        self.assertEqual(len(s['contracts']),6)
        self.assertEqual(s['contracts'][-1]['american_odds'],100)
        self.assertIsNone(b[0]['quote_last_modified_utc'])

    def test_no_grand_salami(self):
        self.assertIsNone(self.parse(GAME)[1])

    def test_refuses_invalid_or_partial_board(self):
        for text in (GS+GAME+GAME,GS+GAME.replace('u 6.5','u 7.5'),
                     GS+GAME.replace('-112','-99'),GS+GAME.replace('3:08 PM','3:20 PM'),
                     GS.replace('11/28/26','11/29/26')+GAME,
                     GS.replace('-4.5','-3.5')+GAME,GS+GAME.replace('+ 178','')):
            with self.subTest(text=text),self.assertRaises(ValueError): self.parse(text)
        sch=deepcopy(SCHEDULE);sch['games'].append({'away':'BOS','home':'NYR','start_utc':'2026-11-28T22:00:00Z','state':'PRE'})
        with self.assertRaisesRegex(ValueError,'full attested'):self.parse(sch=sch)

    def test_unattested_or_started_schedule_fails(self):
        for key,val in [('full_slate_attested',False),('source','')]:
            sch=deepcopy(SCHEDULE);sch[key]=val
            with self.assertRaises(ValueError):self.parse(sch=sch)
        sch=deepcopy(SCHEDULE);sch['games'][0]['state']='LIVE'
        with self.assertRaises(ValueError):self.parse(sch=sch)

    def test_contract_gate(self):
        b,s=self.parse()
        rows=[]
        for m,sel,line,odds in [('ML','MTL',None,-112),('ML','VGK',None,-108),('PL','MTL -1.5',-1.5,235),('PL','VGK +1.5',1.5,-285),('OU','Over',6.5,-103),('OU','Under',6.5,-117)]:
            for model in rp.MODELS:
                rows.append(dict(game='MTL @ VGK',market=m,selection=sel,line=line,american_odds=odds,model=model,authorized_stake_usd=0,internal_ev='0.01'))
        for c in s['contracts']:
            rows.append(dict(game='Away Goals @ Home Goals',model='GS fixture',authorized_stake_usd=0,internal_ev='',**c))
        self.assertEqual(rp.verify_scores(b,s,rows),{'quoted_sides':12,'all_rows':24,'positive_rows':18,'gs_rows':6})
        with self.assertRaises(ValueError):rp.verify_scores(b,s,rows[:-1])
        with self.assertRaises(ValueError):rp.verify_scores(b,s,rows+[rows[0]])
        wrong=deepcopy(rows);wrong[0]['american_odds']=-120
        with self.assertRaises(ValueError):rp.verify_scores(b,s,wrong)


class PartialPasteTests(unittest.TestCase):
    def test_full_board_same_as_strict_parser(self):
        from gambling.betsheets.nhl import partial_board as part
        b,s=pb.parse((GS+GAME).encode(),DATE,SCHEDULE)
        bb,ss,blocked,coverage=part.parse((GS+GAME).encode(),DATE,SCHEDULE)
        self.assertEqual((b,s),(bb,ss))
        self.assertEqual(blocked,[])
        self.assertEqual(coverage[0]['priced_sides'],6)

    def fixture(self):
        sch=deepcopy(SCHEDULE)
        sch['games'].extend([
            {'away':'BOS','home':'NYR','start_utc':'2026-11-28T22:00:00Z','state':'PRE'},
            {'away':'EDM','home':'SEA','start_utc':'2026-11-29T03:00:00Z','state':'PRE'}])
        incomplete=GAME.replace('3:08 PM','4:08 PM').replace('Montreal Canadiens','Boston Bruins').replace('Vegas Golden Knights','New York Rangers').replace('-108','N/A')
        return sch,incomplete

    def test_incomplete_game_and_missing_game_block_grand_salami(self):
        from gambling.betsheets.nhl import partial_board as part
        sch,incomplete=self.fixture()
        b,s,blocked,coverage=part.parse((GS+GAME+incomplete).encode(),DATE,sch)
        self.assertEqual(len(b),1)
        self.assertIsNone(s)
        self.assertEqual(len(blocked),42)
        self.assertEqual(len(coverage),3)
        from collections import Counter
        self.assertEqual(Counter(r['scoring_status'] for r in blocked),
                         {'BLOCKED_INCOMPLETE_GAME_MARKETS':18,'BLOCKED_GAME_NOT_IN_PASTE':18,
                          'BLOCKED_GRAND_SALAMI_INCOMPLETE_SLATE':6})
        for r in blocked:
            self.assertEqual(r['authorized_stake_usd'],0)
            self.assertFalse(any(r.get(k) is not None for k in ('internal_ev','p_win','p_push','full_kelly_diagnostic')))
        offered=[r for r in blocked if r['game']=='BOS @ NYR' and r['market']=='ML']
        self.assertEqual(sum(r['american_odds']==-112 for r in offered),3)
        self.assertEqual(sum(r['american_odds'] is None for r in offered),3)
        self.assertEqual(sum(r['market']=='GS Total' and r['american_odds']==100 for r in blocked),1)

    def test_partial_input_does_not_relax_schema_or_schedule(self):
        from gambling.betsheets.nhl import partial_board as part
        sch,incomplete=self.fixture()
        for bad in [GS+GAME+GAME,GS+GAME+incomplete.replace('N/A','+20'),
                    GS+GAME+incomplete.replace('N/A\n',''),
                    GS.replace('11/28/26','11/29/26')+GAME+incomplete,
                    incomplete]:
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                part.parse(bad.encode(),DATE,sch)


class PartialDay0Tests(unittest.TestCase):
    def test_partial_pairs_equal_frozen_full_board(self):
        import importlib.util
        from pathlib import Path
        from gambling.betsheets.nhl import partial_board as part, partial_day0 as pd
        source=Path(__file__).resolve().parents[1]/'legacy_models/nhl_day0/day0_production.py'
        spec=importlib.util.spec_from_file_location('test_frozen_day0',source)
        frozen=importlib.util.module_from_spec(spec);spec.loader.exec_module(frozen)
        # Synthetic coefficients exercise nonzero integer-total pushes and ML/PL routing.
        params={f'OU|{side}|{side}_six':dict(shrunken_delta=delta,training_resolved=100,push_rate=.16)
                for side,delta in [('over',.02),('under',-.01)]}
        sch=deepcopy(SCHEDULE)
        sch['games'].append({'away':'BOS','home':'NYR','start_utc':'2026-11-28T22:00:00Z','state':'PRE'})
        game=GAME.replace('6.5','6')
        other=GAME.replace('3:08 PM','4:08 PM').replace('Montreal Canadiens','Boston Bruins').replace('Vegas Golden Knights','New York Rangers')
        board,_=pb.parse((game+other).encode(),DATE,sch)
        full,_=frozen.score_games(board,params)
        expected={(r['game'],r['market'],r['selection']):r for r in full if r['model_role']=='CHAMPION'}
        for token,markets in [('-112',{'OU'}),('+235',{'ML','OU'}),('-103',{'ML','PL'})]:
            with self.subTest(missing=token):
                partial=game.replace(token,'N/A',1)+other
                _,_,blocked,_=part.parse(partial.encode(),DATE,sch)
                recovered=pd.recover_pairs(frozen,params,blocked)
                self.assertEqual({r['market'] for _,r in recovered},markets)
                self.assertEqual(len(recovered),2*len(markets))
                for _,r in recovered:
                    e=expected[r['game'],r['market'],r['selection']]
                    self.assertEqual(r['p_win'],e['model_p_win'])
                    self.assertEqual(r['p_push'],e['model_p_push'])
                    self.assertEqual(r['internal_ev'],e['model_ev'])
                    self.assertEqual(r['full_kelly_diagnostic'],e['full_kelly_diagnostic'])
                    self.assertEqual(r['tier'],e['tier'])
                    self.assertEqual(r['authorized_stake_usd'],0)
        # Grand Salami and absent games cannot be recovered from incomplete inputs.
        self.assertEqual(pd.recover_pairs(frozen,params,[{'model':'Day-0 Champion','scoring_status':'BLOCKED_GAME_NOT_IN_PASTE'}]),[])

if __name__=='__main__':unittest.main()
