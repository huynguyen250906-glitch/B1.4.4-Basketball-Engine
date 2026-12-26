"""Separate query projections for historical extracts and normalized score archive."""
import json
import subprocess

def datasets(root):
    return {
        "historical": json.loads(subprocess.check_output(["node","engine/export-historical.mjs"],cwd=root)),
        "scores": json.loads(subprocess.check_output(["node","engine/export-score-archive.mjs"],cwd=root)),
    }

def canonical(row):
    return json.dumps(row,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(",",":"))

def require(ok,message):
    if not ok:
        raise ValueError(message)

HISTORY = {
    "archive_counterfactual_quotes":"counterfactual_quotes",
    "archive_published_decisions":"published_decisions",
    "archive_diagnostics":"diagnostics",
    "archive_not_ready":"not_ready",
}
HIST_COLUMNS = ["record_id","batch","revision","fixture_id","league","period","kind","side","line","hk","grade","selected","role","source_path","source_blob"]
SCORE_COLUMNS = {
    "score_games":["game_key","date","home","away","gamebook","source_class","strict_as_of_verified"],
    "score_team_boxes":["game_key","period","side","team","points","seconds","possessions_proxy"],
    "score_player_boxes":["game_key","period","side","row_no","team","name","player_id","seconds","status","points"],
}

def add_table(con,name,columns,types,keys,rows):
    con.execute("CREATE TABLE "+name+" ("+
        ",".join('"' + c + '" '+t for c,t in zip(columns,types))+
        ",payload JSON NOT NULL, PRIMARY KEY("+",".join('"'+k+'"' for k in keys)+"))")
    con.executemany("INSERT INTO "+name+" VALUES ("+",".join("?" for _ in range(len(columns)+1))+")",
        [tuple(r.get(k) for k in columns)+(canonical(r),) for r in rows])

def add_projections(con,data):
    h,s=data["historical"],data["scores"]
    require(h["summary"]["primary"]==0 and s["summary"]["strict_as_of_eligible"]==0,"Unexpected primary admission")
    for table,key in HISTORY.items():
        types=["DOUBLE" if c in ("line","hk") else "BOOLEAN" if c=="selected" else "VARCHAR" for c in HIST_COLUMNS]
        add_table(con,table,HIST_COLUMNS,types,["record_id"],h[key])
    add_table(con,"archive_historical_tickets",["id","batch","revision","historical_main","grade"],
        ["VARCHAR","VARCHAR","VARCHAR","BOOLEAN","VARCHAR"],["id"],h["historical_tickets"])
    games=[]
    for g in s["games"]:
        row=dict(g)
        row.update(ft_home=g["FT"][0],ft_away=g["FT"][1],
            ht_home=g["HT"][0] if g["HT"] is not None else None,
            ht_away=g["HT"][1] if g["HT"] is not None else None)
        games.append(row)
    add_table(con,"score_games",SCORE_COLUMNS["score_games"]+["ft_home","ft_away","ht_home","ht_away"],
        ["VARCHAR","DATE","VARCHAR","VARCHAR","BOOLEAN","VARCHAR","BOOLEAN","INTEGER","INTEGER","INTEGER","INTEGER"],["game_key"],games)
    add_table(con,"score_team_boxes",SCORE_COLUMNS["score_team_boxes"],
        ["VARCHAR","VARCHAR","VARCHAR","VARCHAR","INTEGER","INTEGER","DOUBLE"],["game_key","period","side"],s["team_boxes"])
    add_table(con,"score_player_boxes",SCORE_COLUMNS["score_player_boxes"],
        ["VARCHAR","VARCHAR","VARCHAR","INTEGER","VARCHAR","VARCHAR","VARCHAR","INTEGER","VARCHAR","INTEGER"],["game_key","period","side","row_no"],s["player_boxes"])
    con.execute("""CREATE VIEW archive_diagnostic_summary AS
       SELECT batch,revision,count(*) AS records,count(*) FILTER(WHERE grade='W') AS w,
         count(*) FILTER(WHERE grade='L') AS l,count(*) FILTER(WHERE grade='P') AS p
       FROM archive_diagnostics GROUP BY batch,revision""")
    con.execute("""CREATE VIEW score_team_games AS
       SELECT game_key,date,home AS team,away AS opponent,'H' AS venue,ft_home AS ft_pf,ft_away AS ft_pa,ht_home AS ht_pf,ht_away AS ht_pa,strict_as_of_verified FROM score_games
       UNION ALL
       SELECT game_key,date,away,home,'A',ft_away,ft_home,ht_away,ht_home,strict_as_of_verified FROM score_games""")
    con.execute("""CREATE VIEW score_team_pace_proxy AS
       SELECT a.game_key,a.period,a.team,
       (a.possessions_proxy+b.possessions_proxy)/2 AS possessions_proxy,
       100*a.points/nullif((a.possessions_proxy+b.possessions_proxy)/2,0) AS offensive_rating_proxy,
       100*b.points/nullif((a.possessions_proxy+b.possessions_proxy)/2,0) AS defensive_rating_proxy
       FROM score_team_boxes a JOIN score_team_boxes b ON a.game_key=b.game_key AND a.period=b.period AND a.side<>b.side""")
    # Distinct historical tables deliberately do not UNION counterfactuals with predictions.
    return verify_projections(con,data)

def verify_projections(con,data):
    h,s=data["historical"],data["scores"]
    table_data={t:h[k] for t,k in HISTORY.items()}
    table_data["archive_historical_tickets"]=h["historical_tickets"]
    table_data["score_team_boxes"]=s["team_boxes"]
    table_data["score_player_boxes"]=s["player_boxes"]
    table_data["score_games"]=[{**g,"ft_home":g["FT"][0],"ft_away":g["FT"][1],
        "ht_home":g["HT"][0] if g["HT"] is not None else None,
        "ht_away":g["HT"][1] if g["HT"] is not None else None} for g in s["games"]]
    for t,rows in table_data.items():
        stored=[canonical(json.loads(r[0])) for r in con.execute("SELECT payload FROM "+t).fetchall()]
        require(sorted(stored)==sorted(canonical(r) for r in rows),"Projection payload mismatch "+t)
    require(con.execute("SELECT count(*) FROM score_team_games").fetchone()[0]==2*s["summary"]["games"],"Team game projection mismatch")
    require(con.execute("SELECT count(*) FROM score_games WHERE ht_home IS NOT NULL AND ht_away IS NOT NULL").fetchone()[0]==s["summary"]["HT"],"HT coverage mismatch")
    require(con.execute("SELECT count(*) FROM score_games WHERE strict_as_of_verified").fetchone()[0]==0,"Archive as-of status changed")
    require(con.execute("SELECT count(*) FROM score_player_boxes WHERE player_id IS NULL").fetchone()[0]==s["summary"]["missing_player_ids"],"Invented player identity")
    return {"verified":True,"historical_quotes":h["summary"]["quote_rows"],"historical_decisions":h["summary"]["published_decisions"],"historical_diagnostics":h["summary"]["diagnostic_rows"],"historical_not_ready":h["summary"]["not_ready_rows"],"historical_tickets":h["summary"]["master_tickets"],"score_games":s["summary"]["games"],"score_HT":s["summary"]["HT"],"team_boxes":s["summary"]["team_boxes"],"player_boxes":s["summary"]["player_boxes"],"strict_as_of_eligible":0}
