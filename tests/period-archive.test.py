import sys
import json
import tempfile
import unittest
import hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"engine"))
from period_archive import final_row,espn_periods,asian_periods,enrich_day,enrich_run,verify_run,integer,bounded_attempt
CLOCK=lambda:"2026-12-27T00:00:00+00:00"
FLAT={"game_id":1,"home_id":2,"away_id":3,"home_score":"104","away_score":"98",
      "status_type_completed":True,"status_type_state":"post","status_type_name":"STATUS_FINAL"}
def event():
    return {"id":"1","competitions":[{"status":{"type":{"completed":True,"state":"post","name":"STATUS_FINAL"}},
        "competitors":[{"homeAway":"away","team":{"id":"3"},"score":"98","linescores":[{"value":x} for x in [24,24,24,26]]},
        {"homeAway":"home","team":{"id":"2"},"score":"104","linescores":[{"value":x} for x in [25,25,26,28]]}]}]}
class PeriodTests(unittest.TestCase):
    def test_espn(self):
        f=final_row("NBA",FLAT)
        self.assertEqual(espn_periods(event(),f)["HT"],[50,48])
        bad=event();bad["competitions"][0]["competitors"][1]["team"]["id"]="4"
        with self.assertRaises(ValueError):espn_periods(bad,f)
        bad=event();bad["competitions"][0]["competitors"][1]["linescores"][0]["value"]=24
        with self.assertRaises(ValueError):espn_periods(bad,f)
    def test_espn_integral_numeric_types(self):
        f=final_row("NBA",FLAT)
        e=event()
        e['competitions'][0]['competitors'][1]['linescores'][0]['value']=25.0
        e['competitions'][0]['competitors'][1]['linescores'][1]['value']='25.0'
        self.assertEqual(espn_periods(e,f)['HT'],[50,48])
        e['competitions'][0]['competitors'][1]['linescores'][0]['value']=25.5
        with self.assertRaises(ValueError):espn_periods(e,f)
    def test_numeric_integrality(self):
        self.assertEqual(integer(24.0),24)
        for value in (True,False,24.1,-1.0,float("nan"),float("inf"),None):
            with self.assertRaises(ValueError):
                integer(value)
        e=event()
        for c in e["competitions"][0]["competitors"]:
            for line in c["linescores"]:
                line["value"]=float(line["value"])
        self.assertEqual(espn_periods(e,final_row("NBA",FLAT))["HT"],[50,48])
    def test_bounded_period_retry(self):
        calls=[]
        delays=[]
        def fetch():
            calls.append(1)
            if len(calls)<3:
                raise RuntimeError("source")
            return {"events":[event()]}
        r=bounded_attempt(fetch,CLOCK,10,lambda:0,delays.append)
        self.assertEqual(delays,[1,3])
        self.assertEqual([a["status"] for a in r["attempts"]],["FAILED","FAILED","RECEIVED"])
        self.assertEqual(r["status"],"RECEIVED")
        self.assertIsNone(bounded_attempt(fetch,CLOCK,0,lambda:1,delays.append))
    def test_asia(self):
        cba={"schedule_id":123,"home_team_id":2,"visiting_team_id":3,"home_team_score":104,"visiting_team_score":98,"status":4,"quarter":4}
        rows=[{"schedule_id":123,"side":s,"period":i+1,"points":x} for s,ls in [("home",[25,25,26,28,0]),("away",[24,24,24,26,0])] for i,x in enumerate(ls)]
        self.assertEqual(asian_periods("CBA",rows,final_row("CBA",cba),cba)["HT"],[50,48])
        kbl={"gmkey":"S49G01N1","home_team_code":"02","away_team_code":"03","home_score":104,"away_score":98,"is_started":1,"is_ended":1}
        krows=[{"gmkey":kbl["gmkey"],"team_code":t,"side":s,"period":i+1,"score":x} for s,t,ls in [("home","02",[25,25,26,28]),("away","03",[24,24,24,26])] for i,x in enumerate(ls)]
        self.assertEqual(asian_periods("KBL",krows,final_row("KBL",kbl),kbl)["FT"],[104,98])
        krows[0]["team_code"]="99"
        with self.assertRaises(ValueError):asian_periods("KBL",krows,final_row("KBL",kbl),kbl)
    def test_missing_not_fake(self):
        x=enrich_day("NBA","2026-12-25",[FLAT],lambda _:{"events":[]},CLOCK,1,lambda:0)
        self.assertEqual(x["status"],"PARTIAL_UNVERIFIED");self.assertIsNone(x["records"][0]["HT"])
        y=enrich_day("NBA","2026-12-25",[FLAT],lambda _:None,CLOCK,0,lambda:1)
        self.assertEqual(y["records"][0]["status"],"BUDGET_LIMIT")
    def test_archive(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);day="2026-12-25";(root/day).mkdir()
            raw=json.dumps([FLAT]).encode();(root/day/"NBA.json").write_bytes(raw)
            report={"results":{day:{"NBA":{"status":"OK","sha256":hashlib.sha256(raw).hexdigest()}}}}
            f={"NBA":lambda _:{"events":[event()]},"NBL":lambda _:None,"CBA":lambda _:None,"KBL":lambda _:None}
            report["period_results"]=enrich_run(root,report,f,CLOCK)
            self.assertEqual(verify_run(root,report),1)
            p=root/day/"periods-NBA.json";p.write_bytes(p.read_bytes()+b" ")
            with self.assertRaises(ValueError):verify_run(root,report)
    def test_pregame(self):
        f=dict(FLAT,status_type_completed=False,status_type_state="pre",status_type_name="STATUS_SCHEDULED")
        self.assertIsNone(final_row("NBA",f))
        x=enrich_day("NBA","2026-12-25",[f],lambda _:self.fail("No final should not fetch"),CLOCK,1,lambda:0)
        self.assertEqual(x["expected_finals"],0)
if __name__=="__main__":
    unittest.main()
