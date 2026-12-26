"""Reconstruct regular-season score records from a pinned public archive.

No NBA site scraping, no odds, no primary prospective eligibility. No tar extraction
to disk. Read only the named CSV member and verify every compressed Git blob.
"""
import argparse
import csv
import hashlib
import io
import json
import re
import tarfile
from collections import Counter
from datetime import date
from pathlib import Path, PurePosixPath
from urllib.request import Request,urlopen

ROOT=Path(__file__).resolve().parents[1]
MAX_COMPRESSED=25_000_000
MAX_CSV=300_000_000
ALIASES={"WSH":"WAS","NY":"NYK","SA":"SAS","NO":"NOP","BRK":"BKN","CHO":"CHA","GS":"GSW","UTAH":"UTA"}
TEAMS=set("ATL BOS BKN CHA CHI CLE DAL DEN DET GSW HOU IND LAC LAL MEM MIA MIL MIN NOP NYK OKC ORL PHI PHX POR SAC SAS TOR UTA WAS".split())

def require(ok,message):
    if not ok:
        raise ValueError(message)

def intfield(value):
    v=str(value).strip()
    require(re.fullmatch(r"\d+(?:\.0+)?",v) is not None,"Noninteger field")
    return int(v.split(".")[0])

def game_id(value):
    i=str(intfield(value)).zfill(10)
    require(len(i)==10,"Invalid game ID")
    return i

def game_date(value):
    t=str(value).strip()
    if re.fullmatch(r"\d{8}(?:\.0+)?",t):
        t=t[:8];t=t[:4]+"-"+t[4:6]+"-"+t[6:8]
    elif re.fullmatch(r"\d{4}-\d\d-\d\d(?: 00:00:00|T00:00:00)?",t):
        t=t[:10]
    return date.fromisoformat(t).isoformat()

def norm_team(t):
    t=str(t).strip().upper()
    t=ALIASES.get(t,t)
    require(t in TEAMS,"Unknown team code")
    return t

