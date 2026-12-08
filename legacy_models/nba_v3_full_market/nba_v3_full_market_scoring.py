"""
NBA Model Authority V3 — full-market contract scoring layer.

Scope:
- Inherits structural game forecasts from NBA_MODEL_AUTHORITY_V2_V27.
- Assigns Broad P/EV/Full Kelly to every valid current ML, spread, and total contract.
- Does NOT promote new production tiers.
- Existing V27 B/B+ tier rules remain the wager-authorization layer.
"""
from __future__ import annotations
import math, json
from pathlib import Path

DEFAULT_CONFIG = Path(__file__).with_name("NBA_MODEL_AUTHORITY_V3_FULL_MARKET_CONFIG.json")

def implied_prob(american: float) -> float:
    return 100/(american+100) if american > 0 else -american/(-american+100)

def net_payout(american: float) -> float:
    return american/100 if american > 0 else 100/(-american)

def no_vig_pair(away_odds: float, home_odds: float):
    a,h=implied_prob(away_odds),implied_prob(home_odds)
    z=a+h
    if not (z>0):
        raise ValueError("Invalid two-sided moneyline.")
    return a/z,h/z

def logistic(x: float) -> float:
    if x >= 0:
        e=math.exp(-x)
        return 1/(1+e)
    e=math.exp(x)
    return e/(1+e)

def logit(p: float) -> float:
    p=min(max(p,1e-12),1-1e-12)
    return math.log(p/(1-p))

def ev_push(p_win: float, p_push: float, p_loss: float, american: float) -> float:
    return p_win*net_payout(american)-p_loss

def full_kelly_push(p_win: float, p_push: float, p_loss: float, american: float) -> float:
    b=net_payout(american)
    den=b*(p_win+p_loss)
    if den <= 0:
        return 0.0
    return max(0.0,(b*p_win-p_loss)/den)

def _spread_push_prob(line: float, cfg: dict) -> float:
    if abs(line-round(line)) > 1e-9:
        return 0.0
    target=abs(int(round(line)))
    tbl=cfg["broad_scoring"]["spread"]["push_table"]
    for r in tbl:
        if int(r["abs_integer_spread"]) == target:
            return float(r["smoothed_rate"])
    return float(cfg["broad_scoring"]["spread"]["push_global_integer_rate"])

def _total_push_prob(line: float, cfg: dict) -> float:
    if abs(line-round(line)) > 1e-9:
        return 0.0
    if line <= 215:
        label="<=215"
    elif line <= 225:
        label=">215–225"
    elif line <= 235:
        label=">225–235"
    else:
        label=">235"
    for r in cfg["broad_scoring"]["total"]["push_regimes"]:
        if r["regime"] == label:
            return float(r["smoothed_rate"])
    return float(cfg["broad_scoring"]["total"]["push_global_integer_rate"])

def score_spread(pred_home_margin: float, away_line: float,
                 away_odds: float, home_odds: float, cfg: dict):
    # Away line is market-implied home winning margin in the frozen V27 convention.
    edge=pred_home_margin-away_line
    beta=float(cfg["broad_scoring"]["spread"]["beta"])
    p_home_cond=logistic(beta*(edge/10))
    pp=_spread_push_prob(away_line,cfg)
    selected="home" if edge>0 else "away"
    out={}
    for side,odds in [("away",away_odds),("home",home_odds)]:
        pcond=p_home_cond if side=="home" else 1-p_home_cond
        pw=(1-pp)*pcond
        pl=(1-pp)*(1-pcond)
        line=(-away_line) if side=="home" else away_line
        tier="Pass"; tier_cond=None; auth=False
        if side==selected and line>0 and abs(edge)>=5:
            tier="B"
            tier_cond=float(cfg["production_tiers"]["SPREAD_B"]["conditional_p"])
            auth=True
        tier_values=None
        if tier_cond is not None:
            tpw=(1-pp)*tier_cond
            tpl=(1-pp)*(1-tier_cond)
            tier_values={
                "p_win":tpw,"p_push":pp,"p_loss":tpl,
                "ev":ev_push(tpw,pp,tpl,odds),
                "full_kelly":full_kelly_push(tpw,pp,tpl,odds)
            }
        out[side]={
            "broad_p_win":pw,"broad_p_push":pp,"broad_p_loss":pl,
            "broad_ev":ev_push(pw,pp,pl,odds),
            "broad_full_kelly":full_kelly_push(pw,pp,pl,odds),
            "tier":tier,"authorized":auth,"tier_score":tier_values,
            "edge_for_side":edge if side=="home" else -edge
        }
    return out

