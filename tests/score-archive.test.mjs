import assert from "node:assert/strict";
import {replayScoreArchive,assembleScoreArchive} from "../engine/score-archive.mjs";
import {archivedPointBaseline,evaluateArchive} from "../engine/point-baseline.mjs";
const d=replayScoreArchive(process.cwd());
assert.deepEqual(d.summary,{games:302,gamebooks:181,history_games:226,overlap:105,teams:30,HT:280,team_boxes:2172,player_boxes:9402,missing_player_ids:9402,strict_as_of_eligible:0});
assert.ok(d.games.every(r=>r.available_at===null&&r.game_end_at===null&&!r.strict_as_of_verified));
assert.ok(d.games.every(r=>r.home!=="WSH"&&r.away!=="WSH"));
const replay=evaluateArchive(d.games);
assert.equal(replay.counts.FT.ready,1);
assert.equal(replay.counts.HT.ready,0);
assert.equal(replay.primary,0);
const g=[];
for(let i=1;i<=20;i++){
  const date="2026-11-"+String(i).padStart(2,"0");
  g.push({game_key:"H"+i,date,home:"ATL",away:"BOS",FT:[110,100],HT:[55,50]},{game_key:"A"+i,date,home:"CHA",away:"CHI",FT:[100,110],HT:[50,55]});
}
const target={date:"2026-11-21",home:"ATL",away:"CHA"};
assert.deepEqual(archivedPointBaseline(g,target,"FT").forecast,{home:110,away:100,total:210,margin:10});
assert.equal(archivedPointBaseline([...g,{game_key:"future",date:target.date,home:"ATL",away:"CHA",FT:[200,0],HT:[100,0]}],target,"FT").forecast.total,210);
const missing=structuredClone(g);missing[0].HT=null;
assert.equal(archivedPointBaseline(missing,target,"HT").status,"NOT_READY");
assert.equal(archivedPointBaseline(g.slice(2),target,"FT").status,"NOT_READY");
assert.throws(()=>archivedPointBaseline([...g,g[0]],target,"FT"),/Duplicate/);
console.log(JSON.stringify({assertions:11,summary:d.summary,retrospective:replay.counts}));
