# MOD-01 | Recovered V27 schedule signs and score sources

December 28, 2026. Follow-up to [paired margin attribution](MARGIN_ATTRIBUTION.md). This manual record completes the retrospective source comparison in that handoff. No scheduled slot is consumed.

R3 matches the reconstructed V27 convention on every informative scheduling contrast. R4 has the opposite sign. In all 8,909 raw feature rows, the stored difference equals the away indicator minus the home indicator. Nonzero contrasts number 2,110 for back-to-backs, 2,797 for three games in four days, and 3,082 for four games in six days. Zero contrasts provide no directional evidence. The groups overlap. This documents replay compatibility. Original training code remains unavailable.

All 8,909 keys in the original master, corrected research overlay and reconstructed features agree with both release histories through June 22, 2025. The two source score versions differ in exactly 82 games. R3 agrees with the corrected overlay on 8,909 and the original master on 8,827. R4 agrees with the original master on 8,909 and the overlay on 8,827. These versions explain the entire earlier conflict set. Independent verification of the underlying scores is a separate question.

**Decision.** Prefer the R3 schedule convention for further research. Preserve frozen R4 as operational baseline. The historical margin advantage is explainable. No new forecast or validation pairs, market-based profitability, model promotion or runtime changes. The strict comparison still requires authenticated training and selection evidence, disjoint post-freeze paired forecasts and pregame timestamps. Verify actual prices and settlement separately for profitability. Follow N28-03 and real admission under N28-04. Do not repeat the completed attribution or score-source check.

## Reproduction

The following read-only check uses the two frozen archives and NBA_V27_FORENSIC_RECOVERY_2026_10_29.zip pinned in [the prior review](SAME_DAY_R3_R4.md). With scripts/research on the import path, call reference_check on those three paths in order. Source file identifiers remain private.

```python
from nba_margin_attribution import base, read, np, io, zipfile

def reference_check(r3, r4, recovery):
    """Audit reconstructed sign direction and the original and corrected score files."""
    with zipfile.ZipFile(io.BytesIO(base.pinned(recovery.read_bytes(),base.RECOVERY))) as z:
        def index(name):
            raw = base.rows(z.read("NBA_V27_FORENSIC_RECOVERY/"+name))
            rows = {g["Game_Key"]:g for g in raw}
            base.check(len(raw)==len(rows)==8909)
            return rows
        ref=index("reconstructed_features_raw.csv")
        orig=index("data/NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv")
        fixed=index("data/corrected_score_research_overlay.csv")
    base.check(ref.keys()==orig.keys()==fixed.keys())
    out={}
    for field,flag in (("b2b","b2b"),("three4","3in4"),("four6","4in6")):
        x=np.array([[float(g[field+"_diff_home"]),float(g["away_"+flag])-float(g["home_"+flag])]
                    for g in ref.values()])
        base.check(np.isfinite(x).all())
        out[field]=dict(nonzero=int((x[:,1]!=0).sum()),away_minus_home=int((x[:,0]==x[:,1]).sum()),
                        home_minus_away=int((x[:,0]==-x[:,1]).sum()))
    def score(g):
        return float(g["Resolved_Home_Score"]),float(g["Resolved_Away_Score"])
    out["source_changes"]=sum(score(orig[k])!=score(fixed[k]) for k in ref)
    for p,sha,root,name in [(r3,base.R3,"nba_authoritative_r3/","R3"),
                            (r4,base.R4,"nba_previous_production_r4/production/","R4")]:
        g={r["game_key"]:(float(r["home_score"]),float(r["away_score"]))
           for r in read(p,sha,root)[2] if r["date"]<="2025-06-22"}
        base.check(g.keys()==ref.keys())
        out[name]=dict(matches_original=sum(g[k]==score(orig[k]) for k in ref),
                       matches_overlay=sum(g[k]==score(fixed[k]) for k in ref))
    return out
```

```json
{
  "b2b": {
    "nonzero": 2110,
    "away_minus_home": 8909,
    "home_minus_away": 6799
  },
  "three4": {
    "nonzero": 2797,
    "away_minus_home": 8909,
    "home_minus_away": 6112
  },
  "four6": {
    "nonzero": 3082,
    "away_minus_home": 8909,
    "home_minus_away": 5827
  },
  "source_changes": 82,
  "R3": {
    "matches_original": 8827,
    "matches_overlay": 8909
  },
  "R4": {
    "matches_original": 8909,
    "matches_overlay": 8827
  }
}
```
