import {readJSON,readPinned,need} from "./pinned-archive.mjs";
import {replayRegistered} from "./replay-manual.mjs";
import {replayHistory} from "./replay-history.mjs";
const root=process.cwd(),state=readJSON(root,"STATE.json"),registry=readJSON(root,"engine/registered-runs.json");
need(registry.sport===state.sport&&registry.runs.length>0,"Registry empty or wrong sport");
for(const r of registry.runs){
  const audit=replayRegistered(root,r,state);
  const history=replayHistory(readPinned(root,r.snapshot),readPinned(root,r.computed),readPinned(root,r.report));
  console.log(JSON.stringify({batch:r.batch,audit,history}));
}
const registered=new Set(registry.runs.map(r=>r.batch));
console.log(JSON.stringify({latest_archived:state.last_archived_batch,latest_registered:registered.has(state.last_archived_batch),scope:"Registered manual archive replay only; future archives must be registered, no live prediction execution"}));
