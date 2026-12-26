import {need,equal,near} from "./pinned-archive.mjs";
const avg=(xs,k)=>xs.reduce((a,x)=>a+x[k],0)/xs.length;
function predict(h,a,p){
  const hs=h.filter(x=>x[p]!==null).map(x=>x[p]),as=a.filter(x=>x[p]!==null).map(x=>x[p]);
  need(hs.length>0&&as.length>0,"Empty period history");
  const home=(avg(hs,0)+avg(as,1))/2,away=(avg(as,0)+avg(hs,1))/2;
  return {home,away,total:home+away,margin:home-away};
}
export function replayHistory(snapshot,computed,report){
  const target=snapshot.provider_date,earliest=new Date(Date.parse(target)-60*86400000).toISOString().slice(0,10);
  const expected=new Set(snapshot.entries.flatMap(x=>[x.home,x.away]));
  need(Object.keys(computed.teams).length===expected.size,"Team coverage mismatch");
  const games=new Map();let ft=0,ht=0,ht7=0,comparisons=0,fullHT=0;
  const scoreOk=x=>Array.isArray(x)&&x.length===2&&x.every(v=>Number.isInteger(v)&&v>=0);
  for(const [team,rows] of Object.entries(computed.teams)){
    need(expected.has(team)&&rows.length===20,"Unexpected team or FT count");
    const seen=new Set();
    for(const [i,r] of rows.entries()){
      need(/^\d{4}-\d\d-\d\d$/.test(r.date)&&r.date>=earliest&&r.date<target&&(!i||rows[i-1].date>r.date),"Historical dates out of order or cutoff");
      need(!seen.has(r.date)&&["H","A"].includes(r.venue)&&r.opp!==team&&scoreOk(r.FT),"Invalid team-game");
      seen.add(r.date);ft++;
      if(r.HT!==null){need(scoreOk(r.HT)&&r.HT.every((v,j)=>v<=r.FT[j]),"Invalid HT");ht++;if(i<7)ht7++;}
      else need(i>=7,"Missing recent HT");
      const home=r.venue==="H"?team:r.opp,away=r.venue==="H"?r.opp:team,key=[r.date,home,away].join("|");
      const oriented=x=>x===null?null:r.venue==="H"?x:[x[1],x[0]];
      const f=oriented(r.FT),h=oriented(r.HT),prior=games.get(key);
      if(prior)need(equal(prior.FT,f)&&(!prior.HT||!h||equal(prior.HT,h)),"Conflicting mirrored score "+key);
      games.set(key,{FT:f,HT:prior?.HT??h});
    }
  }
  for(const f of report.fixtures){
    const e=snapshot.entries.find(x=>x.id===f.id);need(e,"Unexpected replay fixture");
    const h=computed.teams[e.home],a=computed.teams[e.away];
    for(const p of ["FT","HT"]){
      const w7=predict(h.slice(0,7),a.slice(0,7),p),w20=predict(h,a,p),venue=predict(h.filter(x=>x.venue==="H"),a.filter(x=>x.venue==="A"),p);
      const home=(w7.home+w20.home)/2,away=(w7.away+w20.away)/2,base={home,away,total:home+away,margin:home-away};
      const n=[h.filter(x=>x[p]!==null).length,a.filter(x=>x[p]!==null).length],strict=n.every(x=>x===20);
      need(equal(n,f.periods[p].n)&&strict===f.periods[p].strict,"Window label mismatch");
      if(p==="HT"&&strict)fullHT++;
      for(const [key,obj] of Object.entries({w7,w20,venue,base}))for(const k of Object.keys(obj)){need(near(obj[k],f.periods[p][key][k]),"Forecast arithmetic mismatch "+f.id+" "+p+" "+key+" "+k);comparisons++;}
    }
  }
  need(ft===report.coverage.FT_team_observations&&ht===report.coverage.HT_team_observations&&ht7===report.coverage.HT_recent7&&ft-ht===report.coverage.HT_missing&&fullHT===report.coverage.full_HT_20_pairs,"Reported history coverage differs");
  return {FT_team_observations:ft,HT_team_observations:ht,HT_recent7:ht7,unique_games:games.size,unique_games_with_HT:[...games.values()].filter(x=>x.HT).length,full_HT_pairs:fullHT,arithmetic_checks:comparisons,strict_as_of_verified:false,note:"Date and arithmetic replay only, not independent event-time or publication verification"};
}
