"""Read-only research replay of the recovered key-aware Shadow v3 frozen distribution.
The original prospective freeze remains untouched. Parameters come from its manifest.
"""
from pathlib import Path
import hashlib,json,math,csv
from ..analytics import expected_value,full_kelly
from ..reporting.consolidated import SNAP

class FrozenShadow:
    def __init__(self,root):
        self.root=Path(root)/'sports/ncaafb/recovered/20261126';self.manifest=json.loads((self.root/'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json').read_text())
        for key in ('source_params','output_file','source_historical_features'):
            f=self.root/self.manifest[key];sha_key={'source_params':'source_params_sha256','output_file':'output_sha256','source_historical_features':'source_historical_features_sha256'}[key]
            if hashlib.sha256(f.read_bytes()).hexdigest()!=self.manifest[sha_key]:raise ValueError('Frozen artifact integrity mismatch: '+str(f))
        p=json.loads((self.root/self.manifest['source_params']).read_text())['frozen_key_params'];self.sd=p['sigma'];self.k3=p['key_3_multiplier'];self.k7=p['key_7_multiplier'];self.beta=self.manifest['beta']
    def mass(self,m,mu):
        from scipy.stats import norm
        return norm.cdf((m+.5-mu)/self.sd)-norm.cdf((m-.5-mu)/self.sd)
    def cover(self,line,mu):
        from scipy.stats import norm
        target=-line
        if abs(target-round(target))<1e-8:
            w=norm.sf((target+.5-mu)/self.sd);l=norm.cdf((target-.5-mu)/self.sd);pu=1-w-l
        else:w=norm.sf((math.ceil(target)-.5-mu)/self.sd);l=1-w;pu=0
        den=1.
        for m,k in [(-3,self.k3),(3,self.k3),(-7,self.k7),(7,self.k7)]:
            extra=(k-1)*self.mass(m,mu);den+=extra
            if m+line>1e-9:w+=extra
            elif m+line< -1e-9:l+=extra
            else:pu+=extra
        return w/den,pu/den,l/den
    def predict(self,line,away_odds,home_odds,slope):
        from scipy.optimize import brentq
        def implied(o):return -o/(100-o) if o<0 else 100/(100+o)
        p=implied(away_odds)/(implied(away_odds)+implied(home_odds))
        def f(mu):
            w,_,l=self.cover(line,mu);return w/(w+l)-p
        mu=brentq(f,-line-100,-line+100,xtol=1e-11);a,push,h=self.cover(line,mu+self.beta*slope)
        return a,push,h

def rows(p):
    with Path(p).open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def replay(root,out):
    root=Path(root);out=Path(out);m=FrozenShadow(root);prior=rows(m.root/m.manifest['output_file']);errors=[]
    for x in prior:
        a,p,h=m.predict(*[float(x[k]) for k in ('away_spread','away_spread_odds','home_spread_odds','slope_diff')]);vals=(a,p,h,expected_value(a,p,float(x['away_spread_odds'])),expected_value(h,p,float(x['home_spread_odds'])))
        errors.extend(abs(float(x[k])-v) for k,v in zip(('p_away_cover','p_push','p_home_cover','shadow_away_ev','shadow_home_ev'),vals))
    assert len(prior)==61 and max(errors)<1e-10
    features={r['matchup']:r for r in rows(root/SNAP/'features_NCAAFB.csv')};board=[r for r in rows(root/SNAP/'board_normalized.csv') if r['sport']=='NCAAFB'];saved={(x['matchup'],x['side']):x for x in rows(root/SNAP/'ALL_SPORTS_BETSHEET_20261126_TIMESTAMPED.csv') if x['model']=='Shadow v3'};result=[];e=[];missing=[]
    for r in board:
        k=r['away']+' @ '+r['home'];feat=features.get(k)
        if not feat or not feat['slope_diff']:missing.append(k);continue
        a,p,h=m.predict(float(r['away_line']),float(r['away_spread_odds']),float(r['home_spread_odds']),float(feat['slope_diff']))
        for side,w,l,odds in [('Away',a,h,float(r['away_spread_odds'])),('Home',h,a,float(r['home_spread_odds']))]:
            x=saved[(k,side)];new={'p_win':w,'p_push':p,'p_loss':l,'ev':expected_value(w,p,odds),'full_kelly':full_kelly(w,p,odds)};e.extend(abs(float(x[key])-v) for key,v in new.items());result.append({'matchup':k,'side':side,'model':m.manifest['model_id'],**new,'scope':'ARCHIVE_RESEARCH_ONLY'})
    assert len(result)==126 and len(missing)==4 and max(e)<1e-9
    with (out/'shadow_replay.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(result[0]));w.writeheader();w.writerows(result)
    return {'week12_games':len(prior),'week12_numeric_cells':len(errors),'week12_max_abs_error':max(errors),'week13_rows':len(result),'week13_numeric_cells':len(e),'week13_max_abs_error':max(e),'missing_feature_matchups':missing,'scope':'frozen research replay; not a new prospective freeze'}