def score_total(pred_total: float, market_total: float,
                over_odds: float, under_odds: float, cfg: dict):
    edge_under=market_total-pred_total
    b1=float(cfg["broad_scoring"]["total"]["beta1"])
    b3=float(cfg["broad_scoring"]["total"]["beta3"])
    z=edge_under/10
    p_under_cond=logistic(b1*z+b3*z**3)
    pp=_total_push_prob(market_total,cfg)
    out={}
    for side,odds in [("over",over_odds),("under",under_odds)]:
        pcond=p_under_cond if side=="under" else 1-p_under_cond
        pw=(1-pp)*pcond
        pl=(1-pp)*(1-pcond)
        tier="Pass"; tier_cond=None; auth=False
        if side=="under" and edge_under>=10:
            tier="B"
            tier_cond=float(cfg["production_tiers"]["OU_B"]["conditional_p"])
            auth=True
        tier_values=None
        if tier_cond is not None:
            tpw=(1-pp)*tier_cond
            tpl=(1-pp)*(1-tier_cond)
            tier_values={
                "p_win":tpw,"p_push":pp,"p_loss":tpl,
                "ev":ev_push(tpw,pp,tpl,odds),
                "full_kelly":full_kelly_push(tpw,pp,tpl,odds)
            }
        out[side]={
            "broad_p_win":pw,"broad_p_push":pp,"broad_p_loss":pl,
            "broad_ev":ev_push(pw,pp,pl,odds),
            "broad_full_kelly":full_kelly_push(pw,pp,pl,odds),
            "tier":tier,"authorized":auth,"tier_score":tier_values,
            "edge_for_side":edge_under if side=="under" else -edge_under
        }
    return out

def score_moneyline(structural_home_p: float, away_odds: float,
                    home_odds: float, cfg: dict):
    away_mkt,home_mkt=no_vig_pair(away_odds,home_odds)
    structural={"away":1-structural_home_p,"home":structural_home_p}
    market={"away":away_mkt,"home":home_mkt}
    residual={s:structural[s]-market[s] for s in ("away","home")}
    selected=max(residual,key=residual.get)
    out={}
    for side,odds in [("away",away_odds),("home",home_odds)]:
        broad=market[side]  # broad champion remains no-vig market
        tier="Pass"; auth=False; tier_p=None
        if side==selected and market[side] < .30 and .03 <= residual[side] < .06:
            tier="B+"
            off=.35929029695686326
            tier_p=logistic(logit(market[side])+off)
            auth=True
        elif side==selected and market[side] < .30 and .06 <= residual[side] < .08:
            tier="Lean"
        broad_ev=broad*net_payout(odds)-(1-broad)
        struct_ev=structural[side]*net_payout(odds)-(1-structural[side])
        tier_score=None
        if tier_p is not None:
            tev=tier_p*net_payout(odds)-(1-tier_p)
            tier_score={"p_win":tier_p,"p_push":0.0,"p_loss":1-tier_p,
                        "ev":tev,"full_kelly":max(0,tev/net_payout(odds))}
        out[side]={
            "broad_p_win":broad,"broad_p_push":0.0,"broad_p_loss":1-broad,
            "broad_ev":broad_ev,"broad_full_kelly":max(0,broad_ev/net_payout(odds)),
            "structural_p":structural[side],"structural_residual":residual[side],
            "structural_research_ev":struct_ev,
            "tier":tier,"authorized":auth,"tier_score":tier_score
        }
    return out

def load_config(path=DEFAULT_CONFIG):
    with open(path,"r") as f:
        return json.load(f)
