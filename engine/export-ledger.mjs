import {replayLedger} from "./replay-ledger.mjs";
const d=replayLedger(process.cwd());
console.log(JSON.stringify(process.argv.includes("--summary")?{scope:d.scope,summary:d.summary,strata:d.strata}:d,null,2));
