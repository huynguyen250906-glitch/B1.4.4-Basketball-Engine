import {gradeLine} from "./c20-core.mjs";
import {readJSON,readPinned,need,near,equal} from "./pinned-archive.mjs";
const kind=k=>({total:"total",spread:"handicap",handicap:"handicap",FT_total:"total",HT_total:"total",FT_home_handicap:"handicap",HT_home_handicap:"handicap"})[k];
const grade=x=>({WIN:"W",LOSS:"L",PUSH:"P",UNVERIFIED:null,win:"W",loss:"L",push:"P",pending:null,W:"W",L:"L",P:"P",HW:"HW",HL:"HL"})[x];
const side=(v,h,a)=>({OVER:"over",UNDER:"under",Over:"over",Under:"under",over:"over",under:"under",home:"home",away:"away"})[v]??(v===h?"home":v===a?"away":null);
const validScore=s=>Array.isArray(s)&&s.length===2&&s.every(v=>Number.isInteger(v)&&v>=0);
function score(r,s,g){const out=validScore(s)?gradeLine({home:s[0],away:s[1],kind:r.kind,side:r.side,line:r.line}).grade:null;need(grade(g)!==undefined&&out===grade(g),"Archived grade mismatch "+r.record_id);return out;}
const rawScore=(f,p)=>[f[p.toLowerCase()+"_home"],f[p.toLowerCase()+"_away"]];
const pair=v=>Array.isArray(v)?v:[v?.home,v?.away];
const assertUnique=(rows,key)=>need(new Set(rows.map(x=>x[key])).size===rows.length,"Duplicate "+key);
function priceCheck(q,p,k,s,l,o){
  const [L,ov,un,H,ho,aw]=q[p];
  need(l===(k==="total"?L:s==="home"?H:-H)&&o===(k==="total"?(s==="over"?ov:un):(s==="home"?ho:aw)),"Original quote mismatch");
}
const provenance=(r,a)=>({source_path:r.path,source_blob:r.blob_sha,result_source_path:a.path,result_source_blob:a.blob_sha});
export function replayHistorical(root){
 const manifest=readJSON(root,"ledger/historical-replay-sources.json"),ref=manifest.sources;
 need(manifest.sport==="basketball","Wrong sport");
 const d=Object.fromEntries(Object.entries(ref).map(([k,v])=>[k,readPinned(root,v)]));
 const quotes=[],decisions=[],diagnostics=[],notReady=[];
 const m=d.master,fixtureMap=new Map(m.fixtures.map(x=>[x.fixture_id,x]));
 need(fixtureMap.size===m.fixtures.length,"Duplicate MASTER fixture");
 for(const q of m.odds_and_counterfactual_grades){
  const f=fixtureMap.get(q.fixture_id);need(f&&f.batch===q.batch,"Unknown MASTER fixture");
  const r={record_id:q.quote_id,batch:q.batch,revision:null,league:"NBA",fixture_id:q.fixture_id,period:q.period,kind:kind(q.market),side:q.side,line:q.line,hk:q.hk_odds,role:"COUNTERFACTUAL_QUOTE_ONLY",...provenance(ref.master,ref.master)};
  need(near(q.decimal_odds,1+q.hk_odds),"Decimal mismatch");
  r.grade=score(r,rawScore(f.result,r.period),q.grade);quotes.push(r);
 }
 const byQuote=new Map(quotes.map(r=>[r.record_id,r]));
 assertUnique(quotes,"record_id");
 for(const s of m.selections){
  const q=byQuote.get(s.quote_id);need(q&&q.fixture_id===s.fixture_id&&q.period===s.period&&q.kind===kind(s.market)&&q.side===s.side&&q.line===s.line&&q.hk===s.hk_odds&&q.grade===grade(s.grade),"MASTER decision differs from quote");
  decisions.push({...q,record_id:s.selection_id,quote_id:s.quote_id,revision:s.revision,version:s.version,role:"HISTORICAL_PUBLISHED_DECISION",historical_main:s.counts_in_main_ledger===true,ticket_id:s.ticket_id??null,primary_eligible:false});
 }
 const bySelection=new Map(decisions.map(r=>[r.record_id,r]));
 const tickets=m.tickets.map(t=>{
  const legs=t.selection_ids.map(id=>bySelection.get(id));
  need(legs.every(Boolean)&&legs.length===3&&new Set(legs.map(l=>l.fixture_id)).size===3,"MASTER ticket identity");
  need(legs.every(l=>l.ticket_id===t.ticket_id&&l.historical_main===t.counts_in_main_ledger),"MASTER ticket linkage");
  need(legs.some(l=>l.grade==="L")&&grade(t.grade)==="L","MASTER ticket outcome");
  return {id:t.ticket_id,batch:t.batch,revision:t.revision,historical_main:t.counts_in_main_ledger,legs:t.selection_ids,grade:"L"};
 });
 function add(r,actual,reported){
  need(r.kind&&r.side&&["HT","FT"].includes(r.period)&&Number.isFinite(r.line),"Malformed historical direction");
  diagnostics.push({...r,role:"HISTORICAL_DIAGNOSTIC",primary_eligible:false,grade:score(r,actual,reported)});
 }
 const p8=m.postmortem_extensions.B008_P8;
 for(const [revision,rs] of Object.entries(p8.revision_forecasts))for(const [i,r] of rs.entries()){
  const actual=p8.games[r.game];need(actual,"P8 missing game");
  add({record_id:"B008/"+revision+"/"+i,batch:"B008",revision,league:"NBA",fixture_id:"B008/"+r.game,period:r.period,kind:kind(r.market),side:r.side,line:r.line,hk:null,selected:null,provenance_limit:"Extract only; original odds and exact freeze not available",...provenance(ref.master,ref.master)},rawScore(actual,r.period),r.grade);
 }
 for(const r of d.p9.all_diagnostic_directions){
  const f=d.r9.records.find(x=>x.fixture_id===r.fixture_id),a=d.p9.games.find(x=>x.fixture_id===r.fixture_id);
  const c=f?.candidates.find(x=>x.market===r.market);
  need(c&&a&&["direction","line","price"].every(k=>c[k]===r[k]),"P9 frozen direction mismatch");
  const selected=f.selected_research_forecast?.market===r.market;
  need(selected===r.selected,"P9 selection changed");
  add({record_id:"B009/R1/"+r.fixture_id+"/"+r.market,batch:"B009",revision:"R1",league:"NBA",fixture_id:"B009/"+r.fixture_id,period:r.market.slice(0,2),kind:kind(r.market),side:r.direction,line:r.line,hk:r.price,selected,provenance_limit:"Secondary result; original local hash is not independent pre-tip proof",...provenance(ref.r9,ref.p9)},a[r.market.slice(0,2)],r.grade);
 }
 for(const a of d.p10.matches){
  const f=d.r10.results.find(x=>x.id===a.id),f2=d.r10b.results.find(x=>x.id===a.id);
  need(f&&f2&&f.home===a.home&&f.away===a.away&&equal(f.KU,f2.KU),"P10 frozen fixture mismatch");
  for(const [rev,periods] of [["R1",["FT","HT"]],["R2",["FT"]]])for(const p of periods)for(const k of ["total","spread"]){
   const r=rev==="R1"?a.markets.R1[p][k]:a.markets.R2_FT[k];
   const src=rev==="R1"?f.pred[p].markets[k]:f2.FT_markets[k];
   const s=k==="total"?(r.direction===1?"over":"under"):(r.direction===1?"home":"away");
   need([1,-1].includes(r.direction)&&side(src.direction,a.home,a.away)===s,"P10 frozen direction mismatch");
   const [L,ov,un,H,ho,aw]=f.KU[p],l=k==="total"?L:s==="home"?H:-H,o=k==="total"?(s==="over"?ov:un):(s==="home"?ho:aw);
   need(r.odds_hk===o&&src.line===(k==="total"?L:H),"P10 original odds mismatch");
   const selected=rev==="R1"?f.diagnostic?.period===p&&f.diagnostic?.market===k:f2.FT_sensitivity_best===k;
   const reported=rev==="R1"?a.selected_R1:a.selected_R2;
   need(selected===(reported?.period===p&&reported?.market===k),"P10 selection changed");
   add({record_id:"B010/"+rev+"/"+a.id+"/"+p+"/"+k,batch:"B010",revision:rev,league:"NBA",fixture_id:String(a.id),period:p,kind:kind(k),side:s,line:l,hk:o,selected,provenance_limit:"Mixed historical result sources; paired revisions",...provenance(rev==="R1"?ref.r10:ref.r10b,ref.p10)},a.actual[p],r.grade);
  }
 }
 for(const a of d.p11.rows){
  const f=d.r11.games.find(x=>x.fixture_id===a.id),supp=d.s11.rows.find(x=>x.id===a.id);
  need(f&&supp&&f.home===a.home&&f.away===a.away,"P11 fixture mismatch");
  for(const k of ["total","spread"]){
   const r=a.markets[k],src=f.markets.FT[k],extra=supp.markets.find(x=>x.market===k),s=side(r.side,a.home,a.away);
   need(extra&&r.code===src.shadow_code&&r.code===extra.code&&r.side===src.shadow_direction&&r.line===src.shadow_line&&r.odds_hk===src.shadow_odds_hk&&r.side===extra.side&&r.line===extra.line&&r.odds_hk===extra.odds_hk,"P11 frozen direction mismatch");
   priceCheck(f.user_quote,"FT",kind(k),s,r.line,r.odds_hk);
   const selected=d.s11.ranked.some(x=>x.id===a.id&&x.code===r.code);
   need(selected===r.chosen,"P11 selection changed");
   add({record_id:r.code,batch:"B011",revision:"R1",league:"NBA",fixture_id:String(a.id),period:"FT",kind:kind(k),side:s,line:r.line,hk:r.odds_hk,selected,provenance_limit:"Historical paper; supplemental selection source pinned separately",...provenance(ref.r11,ref.p11)},pair(a.actual.FT),r.grade);
   need(f.markets.HT[k].forecast_status==="NOT_READY_NO_OBSERVED_HT_HISTORY"&&f.markets.HT[k].shadow_direction===null,"P11 HT state differs");
   notReady.push({record_id:"B011/"+a.id+"/HT/"+k,batch:"B011",fixture_id:String(a.id),period:"HT",kind:kind(k),status:"NOT_READY_NO_OBSERVED_HT_HISTORY",...provenance(ref.r11,ref.p11)});
  }
 }
 for(const a of d.p12.rows){
  const f=d.r12.games.find(x=>String(x.id)===String(a.id));need(f&&f.league===a.league&&f.home===a.home&&f.away===a.away&&equal(f.user_quote,a.original_quote),"P12 frozen fixture mismatch");
  for(const r of a.markets){
   const src=f.markets.find(x=>x.code===r.code),s=side(r.side,a.home,a.away);
   need(src&&["period","market","side","line","odds_hk"].every(k=>r[k]===src[k]),"P12 frozen market mismatch");
   priceCheck(f.user_quote,r.period,kind(r.market),s,r.line,r.odds_hk);
   const selected=f.selected?.code===r.code;need(selected===r.chosen,"P12 selection changed");
   add({record_id:r.code,batch:"B012",revision:"R1",league:a.league,fixture_id:String(a.id),period:r.period,kind:kind(r.market),side:s,line:r.line,hk:r.odds_hk,selected,provenance_limit:"Provider FT and secondary HT; exact quote and start provenance incomplete",...provenance(ref.r12,ref.p12)},pair(a.actual[r.period]),r.grade);
  }
 }
 assertUnique(decisions,"record_id");assertUnique(diagnostics,"record_id");assertUnique(notReady,"record_id");
 const counts=rows=>rows.reduce((a,r)=>(a[r.grade??"UNVERIFIED"]=(a[r.grade??"UNVERIFIED"]??0)+1,a),{});
 const strata={};
 for(const r of diagnostics){const key=r.batch+"/"+r.revision;const x=strata[key]??={records:0,selected:0,grades:{}};x.records++;if(r.selected===true)x.selected++;x.grades[r.grade??"UNVERIFIED"]=(x.grades[r.grade??"UNVERIFIED"]??0)+1;}
 const main=decisions.filter(x=>x.historical_main);
 return {schema:1,scope:manifest.scope,notes:["Counterfactual quotes are not forecasts","Older fixture identities are archive-local; no pooled independent sample claim","P8 R5 duplicate not added; P8 exact prices not recovered","P9-P12 groups remain in pinned source, not normalized by this adapter","No primary validation admitted"],sources:ref,summary:{quote_rows:quotes.length,quote_grades:counts(quotes),published_decisions:decisions.length,historical_main_decisions:main.length,historical_main_grades:counts(main),master_tickets:tickets.length,diagnostic_rows:diagnostics.length,not_ready_rows:notReady.length,primary:0,missing_original_files:m.source_archive_manifest.length},strata,counterfactual_quotes:quotes,published_decisions:decisions,historical_tickets:tickets,diagnostics,not_ready:notReady,missing_original_files:m.source_archive_manifest};
}
