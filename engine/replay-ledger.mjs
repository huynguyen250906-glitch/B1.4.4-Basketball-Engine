import {gradeLine,validateLedger} from "./c20-core.mjs";
import {readJSON,readPinned,need,equal} from "./pinned-archive.mjs";
const kindOf=m=>({TX:"total",HDC:"handicap",total:"total",handicap:"handicap",spread:"handicap"})[m.kind??m.market];
function sideOf(m,home,away){const k=kindOf(m);if(k==="total"){need(["OVER","UNDER"].includes(m.side),"Invalid total side");return m.side.toLowerCase();}need(k==="handicap"&&[home,away].includes(m.side),"Invalid handicap side");return m.side===home?"home":"away";}
function checkGrade(row,actual,reported){const grade=gradeLine({home:actual[0],away:actual[1],kind:row.kind,side:row.side,line:row.line}).grade;need(grade===reported,"Grade differs: "+row.prediction_id);return grade;}
function putUnique(map,code,value){need(code&&!map.has(code),"Duplicate archived market: "+code);map.set(code,value);}
function refFields(ref){return {result_source_path:ref.path,result_source_blob:ref.blob_sha};}
export function replayLedger(root){
  const manifest=readJSON(root,"ledger/replay-sources.json"),refs=manifest.sources;
  need(manifest.sport==="basketball","Wrong ledger sport");
  const d=Object.fromEntries(Object.entries(refs).map(([k,r])=>[k,readPinned(root,r)]));
  need(d.legacy.sport==="basketball","Mixed sport");
  for(const r of d.legacy.sources)readPinned(root,r);
  const cba=new Map(),nbl=new Map(),nba=new Map(),p15=new Map();
  for(const f of d.P13.rows)for(const m of f.markets)putUnique(cba,m.code,{m,f});
  for(const m of d.P13reconcile.NBL.market_arithmetic)putUnique(nbl,m.code,m);
  for(const key of ["R1_R2","R3"])for(const f of d.P14.P1[key].rows)for(const m of f.markets)putUnique(nba,m.code,{m,f,key});
  for(const f of d.P15.P1.rows)for(const m of f.markets)putUnique(p15,m.code,{m,f});
  const rows=[],matched=new Set();
  for(const r of d.legacy.rows){
    let row={...r,primary_eligible:false};
    if(r.batch==="B013"&&r.league==="NBL"){
      const m=nbl.get(r.prediction_id);need(m&&m.period===r.period&&m.reference_line===r.line&&m.original_line===r.original_line&&m.selected===r.selected,"NBL identity mismatch");
      row={...row,stratum:"P13_NBL_QUARANTINED",settlement_reported:checkGrade(row,d.P13reconcile.NBL.actual[r.period],m.reference_grade),original_grade:checkGrade({...row,line:r.original_line},d.P13reconcile.NBL.actual[r.period],m.original_grade),settlement_quality:"QUARANTINED_NOT_PROSPECTIVE",...refFields(refs.P13reconcile)};
    }else if(r.batch==="B013"&&r.league==="CBA"){
      const x=cba.get(r.prediction_id);need(x,"CBA market missing");const {m,f}=x;
      need(String(f.id)===r.fixture_id&&m.period===r.period&&kindOf(m)===r.kind&&sideOf(m,f.home,f.away)===r.side&&m.reference_line===r.line&&m.original_line===r.original_line&&m.odds_hk===r.original_odds_hk&&m.chosen===r.selected,"CBA frozen identity mismatch");
      const a=[f.actual[r.period].home,f.actual[r.period].away];
      row={...row,stratum:"P13_CBA_PAPER",settlement_reported:checkGrade(row,a,m.reference_grade),original_grade:checkGrade({...row,line:r.original_line},a,m.original_grade),settlement_quality:r.period==="FT"?"PROVIDER_FT_PAPER_RULE":"SECONDARY_HT_PAPER_RULE",...refFields(refs.P13reconcile)};
    }else if(r.batch==="B014"){
      const x=nba.get(r.prediction_id);need(x,"NBA market missing");const {m,f,key}=x;
      need(f.fixture_id===r.fixture_id&&m.period===r.period&&kindOf(m)===r.kind&&sideOf(m,f.actual.home,f.actual.away)===r.side&&m.line===r.line&&m.odds_hk===r.original_odds_hk&&m.selected===r.selected,"NBA frozen identity mismatch "+r.prediction_id);
      row={...row,stratum:"P14_"+key,settlement_reported:checkGrade(row,f.actual[r.period],m.grade),settlement_quality:"OFFICIAL_SCORE_PAPER_RULE",...refFields(refs.P14)};
    }else throw Error("Unknown legacy scope");
    matched.add(row.prediction_id);rows.push(row);
  }
  need(matched.size===cba.size+nbl.size+nba.size,"Unmatched legacy settlement");
  for(const [i,f] of d.B015.fixtures.entries()){
    const orig=d.B015original.games[i];need(orig.name===f.fixture&&orig.home===f.home&&orig.away===f.away,"Original exception fixture mismatch");
    need(equal(f.forecast.FT,orig.variants.FT.blend)&&equal(f.forecast.HT,orig.variants.HT.blend),"Original exception forecast mismatch");
    for(const m of f.markets){
      const q=orig.markets.find(x=>x.code===m.code),x=p15.get(m.code);
      need(q&&x&&x.f.fixture===f.fixture&&["period","kind","side","line","hk"].every(k=>m[k]===q[k]&&m[k]===x.m[k]),"Exception original direction mismatch");
      const marker=d.B015.selected_markers.find(v=>v.market_code===m.code);
      const row={prediction_id:m.code,sport:"basketball",league:"CBA",fixture_id:x.f.fixture_id,period:m.period,stat:"points",kind:kindOf(m),side:sideOf(m,f.home,f.away),line:m.line,original_line:m.line,original_odds_hk:m.hk,role:"DIAGNOSTIC",batch:"B015",revision:"R1",selected:!!marker,selection_timing:marker?.selection_provenance??null,stratum:"P15_AUTHORIZED_EXCEPTION",primary_eligible:false,settlement_quality:"AUTHORIZED_EXCEPTION_PAPER_RULE",source_path:refs.B015.path,source_blob:refs.B015.blob_sha,...refFields(refs.P15)};
      row.settlement_reported=checkGrade(row,x.f.actual[m.period],x.m.grade);
      matched.add(m.code);rows.push(row);
    }
  }
  need([...p15.keys()].every(k=>matched.has(k)),"Unmatched exception settlement");
  for(const f of d.B016.fixtures)for(const m of f.markets){
    const marker=d.B016.research_markers.find(v=>v.market_code===m.code);
    rows.push({prediction_id:m.code,sport:"basketball",league:"NBA",fixture_id:f.id,period:m.period,stat:"points",kind:kindOf(m),side:sideOf(m,f.home,f.away),line:m.line,original_line:m.line,original_odds_hk:m.hk,role:"DIAGNOSTIC",batch:"B016",revision:"R1",selected:!!marker,stratum:"P16_PENDING_AT_PINNED_SNAPSHOT",primary_eligible:false,settlement_reported:null,settlement_quality:"PENDING",source_path:refs.B016.path,source_blob:refs.B016.blob_sha,result_source_path:null,result_source_blob:null});
  }
  const summary=validateLedger(rows);need(summary.primary===0&&rows.every(r=>r.sport==="basketball"&&!r.primary_eligible),"Unexpected primary admission");
  const by=new Map(rows.map(r=>[r.prediction_id,r])),groups=[];
  for(const key of ["R1_R2","R3"]){const g=d.P14.P1[key].group,legs=g.legs.map(l=>{const r=by.get(l.code);need(r&&r.selected&&r.settlement_reported===l.grade,"Group outcome mismatch");return r;});need(legs.length===3&&new Set(legs.map(l=>l.fixture_id)).size===3&&legs.some(l=>l.settlement_reported==="L")&&g.grade==="L","Group integrity");groups.push({id:g.id,stratum:"P14_"+key,legs:g.legs.map(l=>l.code),status:"PAPER_SCORED",grade:g.grade,...refFields(refs.P14)});}
  for(const g of d.B016.groups){const legs=g.legs.map(l=>by.get(l.code));need(legs.length===3&&legs.every(r=>r&&r.selected)&&new Set(legs.map(r=>r.fixture_id)).size===3,"Pending group integrity");groups.push({id:g.id,stratum:"P16_PENDING_AT_PINNED_SNAPSHOT",legs:g.legs.map(l=>l.code),status:"PENDING",grade:null});}
  const strata={};
  for(const r of rows){const s=strata[r.stratum]??={records:0,fixtures:[],selected:0,grades:{W:0,L:0,P:0,HW:0,HL:0,PENDING:0}};s.records++;if(!s.fixtures.includes(r.fixture_id))s.fixtures.push(r.fixture_id);if(r.selected)s.selected++;s.grades[r.settlement_reported??"PENDING"]++;}
  for(const s of Object.values(strata)){s.unique_fixtures=s.fixtures.length;delete s.fixtures;}
  return {schema:1,scope:manifest.scope,notes:["Frozen historical replay, not automatically refreshed from future results","No pooled success rate across paired revisions or quarantine","No primary validation admitted"],summary:{...summary,scored:rows.filter(r=>r.settlement_reported!==null).length,quarantined:rows.filter(r=>r.role==="QUARANTINED").length,pending:rows.filter(r=>r.settlement_reported===null).length,selected:rows.filter(r=>r.selected).length,groups:groups.length},strata,rows,groups};
}
