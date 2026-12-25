import fs from "node:fs";
import path from "node:path";
import {createHash} from "node:crypto";
import {collectorHealth} from "./c20-core.mjs";
const r=JSON.parse(fs.readFileSync("archive/daily/latest-run.json","utf8"));
const root=process.cwd();
for(const [day,leagues] of Object.entries(r.results))for(const [league,m] of Object.entries(leagues)){if(m.status==="FAILED")continue;const p=path.resolve(root,r.path,day,league+".json");if(!p.startsWith(root+path.sep))throw Error("Path escape");const b=fs.readFileSync(p);if(createHash("sha256").update(b).digest("hex")!==m.sha256)throw Error("Hash mismatch "+p);const d=JSON.parse(b);if(!Array.isArray(d)||d.length!==m.rows)throw Error("Count mismatch "+p);}
const health=collectorHealth(r);console.log(JSON.stringify(health,null,2));if(health.unresolved.length)process.exitCode=2;
