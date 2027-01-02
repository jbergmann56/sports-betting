// Research only; synthetic fixture prices are not observed.
// Structural consistency only: independently authenticated bytes, parsed receipt,
// immutable timestamp anchor and precommitted timing policy are external prerequisites.
// No fetching, scoring, wagering, or automatic certification.
export function qualify(offer, legs, anchor, policy) {
  const fail=reason=>({consistent:false,reason});
  const utc=s=>{
    if(typeof s!=="string"||!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/.test(s))throw Error("time");
    const t=Date.parse(s);if(!Number.isFinite(t)||new Date(t).toISOString()!==s)throw Error("time");return t;
  };
  const str=s=>typeof s==="string"&&s.length>0&&s.trim()===s;
  const hash=s=>typeof s==="string"&&/^[0-9a-f]{64}$/.test(s);
  const odds=x=>typeof x==="number"&&Number.isFinite(x)&&x>1;
  const fields=["game","market","side","line","quoteId","decimalOdds"];
  const lineage=["releaseId","releaseHash","featureHash","scoreSourceHash","quoteSourceHash","startAt","scoreAt","featureCutoff","releaseFrozenAt","quoteAt","quoteReceivedAt","probabilityAsOf"];
  const eq=(x,y,keys)=>keys.every(k=>x[k]===y[k]);
  try {
    if(![policy.maxQuoteAgeMs,policy.maxReceiptLagMs].every(x=>Number.isSafeInteger(x)&&x>=0))return fail("policy");
    if(offer.book!=="Bovada"||offer.kind!=="standard_pregame"||offer.priceSource!=="captured_combined_offer"||!odds(offer.decimalOdds)||!hash(offer.sourceHash)||!str(offer.offerId))return fail("offer");
    if(!Array.isArray(legs)||legs.length<2||legs.length>16||![offer.legs,anchor.legs,anchor.offer.legs].every(x=>Array.isArray(x)&&x.length===legs.length))return fail("leg_count");
    if(!hash(anchor.manifestHash)||!eq(offer,anchor.offer,["book","kind","priceSource","decimalOdds","sourceHash","offerId","quotedAt","receivedAt"]))return fail("offer_anchor");
    const q=utc(offer.quotedAt),r=utc(offer.receivedAt),a=utc(anchor.recordedAt);
    if(q>r||r>a||r-q>policy.maxReceiptLagMs)return fail("offer_chronology");
    const games=new Set(),ids=new Set();
    for(let i=0;i<legs.length;i++){
      const l=legs[i];
      if(!["game","market","side","line","quoteId","releaseId"].every(k=>str(l[k]))||!odds(l.decimalOdds)||!["releaseHash","featureHash","scoreSourceHash","quoteSourceHash"].every(k=>hash(l[k])))return fail("leg_fields");
      if(!eq(l,offer.legs[i],fields)||!eq(l,anchor.offer.legs[i],fields)||games.has(l.game)||ids.has(l.quoteId))return fail("leg_identity");
      games.add(l.game);ids.add(l.quoteId);
      if(!eq(l,anchor.legs[i],[...fields,...lineage]))return fail("leg_anchor");
      const start=utc(l.startAt),score=utc(l.scoreAt),feature=utc(l.featureCutoff),freeze=utc(l.releaseFrozenAt),single=utc(l.quoteAt),received=utc(l.quoteReceivedAt),asof=utc(l.probabilityAsOf);
      if(feature>asof||freeze>asof||asof>score||score>q||single>received||received>score||q-single>policy.maxQuoteAgeMs||a>=start)return fail("leg_chronology");
    }
    return {consistent:true,reason:"structural_only"};
  }catch{return fail("malformed");}
}
export function selfTest(){
  const h="a".repeat(64),j="b".repeat(64),t=s=>"2026-01-01T12:00:"+s+".000Z";
  const copy=x=>JSON.parse(JSON.stringify(x));
  function fixture(){
    const legs=[1,2].map(i=>({game:"synthetic-"+i,market:"ML",side:"home",line:"NA",quoteId:"q"+i,decimalOdds:1.9,releaseId:"synthetic-release",scoreSourceHash:h,featureHash:h,releaseHash:h,quoteSourceHash:h,startAt:t("59"),scoreAt:t("20"),featureCutoff:t("00"),releaseFrozenAt:t("00"),quoteAt:t("10"),quoteReceivedAt:t("11"),probabilityAsOf:t("15")}));
    const offer={book:"Bovada",kind:"standard_pregame",priceSource:"captured_combined_offer",decimalOdds:3.5,sourceHash:j,offerId:"synthetic-offer",quotedAt:t("25"),receivedAt:t("26"),legs:legs.map(l=>Object.fromEntries(["game","market","side","line","quoteId","decimalOdds"].map(k=>[k,l[k]])))};
    return {offer,legs,anchor:{recordedAt:t("27"),manifestHash:h,offer:copy(offer),legs:copy(legs)},policy:{maxQuoteAgeMs:30000,maxReceiptLagMs:2000}};
  }
  const update=(f,k,v)=>{f.legs[0][k]=v;f.anchor.legs[0][k]=v;};
  const updateOffer=(f,k,v)=>{f.offer[k]=v;f.anchor.offer[k]=v;};
  const cases=[
    ["valid structural only",()=>{},true,"structural_only"],
    ["product price",f=>updateOffer(f,"priceSource","multiplied_singles"),false,"offer"],
    ["wrong exact line",f=>f.offer.legs[0].line="1.5",false,"leg_identity"],
    ["wrong side",f=>f.offer.legs[0].side="away",false,"leg_identity"],
    ["wrong single odds",f=>f.offer.legs[0].decimalOdds=2,false,"leg_identity"],
    ["swapped legs",f=>f.offer.legs.reverse(),false,"leg_identity"],
    ["same game",f=>{for(const x of [f.legs,f.offer.legs,f.anchor.legs,f.anchor.offer.legs])x[1].game=x[0].game},false,"leg_identity"],
    ["late anchor",f=>f.anchor.recordedAt=t("59"),false,"leg_chronology"],
    ["late score",f=>update(f,"scoreAt",t("30")),false,"leg_chronology"],
    ["late feature",f=>update(f,"featureCutoff",t("16")),false,"leg_chronology"],
    ["late release",f=>update(f,"releaseFrozenAt",t("16")),false,"leg_chronology"],
    ["missing as-of",f=>update(f,"probabilityAsOf",undefined),false,"malformed"],
    ["stale singles",f=>f.policy.maxQuoteAgeMs=1000,false,"leg_chronology"],
    ["late receipt",f=>updateOffer(f,"receivedAt",t("28")),false,"offer_chronology"],
    ["wrong offer hash",f=>f.anchor.offer.sourceHash=h,false,"offer_anchor"],
    ["wrong anchor release",f=>f.anchor.legs[0].releaseHash=j,false,"leg_anchor"],
    ["noncanonical timestamp",f=>updateOffer(f,"quotedAt","2026-01-01T12:00:25Z"),false,"malformed"],
    ["SGP excluded",f=>updateOffer(f,"kind","same_game"),false,"offer"],
    ["invalid policy",f=>f.policy.maxQuoteAgeMs=Infinity,false,"policy"],
    ["unobserved receipt",f=>delete f.offer.sourceHash,false,"offer"],
    ["quote receipt after score",f=>update(f,"quoteReceivedAt",t("21")),false,"leg_chronology"],
    ["invalid combined price",f=>updateOffer(f,"decimalOdds",1),false,"offer"],
    ["anchor combined price mismatch",f=>f.anchor.offer.decimalOdds=3.6,false,"offer_anchor"],
    ["anchor leg set mismatch",f=>f.anchor.offer.legs[0].quoteId="different",false,"leg_identity"],
    ["duplicate quote identity",f=>{for(const x of [f.legs,f.offer.legs,f.anchor.legs,f.anchor.offer.legs])x[1].quoteId=x[0].quoteId},false,"leg_identity"]
  ];
  return cases.map(([name,mutate,expected,reason])=>{
    const f=fixture();mutate(f);const x=qualify(f.offer,f.legs,f.anchor,f.policy);
    if(x.consistent!==expected||x.reason!==reason)throw Error(name+": "+JSON.stringify(x));
    return {name,passed:true,reason:x.reason};
  });
}
console.log(JSON.stringify(selfTest(),null,2));
