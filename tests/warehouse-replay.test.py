import json
import subprocess
import sys
import tempfile
from pathlib import Path
import duckdb

ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as folder:
    db=Path(folder)/"test.duckdb"
    cmd=[sys.executable,"engine/materialize-research-db.py","--output",str(db)]
    result=json.loads(subprocess.check_output(cmd,cwd=ROOT,text=True))
    assert result["verified"] is True
    assert (result["records"],result["scored"],result["pending"],result["primary"])==(104,76,28,0)
    assert result["market_identity_checks"]==104
    assert result["archive"]=={"verified":True,"historical_quotes":416,"historical_decisions":50,"historical_diagnostics":179,"historical_not_ready":30,"historical_tickets":16,"score_games":302,"score_HT":280,"team_boxes":2172,"player_boxes":9402,"strict_as_of_eligible":0}
    assert json.loads(subprocess.check_output(cmd+["--verify"],cwd=ROOT,text=True))==result
    with duckdb.connect(str(db),read_only=True) as con:
        assert con.execute("SELECT count(*) FROM historical_quarantine").fetchone()[0]==4
        assert con.execute("SELECT count(*) FROM pending_records").fetchone()[0]==28
        assert con.execute("SELECT count(*) FROM original_selections").fetchone()[0]==24
        assert con.execute("SELECT count(*) FROM group_legs").fetchone()[0]==9
        assert con.execute("SELECT count(*) FROM stratum_summary").fetchone()[0]==6
        assert con.execute("SELECT count(*) FROM score_team_games").fetchone()[0]==604
        assert con.execute("SELECT count(*) FROM archive_counterfactual_quotes").fetchone()[0]==416
        assert con.execute("SELECT count(*) FROM archive_not_ready").fetchone()[0]==30
    second=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
    assert second.returncode!=0 and "Refusing to overwrite" in second.stderr
    assert db.exists()
    print(json.dumps({"assertions":15,"summary":result}))
