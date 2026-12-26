import {replayScoreArchive} from "./score-archive.mjs";
const d=replayScoreArchive(process.cwd());
console.log(JSON.stringify(process.argv.includes("--summary")?{scope:d.scope,summary:d.summary}:d));
