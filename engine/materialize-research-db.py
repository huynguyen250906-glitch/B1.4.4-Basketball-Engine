"""Build a disposable, reproducible DuckDB from the pinned recent paper ledger.

No data collection, training, price changes, or admission into a primary cohort.
The normalized ledger remains the source of truth; this is a query projection.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

import duckdb
from archive_warehouse import datasets, add_projections, verify_projections

ROOT = Path(__file__).resolve().parents[1]
PREDICTION_FIELDS = [
    "prediction_id", "sport", "league", "fixture_id", "period", "stat",
    "kind", "side", "line", "original_line", "original_odds_hk",
    "role", "batch", "revision", "selected", "stratum",
    "primary_eligible", "settlement_reported", "settlement_quality",
    "source_path", "source_blob", "result_source_path", "result_source_blob",
    "selection_timing",
]
SCHEMA = """
CREATE TABLE predictions (
 prediction_id VARCHAR PRIMARY KEY,
 sport VARCHAR NOT NULL CHECK(sport='basketball'),
 league VARCHAR NOT NULL CHECK(league IN ('NBA','CBA','KBL','NBL')),
 fixture_id VARCHAR NOT NULL,
 period VARCHAR NOT NULL CHECK(period IN ('HT','FT')),
 stat VARCHAR NOT NULL CHECK(stat='points'),
 kind VARCHAR NOT NULL CHECK(kind IN ('total','handicap')),
 side VARCHAR NOT NULL,
 line DOUBLE NOT NULL,
 original_line DOUBLE NOT NULL,
 original_odds_hk DOUBLE NOT NULL CHECK(original_odds_hk>0),
 role VARCHAR NOT NULL CHECK(role IN ('DIAGNOSTIC','QUARANTINED','LEGACY')),
 batch VARCHAR NOT NULL,
 revision VARCHAR NOT NULL,
 selected BOOLEAN NOT NULL,
 stratum VARCHAR NOT NULL,
 primary_eligible BOOLEAN NOT NULL CHECK(NOT primary_eligible),
 settlement_reported VARCHAR CHECK(settlement_reported IN ('W','L','P','HW','HL')),
 settlement_quality VARCHAR NOT NULL,
 source_path VARCHAR NOT NULL,
 source_blob VARCHAR NOT NULL,
 result_source_path VARCHAR,
 result_source_blob VARCHAR,
 selection_timing VARCHAR,
 CHECK((kind='total' AND side IN ('over','under')) OR
       (kind='handicap' AND side IN ('home','away'))),
 CHECK((result_source_path IS NULL)=(result_source_blob IS NULL))
);
CREATE TABLE research_groups (
 group_id VARCHAR PRIMARY KEY,
 stratum VARCHAR NOT NULL,
 status VARCHAR NOT NULL CHECK(status IN ('PAPER_SCORED','PENDING')),
 grade VARCHAR CHECK(grade IN ('W','L','P','HW','HL')),
 payload JSON NOT NULL
);
CREATE TABLE group_legs (
 group_id VARCHAR NOT NULL REFERENCES research_groups(group_id),
 leg_no INTEGER NOT NULL CHECK(leg_no BETWEEN 1 AND 3),
 prediction_id VARCHAR NOT NULL REFERENCES predictions(prediction_id),
 PRIMARY KEY(group_id,leg_no),
 UNIQUE(group_id,prediction_id)
);
CREATE TABLE source_files (
 path VARCHAR NOT NULL,
 blob_sha VARCHAR NOT NULL,
 PRIMARY KEY(path,blob_sha)
);
CREATE TABLE warehouse_metadata (
 key VARCHAR PRIMARY KEY, value VARCHAR NOT NULL
);
CREATE VIEW stratum_summary AS
SELECT stratum, count(*) AS records,
 count(DISTINCT league || ':' || fixture_id) AS unique_fixtures,
 count(*) FILTER (WHERE selected) AS selected,
 count(*) FILTER (WHERE settlement_reported='W') AS w,
 count(*) FILTER (WHERE settlement_reported='L') AS l,
 count(*) FILTER (WHERE settlement_reported='P') AS p,
 count(*) FILTER (WHERE settlement_reported='HW') AS hw,
 count(*) FILTER (WHERE settlement_reported='HL') AS hl,
 count(*) FILTER (WHERE settlement_reported IS NULL) AS pending,
 count(*) FILTER (WHERE role='QUARANTINED') AS quarantined
