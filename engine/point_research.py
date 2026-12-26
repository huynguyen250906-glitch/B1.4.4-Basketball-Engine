"""Fixed-protocol retrospective NBA point-score comparisons.

No odds, selections, EV or promotion. Date-only input is a historical reconstruction,
not verified pre-event information. Hyperparameters fixed in the source manifest.
"""
import argparse
from collections import defaultdict
from datetime import date,timedelta
import json
import math
from pathlib import Path
import numpy as np

ALPHA=10.0
MIN_TRAIN=200
MIN_CAL=100
CAL_DAYS=60
TEST_DAYS=14
BOOTSTRAP=1000
SEED=20261227

def require(ok,message):
    if not ok:
        raise ValueError(message)
def pair(g,team):
    return g["FT"] if g["home"]==team else g["FT"][::-1]
def point_window(h,a,n):
    x=np.array([v[1] for v in h[:n]],dtype=float)
    y=np.array([v[1] for v in a[:n]],dtype=float)
    H=(x[:,0].mean()+y[:,1].mean())/2
    A=(y[:,0].mean()+x[:,1].mean())/2
    return float(H+A),float(H-A)
def opponent_fit(prior,teams):
    # Ridge score regression with attack/defence effects and home indicator,
    # intercept unpenalized. Fit ONLY earlier dates in the same season.
    ix={t:i for i,t in enumerate(teams)}
    n=len(teams)
    X=np.zeros((2*len(prior),2*n+2));y=np.zeros(2*len(prior))
    for j,g in enumerate(prior):
        for k,(t,o) in enumerate(((g["home"],g["away"]),(g["away"],g["home"]))):
            i=2*j+k;X[i,0]=1;X[i,1]=float(k==0);X[i,2+ix[t]]=1;X[i,2+n+ix[o]]=1
            y[i]=g["FT"][k]
    penalty=np.eye(X.shape[1])*ALPHA;penalty[0,0]=0
    b=np.linalg.solve(X.T@X+penalty,X.T@y)
    return ix,b
def opponent_predict(fit,h,a):
    ix,b=fit;n=len(ix)
    H=b[0]+b[1]+b[2+ix[h]]+b[2+n+ix[a]]
    A=b[0]+b[2+ix[a]]+b[2+n+ix[h]]
    return float(H+A),float(H-A)
def features(games):
    ids=set();by_season=defaultdict(list);out=[];coverage={}
    for g in games:
        require(g["game_key"] not in ids and g["league"]=="NBA","Duplicate or wrong sport fixture")
        ids.add(g["game_key"]);by_season[g["season_start"]].append(g)
    for season,rows in sorted(by_season.items()):
        rows.sort(key=lambda x:(x["date"],x["game_key"]))
        all_teams=sorted({t for g in rows for t in (g["home"],g["away"])})
        team_history=defaultdict(list);previous=[];dates=defaultdict(list);ready=0
        for g in rows:dates[g["date"]].append(g)
        for ds,targets in sorted(dates.items()):
            d=date.fromisoformat(ds);lower=(d-timedelta(days=60)).isoformat()
            prior=[g for g in previous if g["date"]>=lower]
            fit=None
            for g in targets:
                h,a=g["home"],g["away"]
                H=[(r,pair(r,h)) for r in reversed(team_history[h]) if r["date"]>=lower][:20]
                A=[(r,pair(r,a)) for r in reversed(team_history[a]) if r["date"]>=lower][:20]
                if len(H)!=20 or len(A)!=20:continue
                w7,m7=point_window(H,A,7);w20,m20=point_window(H,A,20)
                a1=(w7+w20)/2;am=(m7+m20)/2
                if fit is None:fit=opponent_fit(prior,all_teams)
                ot,om=opponent_predict(fit,h,a)
                rh=min(7,(d-date.fromisoformat(H[0][0]["date"])).days)
                ra=min(7,(d-date.fromisoformat(A[0][0]["date"])).days)
                league=float(np.mean([sum(r["FT"]) for r in prior]))
                actual=sum(g["FT"])
                out.append({"id":g["game_key"],"date":ds,"season":season,"actual":actual,"a1":a1,
                    "a1_margin":am,"opp_adjusted":ot,"league_average":league,
                    "x":[a1,w7-w20,ot-a1,league-a1,rh,ra,abs(am),abs(om)],
                    "max_feature_date":max(r["date"] for r in prior)})
                ready+=1
            # A whole provider date is appended only AFTER forecasting all games on that date.
            for g in targets:
                previous.append(g)
                team_history[g["home"]].append(g)
                team_history[g["away"]].append(g)
        coverage[str(season)]={"games":len(rows),"ready_7_20":ready,"not_ready":len(rows)-ready}
    require(all(r["max_feature_date"]<r["date"] for r in out),"Feature lookahead")
    return out,coverage
def fit_residual(rows):
    require(len(rows)>=MIN_TRAIN,"Training count below fixed floor")
    X=np.array([r["x"] for r in rows],dtype=float)
    y=np.array([r["actual"]-r["a1"] for r in rows],dtype=float)
    mu=X.mean(axis=0);sd=X.std(axis=0);sd[sd<1e-8]=1
    Z=(X-mu)/sd
    ym=y.mean()
    beta=np.linalg.solve(Z.T@Z+ALPHA*np.eye(Z.shape[1]),Z.T@(y-ym))
    return mu,sd,beta,float(ym)
