"""Read-only provider contract probe on a small pinned historical cohort."""
import hashlib
import json
from pathlib import Path
from period_archive import enrich_day,sources
from datetime import datetime,timezone

def clock():
    return datetime.now(timezone.utc).isoformat()
BASE=Path("archive/daily/run-51976996849-1")
PLAN={"NBA":("2026-12-25","401909097"),"NBL":("2026-12-25","401875333"),
      "CBA":("2026-12-26","100110904"),"KBL":("2026-12-26","S49G01N118")}
def main():
    from period_archive import final_row
    import time
    report=json.loads((BASE/"summary.json").read_text())
    fetch=sources()
    results={}
    for league,(day,fixture) in PLAN.items():
        raw=(BASE/day/(league+".json")).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=report["results"][day][league]["sha256"]:
            raise ValueError("Pinned source checksum mismatch")
        rows=[r for r in json.loads(raw) if (f:=final_row(league,r)) and f["fixture_id"]==fixture]
        if len(rows)!=1:
            raise ValueError("Pinned final fixture not unique")
        result=enrich_day(league,day,rows,fetch[league],clock,time.monotonic()+45)
        # No sensitive raw errors in log. Store source and checks in private artifact.
        results[league]=result
        print(json.dumps({"league":league,"fixture":fixture,"status":result["status"],
              "records":[{k:v for k,v in r.items() if k!="raw_response"} for r in result["records"]]},ensure_ascii=False))
    path=Path("warehouse/provider-period-smoke.json")
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps({"schema":1,"scope":"read-only small provider probe; no prospective validation", "results":results},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"reconciled_leagues":sum(x["reconciled"]==1 for x in results.values()),"total_leagues":4}))
if __name__=="__main__":
    main()
