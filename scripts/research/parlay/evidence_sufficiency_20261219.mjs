// P5 research-only evidence count review; not a source verifier or certification gate.
// Wilson interval illustration assumes iid Bernoulli observations, NOT overlapping parlays or actual date blocks.
function classify(e) {
  // Counts are from independent verifiers, not proof by themselves.
  const keys=["candidateRows","authenticatedPredictions","evaluationBlocks","authenticatedOffers","verifiedBonusTerms"];
  for(const k of keys) if(!Number.isSafeInteger(e[k])||e[k]<0) throw new Error("invalid evidence count: "+k);
  if(e.authenticatedPredictions>e.candidateRows) throw new Error("inconsistent prediction count");
  if(e.evaluationBlocks>e.authenticatedPredictions) throw new Error("inconsistent block count");
  if(e.authenticatedOffers>0 && e.authenticatedPredictions===0) throw new Error("offer count must be matched to authenticated predictions");
  const predictive=e.authenticatedPredictions>0&&e.evaluationBlocks>0;
  const pricing=predictive&&e.authenticatedOffers>0;
  return {predictive:predictive?"eligible_for_review":"blocked",pricing:pricing?"eligible_for_review":"blocked",bonus:pricing&&e.verifiedBonusTerms>0?"eligible_for_review":"blocked",certification:"not_certified",productionAuthorization:false};
}

function wilson(k,n,z=1.959963984540054) {
  if(!Number.isSafeInteger(n)||n<1||!Number.isSafeInteger(k)||k<0||k>n||!Number.isFinite(z)||z<=0) throw new Error("invalid binomial input");
  const p=k/n,d=1+z*z/n,c=(p+z*z/(2*n))/d,h=z*Math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d;
  return [Math.max(0,c-h),Math.min(1,c+h)];
}

function runTests(){
 const base={candidateRows:259,authenticatedPredictions:0,evaluationBlocks:0,authenticatedOffers:0,verifiedBonusTerms:0};
 const eq=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw new Error("mismatch "+JSON.stringify([a,b]));};
 const reject=(fn)=>{let ok=false;try{fn()}catch{ok=true}if(!ok)throw new Error("expected rejection")};
 const tests=[
 ()=>eq(classify(base),{predictive:"blocked",pricing:"blocked",bonus:"blocked",certification:"not_certified",productionAuthorization:false}),
 ()=>eq(classify({...base,authenticatedPredictions:2,evaluationBlocks:1}).pricing,"blocked"),
 ()=>eq(classify({...base,authenticatedPredictions:2,evaluationBlocks:1,authenticatedOffers:1}).bonus,"blocked"),
 ()=>eq(classify({...base,authenticatedPredictions:2,evaluationBlocks:1,authenticatedOffers:1,verifiedBonusTerms:1}).certification,"not_certified"),
 ()=>eq(classify({...base,authenticatedPredictions:2,evaluationBlocks:1,authenticatedOffers:1,verifiedBonusTerms:1}).productionAuthorization,false),
 ()=>reject(()=>classify({...base,authenticatedPredictions:260})),
 ()=>reject(()=>classify({...base,evaluationBlocks:1})),
 ()=>reject(()=>classify({...base,authenticatedOffers:1})),
 ()=>reject(()=>classify({...base,verifiedBonusTerms:-1})),
 ()=>reject(()=>wilson(0,0)),
 ()=>reject(()=>wilson(3,2)),
 ()=>{const [l,u]=wilson(1,2);if(Math.abs(l-.0945312)>1e-6||Math.abs(u-.9054688)>1e-6)throw new Error("incorrect Wilson bounds")},
 ()=>{const a=wilson(10,20),b=wilson(50,100);if(a[1]-a[0]<=b[1]-b[0])throw new Error("width should decline in this control")}
 ];for(const t of tests)t();return {passed:tests.length,baseline:classify(base),illustrative:[2,20,100].map(n=>({n,bounds:wilson(n/2,n)}))};
}
console.log(JSON.stringify(runTests(),null,2));
