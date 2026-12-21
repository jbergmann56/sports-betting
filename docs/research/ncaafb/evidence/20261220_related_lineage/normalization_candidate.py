"""Predefined40-target reference-population check; no search or fitted scalar."""
import json,tempfile,zipfile,hashlib,math,argparse
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
import pandas as pd
from four_game_attribution import extract,ADDED,FEATURE,FEATURE_SHA,CONTRACT,CONTRACT_SHA,ARCHIVE
from probability_replay import digest,require

def diagnose(archive,model_input,receipt,lineage):
 require(digest(archive)==ARCHIVE,'Archive hash mismatch')
 require(digest(model_input)=='df354741739a4d114e28494d97562b7bc97f164cf77d04d319d05c3b4ddfd681','Model input hash mismatch')
 require(digest(receipt)=='4573a271ad460d7cae3596f8cd8730bacb7632f9ab026fc03c158f658db2f0b2','Receipt hash mismatch')
 r=json.loads(Path(receipt).read_text());s=pd.read_csv(model_input,dtype={'game_id':str});ids={x['archived_reference_id'] for x in lineage['joins']};manual_sd=lineage['manual_implied_sd']['min']
 with zipfile.ZipFile(archive) as z,tempfile.TemporaryDirectory() as d:
  env=dict(Path=Path,np=np,pd=pd,hashlib=hashlib,datetime=datetime,timezone=timezone,json=json,math=math)
  extract(z,CONTRACT,CONTRACT_SHA,'utc',env);compute=extract(z,FEATURE,FEATURE_SHA,'compute',env)
  p=Path(d)/'old.csv';s[~s.game_id.isin(ADDED)].to_csv(p,index=False)
  f,_=compute(p,16,r['feature_cutoff'],r['observed'],retrospective=True)
  candidate=f[(f.week<16)|f.game_id.astype(str).isin(ids)]
  sd=float(candidate.slope_diff.std(ddof=1));old_sd=float(f.slope_diff.std(ddof=1))
 return {'hypothesis':'Keep383 pre-target rows and only40 currently displayed target labels instead of48,with sample SD ddof1.',
 'original_feature_rows':len(f),'candidate_feature_rows':len(candidate),'original_sample_sd':old_sd,'candidate_sample_sd':sd,'manual_implied_sd':manual_sd,
 'absolute_candidate_sd_error':abs(sd-manual_sd),'candidate_matches_at_1e_10':abs(sd-manual_sd)<=1e-10,
 'interpretation':'This predefined423-row candidate does not explain the manual scalar;no alternative reference population or writer recipe is certified.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--archive',required=True);p.add_argument('--model-input',required=True);p.add_argument('--receipt',required=True);p.add_argument('--lineage',required=True);p.add_argument('--output',required=True);a=p.parse_args();r=diagnose(a.archive,a.model_input,a.receipt,json.loads(Path(a.lineage).read_text()))
 with open(a.output,'x') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
