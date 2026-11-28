"""Research-only normalized-board scoring. Frozen conditional and unconditional EV kept separate."""
import argparse, csv, json, io, zipfile
from pathlib import Path
from datetime import date
import numpy as np
from scipy.special import expit
from score_shadow import ROOT, read, number, score as shadow_score
from sports_platform.analytics import expected_value, full_kelly, profit_multiple

ML='EXISTING-W8PLUS-ML-UNCHANGED'; OU='EXISTING-OU-RESEARCH-UNCHANGED'; CH='FROZEN-CONTINUOUS-v1-20261023'

def valid_odds(o):
    return o is not None and abs(o)>=100 and o==int(o)

def frozen():
    with zipfile.ZipFile(ROOT/'models/NCAAFB_week11_complete_dual_score.zip') as z:
        a=json.loads(z.read('inputs/authority.json'))
        q=list(csv.DictReader(io.StringIO(z.read('inputs/posterior_quadrature.csv').decode('utf-8-sig'))))
    i,s,w=[np.array([float(r[k]) for r in q]) for k in ('Intercept','Slope','PosteriorWeight')]
    if abs(w.sum()-1)>1e-10:raise ValueError('Invalid posterior weights')
    return a['ModelVersion'],{r['Group']:r['ModelP'] for r in a['Calibration']},lambda v:float(w@expit(i+s*(v-1.243)))

def score(board,features,day):
    date.fromisoformat(day); ver,cal,continuous=frozen(); fs={f['matchup']:f for f in features}
    if len(fs)!=len(features):raise ValueError('Duplicate feature matchups')
    out=[]; seen=set()
    for q in board:
        if q.get('sport','NCAAFB')!='NCAAFB' or (q.get('tip') or q.get('date',''))[:10]!=day:continue
        k=q['away']+' @ '+q['home']; f=fs.get(k,{}); period=q.get('period') or 'Full Game'; full=period.lower() in ('full game','full_game','game','fg'); tip=q.get('tip') or ''
        line,ao,ho,am,hm,total,oo,uo=[number(q.get(x)) for x in ('away_line','away_spread_odds','home_spread_odds','away_ml','home_ml','total','over_odds','under_odds')]
        z,slope,pfpa=[number(f.get(x)) for x in ('z','slope_diff','pfpa')]
        def row(market,side,l,o,model,tier,reason,p=None,adj=None,segment=None):
            conditional=p is not None and market!='Moneyline' and l is not None and l.is_integer()
            ev=expected_value(p,0,o) if p is not None else None
            if ev is not None and ev<=0:tier='Pass'
            out.append(dict(date=day,tip=tip,matchup=k,period=period,market=market,side=side,selection=q['away'] if side=='Away' else q['home'] if side=='Home' else side,line=l,odds=o,model_version=model,tier=tier,segment=segment,p_win=None if conditional else p,p_push=0. if p is not None and not conditional else None,conditional_probability=p if conditional else None,conditional_ev=ev if conditional else None,ev=None if conditional else ev,full_kelly=full_kelly(p,0,o) if p is not None else None,adjusted_kelly=adj,baseline_ev=None,cash_bets=None,cash_pnl=None,cash_pnl_per_bet=None,cash_coverage=None,paper_bets=None,paper_pnl=None,paper_pnl_per_bet=None,paper_coverage=None,status=reason,production='NO',feature_source=f.get('source',f.get('scope','')),quote_source=q.get('source','')))
        for market,side,l,o in [('Spread','Away',line,ao),('Spread','Home',-line if line is not None else None,ho),('Moneyline','Away',None,am),('Moneyline','Home',None,hm),('Total','Over',total,oo),('Total','Under',total,uo)]:
            key=(tip,k,period,market,side,l,o)
            if key in seen:raise ValueError('Duplicate contract '+str(key))
            seen.add(key)
            models=(ver,CH) if market=='Spread' else (ML,) if market=='Moneyline' else (OU,)
            for model in models:
                tier='Unscored';reason='Unsupported period' if not full else 'Missing or invalid price' if not valid_odds(o) else '';p=None;adj=None;seg=None
                if not reason and market=='Spread':
                    if z is None or slope is None or l is None:reason='Missing slope or line'
                    elif l*2!=round(l*2):reason='Unsupported spread increment'
                    elif not f:reason='Missing feature'
                    elif (slope>0)!=(side=='Away') or l<=0 or abs(z)<1.243:reason='Original spread eligibility not met';tier='Pass'
                    else:
                        seg='Strong' if abs(z)>=1.75 else 'Moderate';tier='B+ provisional' if seg=='Strong' else 'B provisional';p=cal[seg] if model==ver else continuous(abs(z));reason='RESEARCH_ONLY; supplied retrospective features; FBS/week scope not independently certified'
                elif not reason and market=='Moneyline':
                    if not valid_odds(am) or not valid_odds(hm) or total is None:reason='Missing paired ML or total quote'
                    elif o!=max(am,hm) or am==hm or not 250<=o<=400 or not 45<=total<=55:reason='Original ML eligibility not met';tier='Pass'
                    else:reason='Week 13 probability authority withheld; no ML probability emitted'
                elif not reason and market=='Total':
                    if pfpa is None or l is None:reason='Missing PFPA or total'
                    elif l*2!=round(l*2):reason='Unsupported total increment'
                    elif side!='Under' or pfpa-l>-5:reason='Original PFPA Under eligibility not met';tier='Pass'
                    else:p=54/99;tier='Lean';adj=0.;seg='PFPA Under';reason='RESEARCH_ONLY; original zero allocation'
                row(market,side,l,o,model,tier,reason,p,adj,seg)
    # Shadow has its own original push-aware probability model. Only scheduled full-game records go through it.
    sh=shadow_score([q for q in board if q.get('tip') and (q.get('period') or 'Full Game').lower() in ('full game','full_game','game','fg')],features,day)
    for r in sh:
        base=next(x for x in out if all(x[k]==r[k] for k in ('tip','matchup','market','side','line','odds')))
        out.append({**base,**{k:r[k] for k in ('model_version','p_win','p_push','ev','full_kelly','adjusted_kelly','tier','status','production')},'segment':None,'conditional_probability':None,'conditional_ev':None})
    return sorted(out,key=lambda x:(x['tip'] or '9999',x['matchup'],x['period'],x['market'],x['side'],x['model_version']))

def write(path,rows):
    if not rows:raise ValueError('No matching contracts')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--date',required=True);p.add_argument('--board',type=Path,required=True);p.add_argument('--features',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=score(read(a.board),read(a.features),a.date);write(a.output,r);print(len(r),'records;',sum(x['ev'] is not None for x in r),'unconditional EV;',sum(x['conditional_ev'] is not None for x in r),'conditional EV; research only')
if __name__=='__main__':main()
