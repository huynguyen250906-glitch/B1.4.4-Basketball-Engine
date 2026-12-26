import {instant,classifyFixtures} from "./c20-core.mjs";
import {auditRun} from "./run-contract.mjs";
import {need,equal,near,readPinned,gitLock} from "./pinned-archive.mjs";
const norm=x=>({BRK:"BKN",CHO:"CHA",GS:"GSW",NO:"NOP",NY:"NYK",SA:"SAS",UTAH:"UTA",WSH:"WAS"}[x]??x);
function time(s){return instant(s.replace(/T(\d\d:\d\d)(Z|[+-]\d\d:\d\d)$/,"T$1:00$2"));}
const fields=["period","kind","side","line","hk"];
function sameMarket(a,b){return fields.every(k=>a[k]===b[k]);}
export function auditManual(snapshot,report,state,schedule,collectorAt,freezeAt){
  need(state.sport==="basketball"&&report.engine===state.champion&&snapshot.engine===report.engine,"Wrong engine");
  need(snapshot.mode==="MANUAL_UPLOAD_IMMEDIATE_ANALYSIS_ALL_FIXTURES"&&report.batch===snapshot.batch,"Wrong manual batch");
  need(report.status==="FROZEN_PAPER_DIAGNOSTIC"&&!report.weights_changed&&!report.champion_changed,"Invalid frozen diagnostic state");
  const cutoff=instant(report.analysis_cutoff_vn),req=instant(snapshot.observed_request_clock),freeze=instant(freezeAt);
  need(req<=cutoff&&cutoff<=freeze&&instant(collectorAt)<=req,"Invalid input/freeze chronology");
  need(snapshot.entries.length===snapshot.fixture_count&&snapshot.entries.length===report.fixtures.length,"Fixture count mismatch");
  const request=snapshot.entries.map(e=>{
    const ss=schedule.filter(x=>String(x.game_id)===e.id);
    need(ss.length===1,"Schedule identity missing or duplicate");
    const x=ss[0];
    need(norm(x.home_abbreviation)===e.home&&norm(x.away_abbreviation)===e.away&&time(x.date)===instant(e.scheduled_start),"Schedule mismatch "+e.id);
    need(x.status_type_state==="pre"&&x.status_type_completed===false,"Archived provider state not PRE");
    need(freeze<instant(e.scheduled_start),"Commit not before scheduled start");
    return {id:e.id,start_at:e.scheduled_start,status:"PRE",requested_markets:["FT-handicap","FT-total","HT-handicap","HT-total"]};
  });
  const scope=classifyFixtures(request,"manual",report.analysis_cutoff_vn,state.rules);
  need(scope.every(x=>x.status==="IN_SCOPE"),"Manual scope incomplete");
  const marketMap=new Map(), fixtureMap=new Map();
  const fixtures=report.fixtures.map(f=>{
    const e=snapshot.entries.find(x=>x.id===f.id);
    need(e&&["fixture_code","home","away","scheduled_start"].every(k=>e[k]===f[k]),"Fixture metadata changed");
    need(!fixtureMap.has(f.fixture_code),"Duplicate fixture code");fixtureMap.set(f.fixture_code,f);
    for(const p of ["FT","HT"]){const q=e[p];need(Array.isArray(q)&&q.length===6&&q.every(Number.isFinite)&&q[0]>=0&&[q[0],q[3]].every(v=>Number.isInteger(v*4))&&[q[1],q[2],q[4],q[5]].every(v=>v>0),"Malformed original quote");need(equal(f[p],q),"Original quote array altered "+f.id+" "+p);}
    return {id:f.id,scope_status:"IN_SCOPE",markets:f.markets.map(m=>{
      need(["HT","FT"].includes(m.period)&&["TX","HDC"].includes(m.kind),"Invalid market");
      need(m.code===f.fixture_code+"-"+m.period+"-"+m.kind&&!marketMap.has(m.code),"Market code mismatch");
      const [L,ov,un,S,ho,aw]=e[m.period];const tx=m.kind==="TX";
      need(tx?["OVER","UNDER"].includes(m.side):[f.home,f.away].includes(m.side),"Invalid market side");
      const expectedLine=tx?L:m.side===f.home?S:-S,expectedOdds=tx?(m.side==="OVER"?ov:un):(m.side===f.home?ho:aw);
      need(m.line===expectedLine&&m.hk===expectedOdds,"Original selected price or line changed "+m.code);
      need(m.grade==="U"&&m.p===null&&m.EV===null,"Unverified probability or grade");
      marketMap.set(m.code,{...m,fixture_id:f.id});
      return {code:m.code,key:m.period+"-"+(tx?"total":"handicap"),status:"DIAGNOSTIC"};
    })};
  });
  const markers=report.research_markers.map(m=>{
    const f=fixtureMap.get(m.fixture),q=marketMap.get(m.market_code);
    need(f&&q&&q.fixture_id===f.id&&sameMarket(m,q)&&equal(f.selection,m),"Marker does not match frozen market");
    need(m.paper_only===true&&m.grade==="U"&&m.probability===null&&m.EV===null,"Invalid marker claim");
    return {id:m.id,market_code:m.market_code,fixture_id:f.id};
  });
  const groups=report.groups.map(g=>{
    need(g.paper_only===true&&g.grade==="U"&&g.probability===null&&g.EV===null,"Invalid group claim");
    need(Array.isArray(g.markers)&&Array.isArray(g.legs)&&g.markers.length===g.legs.length,"Group legs mismatch");
    for(let i=0;i<g.markers.length;i++){
      const m=report.research_markers.find(x=>x.id===g.markers[i]),leg=g.legs[i];
      need(m&&leg.code===m.market_code&&sameMarket(m,leg),"Group leg changed");
    }
    need(near(g.decimal_product,g.legs.reduce((s,m)=>s*(1+m.hk),1)),"Group product mismatch");
    return {id:g.id,legs:g.markers};
  });
  const audit=auditRun({sport:"basketball",engine:report.engine,mode:"manual",requested:request,fixtures,markers,groups,no_group_reason:report.group_note},state);
  need(audit.markets===snapshot.market_count&&snapshot.price_count===audit.markets*2&&report.coverage.fixtures===audit.fixtures&&report.coverage.markets===audit.markets&&report.coverage.prices===snapshot.price_count&&report.group_count===audit.groups&&report.group_cap===audit.cap,"Declared coverage mismatch");
  return {...audit,prices:snapshot.price_count,freeze_before_schedule:true,actual_tipoff_verified:false,strict_primary_eligible:false};
}
export function replayRegistered(root,entry,state){
  const snap=readPinned(root,entry.snapshot),report=readPinned(root,entry.report);
  const source=readPinned(root,entry.schedule);
  need(snap.schedule.path===entry.schedule.path&&snap.schedule.blob_sha===entry.schedule.blob_sha,"Schedule pin mismatch");
  const lock=gitLock(root,entry.freeze_commit,entry.report);
  const snapshotLock=gitLock(root,entry.freeze_commit,entry.snapshot);
  need(lock===snapshotLock,"Snapshot not present at freeze");
  need(instant(lock)===instant(entry.freeze_at),"Stored freeze time differs from Git committer timestamp");
  return auditManual(snap,report,state,source,snap.schedule.collector_at,lock);
}
