import {need} from "./pinned-archive.mjs";
import {normalizeTeam} from "./score-archive.mjs";
const average=x=>x.reduce((a,b)=>a+b,0)/x.length;
const pair=r=>Array.isArray(r)&&r.length===2&&r.every(Number.isFinite);
export function archivedPointBaseline(games,target,period){
  need(["FT","HT"].includes(period)&&/^\d{4}-\d\d-\d\d$/.test(target.date),"Invalid point request");
  const home=normalizeTeam(target.home),away=normalizeTeam(target.away);
  need(home&&away&&home!==away,"Invalid teams");
  const lower=new Date(Date.parse(target.date)-60*86400000).toISOString().slice(0,10);
  const seen=new Set();
  for(const r of games){need(r.game_key&&!seen.has(r.game_key),"Duplicate archive game");seen.add(r.game_key);}
  function window(t){return games.filter(r=>r.date>=lower&&r.date<target.date&&(r.home===t||r.away===t)).sort((a,b)=>b.date.localeCompare(a.date)).slice(0,20).map(r=>({key:r.game_key,date:r.date,score:r[period]===null?null:r.home===t?r[period]:r[period].slice().reverse()}));}
  const h=window(home),a=window(away),coverage={home:h.length,away:a.length,home_period:h.filter(r=>pair(r.score)).length,away_period:a.filter(r=>pair(r.score)).length};
  if(h.length<20||a.length<20||[...h,...a].some(r=>!pair(r.score)))return {status:"NOT_READY",period,coverage,strict_as_of_verified:false};
  function w(n){const H=h.slice(0,n),A=a.slice(0,n),home=(average(H.map(r=>r.score[0]))+average(A.map(r=>r.score[1])))/2,away=(average(A.map(r=>r.score[0]))+average(H.map(r=>r.score[1])))/2;return {home,away,total:home+away,margin:home-away};}
  const w7=w(7),w20=w(20),H=(w7.home+w20.home)/2,A=(w7.away+w20.away)/2;
  return {status:"ARCHIVE_DATE_ONLY_DIAGNOSTIC",period,coverage,w7,w20,forecast:{home:H,away:A,total:H+A,margin:H-A},history_keys:{home:h.map(r=>r.key),away:a.map(r=>r.key)},strict_as_of_verified:false,probability:null,model:"A1_RECONSTRUCTED_NOT_ORIGINAL_SOURCE"};
}
export function evaluateArchive(games){
  const rows=[],counts={FT:{ready:0,not_ready:0},HT:{ready:0,not_ready:0,missing_target:0}};
  for(const g of games)for(const p of ["FT","HT"]){
    if(g[p]===null){counts[p].missing_target++;continue;}
    const x=archivedPointBaseline(games,g,p);
    if(x.status==="NOT_READY"){counts[p].not_ready++;continue;}
    counts[p].ready++;
    rows.push({game_key:g.game_key,period:p,forecast:x.forecast,actual:g[p],error_total:g[p][0]+g[p][1]-x.forecast.total,error_margin:g[p][0]-g[p][1]-x.forecast.margin});
  }
  return {scope:"Retrospective partial archive only; same-day rows excluded; not a prospective sample",counts,rows,calibrated:false,validated:false,primary:0};
}
