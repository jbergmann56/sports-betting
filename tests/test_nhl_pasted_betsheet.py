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

if __name__=='__main__':unittest.main()
