"""Date-independent Shadow V3 research adapter; no feature refresh or production approval."""
import argparse,csv,math,sys
from datetime import date
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from sports_platform.models.ncaafb_shadow import FrozenShadow
from sports_platform.analytics import expected_value,full_kelly

def read(path):
    with open(path,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def number(s):
    try:v=float(s);return v if math.isfinite(v) else None
    except (ValueError,TypeError):return None

def score(board,features,day):
    date.fromisoformat(day)
    model=FrozenShadow(ROOT); indexed={}
    for f in features:
        key=f['matchup']
        if key in indexed:raise ValueError('Duplicate feature matchup: '+key)
        indexed[key]=f
    out=[];seen=set()
    for q in board:
        if q.get('sport','NCAAFB')!='NCAAFB' or q.get('tip','')[:10]!=day:continue
        k=q['away']+' @ '+q['home']; f=indexed.get(k,{})
        line,ao,ho=[number(q.get(x)) for x in ('away_line','away_spread_odds','home_spread_odds')]
        slope=number(f.get('slope_diff')); error='';p=None
        if q.get('period','Full Game').strip().lower() not in ('full game','full_game','game','fg'):error='Unsupported period'
        elif slope is None:error='Missing slope feature'
        elif line is None or ao is None or ho is None:error='Missing paired spread quotes'
        elif abs(ao)<100 or abs(ho)<100 or ao!=int(ao) or ho!=int(ho) or line*2!=round(line*2):error='Invalid spread contract'
        else:p=model.predict(line,ao,ho,slope)
        for side,odds,l in [('Away',ao,line),('Home',ho,-line if line is not None else None)]:
            key=(q['tip'],k,q.get('period','Full Game'),side,l,odds)
            if key in seen:raise ValueError('Duplicate quote contract: '+str(key))
            seen.add(key)
            w,push,loss=(p if side=='Away' else (p[2],p[1],p[0])) if p is not None else (None,None,None)
            out.append(dict(tip=q['tip'],matchup=k,market='Spread',period=q.get('period','Full Game'),side=side,line=l,odds=odds,model_version=model.manifest['model_id'],p_win=w,p_push=push,p_loss=loss,ev=expected_value(w,push,odds) if w is not None else None,full_kelly=full_kelly(w,push,odds) if w is not None else None,adjusted_kelly=None,tier='Research only' if p is not None else 'Unscored',status=error or 'RESEARCH_ONLY',feature_source=f.get('source',f.get('scope','')),quote_source=q.get('source',''),production='NO'))
    return sorted(out,key=lambda x:(x['tip'],x['matchup'],x['side']))

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--date',required=True);ap.add_argument('--board',required=True,type=Path);ap.add_argument('--features',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);a=ap.parse_args()
    rows=score(read(a.board),read(a.features),a.date)
    if not rows:ap.error('No matching NCAAFB board rows for requested date')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(f'{len(rows)} spread records; {sum(r["ev"] is not None for r in rows)} evaluated; RESEARCH ONLY')
if __name__=='__main__':main()
