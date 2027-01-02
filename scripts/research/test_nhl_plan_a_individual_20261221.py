from copy import deepcopy
import json
import unittest

import nhl_plan_a_individual_dec21_20261221 as day
import nhl_plan_a_individual_shadow_20261221 as shadow


def fixture():
    games, rows, pub = [], [], []
    saved = json.loads((shadow.BASE/'2026-12-21-nhl-plan-a-individual-dec21.json').read_text())
    for g in saved['pairs']:
        code = g['game_id']
        away, home = g['game'].split(' @ ')
        start = day.START[code]
        games.append(dict(game_id=code, away=away, home=home, scheduled_start_utc=start))
        pub.append(dict(game_id=code, away=away, home=home, start_utc=start, p_away=.6, p_home=.4))
        for m, sel, line in [('ML',away,None), ('PL',away+' +1.5',1.5), ('OU','Over',g['total'])]:
            for release in [day.LEAD, f'NHL-{m}-DAY0-V1-2026-10-25']+([day.V15] if m=='OU' else []):
                rows.append(dict(id=code, market=m, selection=sel, release=release,
                                 match=g['game'], scheduled_utc=start, line=line,
                                 win_push_loss=[.4,.2,.4] if line==6 else [.4,0,.6]))
    native = dict(source=dict(sha256=day.SOURCE, timestamp='2026-12-21T16:04:29.373357Z'),
                  cutoff_exclusive='2026-12-21', prior_finals=584, rows=rows)
    return native, games, pub, deepcopy(pub)


class Individual(unittest.TestCase):
    def test_sealed_totals(self):
        r = day.evaluate(*fixture())
        self.assertEqual(set(r['scores']), {'ML','PL'})
        self.assertEqual(len(r['events']['ML']), 3)
        self.assertEqual(sum(x['total']==6.5 for x in r['pairs']), 4)
        self.assertEqual(sum(x['final_away_home'] is None for x in r['pairs']), 2)

    def test_reject_collision(self):
        args = fixture()
        args[0]['rows'][1] = args[0]['rows'][0]
        with self.assertRaises(ValueError):
            day.evaluate(*args)

    def test_identity(self):
        for k,v in [('selection','TOR'), ('line',6), ('win_push_loss',[.1,0,.2]), ('release',day.V15)]:
            args = fixture()
            args[0]['rows'][0][k] = v
            with self.assertRaises(ValueError):
                day.evaluate(*args)

    def test_external(self):
        args = fixture()
        args[2][0]['away'] = 'TOR'
        with self.assertRaises(ValueError):
            day.evaluate(*args)

    def test_snapshot(self):
        for k,v in [('timestamp','2026-12-21T20:00:00Z'),('sha256','wrong')]:
            args = fixture()
            args[0]['source'][k] = v
            with self.assertRaises(ValueError):
                day.evaluate(*args)

    def test_live(self):
        finals = dict(day.FINALS)
        finals['2026020585'] = ('WSH @ TOR', 3, 0, 'LIVE')
        with self.assertRaises(ValueError):
            day.evaluate(*fixture(), finals=finals)

    def test_shadow_inputs(self):
        for k,v in [('final',[3,3]), ('start','2026-10-29T18:22:00Z')]:
            d = shadow.read_panel()
            d['games'][0][k] = v
            with self.assertRaises(ValueError):
                shadow.validate(d)

    def test_shadow_repeated(self):
        d = shadow.read_panel()
        d['games'][1] = d['games'][0]
        with self.assertRaises(ValueError):
            shadow.validate(d)

    def test_shadow_baseline(self):
        d = shadow.read_panel()
        d['games'][0]['markets']['ML']['anchor'][0] += .01
        with self.assertRaises(ValueError):
            shadow.analyze(d)

    def test_push(self):
        self.assertAlmostEqual(shadow.score([.4,.2], 1)[0], .96)

    def test_quadrature_and_archive(self):
        d = shadow.read_panel()
        actual = shadow.analyze(d)
        high = shadow.analyze(d, 15)
        expected = json.loads((shadow.BASE/'2026-12-21-nhl-plan-a-individual-shadow-results.json').read_text())

        def compare(a,b,tol):
            if isinstance(a,dict):
                self.assertEqual(a.keys(),b.keys())
                for k in a:
                    if k != 'order':
                        compare(a[k],b[k],tol)
            elif isinstance(a,list):
                self.assertEqual(len(a),len(b))
                for x,y in zip(a,b):
                    compare(x,y,tol)
            elif isinstance(a,float):
                self.assertAlmostEqual(a,b,delta=tol)
            else:
                self.assertEqual(a,b)

        compare(actual, expected, 1e-11)
        compare(actual, high, 1e-8)
        self.assertEqual(actual['selected_games'],10)
        self.assertLess(actual['issued']['PL']['log_loss']['delta'],0)
        self.assertGreater(actual['retrospective']['selected_PL']['log_loss']['delta'],0)
        for k in ('OU','6.0','6.5'):
            r = actual['retrospective'][k]
            for n in ('day0','anchor','integrated'):
                self.assertAlmostEqual(r['log_loss'][n],r['push_log'][n]+r['direction_contribution'][n])
