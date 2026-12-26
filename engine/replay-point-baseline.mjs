import {replayScoreArchive} from "./score-archive.mjs";
import {evaluateArchive} from "./point-baseline.mjs";
console.log(JSON.stringify(evaluateArchive(replayScoreArchive(process.cwd()).games),null,2));
