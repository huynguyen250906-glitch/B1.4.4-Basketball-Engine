"""Bounded read-only source collection. Archives are immutable per run/attempt.

Observation timestamps indicate receipt, not source publication or actual tipoff.
Keep the legacy payload and manifest layout for existing replay consumers.
"""
import argparse
import hashlib
import json
import os
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

LEAGUES = ("NBA", "CBA", "KBL", "NBL")
MAX_ATTEMPTS = 3
BACKOFF = (1, 3)

def utc_now():
    return datetime.now(timezone.utc).isoformat()

def requested_days(value, now=None):
    if value:
        return [date.fromisoformat(value).isoformat()]
    today = (now or datetime.now(ZoneInfo("Asia/Ho_Chi_Minh"))).astimezone(ZoneInfo("Asia/Ho_Chi_Minh")).date()
    return [(today-timedelta(days=1)).isoformat(), today.isoformat()]

def fetch_cell(fetch, *, clock=utc_now, sleep=time.sleep):
    attempts = []
    for i in range(MAX_ATTEMPTS):
        started = clock()
        try:
            result = fetch()
            rows = result if isinstance(result, list) else result.to_dicts()
            if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
                raise ValueError("Non-record payload")
            payload = json.dumps(rows, ensure_ascii=False, default=str, allow_nan=False).encode("utf-8")
            received = clock()
            status = "OK" if rows else "EMPTY_UNVERIFIED"
            attempts.append({"attempt": i+1, "started_at": started, "completed_at": received,
                             "status": status, "rows": len(rows)})
            if rows or i==MAX_ATTEMPTS-1:
                return payload, {"status": status, "rows": len(rows),
                    "sha256": hashlib.sha256(payload).hexdigest(),
                    "observed_at": received, "available_at": None,
                    "attempts": attempts}
        except Exception as e:
            # Exception class only: provider error text can include URLs or secrets.
            attempts.append({"attempt": i+1, "started_at": started,
                "completed_at": clock(), "status": "FAILED", "error_type": type(e).__name__})
            if i==MAX_ATTEMPTS-1:
                return None, {"status": "FAILED", "error_type": type(e).__name__,
                    "observed_at": None, "available_at": None, "attempts": attempts}
        sleep(BACKOFF[i])
    raise RuntimeError("Retry state inconsistent")

def collect(root, days, sources, *, clock=utc_now, sleep=time.sleep, period_sources=None):
    if not days or len(set(days))!=len(days) or set(sources)!=set(LEAGUES):
        raise ValueError("Expected unique provider days and all four leagues")
    for d in days:
        if date.fromisoformat(d).isoformat()!=d:
            raise ValueError("Noncanonical provider day")
    root.mkdir(parents=True, exist_ok=False)
    start = clock()
    report = {"schema": 2, "collected_at": start, "collection_started_at": start,
        "date_basis": "provider_calendar", "expected_days": days,
        "expected_leagues": list(LEAGUES), "results": {},
        "timestamp_note": "observed_at is response receipt, not publication time. No strict as-of claim."}
    for d in days:
        out = root / d
        out.mkdir()
        report["results"][d] = {}
        for league in LEAGUES:
            payload, cell = fetch_cell(lambda: sources[league](d), clock=clock, sleep=sleep)
            if payload is not None:
                (out / (league+".json")).write_bytes(payload)
            report["results"][d][league] = cell
    if period_sources is not None:
        from period_archive import enrich_run, verify_run
        report["period_results"] = enrich_run(root,report,period_sources,clock)
        report["reconciled_period_records"] = verify_run(root,report)
    report["collection_completed_at"] = clock()
    (root/"summary.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    return report

def health(report):
    expected_days = report.get("expected_days")
    expected_leagues = report.get("expected_leagues")
    if not isinstance(expected_days, list) or not expected_days or len(set(expected_days)) != len(expected_days) or expected_leagues != list(LEAGUES):
        raise ValueError("Invalid expected day/league manifest")
    problems = []
    results = report.get("results", {})
    for day in expected_days:
        for league in LEAGUES:
            cell = results.get(day, {}).get(league)
            state = cell.get("status") if isinstance(cell, dict) else "MISSING"
            if state != "OK":
                problems.append({"day": day, "league": league, "status": state})
            elif not isinstance(cell.get("rows"), int) or cell["rows"] <= 0 or not cell.get("observed_at"):
                problems.append({"day": day, "league": league, "status": "INVALID_OK"})
    for day, leagues in results.items():
        if day not in expected_days:
            problems.append({"day": day, "status": "UNEXPECTED_DAY"})
        for league in leagues:
            if league not in LEAGUES:
                problems.append({"day": day, "league": league, "status": "UNEXPECTED_LEAGUE"})
    return problems

def sources():
    from sportsdataverse.nba.nba_espn_ext import espn_nba_scoreboard
    from sportsdataverse.basketball.cba import cba_schedule_day
    from sportsdataverse.basketball.kbl import kbl_schedule
    from sportsdataverse.basketball.nbl import espn_nbl_scoreboard
    return {
        "NBA": lambda d: espn_nba_scoreboard(dates=d.replace("-", "")),
        "CBA": lambda d: cba_schedule_day(day=d),
        "KBL": lambda d: kbl_schedule(from_date=d.replace("-", ""), to_date=d.replace("-", "")),
        "NBL": lambda d: espn_nbl_scoreboard(dates=d.replace("-", "")),
    }

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    args=p.parse_args()
    latest=Path("archive/daily/latest-run.json")
    if args.check:
        report=json.loads(latest.read_text(encoding="utf-8"))
        issues=health(report)
        from period_archive import verify_run
        verify_run(Path(report["path"]),report)
        for day,ls in report.get("period_results",{}).items():
            for league,cell in ls.items():
                if cell["status"] != "OK":
                    issues.append({"day":day,"league":league,"status":"PERIOD_"+cell["status"]})
        print(json.dumps({"unresolved_cells":issues,"schedule_completeness_verified":False}))
        if issues:
            raise SystemExit(2)
        return
    run_id=os.environ["GITHUB_RUN_ID"]
    attempt=os.environ["GITHUB_RUN_ATTEMPT"]
    if not run_id.isascii() or not attempt.isascii() or not run_id.isdigit() or not attempt.isdigit():
        raise ValueError("Invalid run identity")
    days=requested_days(os.environ.get("MATCH_DATE","").strip())
    root=Path("archive/daily")/f"run-{run_id}-{attempt}"
    from period_archive import sources as period_sources
    try:
        enrich_sources=period_sources()
    except (ImportError,AttributeError):
        # Preserve base archive if the provider wrapper is unavailable.
        def unavailable(_):
            raise ImportError("Period provider unavailable")
        enrich_sources={l:unavailable for l in LEAGUES}
    report=collect(root,days,sources(),period_sources=enrich_sources)
    tmp=latest.with_suffix(".tmp")
    tmp.write_text(json.dumps({"path":str(root),**report},indent=2)+"\n",encoding="utf-8")
    os.replace(tmp,latest)
    print(json.dumps(report,indent=2))
if __name__=="__main__":
    main()
