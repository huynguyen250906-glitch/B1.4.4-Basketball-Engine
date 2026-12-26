import importlib.util
import hashlib
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

spec=importlib.util.spec_from_file_location("daily",Path(__file__).resolve().parents[1]/"engine/collect-daily.py")
daily=importlib.util.module_from_spec(spec)
spec.loader.exec_module(daily)
CLOCK=lambda:"2026-12-27T00:00:00+00:00"

class CollectorTests(unittest.TestCase):
    def test_retry_recovers(self):
        calls=[]
        sleeps=[]
        def fetch():
            calls.append(1)
            if len(calls)==1:
                raise RuntimeError("sensitive details")
            if len(calls)==2:
                return []
            return [{"id":1}]
        payload,cell=daily.fetch_cell(fetch,clock=CLOCK,sleep=sleeps.append)
        self.assertEqual(sleeps,[1,3])
        self.assertEqual(cell["status"],"OK")
        self.assertEqual([a["status"] for a in cell["attempts"]],["FAILED","EMPTY_UNVERIFIED","OK"])
        self.assertNotIn("sensitive",json.dumps(cell))
        self.assertEqual(cell["sha256"],hashlib.sha256(payload).hexdigest())
        self.assertIsNone(cell["available_at"])
    def test_empty_stays_unverified(self):
        data,cell=daily.fetch_cell(lambda:[],clock=CLOCK,sleep=lambda _:None)
        self.assertEqual(data,b"[]")
        self.assertEqual(cell["status"],"EMPTY_UNVERIFIED")
        self.assertEqual(len(cell["attempts"]),3)
    def test_invalid_payload_fails(self):
        for bad in [[None],[{"x":float("nan")}]]:
            data,cell=daily.fetch_cell(lambda:bad,clock=CLOCK,sleep=lambda _:None)
            self.assertIsNone(data)
            self.assertEqual(cell["status"],"FAILED")
            self.assertEqual(len(cell["attempts"]),3)
    def test_archive_and_missing_cell(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"run"
            fetches={l:lambda _: [{"x":1}] for l in daily.LEAGUES}
            fetches["KBL"]=lambda _:[]
            report=daily.collect(root,["2026-12-26"],fetches,clock=CLOCK,sleep=lambda _:None)
            self.assertEqual(report,json.loads((root/"summary.json").read_text()))
            self.assertEqual(daily.health(report),[{"day":"2026-12-26","league":"KBL","status":"EMPTY_UNVERIFIED"}])
            del report["results"]["2026-12-26"]["NBA"]
            self.assertIn({"day":"2026-12-26","league":"NBA","status":"MISSING"},daily.health(report))
            with self.assertRaises(FileExistsError):
                daily.collect(root,["2026-12-26"],fetches,clock=CLOCK,sleep=lambda _:None)
    def test_provider_dates(self):
        self.assertEqual(daily.requested_days("",datetime(2026,12,26,18,tzinfo=timezone.utc)),["2026-12-26","2026-12-27"])
        self.assertEqual(daily.requested_days("2026-12-25"),["2026-12-25"])
    def test_no_fake_ok(self):
        report={"expected_days":["2026-12-26"],"expected_leagues":list(daily.LEAGUES),
          "results":{"2026-12-26":{l:{"status":"OK","rows":0} for l in daily.LEAGUES}}}
        self.assertEqual(len(daily.health(report)),4)
        self.assertTrue(all(x["status"]=="INVALID_OK" for x in daily.health(report)))

if __name__=="__main__":
    unittest.main()
