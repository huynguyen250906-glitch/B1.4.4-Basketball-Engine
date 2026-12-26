import io,tarfile,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"engine"))
from nba_backfill import metadata,cumulative_scores,assemble,csv_rows
class BackfillTests(unittest.TestCase):
    def test_regular_season(self):
        m=metadata([{"GAME_ID":"0022200001","GAME_DATE":"20221018","HTM":"BOS","VTM":"PHI"}],2022)
        raw=[{"gameId":"22200001","period":i,"actionNumber":i*10,"scoreHome":h,"scoreAway":a}
            for i,(h,a) in enumerate([(30,25),(55,50),(80,75),(110,100)],1)]
        s,p,b=cumulative_scores(raw,2022)
        games,rejected=assemble(m,s,p,b,2022)
        self.assertEqual(len(games),1)
        self.assertEqual(games[0]["HT"],[55,50])
        self.assertEqual(games[0]["FT"],[110,100])
        self.assertFalse(games[0]["strict_as_of_verified"])
        self.assertEqual(rejected,{})
    def test_missing_period(self):
        m={"0022200001":("2022-10-18","BOS","PHI")}
        s={"0022200001":{1:(1,1,30,25),2:(2,2,55,50),4:(4,4,110,100)}}
        self.assertEqual(assemble(m,s,{"0022200001":{1,2,4}}, {},2022)[0],[])
    def test_tar(self):
        buf=io.BytesIO()
        raw=b"GAME_ID,GAME_DATE,HTM,VTM\n0022200001,20221018,BOS,PHI\n"
        with tarfile.open(fileobj=buf,mode="w:xz") as t:
            info=tarfile.TarInfo("shotdetail_2022.csv");info.size=len(raw);t.addfile(info,io.BytesIO(raw))
        self.assertEqual(len(list(csv_rows(buf.getvalue(),"shotdetail_2022.csv",["GAME_ID","GAME_DATE"]))),1)
        with self.assertRaises(ValueError):list(csv_rows(buf.getvalue(),"shotdetail_2022.csv",["BAD"]))
if __name__=="__main__":unittest.main()
