import fs from "node:fs";
import path from "node:path";
import {createHash} from "node:crypto";
import {execFileSync} from "node:child_process";
export function need(ok,message){if(!ok)throw Error(message);}
export function blobHash(bytes){return createHash("sha1").update(Buffer.from("blob "+bytes.length+"\0")).update(bytes).digest("hex");}
export function localFile(root,name){
  need(typeof name==="string"&&name.length>0&&!path.isAbsolute(name),"Invalid archive path");
  const p=path.resolve(root,name), real=fs.realpathSync(p), rr=fs.realpathSync(root);
  need(real.startsWith(rr+path.sep),"Archive path escape");return real;
}
export function readJSON(root,name){return JSON.parse(fs.readFileSync(localFile(root,name),"utf8"));}
export function readPinned(root,ref){
  need(/^[0-9a-f]{40}$/.test(ref.blob_sha??""),"Missing blob SHA: "+ref.path);
  const bytes=fs.readFileSync(localFile(root,ref.path));
  need(blobHash(bytes)===ref.blob_sha,"Archive hash mismatch: "+ref.path);
  return JSON.parse(bytes.toString("utf8"));
}
export function gitLock(root,commit,ref){
  need(/^[0-9a-f]{40}$/.test(commit),"Invalid commit SHA");
  const git=(...a)=>execFileSync("git",a,{cwd:root,encoding:"utf8",maxBuffer:10*1024*1024}).trim();
  need(git("rev-parse",commit+":"+ref.path)===ref.blob_sha,"Commit does not contain pinned blob");
  git("merge-base","--is-ancestor",commit,"HEAD");
  return git("show","-s","--format=%cI",commit);
}
export const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
export function near(a,b,tol=1e-8){return Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<=tol;}
