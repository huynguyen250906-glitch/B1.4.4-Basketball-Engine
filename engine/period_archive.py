"""Period-score enrichment; preserve provider identity, raw rows and uncertainty."""
import hashlib
import json
import math
import re
import time
from pathlib import Path

LEAGUES=("NBA","NBL","CBA","KBL")
MAX_GAMES_PER_CELL=20
MAX_ENRICH_SECONDS=120

def require(ok,message):
    if not ok:
        raise ValueError(message)

def integer(x):
    if type(x) is float and math.isfinite(x) and x.is_integer():
        x=int(x)
    elif isinstance(x,str) and re.fullmatch(r"[0-9]+(?:\.0+)?",x):
        x=int(x.split(".")[0])
    require(type(x) is int and x>=0,"Invalid nonnegative integer")
    return x

def final_row(league,r):
    if league in ("NBA","NBL"):
        final=r.get("status_type_completed") is True and r.get("status_type_state")=="post" and r.get("status_type_name")=="STATUS_FINAL"
        keys=("game_id","home_id","away_id","home_score","away_score")
    elif league=="CBA":
        final=r.get("status")==4
        keys=("schedule_id","home_team_id","visiting_team_id","home_team_score","visiting_team_score")
    else:
        final=r.get("is_started")==1 and r.get("is_ended")==1
        keys=("gmkey","home_team_code","away_team_code","home_score","away_score")
    if not final:
        return None
    i,h,a,hp,ap=(r.get(k) for k in keys)
    require(all(x is not None and str(x) for x in (i,h,a)) and str(h)!=str(a),"Missing final identity")
    ft=[integer(hp),integer(ap)]
    require(ft[0]!=ft[1],"Tied final")
    return {"fixture_id":str(i),"home_id":str(h),"away_id":str(a),"FT":ft}

def validated_periods(home,away,final):
    require(len(home)==len(away) and len(home)>=4,"Missing or mismatched periods")
    h,a=([integer(x) for x in side] for side in (home,away))
    require([sum(h),sum(a)]==final["FT"],"Period sum differs from archived final")
    for n in range(4,len(h)):
        require(sum(h[:n])==sum(a[:n]),"Overtime does not follow a tie")
    return {"quarters":[h,a],"HT":[sum(h[:2]),sum(a[:2])],"FT":final["FT"],
        "regulation":[sum(h[:4]),sum(a[:4])],"OT_periods":len(h)-4}

def espn_periods(event,final):
    require(str(event.get("id"))==final["fixture_id"],"ESPN fixture mismatch")
    comps=event.get("competitions")
    require(isinstance(comps,list) and len(comps)==1,"ESPN competition missing/ambiguous")
    comp=comps[0]
    st=(comp.get("status") or event.get("status") or {}).get("type",{})
    require(st.get("completed") is True and st.get("state")=="post" and st.get("name")=="STATUS_FINAL","ESPN not final")
    entries=comp.get("competitors")
    require(isinstance(entries,list) and len(entries)==2 and {e.get("homeAway") for e in entries}=={"home","away"},"ESPN orientation missing")
    by={e["homeAway"]:e for e in entries}
    values=[]
    for j,s in enumerate(("home","away")):
        e=by[s]
        require(str(e.get("team",{}).get("id"))==final[s+"_id"] and integer(e.get("score"))==final["FT"][j],"ESPN team or score mismatch")
        ls=e.get("linescores")
        require(isinstance(ls,list) and len(ls)>=4,"ESPN linescores absent")
        period=[r.get("period") for r in ls]
        require(all(v is None for v in period) or period==list(range(1,len(ls)+1)),"ESPN period order invalid")
        values.append([integer(r.get("value")) for r in ls])
    return validated_periods(*values,final)