def predict(fit,row):
    mu,sd,beta,ym=fit
    return float(row["a1"]+ym+((np.array(row["x"])-mu)/sd)@beta)
def interval_radius(residuals,coverage):
    require(0<coverage<1 and len(residuals)>0,"Invalid interval input")
    k=math.ceil((len(residuals)+1)*coverage)
    require(k<=len(residuals),"Calibration sample too small")
    return float(sorted(abs(x) for x in residuals)[k-1])
def metrics(rows,key):
    e=np.array([r["actual"]-r[key] for r in rows])
    return {"n":len(rows),"MAE":float(np.mean(np.abs(e))),"RMSE":float(np.sqrt(np.mean(e*e))),"bias":float(np.mean(e))}
def bootstrap(rows):
    grouped=defaultdict(list)
    for r in rows:grouped[r["date"]].append(abs(r["actual"]-r["ridge"])-abs(r["actual"]-r["a1"]))
    days=sorted(grouped);sums=np.array([sum(grouped[d]) for d in days]);sizes=np.array([len(grouped[d]) for d in days])
    rng=np.random.default_rng(SEED)
    ix=rng.integers(0,len(days),size=(BOOTSTRAP,len(days)))
    diffs=sums[ix].sum(axis=1)/sizes[ix].sum(axis=1)
    return {"paired_MAE_difference_ridge_minus_A1":float(sums.sum()/sizes.sum()),"day_cluster_bootstrap_95pct":[float(x) for x in np.quantile(diffs,[.025,.975])],"date_clusters":len(days),"repetitions":BOOTSTRAP}
def run(rows,test_season):
    require(len({r["id"] for r in rows})==len(rows),"Repeated fixture")
    hold=[r for r in rows if r["season"]==test_season]
    if not hold:return {"status":"NOT_READY_NO_TEST_ROWS"}
    start=date.fromisoformat(min(r["date"] for r in hold));last=date.fromisoformat(max(r["date"] for r in hold))
    records=[];folds=[]
    while start<=last:
        train_end=(start-timedelta(days=CAL_DAYS)).isoformat()
        cal_end=start.isoformat();test_end=(start+timedelta(days=TEST_DAYS)).isoformat()
        train=[r for r in rows if r["date"]<train_end]
        cal=[r for r in rows if train_end<=r["date"]<cal_end]
        test=[r for r in hold if cal_end<=r["date"]<test_end]
        fold={"train_end_exclusive":train_end,"calibration_end_exclusive":cal_end,"test_end_exclusive":test_end,
              "n_train":len(train),"n_calibration":len(cal),"n_test":len(test)}
        if len(train)<MIN_TRAIN or len(cal)<MIN_CAL or not test:
            fold["status"]="NOT_READY";folds.append(fold);start+=timedelta(days=TEST_DAYS);continue
        require(max(r["date"] for r in train)<min(r["date"] for r in cal)<min(r["date"] for r in test),"Time split leaked")
        model=fit_residual(train)
        residuals=[r["actual"]-predict(model,r) for r in cal]
        radii={str(v):interval_radius(residuals,v) for v in (.8,.9)}
        fold["status"]="REPLAYED";fold["calibration_radii"]=radii;folds.append(fold)
        for r in test:
            value=predict(model,r)
            records.append({**r,"ridge":value,"radii":radii})
        start+=timedelta(days=TEST_DAYS)
    if not records:return {"status":"NOT_READY_NO_VALID_FOLDS","folds":folds}
    require(len({r["id"] for r in records})==len(records),"Test fixture repeated")
    intervals={}
    for k in ("0.8","0.9"):
        intervals[k]={"empirical_coverage":sum(abs(r["actual"]-r["ridge"])<=r["radii"][k] for r in records)/len(records),
                      "mean_width":float(np.mean([2*r["radii"][k] for r in records]))}
    return {"status":"RETROSPECTIVE_POINT_RESEARCH_ONLY","test_season":test_season,"n":len(records),
        "metrics":{key:metrics(records,key) for key in ["league_average","a1","opp_adjusted","ridge"]},
        "intervals":intervals,"paired_comparison":bootstrap(records),"folds":folds,"rows":records}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();data=json.loads(a.input.read_text())
    full={r["year"] for r in data["seasons"] if r["status"]=="EXPECTED_COUNT_MATCH"}
    if full!={2022,2023,2024}:
        result={"status":"NOT_READY_BACKFILL_INCOMPLETE","seasons":data["seasons"]}
    else:
        rows,cov=features(data["games"]);result=run(rows,2024);result["feature_coverage"]=cov
    result.update({"scope":"Fixed-protocol NBA FT point-score reconstruction, not same-time odds comparison or prospective validation",
        "protocol":{"alpha":ALPHA,"min_train":MIN_TRAIN,"min_calibration":MIN_CAL,"calibration_days":CAL_DAYS,"test_days":TEST_DAYS,
                    "heldout_season_start":2024,"bootstrap_seed":SEED},"primary_eligible":0,"market_comparison":None,"promotion_eligible":False})
    with a.output.open("x",encoding="utf-8") as f:json.dump(result,f,ensure_ascii=False,separators=(",",":"))
    print(json.dumps({k:v for k,v in result.items() if k not in ("rows","folds")},ensure_ascii=False))
if __name__=="__main__":main()
