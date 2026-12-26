import {replayHistorical} from "./replay-historical.mjs";
const data=replayHistorical(process.cwd());
console.log(JSON.stringify(process.argv.includes("--summary")?{scope:data.scope,summary:data.summary,strata:data.strata,notes:data.notes}:data,null,2));