def asian_periods(league,rows,final,provider_row):
    require(league in ("CBA","KBL") and isinstance(rows,list) and rows,"Period rows absent")
    by={"home":{},"away":{}}
    identity_key="schedule_id" if league=="CBA" else "gmkey"
    point_key="points" if league=="CBA" else "score"
    for r in rows:
        require(str(r.get(identity_key))==final["fixture_id"],"Period fixture mismatch")
        s=r.get("side")
        require(s in by,"Period side invalid")
        if league=="KBL":
            require(str(r.get("team_code"))==final[s+"_id"],"KBL team mismatch")
        p=integer(r.get("period"))
        require(p>=1 and p not in by[s],"Duplicate or invalid period")
        by[s][p]=integer(r.get(point_key))
    # CBA may expose unused overtime slots. Trim only if schedule explicitly gives
    # the number of played quarters and the extra slots on both sides are zero.
    if league=="CBA":
        q=provider_row.get("quarter")
        if type(q) is int and q>=4:
            for s in by:
                for p in list(by[s]):
                    if p>q:
                        require(by[s][p]==0,"Unexpected points beyond recorded final period")
                        del by[s][p]
            require(len(by["home"])==q and len(by["away"])==q,"CBA played-period coverage missing")
    n=len(by["home"])
    require(set(by["home"])==set(by["away"])==set(range(1,n+1)),"Period sequence incomplete")
    return validated_periods([by["home"][i] for i in range(1,n+1)],[by["away"][i] for i in range(1,n+1)],final)

def sources():
    from sportsdataverse.nba.nba_espn_ext import espn_nba_scoreboard
    from sportsdataverse.basketball.nbl import espn_nbl_scoreboard
    from sportsdataverse.basketball.cba import cba_period_scores
    from sportsdataverse.basketball.kbl import kbl_period_scores
    return {
        "NBA":lambda d:espn_nba_scoreboard(dates=d.replace("-",""),return_parsed=False),
        "NBL":lambda d:espn_nbl_scoreboard(dates=d.replace("-",""),return_parsed=False),
        "CBA":lambda i:cba_period_scores(schedule_id=int(i)).to_dicts(),
        "KBL":lambda i:kbl_period_scores(gmkey=i).to_dicts(),
    }

def attempt(fetch,clock):
    start=clock()
    try:
        raw=fetch()
        # JSON-compatible copy, no nonfinite numeric values or unarchivable data.
        raw=json.loads(json.dumps(raw,ensure_ascii=False,default=str,allow_nan=False))
        return {"started_at":start,"observed_at":clock(),"available_at":None,"status":"RECEIVED","raw":raw}
    except Exception as e:
        return {"started_at":start,"observed_at":None,"available_at":None,"status":"FAILED","error_type":type(e).__name__,"raw":None}

def bounded_attempt(fetch,clock,deadline,monotonic,sleep=time.sleep):
    history=[]
    for i in range(3):
        if monotonic()>=deadline:
            break
        r=attempt(fetch,clock)
        history.append({k:v for k,v in r.items() if k!="raw"})
        if r["status"]=="RECEIVED" or i==2:
            return {**r,"attempts":history}
        delay=(1,3)[i]
        if monotonic()+delay>=deadline:
            return {**r,"attempts":history}
        sleep(delay)
    return None if not history else {**r,"attempts":history}

def enrich_day(league,day,flat,fetch,clock,deadline,monotonic=time.monotonic):
    eligible=[]
    for r in flat:
        f=final_row(league,r)
        if f is not None:
            eligible.append((r,f))
    require(len({f["fixture_id"] for _,f in eligible})==len(eligible),"Duplicate final provider id")
    shared=None
    if eligible and league in ("NBA","NBL") and monotonic()<deadline:
        shared=bounded_attempt(lambda:fetch(day),clock,deadline,monotonic)
    records=[]
    for j,(r,f) in enumerate(eligible):
        raw=None
        received=None
        error=None
        status="MISSING_PERIOD_SOURCE"
        if j>=MAX_GAMES_PER_CELL or (league not in ("NBA","NBL") and monotonic()>=deadline):
            status="BUDGET_LIMIT"
        else:
            received=shared if league in ("NBA","NBL") else bounded_attempt(lambda:fetch(f["fixture_id"]),clock,deadline,monotonic)
            if received is None:
                status="BUDGET_LIMIT"
            elif received["status"]=="FAILED":
                status="SOURCE_FAILED"
                error=received.get("error_type")
            else:
                raw=received["raw"]
                try:
                    if league in ("NBA","NBL"):
                        events=raw.get("events",[])
                        found=[e for e in events if str(e.get("id"))==f["fixture_id"]]
                        require(len(found)==1,"Event absent or duplicate in raw scoreboard")
                        scores=espn_periods(found[0],f)
                    else:
                        scores=asian_periods(league,raw,f,r)
                    status="RECONCILED_PROVIDER_PERIODS"
                except (ValueError,TypeError,KeyError,AttributeError) as e:
                    status="UNVERIFIED_PERIODS"
                    error=type(e).__name__+": "+str(e)[:160]
        item={**f,"status":status,"error":error,"observed_at":received.get("observed_at") if received else None,
              "available_at":None,"HT":None,"strict_as_of_verified":False,
              "source_identity_basis":"request_id_and_side_plus_final_score" if league=="CBA" else "event_id_team_ids_and_final_score"}
        if league in ("CBA","KBL"):
            item["raw_response"]=received
        if status=="RECONCILED_PROVIDER_PERIODS":
            item.update(scores)
        records.append(item)
    n=sum(r["status"]=="RECONCILED_PROVIDER_PERIODS" for r in records)
    return {"schema":1,"league":league,"day":day,"shared_response":shared,"records":records,
        "expected_finals":len(eligible),"reconciled":n,"status":"OK" if n==len(eligible) else "PARTIAL_UNVERIFIED",
        "independent_source_verified":False}