def fetch_blob(manifest,ref):
    require(0<ref["size"]<=MAX_COMPRESSED and re.fullmatch(r"[0-9a-f]{40}",ref["blob_sha"]) is not None,"Invalid source pin")
    require(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",manifest["repository"]) is not None and re.fullmatch(r"[0-9a-f]{40}",manifest["commit"]) is not None,"Invalid repository pin")
    require(re.fullmatch(r"datasets/(?:nbastatsv3|shotdetail)_20\d\d\.tar\.xz",ref["path"]) is not None,"Unexpected archive path")
    url="https://raw.githubusercontent.com/"+manifest["repository"]+"/"+manifest["commit"]+"/"+ref["path"]
    with urlopen(Request(url,headers={"User-Agent":"C20-research-archive"}),timeout=45) as resp:
        require(resp.status==200,"Source HTTP status")
        raw=resp.read(ref["size"]+1)
    require(len(raw)==ref["size"],"Source size mismatch")
    digest=hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
    require(digest==ref["blob_sha"],"Source Git blob mismatch")
    return raw

def csv_rows(raw,member,columns):
    with tarfile.open(fileobj=io.BytesIO(raw),mode="r:xz") as tar:
        matches=[m for m in tar.getmembers() if PurePosixPath(m.name).name==member]
        require(len(matches)==1 and matches[0].isfile() and 0<matches[0].size<=MAX_CSV,"CSV member missing, unsafe or too large")
        m=matches[0]
        require(not PurePosixPath(m.name).is_absolute() and ".." not in PurePosixPath(m.name).parts,"Unsafe archive member")
        with tar.extractfile(m) as f,io.TextIOWrapper(f,encoding="utf-8-sig",newline="") as stream:
            reader=csv.DictReader(stream)
            require(reader.fieldnames is not None and set(columns)<=set(reader.fieldnames),"CSV schema mismatch")
            yield from reader

def metadata(rows,year):
    games={}
    for r in rows:
        i=game_id(r["GAME_ID"])
        if not i.startswith("002"+str(year)[-2:]):
            continue
        d,h,a=game_date(r["GAME_DATE"]),norm_team(r["HTM"]),norm_team(r["VTM"])
        require(h!=a and f"{year}-07-01"<=d<f"{year+1}-07-01","Unexpected regular-season metadata")
        value=(d,h,a)
        require(i not in games or games[i]==value,"Conflicting shotchart game metadata")
        games[i]=value
    return games

def cumulative_scores(rows,year):
    # Score pair of the last scoring record of each period by action number.
    # Keep all observed period keys so a missing cumulative pair is not hidden.
    games={}
    bad=Counter()
    seen_periods={}
    for seq,r in enumerate(rows):
        i=game_id(r["gameId"])
        if not i.startswith("002"+str(year)[-2:]):
            continue
        p=intfield(r["period"])
        if p<1 or p>20:
            bad[i]+=1;continue
        seen_periods.setdefault(i,set()).add(p)
        h,a=str(r["scoreHome"]).strip(),str(r["scoreAway"]).strip()
        missing={"","None","nan","NaN","NA","null"}
        if h in missing and a in missing:
            continue
        if h in missing or a in missing:
            # Some exports omit one side on non-scoring events. Do not impute.
            continue
        try:
            H,A=intfield(h),intfield(a)
            action=intfield(r["actionNumber"])
        except ValueError:
            bad[i]+=1;continue
        old=games.setdefault(i,{}).get(p)
        if old is None or (action,seq)>old[:2]:
            games[i][p]=(action,seq,H,A)
    return games,seen_periods,bad

def assemble(meta,scores,seen,bad,year):
    accepted=[]
    rejects={}
    team_dates=set()
    for i in sorted(set(meta)|set(seen)|set(scores)):
        try:
            require(i in meta and i in scores and not bad[i],"Missing metadata/score or malformed scoring rows")
            periods=scores[i]
            n=max(seen[i])
            require(n>=4 and set(periods)==seen[i]==set(range(1,n+1)),"Incomplete periods")
            cumulative=[[periods[p][2],periods[p][3]] for p in range(1,n+1)]
            previous=[0,0];hq=[];aq=[]
            for p,(h,a) in enumerate(cumulative,1):
                require(h>=previous[0] and a>=previous[1],"Nonmonotonic cumulative score")
                hq.append(h-previous[0]);aq.append(a-previous[1])
                require(p<4 or p==n or h==a,"Overtime without tied preceding period")
                previous=[h,a]
            require(previous[0]!=previous[1] and all(x>0 for x in previous),"Invalid final")
            d,h,a=meta[i]
            require((d,h) not in team_dates and (d,a) not in team_dates,"Duplicate team/date")
            team_dates.update(((d,h),(d,a)))
            accepted.append({"game_key":i,"league":"NBA","season_start":year,"date":d,"home":h,"away":a,
                "FT":previous,"HT":cumulative[1],"quarters":[hq,aq],"OT_periods":n-4,
                "source_class":"PINNED_BACKFILL_PBP_AND_SHOTCHART","available_at":None,"strict_as_of_verified":False})
        except (ValueError,KeyError,TypeError) as e:
            rejects[i]=str(e)
    accepted.sort(key=lambda r:(r["date"],r["game_key"]))
    return accepted,rejects

def build(manifest,fetch=fetch_blob):
    require(manifest["schema"]==1,"Unknown manifest schema")
    games=[];summaries=[]
    for s in manifest["seasons"]:
        y=s["year"]
        try:
            ref=s["files"]
            raw=fetch(manifest,ref["shotdetail"])
            meta=metadata(csv_rows(raw,f"shotdetail_{y}.csv",["GAME_ID","GAME_DATE","HTM","VTM"]),y)
            raw=fetch(manifest,ref["nbastatsv3"])
            scores,seen,bad=cumulative_scores(csv_rows(raw,f"nbastatsv3_{y}.csv",["gameId","period","scoreHome","scoreAway","actionNumber"]),y)
            rows,rejected=assemble(meta,scores,seen,bad,y)
            n=s["expected_regular_games"]
            full=len(rows)==n and len(meta)==n and not rejected
            status="EXPECTED_COUNT_MATCH" if full else "PARTIAL_UNVERIFIED"
            summaries.append({"year":y,"status":status,"metadata_games":len(meta),"pbp_games":len(seen),"accepted":len(rows),"expected":n,
                "rejected":len(rejected),"reject_reasons":dict(Counter(rejected.values())),"reject_sample":dict(list(rejected.items())[:10]),
                "date_min":rows[0]["date"] if rows else None,"date_max":rows[-1]["date"] if rows else None})
            games.extend(rows)
        except Exception as e:
            summaries.append({"year":y,"status":"SOURCE_OR_SCHEMA_FAILED","error_type":type(e).__name__,"error":str(e)[:180],"accepted":0})
    require(len({r["game_key"] for r in games})==len(games),"Repeated game across seasons")
    return {"schema":1,"scope":manifest["scope"],"source_manifest":manifest,"seasons":summaries,"games":games,
        "strict_as_of_eligible":0,"independent_schedule_verified":False,"market_quotes_available":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    manifest=json.loads((ROOT/"engine/nba-backfill-sources.json").read_text())
    result=build(manifest)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x",encoding="utf-8") as f:
        json.dump(result,f,ensure_ascii=False,separators=(",",":"))
    print(json.dumps({k:v for k,v in result.items() if k not in ("games","source_manifest")},ensure_ascii=False))
if __name__=="__main__":
    main()
