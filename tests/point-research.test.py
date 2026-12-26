import unittest,sys
from pathlib import Path
from datetime import date,timedelta
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"engine"))
from point_research import features,run,interval_radius
class ResearchTests(unittest.TestCase):
    def test_temporal_features(self):
        rows=[]
        for i in range(24):
            d=(date(2024,10,1)+timedelta(days=2*i)).isoformat()
            rows.append({"game_key":str(i),"league":"NBA","season_start":2024,"date":d,"home":"ATL","away":"BOS","FT":[110+i%2,100]})
        x,c=features(rows)
        self.assertEqual(c["2024"]["ready_7_20"],4)
        self.assertTrue(all(r["max_feature_date"]<r["date"] for r in x))
        y=[dict(g) for g in rows];y[-1]["FT"]=[150,160]
        z,_=features(y)
        self.assertEqual(x[-1]["x"],z[-1]["x"])
        self.assertEqual(x[-1]["a1"],z[-1]["a1"])
    def test_interval_and_split(self):
        self.assertEqual(interval_radius(list(range(1,101)),.9),91)
        with self.assertRaises(ValueError):interval_radius([1],.9)
        rows=[]
        for i in range(120):
            d=(date(2023,10,1)+timedelta(days=i)).isoformat()
            for j in range(5):
                rows.append({"id":f"{i}/{j}","date":d,"season":2023 if i<95 else 2024,"x":[210+i%2,1,2,3,1,2,5,6],
                    "actual":211+j,"a1":210,"opp_adjusted":212,"league_average":215})
        z=run(rows,2024)
        self.assertEqual(z["status"],"RETROSPECTIVE_POINT_RESEARCH_ONLY")
        self.assertEqual(z["n"],55)
        self.assertEqual(z["folds"][0]["n_train"],175)
        self.assertEqual(z["folds"][0]["status"],"NOT_READY")
        self.assertEqual(z["folds"][1]["n_train"],245)
        self.assertEqual(z["folds"][1]["status"],"REPLAYED")
        self.assertTrue(all(f["train_end_exclusive"]<f["calibration_end_exclusive"]<f["test_end_exclusive"] for f in z["folds"]))
        self.assertLessEqual(z["intervals"]["0.8"]["empirical_coverage"],1)
        with self.assertRaises(ValueError):run(rows+[rows[0]],2024)
if __name__=="__main__":unittest.main()
