// Research-only paired-score duplicate and calendar-block diagnostic. Synthetic fixture; no observed quotes. Input scores must already be validated and comparable within a single frozen evaluation specification.
function evaluate(rows, {origin="2020-01-01", days=1, minBlocks=20}={}) {
  const req=(v,m)=>{if(!v)throw Error(m)};
  const day=s=>{req(typeof s==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(s)&&Number.isFinite(Date.parse(s))&&new Date(s+"T00:00:00Z").toISOString().slice(0,10)===s,"invalid date");return Date.parse(s)/86400000};
  const start=day(origin);
  req(Number.isSafeInteger(days)&&days>0&&Number.isSafeInteger(minBlocks)&&minBlocks>=2,"invalid policy");
  req(Array.isArray(rows)&&rows.length>0,"empty rows");
  const ids=new Set(), combinations=new Map(), games=new Map(), slates=new Map();
  for(const r of rows){
    const d=day(r.date); req(d>=start,"date before origin");
    req(typeof r.id==="string"&&r.id.length&&!ids.has(r.id),"duplicate ticket id");ids.add(r.id);
    req(Array.isArray(r.legs)&&r.legs.length>=2&&r.legs.length<=6,"invalid legs");
    req(r.legs.every(l=>l&&typeof l.game==="string"&&l.game.length&&typeof l.selection==="string"&&l.selection.length),"invalid leg identity");
    req(new Set(r.legs.map(l=>l.game)).size===r.legs.length,"repeated game");
    req(Number.isFinite(r.brier)&&Number.isFinite(r.log),"invalid paired delta");
    const ordered=r.legs.map(l=>[l.game,l.selection]).sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b)));
    for(const [g] of ordered){req(!games.has(g)||games.get(g)===r.date,"event assigned multiple dates");games.set(g,r.date)}
    const key=JSON.stringify(ordered);
    if(combinations.has(key)){
      const old=combinations.get(key);
      req(old.date===r.date&&old.brier===r.brier&&old.log===r.log,"conflicting duplicate combination");
      continue;
    }
    combinations.set(key,r);
    const s=slates.get(d)??{n:0,brier:0,log:0};
    s.n++;s.brier+=r.brier;s.log+=r.log;slates.set(d,s);
  }
  const daily=[...slates].sort((a,b)=>a[0]-b[0]).map(([d,s])=>({d,n:s.n,brier:s.brier/s.n,log:s.log/s.n}));
  const blocks=new Map();
  for(const s of daily){const i=Math.floor((s.d-start)/days);const b=blocks.get(i)??{n:0,brier:0,log:0};b.n++;b.brier+=s.brier;b.log+=s.log;blocks.set(i,b)}
  const means=[...blocks].map(([i,b])=>({index:i,dates:b.n,brier:b.brier/b.n,log:b.log/b.n}));
  const mean=(a,k)=>a.reduce((s,x)=>s+x[k],0)/a.length;
  return {rawTickets:rows.length,uniqueCombinations:combinations.size,duplicates:rows.length-combinations.size,uniqueGames:games.size,dates:daily.length,blocks:means.length,dailyBrier:mean(daily,"brier"),dailyLog:mean(daily,"log"),equalBlockBrier:mean(means,"brier"),equalBlockLog:mean(means,"log"),intervalStatus:means.length<minBlocks?"insufficient_blocks":"requires_dependence_review"};
}

function selftest(){
 const make=(date,id,games,brier,log)=>({date,id,legs:games.map(g=>({game:g,selection:g+"-A"})),brier,log});
 const rows=[make("2020-01-02","a",["g1","g2"],-.081904,-.182322),make("2020-01-02","b",["g1","g3"],.090096,.223144),make("2020-01-03","c",["g4","g5"],-.081904,-.262364),make("2020-01-04","d",["g6","g7"],.034096,.223144)];
 const dup=Array.from({length:9},(_,i)=>({...rows[2],id:"clone"+i,legs:[...rows[2].legs].reverse()}));
 const clean=evaluate(rows), augmented=evaluate([...rows,...dup]), two=evaluate(rows,{days:2}), seven=evaluate(rows,{days:7});
 const tests=[];const test=(name,f)=>{if(!f())throw Error(name);tests.push(name)};
 const near=(a,b)=>Math.abs(a-b)<1e-10;
 const rejects=(r,opts,msg)=>{try{evaluate(r,opts);return false}catch(e){return e.message.includes(msg)}};
 test("clean counts",()=>clean.uniqueCombinations===4&&clean.uniqueGames===7&&clean.dates===3);
 test("reversed duplicates removed",()=>augmented.duplicates===9&&augmented.uniqueCombinations===4);
 test("duplicate invariant brier",()=>near(clean.dailyBrier,augmented.dailyBrier));
 test("duplicate invariant log",()=>near(clean.dailyLog,augmented.dailyLog));
 test("duplicate id rejects",()=>rejects([rows[0],rows[0]],{},"duplicate ticket id"));
 test("conflicting duplicate rejects",()=>rejects([...rows,{...rows[0],id:"e",log:0}],{},"conflicting duplicate"));
 test("event across dates rejects",()=>rejects([...rows,make("2020-01-05","e",["g1","g8"],0,0)],{},"multiple dates"));
 test("repeated event rejects",()=>rejects([make("2020-01-02","e",["g1","g1"],0,0)],{},"repeated game"));
 test("nonfinite delta rejects",()=>rejects([{...rows[0],log:Infinity}],{},"invalid paired delta"));
 test("invalid date rejects",()=>rejects([{...rows[0],date:"2020-02-30"}],{},"invalid date"));
 test("calendar grouping",()=>two.blocks===2&&seven.blocks===1);
 test("insufficient blocks abstain",()=>seven.intervalStatus==="insufficient_blocks");
 test("no automatic inference at threshold",()=>evaluate(rows,{minBlocks:3}).intervalStatus==="requires_dependence_review");
 test("origin boundary",()=>rejects(rows,{origin:"2020-01-03"},"date before origin"));
 test("distinct selections stay distinct",()=>evaluate([rows[0],{...rows[0],id:"new",legs:[{...rows[0].legs[0],selection:"other"},rows[0].legs[1]]}]).uniqueCombinations===2);
 return {tests:tests.length,names:tests,clean,augmented,two,seven,naiveTicketBrier:[...rows,...dup].reduce((s,r)=>s+r.brier,0)/13,naiveTicketLog:[...rows,...dup].reduce((s,r)=>s+r.log,0)/13};
}

console.log(JSON.stringify(selftest(),null,2));
export {evaluate};
