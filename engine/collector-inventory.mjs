import fs from "node:fs";
import path from "node:path";
import {createHash} from "node:crypto";
import {instant} from "./c20-core.mjs";
import {need,localFile,readJSON,readPinned} from "./pinned-archive.mjs";
export const LEAGUES=["NBA","CBA","KBL","NBL"];
function score(value){if(typeof value==="string"&&/^\d+$/.test(value))value=Number(value);return Number.isInteger(value)&&value>=0?value:null;}
function timestamp(raw){try{return new Date(instant(raw.replace(/T(\d\d:\d\d)(Z|[+-]\d\d:\d\d)$/,"T$1:00$2"))).toISOString();}catch{return null;}}
function id(value){return (typeof value==="string"&&value.trim()||Number.isSafeInteger(value))?String(value):null;}
export function normalizeProviderRow(league,r,day){
  need(LEAGUES.includes(league)&&r&&typeof r==="object","Unknown provider row");
  let fixture,home,away,start,status="UNVERIFIED",h,a,basis;
  if(league==="NBA"||league==="NBL"){
    fixture=id(r.game_id);home=id(r.home_id);away=id(r.away_id);start=timestamp(r.date);basis="PROVIDER_UTC";
    if(r.status_type_completed===true&&r.status_type_state==="post"&&r.status_type_name==="STATUS_FINAL")status="FINAL";
    else if(r.status_type_completed===false&&r.status_type_state==="pre"&&r.status_type_name==="STATUS_SCHEDULED")status="PRE";
    else if(r.status_type_completed===false&&r.status_type_state==="in")status="LIVE";
    h=score(r.home_score);a=score(r.away_score);
  }else if(league==="CBA"){
    fixture=id(r.schedule_id);home=id(r.home_team_id);away=id(r.visiting_team_id);start=timestamp(typeof r.schedule_time==="string"?r.schedule_time.replace(" ","T")+"+08:00":null);basis="ASIA_SHANGHAI_PROVIDER_LOCAL";
    if(r.status===4)status="FINAL";
    h=score(r.home_team_score);a=score(r.visiting_team_score);
  }else{
    fixture=id(r.gmkey);home=id(r.home_team_code);away=id(r.away_team_code);
    const t=String(r.game_start??"");
    start=/^\d{4}$/.test(t)?timestamp(r.game_date+"T"+t.slice(0,2)+":"+t.slice(2)+":00+09:00"):null;basis="ASIA_SEOUL_PROVIDER_LOCAL";
    if(r.is_started===1&&r.is_ended===1)status="FINAL";
    else if(r.is_started===0&&r.is_ended===0)status="PRE";
    else if(r.is_started===1&&r.is_ended===0)status="LIVE";
    h=score(r.home_score);a=score(r.away_score);
  }
  const issues=[];
  if(!fixture||!home||!away||home===away)issues.push("IDENTITY_UNVERIFIED");
  if(!start)issues.push("SCHEDULE_TIME_UNVERIFIED");
  if(status==="UNVERIFIED")issues.push("STATUS_UNVERIFIED");
  if(status==="FINAL"&&(h===null||a===null||h===a)){issues.push("FINAL_SCORE_INVALID");status="UNVERIFIED";}
  return {league,fixture_id:fixture,home_id:home,away_id:away,provider_day:day,start_at:start,time_basis:basis,status,FT:status==="FINAL"?[h,a]:null,HT:null,issues,actual_start_verified:false,available_at_verified:false};
}
export function inspectCollector(root,report,base,expectedDays){
  need(Array.isArray(expectedDays)&&expectedDays.length>0&&new Set(expectedDays).size===expectedDays.length,"Expected provider days required");
  instant(report.collected_at);
  const rows=[],issues=[],seen=new Map(),cells=[];
  for(const day of expectedDays){
    need(/^\d{4}-\d\d-\d\d$/.test(day),"Invalid provider day");
    for(const league of LEAGUES){
      const m=report.results?.[day]?.[league];if(!m){issues.push({day,league,reason:"MISSING_CELL"});continue;}
      cells.push({day,league,status:m.status});
      if(m.status==="FAILED"){issues.push({day,league,reason:"FAILED_FETCH"});continue;}
      need(["OK","EMPTY_UNVERIFIED","EMPTY_CONFIRMED"].includes(m.status),"Unknown transport state");
      const file=path.posix.join(base,day,league+".json"),bytes=fs.readFileSync(localFile(root,file));
      need(createHash("sha256").update(bytes).digest("hex")===m.sha256,"Collector payload hash mismatch: "+file);
      const payload=JSON.parse(bytes.toString("utf8"));
      need(Array.isArray(payload)&&payload.length===m.rows,"Collector row count mismatch");
      if(m.status==="OK")need(payload.length>0,"Empty OK");
      else {need(payload.length===0,"Nonempty empty-state payload");if(m.status!=="EMPTY_CONFIRMED"||!m.empty_confirmation_source)issues.push({day,league,reason:"EMPTY_UNVERIFIED"});}
      for(const raw of payload){
        const r=normalizeProviderRow(league,raw,day);
        r.source_path=file;r.payload_sha256=m.sha256;r.collection_run_started_at=report.collection_started_at??report.collected_at;r.observed_at=m.observed_at??null;r.available_at=null;
        const k=league+":"+r.fixture_id;
        if(r.fixture_id&&seen.has(k))issues.push({day,league,fixture_id:r.fixture_id,reason:"DUPLICATE_PROVIDER_FIXTURE",previous_day:seen.get(k)});
        if(r.fixture_id)seen.set(k,day);
        for(const reason of r.issues)issues.push({day,league,fixture_id:r.fixture_id,reason});
        rows.push(r);
      }
    }
  }
  for(const [day,ls] of Object.entries(report.results??{})){if(!expectedDays.includes(day))issues.push({day,reason:"UNEXPECTED_DAY"});for(const league of Object.keys(ls))if(!LEAGUES.includes(league))issues.push({day,league,reason:"UNEXPECTED_LEAGUE"});}
  const counts={FINAL:0,PRE:0,LIVE:0,UNVERIFIED:0};
  for(const r of rows)counts[r.status]++;
  return {scope:{expected_days:expectedDays,expected_cells:expectedDays.length*LEAGUES.length,observed_cells:cells.length},counts,records:rows.length,rows,issues,transport_ready:!issues.some(i=>["FAILED_FETCH","MISSING_CELL","EMPTY_UNVERIFIED"].includes(i.reason)),schedule_completeness_verified:false,HT_coverage:0,strict_as_of_verified:false,note:"Provider status inventory only; nonempty response is not proof of complete schedule, exact event-time observation or settlement."};
}
export function replayCollector(root){
  const ref=readJSON(root,"engine/collector-replay-source.json"),report=readPinned(root,ref.summary);
  return inspectCollector(root,report,ref.base,ref.expected_days);
}
if(process.argv[1]&&path.resolve(process.argv[1])===path.resolve("engine/collector-inventory.mjs")){
  const root=process.cwd();
  const report=process.argv.includes("--latest")?readJSON(root,"archive/daily/latest-run.json"):null;
  const out=report?inspectCollector(root,report,report.path,report.expected_days??Object.keys(report.results)):replayCollector(root);
  console.log(JSON.stringify({scope:out.scope,counts:out.counts,records:out.records,issues:out.issues,transport_ready:out.transport_ready,schedule_completeness_verified:out.schedule_completeness_verified,HT_coverage:out.HT_coverage,note:out.note},null,2));
  if(process.argv.includes("--strict")&&out.issues.length)process.exitCode=2;
}
