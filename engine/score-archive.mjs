import {readJSON,readPinned,need,equal} from "./pinned-archive.mjs";
const aliases={WSH:"WAS",NY:"NYK",SA:"SAS",NO:"NOP",BRK:"BKN",CHO:"CHA",GS:"GSW",UTAH:"UTA"};
export const normalizeTeam=x=>aliases[x]??x;
const teams=new Set("ATL BOS BKN CHA CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHX POR SAC SAS TOR UTA WAS".split(" "));
const score=x=>Array.isArray(x)&&x.length===2&&x.every(v=>Number.isInteger(v)&&v>=0);
const sum=x=>x.reduce((a,b)=>a+b,0);
const teamCols="seconds FGM FGA 3PM 3PA FTM FTA ORB DRB REB AST PF STL TOV team_TOV BLK plus_minus pts".split(" ");
const playerCols="name player_id jersey position starter minutes seconds DNP status FGM FGA 3PM 3PA FTM FTA ORB DRB REB AST PF STL TOV BLK plus_minus pts".split(" ");
const pin=r=>({path:r.path,blob_sha:r.blob_sha});
export function assembleScoreArchive(packs,history,refs){
  const games=new Map(),team_boxes=[],player_boxes=[],teamDates=new Map(),overlap=new Set(),seenHistory=new Set();
  function add(g,origin,ref){
    const home=normalizeTeam(g.home),away=normalizeTeam(g.away),date=g.date,key=date+"|"+home+"|"+away;
    need(/^\d{4}-\d\d-\d\d$/.test(date)&&new Date(date+"T00:00:00Z").toISOString().slice(0,10)===date&&teams.has(home)&&teams.has(away)&&home!==away,"Invalid archive fixture");
    need(score(g.FT)&&g.FT[0]!==g.FT[1]&&(g.HT===null||score(g.HT)&&g.HT.every((v,i)=>v<=g.FT[i])),"Invalid actual score");
    for(const t of [home,away]){const k=date+"|"+t;need(!teamDates.has(k)||teamDates.get(k)===key,"Multiple games for team/date "+k);teamDates.set(k,key);}
    const prev=games.get(key);
    if(prev){need(equal(prev.FT,g.FT)&&(!prev.HT||!g.HT||equal(prev.HT,g.HT)),"Conflicting archive score "+key);
      if(origin==="GAMEBOOK")throw Error("Duplicate gamebook "+key);
      if(prev.gamebook)overlap.add(key);
      if(!prev.HT&&g.HT)prev.HT=g.HT;
      if(!prev.sources.some(s=>s.blob_sha===ref.blob_sha))prev.sources.push(pin(ref));
      return prev;
    }
    const out={game_key:key,league:"NBA",date,home,away,FT:g.FT,HT:g.HT,gamebook:origin==="GAMEBOOK",
      source_class:origin,source_url:g.source_url??null,retrieved_at:g.retrieved_at??null,pdf_sha256:g.pdf_sha256??null,
      canonical_event_id:g.nba_game_id??null,quarters:g.quarters??null,OT_periods:g.OT_periods??null,
      available_at:null,game_end_at:null,strict_as_of_verified:false,sources:[pin(ref)]};
    games.set(key,out);return out;
  }
  for(const [i,pack] of packs.entries()){
    need(equal(pack.schema.team_box_columns,teamCols)&&equal(pack.schema.player_columns,playerCols),"Gamebook schema drift");
    for(const g of pack.games){
      const h=g.periods_home,a=g.periods_away;
      need(!g.validation_errors?.length&&Array.isArray(h)&&Array.isArray(a)&&h.length===a.length&&h.length===4+g.OT_periods&&[...h,...a].every(x=>Number.isInteger(x)&&x>=0),"Invalid quarter data");
      need(sum(h)===g.FT_home&&sum(a)===g.FT_away&&sum(h.slice(0,2))===g.HT_home&&sum(a.slice(0,2))===g.HT_away&&sum(h.slice(0,4))===g.regulation_home&&sum(a.slice(0,4))===g.regulation_away,"Quarter sum mismatch");
      need(/^https:\/\/statsdmz\.nba\.com\/pdfs\//.test(g.source_url)&&/^[0-9a-f]{64}$/.test(g.pdf_sha256),"Gamebook provenance missing");
      const item=add({...g,FT:[g.FT_home,g.FT_away],HT:[g.HT_home,g.HT_away],quarters:[h,a]},"GAMEBOOK",refs.gamebooks[i]);
      const expected={FT:item.FT,HT:item.HT,Q1:[h[0],a[0]],Q2:[h[1],a[1]],Q3:[h[2],a[2]],Q4:[h[3],a[3]]};
      for(const [p,pair] of Object.entries(expected))for(const [j,s] of ["home","away"].entries()){
        const row=g.team_boxes?.[p]?.[s];need(Array.isArray(row)&&row.length===teamCols.length&&row[17]===pair[j]&&2*row[1]+row[3]+row[5]===row[17],"Team box identity mismatch "+item.game_key);
        const poss=row[2]+.44*row[6]-row[7]+row[14];
        team_boxes.push({game_key:item.game_key,period:p,side:s,team:item[s],points:row[17],seconds:row[0],possessions_proxy:poss,raw:row,source:pin(refs.gamebooks[i])});
      }
      for(const p of ["FT","HT"])for(const s of ["home","away"]){
        const rows=g.players?.[p]?.[s];need(Array.isArray(rows),"Player table absent");
        for(const [n,row] of rows.entries()){
          need(Array.isArray(row)&&row.length===playerCols.length&&typeof row[0]==="string"&&Number.isInteger(row[6])&&row[6]>=0,"Player row invalid");
          if(row[8]==="played")need(Number.isInteger(row[24])&&2*row[9]+row[11]+row[13]===row[24],"Player points mismatch");
          player_boxes.push({game_key:item.game_key,period:p,side:s,team:item[s],row_no:n+1,name:row[0],player_id:row[1],seconds:row[6],status:row[8],points:row[24],raw:row,source:pin(refs.gamebooks[i])});
        }
      }
    }
  }
  for(const [t,rows] of Object.entries(history.teams))for(const r of rows){
    need(["H","A"].includes(r.venue),"Unknown venue");
    const home=r.venue==="H"?t:r.opp,away=r.venue==="H"?r.opp:t,orient=x=>x===null?null:r.venue==="H"?x:x.slice().reverse();
    const item=add({date:r.date,home,away,FT:orient(r.FT),HT:orient(r.HT)},"HISTORY_EXTRACT",refs.history);
    seenHistory.add(item.game_key);
  }
  const rows=[...games.values()].sort((a,b)=>a.game_key.localeCompare(b.game_key));
  return {schema:1,scope:"Pinned partial NBA archive, date-only research; not a complete season",summary:{games:rows.length,gamebooks:rows.filter(r=>r.gamebook).length,history_games:seenHistory.size,overlap:overlap.size,teams:new Set(rows.flatMap(r=>[r.home,r.away])).size,HT:rows.filter(r=>r.HT).length,team_boxes:team_boxes.length,player_boxes:player_boxes.length,missing_player_ids:player_boxes.filter(r=>r.player_id===null).length,strict_as_of_eligible:0},games:rows,team_boxes,player_boxes,columns:{team:teamCols,player:playerCols},source_refs:refs};
}
export function replayScoreArchive(root){
  const refs=readJSON(root,"engine/score-archive-sources.json");
  need(refs.sport==="basketball"&&refs.league==="NBA","Wrong archive");
  return assembleScoreArchive(refs.gamebooks.map(r=>readPinned(root,r)),readPinned(root,refs.history),refs);
}
