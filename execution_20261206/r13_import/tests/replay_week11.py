"""Run untouched historical scorer in a temporary directory; compare archived outputs."""
from pathlib import Path
import tempfile, zipfile, subprocess, sys, json
import pandas as pd
import numpy as np
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    with zipfile.ZipFile(root/'models/NCAAFB_week11_complete_dual_score.zip') as z:
        z.extractall(p)
    expected=pd.read_csv(p/'NCAAFB_WEEK11_ALL_67_GAMES_DUAL_SCORE.csv')
    subprocess.run([sys.executable,str(p/'score_both.py')],check=True,capture_output=True,text=True)
    actual=pd.read_csv(p/'results/ALL_62_GAMES_BOTH_MODEL_TIERS.csv')
    keys=['EventID','Market']; assert not expected.duplicated(keys).any() and not actual.duplicated(keys).any()
    expected=expected.set_index(keys).sort_index(); actual=actual.set_index(keys).sort_index()
    assert expected.index.equals(actual.index)
    errors={}
    for c in ['ChampionP','ChallengerP','ChampionEV','ChallengerEV','ChampionFullKelly','ChallengerFullKelly']:
        a,b=expected[c],actual[c]; assert a.isna().equals(b.isna()); assert np.allclose(a,b,atol=1e-12,rtol=0,equal_nan=True)
        errors[c]=float((a-b).abs().max())
    for c in ['ChampionTier','ChallengerTier']:
        assert expected[c].fillna('').equals(actual[c].fillna(''))
    print(json.dumps({'result':'PASS','games':len(set(expected.index.get_level_values(0))),'market_records':len(expected),'max_absolute_errors':errors,'tiers':'exact'},indent=2))