FROM predictions GROUP BY stratum;
CREATE VIEW pending_records AS SELECT * FROM predictions
WHERE settlement_reported IS NULL;
CREATE VIEW original_selections AS SELECT * FROM predictions
WHERE selected AND role <> 'QUARANTINED'
AND coalesce(selection_timing,'') <> 'NEW_EXPLICIT_WEAK_MARKER_IN_ADDENDUM_NOT_BACKDATED';
CREATE VIEW historical_quarantine AS SELECT * FROM predictions WHERE role='QUARANTINED';
"""

def require(condition, message):
    if not condition:
        raise ValueError(message)

def read_ledger():
    raw = subprocess.check_output(["node", "engine/export-ledger.mjs"], cwd=ROOT)
    data = json.loads(raw)
    require(data["schema"] == 1, "Unknown ledger schema")
    require(data["summary"]["primary"] == 0, "Unexpected primary rows")
    return data

def verify_db(con, ledger):
    summary = ledger["summary"]
    actual = con.execute("""
       SELECT count(*), count(DISTINCT league || ':' || fixture_id),
       count(*) FILTER (WHERE settlement_reported IS NOT NULL),
       count(*) FILTER (WHERE settlement_reported IS NULL),
       count(*) FILTER (WHERE role='QUARANTINED'),
       count(*) FILTER (WHERE selected),
       count(*) FILTER (WHERE primary_eligible)
       FROM predictions
    """).fetchone()
    expected = tuple(summary[k] for k in
        ["records","unique_fixtures","scored","pending","quarantined","selected","primary"])
    require(actual == expected, "Warehouse counts differ from pinned ledger")
    expected_rows = sorted((r["prediction_id"], r["line"], r["original_line"],
        r["original_odds_hk"], r["stratum"], r["settlement_reported"],
        r["source_blob"], r.get("result_source_blob")) for r in ledger["rows"])
    persisted = con.execute("""
        SELECT prediction_id,line,original_line,original_odds_hk,stratum,
        settlement_reported,source_blob,result_source_blob
        FROM predictions ORDER BY prediction_id
    """).fetchall()
    require(persisted == expected_rows, "Persisted market identity differs")
    expected_strata = sorted((key, s["records"], s["unique_fixtures"], s["selected"],
        *(s["grades"][k] for k in ["W","L","P","HW","HL","PENDING"]))
        for key, s in ledger["strata"].items())
    actual_strata = con.execute("""
        SELECT stratum,records,unique_fixtures,selected,w,l,p,hw,hl,pending
        FROM stratum_summary ORDER BY stratum
    """).fetchall()
    require(actual_strata == expected_strata, "Stratum counts changed")
    groups = con.execute("""
       SELECT g.group_id,count(l.prediction_id),count(DISTINCT p.fixture_id),
              count(*) FILTER (WHERE p.stratum<>g.stratum)
       FROM research_groups g LEFT JOIN group_legs l USING(group_id)
       LEFT JOIN predictions p USING(prediction_id) GROUP BY g.group_id
    """).fetchall()
    require(len(groups)==summary["groups"] and all(
        legs==3 and unique==3 and wrong==0 for _,legs,unique,wrong in groups),
        "Group identity changed")
    require(con.execute("SELECT count(*) FROM original_selections WHERE selection_timing='NEW_EXPLICIT_WEAK_MARKER_IN_ADDENDUM_NOT_BACKDATED'").fetchone()[0]==0,
            "Late marker included in original selection view")
    return {"records":actual[0],"unique_fixtures":actual[1],"scored":actual[2],
            "pending":actual[3],"quarantined":actual[4],"selected":actual[5],
            "primary":actual[6],"groups":len(groups),"strata":len(actual_strata),
            "source_refs":con.execute("SELECT count(*) FROM source_files").fetchone()[0],
            "market_identity_checks":len(persisted),"verified":True}

def build(output):
    ledger=read_ledger()
    archives=datasets(ROOT)
    output=output.resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    require(not output.exists(),"Refusing to overwrite an existing database; choose a fresh output path")
    fd,name=tempfile.mkstemp(prefix="c20-",suffix=".duckdb",dir=output.parent)
    os.close(fd)
    temp=Path(name)
    temp.unlink()
    con=None
    try:
        con=duckdb.connect(str(temp))
        con.execute(SCHEMA)
        values=[tuple(row.get(k) for k in PREDICTION_FIELDS) for row in ledger["rows"]]
        con.executemany("INSERT INTO predictions VALUES ("+ ",".join("?" for _ in PREDICTION_FIELDS)+")",values)
        source_refs=set()
        for r in ledger["rows"]:
            source_refs.add((r["source_path"],r["source_blob"]))
            if r.get("result_source_path"):
                source_refs.add((r["result_source_path"],r["result_source_blob"]))
        for g in ledger["groups"]:
            con.execute("INSERT INTO research_groups VALUES (?,?,?,?,?)",
                [g["id"],g["stratum"],g["status"],g["grade"],json.dumps(g,sort_keys=True)])
            con.executemany("INSERT INTO group_legs VALUES (?,?,?)",
                [(g["id"],i,code) for i,code in enumerate(g["legs"],1)])
            if g.get("result_source_path"):
                source_refs.add((g["result_source_path"],g["result_source_blob"]))
        con.executemany("INSERT INTO source_files VALUES (?,?)",sorted(source_refs))
        commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
        con.executemany("INSERT INTO warehouse_metadata VALUES (?,?)",[
            ("schema","1"),("sport","basketball"),("scope",ledger["scope"]),
            ("source_commit",commit),("library_version",duckdb.__version__),
            ("status","PINNED_PAPER_REPLAY_NOT_PRIMARY_VALIDATION")])
        verify_db(con,ledger)
        add_projections(con,archives)
        con.close()
        con=None
        with duckdb.connect(str(temp),read_only=True) as check:
            result=verify_db(check,ledger)
            result['archive']=verify_projections(check,archives)
        os.rename(temp,output)
        return result
    finally:
        if con is not None:
            con.close()
        temp.unlink(missing_ok=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--verify",action="store_true",help="Open an existing database read-only and replay the pinned source")
    args=parser.parse_args()
    if args.verify:
        with duckdb.connect(str(args.output.resolve()),read_only=True) as con:
            result=verify_db(con,read_ledger())
            result["archive"]=verify_projections(con,datasets(ROOT))
    else:
        result=build(args.output)
    print(json.dumps(result,sort_keys=True))

if __name__=="__main__":
    main()