def enrich_run(root,report,fetchers,clock):
    require(set(fetchers)==set(LEAGUES),"Missing period source")
    deadline=time.monotonic()+MAX_ENRICH_SECONDS
    result={}
    for day,ls in report["results"].items():
        result[day]={}
        for league,cell in ls.items():
            if cell["status"]!="OK":
                result[day][league]={"status":"BASE_SOURCE_UNRESOLVED","expected_finals":None,"reconciled":0}
                continue
            path=root/day/(league+".json")
            try:
                flat=json.loads(path.read_text(encoding="utf-8"))
                sidecar=enrich_day(league,day,flat,fetchers[league],clock,deadline)
            except (ValueError,TypeError,KeyError) as e:
                result[day][league]={"status":"BASE_FINAL_IDENTITY_UNVERIFIED","expected_finals":None,"reconciled":0,"error_type":type(e).__name__}
                continue
            out=root/day/("periods-"+league+".json")
            raw=(json.dumps(sidecar,ensure_ascii=False,default=str,allow_nan=False,indent=2)+"\n").encode("utf-8")
            out.write_bytes(raw)
            result[day][league]={k:sidecar[k] for k in ("status","expected_finals","reconciled")}
            result[day][league].update({"sha256":hashlib.sha256(raw).hexdigest(),"path":str(out)})
    return result

def verify_run(root,report):
    checked=0
    for day,ls in report.get("period_results",{}).items():
        for league,cell in ls.items():
            if "path" not in cell:
                continue
            expected=root/day/("periods-"+league+".json")
            require(Path(cell["path"]).resolve()==expected.resolve(),"Period archive path mismatch")
            data=expected.read_bytes()
            require(hashlib.sha256(data).hexdigest()==cell["sha256"],"Period archive hash mismatch")
            sc=json.loads(data)
            require(sc["league"]==league and sc["day"]==day,"Period archive identity mismatch")
            flat_path=root/day/(league+".json")
            flat_bytes=flat_path.read_bytes()
            require(hashlib.sha256(flat_bytes).hexdigest()==report["results"][day][league]["sha256"],"Base archive hash mismatch")
            flat=json.loads(flat_bytes)
            ids={}
            for r in flat:
                f=final_row(league,r)
                if f:
                    require(f["fixture_id"] not in ids,"Duplicate final")
                    ids[f["fixture_id"]]=(r,f)
            require(set(ids)=={r["fixture_id"] for r in sc["records"]} and len(ids)==len(sc["records"])==cell["expected_finals"],"Period coverage differs")
            n=0
            for item in sc["records"]:
                r,f=ids[item["fixture_id"]]
                require(all(item[k]==v for k,v in f.items()),"Period item identity differs")
                require(item["available_at"] is None and not item["strict_as_of_verified"],"Unverified publication claim")
                if item["status"]!="RECONCILED_PROVIDER_PERIODS":
                    require(item["HT"] is None,"Unverified HT emitted")
                    continue
                if league in ("NBA","NBL"):
                    raw=sc["shared_response"]["raw"]
                    found=[e for e in raw["events"] if str(e.get("id"))==f["fixture_id"]]
                    require(len(found)==1,"Raw event not unique")
                    scores=espn_periods(found[0],f)
                else:
                    scores=asian_periods(league,item["raw_response"]["raw"],f,r)
                require(all(item[k]==v for k,v in scores.items()),"Replayed period score differs")
                n+=1
            require(n==sc["reconciled"]==cell["reconciled"],"Reconciled count differs")
            checked+=n
    return checked
