/**
 * Deterministic V3 formula diagnostics. Synthetic examples only.
 * Source correspondence is documented separately; no operational scorer runs here.
 */
function netPayout(odds) {
  if (!Number.isFinite(odds) || odds === 0) throw new Error("invalid American price");
  return odds > 0 ? odds / 100 : -100 / odds;
}

function implied(odds) {
  return 1 / (1 + netPayout(odds));
}

function logistic(x) {
  return x >= 0 ? 1 / (1 + Math.exp(-x)) : Math.exp(x) / (1 + Math.exp(x));
}

function broadMoneyline(structuralHomeP, awayOdds, homeOdds) {
  if (!(structuralHomeP >= 0 && structuralHomeP <= 1)) throw new Error("invalid structural probability");
  const away = implied(awayOdds), home = implied(homeOdds), sum = away + home;
  return {
    awayP: away / sum, homeP: home / sum, overround: sum,
    awayEV: (away / sum) * netPayout(awayOdds) - (1 - away / sum),
    homeEV: (home / sum) * netPayout(homeOdds) - (1 - home / sum)
  };
}

function contractEV(pDecisive, pPush, odds) {
  if (!(pPush >= 0 && pPush <= 1 && pDecisive >= 0 && pDecisive <= 1)) {
    throw new Error("invalid probability");
  }
  return (1 - pPush) * (pDecisive * netPayout(odds) - (1 - pDecisive));
}

function sideProbability(edge, market, cfg) {
  if (market === "Spread") {
    return logistic(cfg.broad_scoring.spread.beta * edge / 10);
  }
  if (market === "Total") {
    const z = edge / 10, c = cfg.broad_scoring.total;
    return logistic(c.beta1 * z + c.beta3 * z * z * z);
  }
  throw new Error("invalid market");
}

function edgeThreshold(odds, market, cfg) {
  const p = implied(odds), logOdds = Math.log(p / (1 - p));
  if (market === "Spread") return 10 * logOdds / cfg.broad_scoring.spread.beta;
  if (market !== "Total") throw new Error("invalid market");
  let low = -100, high = 100;
  for (let i = 0; i < 100; i++) {
    const middle = (low + high) / 2;
    if (sideProbability(middle, market, cfg) < p) low = middle; else high = middle;
  }
  return (low + high) / 2;
}

function auditFrozenV3(cfg) {
  if (cfg.broad_scoring.moneyline.method !== "NO_VIG_MARKET_ANCHOR") throw new Error("unexpected ML model");
  if (!(cfg.broad_scoring.spread.beta > 0 &&
        cfg.broad_scoring.total.beta1 > 0 && cfg.broad_scoring.total.beta3 > 0)) {
    throw new Error("unexpected coefficients");
  }
  let checks = 0;
  const verify = (truth) => { if (!truth) throw new Error("research diagnostic failed"); checks++; };
  const equal = (x, y) => Math.abs(x - y) < 1e-11;
  const quotePairs = [[-105,-105],[-110,-110],[-115,-115],[-120,-120],[-150,130],[155,-180],
                     [200,-230],[100,100],[110,110]];
  const moneyline = [];
  for (const [away, home] of quotePairs) {
    const reference = broadMoneyline(.5, away, home);
    verify(equal(reference.awayP + reference.homeP, 1));
    verify(equal(reference.awayEV, 1 / reference.overround - 1));
    verify(equal(reference.homeEV, reference.awayEV));
    for (const p of [.05,.35,.65,.95]) {
      const row = broadMoneyline(p, away, home);
      verify(equal(row.homeP, reference.homeP) && equal(row.awayEV, reference.awayEV));
    }
    if (reference.overround > 1) verify(reference.awayEV < 0 && reference.homeEV < 0);
    else if (reference.overround < 1) verify(reference.awayEV > 0 && reference.homeEV > 0);
    else verify(equal(reference.awayEV, 0) && equal(reference.homeEV, 0));
    moneyline.push({away_odds: away, home_odds: home, ...reference});
  }
  const thresholds = [];
  for (const odds of [-105,-110,-115,-120]) {
    const row = {odds, decisive_break_even: implied(odds)};
    for (const market of ["Spread","Total"]) {
      const edge = edgeThreshold(odds, market, cfg);
      verify(equal(sideProbability(edge, market, cfg), implied(odds)));
      for (const push of [0,.035,.10]) {
        verify(equal(contractEV(sideProbability(edge, market, cfg), push, odds), 0));
        verify(contractEV(sideProbability(edge-.001, market, cfg), push, odds) < 0);
        verify(contractEV(sideProbability(edge+.001, market, cfg), push, odds) > 0);
      }
      row[market] = edge;
    }
    thresholds.push(row);
  }
  const probabilities = [0,5,10,15].map(edge => ({
    edge, spread: sideProbability(edge,"Spread",cfg), total: sideProbability(edge,"Total",cfg)
  }));
  for (const edge of [0,1,5,10,15]) {
    for (const market of ["Spread","Total"]) {
      verify(equal(sideProbability(edge,market,cfg) + sideProbability(-edge,market,cfg),1));
      verify(contractEV(sideProbability(edge,market,cfg),1,-110) === 0);
    }
  }
  verify(sideProbability(5,"Total",cfg) < sideProbability(5,"Spread",cfg));
  const tierComparisons = [["Spread",5,"SPREAD_B"],["Total",10,"OU_B"]].map(([market,edge,key]) => {
    const broadP = sideProbability(edge,market,cfg), tierP = cfg.production_tiers[key].conditional_p;
    const broadEV = contractEV(broadP,0,-110), tierEV = contractEV(tierP,0,-110);
    verify(tierP > broadP);
    verify(tierEV > broadEV);
    return {market,edge,odds:-110,broad_p:broadP,tier_p:tierP,broad_EV:broadEV,tier_EV:tierEV};
  });
  return {checks, moneyline, thresholds, probabilities, tierComparisons,
          evidence_category:"synthetic formula diagnostics; no operational scorer execution"};
}

export {auditFrozenV3, broadMoneyline, contractEV, edgeThreshold, sideProbability};
