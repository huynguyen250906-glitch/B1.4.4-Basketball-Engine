import fs from "node:fs";
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
function replayArchivedA1(pairs,windows,games){
  const by=new Map();for(const g of games){if(!g.source_url||by.has(g.source_url)||g.validation_errors?.length)throw Error("Invalid archived game");by.set(g.source_url,g);}
  const team=(name,period,n)=>{const urls=windows[name];if(!Array.isArray(urls)||urls.length!==20||new Set(urls).size!==20)throw Error("Missing archived window");
    const out=urls.slice(0,n).map(url=>{const g=by.get(url);if(!g||![g.home,g.away].includes(name))throw Error("Window identity mismatch");const side=g.home===name?"home":"away",other=side==="home"?"away":"home";const pf=g[period+"_"+side],pa=g[period+"_"+other];if(![pf,pa].every(x=>Number.isInteger(x)&&x>=0))throw Error("Missing period points");return {pf,pa};});
    return {pf:out.reduce((s,r)=>s+r.pf,0)/n,pa:out.reduce((s,r)=>s+r.pa,0)/n};};
  const res=[];for(const p of pairs)for(const period of ["FT","HT","regulation"]){
    const w=n=>{const h=team(p.home,period,n),a=team(p.away,period,n);const home=(h.pf+a.pa)/2,away=(a.pf+h.pa)/2;return {home,away,total:home+away,home_margin:home-away};};
    const last7=w(7),last20=w(20),blend=Object.fromEntries(Object.keys(last7).map(k=>[k,(last7[k]+last20[k])/2]));
    res.push({fixture:p.fixture_code,period,last7,last20,blend7_20:blend});
  }return res;
}
const root="archive/research/B014/";
const e=JSON.parse(fs.readFileSync(root+"R3-primary-evidence.json","utf8")),p=JSON.parse(fs.readFileSync(root+"R3-engine-reanalysis.json","utf8"));
const g=e.game_packs.flatMap(x=>{const b=fs.readFileSync(root+x.path);assert.equal(createHash("sha256").update(b).digest("hex"),x.sha256);assert.equal(b.length,x.bytes);return JSON.parse(b).games;});
assert.equal(g.length,181);let n=0,max=0;
for(const r of replayArchivedA1(p.pairs,e.target_windows,g)){const old=p.pairs.find(x=>x.fixture_code===r.fixture).history[r.period];for(const w of ["last7","last20","blend7_20"])for(const k of ["home","away","total","home_margin"]){const err=Math.abs(r[w][k]-old[w][k]);assert.ok(err<1e-9);n++;max=Math.max(max,err);}}
console.log(JSON.stringify({archived_games:g.length,arithmetic_checks:n,max_error:max,prospective_validation:false}));
