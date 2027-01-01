#!/usr/bin/env python3
"""
Step 2 Input, Cutoff Timestamp, Pipeline Separation & CLV Validator
for B1.4.4 Basketball Engine (zero external dependencies).

Usage:
  python3 engine/validate-inputs.py --validate <r1_or_snapshot.json>
  python3 engine/validate-inputs.py --clv <batch_with_closing_lines.json>
  python3 engine/validate-inputs.py --self-test
"""

import argparse
import json
import math
import os
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIPELINES_PATH = os.path.join(ROOT, "protocol", "league-pipelines.json")

DEFAULT_PIPELINES = {
    "nba_primary": {
        "leagues": ["NBA"],
        "min_observed_ft_games": 5,
        "min_observed_ht_games": 5,
        "cutoff_lead_minutes": 15,
        "hard_not_ready_on_unobserved_ht": True,
    },
    "intl_regional": {
        "leagues": ["CBA", "KBL", "NBL"],
        "min_observed_ft_games": 5,
        "min_observed_ht_games": 5,
        "cutoff_lead_minutes": 20,
        "hard_not_ready_on_unobserved_ht": True,
    },
}


def load_pipelines():
    if os.path.exists(PIPELINES_PATH):
        with open(PIPELINES_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data.get("pipelines", DEFAULT_PIPELINES)
    return DEFAULT_PIPELINES


def resolve_pipeline(league, pipelines):
    lg = (league or "").strip().upper()
    for pid, cfg in pipelines.items():
        if lg in [x.upper() for x in cfg.get("leagues", [])]:
            return pid, cfg
    return None, None


def parse_iso_aware(ts_str):
    if not ts_str or not isinstance(ts_str, str):
        return None
    s = ts_str.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    if dt.tzinfo is None:
        return None
    return dt


def is_finite_num(val):
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def compute_market_clv(market_key, m):
    """
    Compute point CLV and odds CLV for a single market dict.
    - For totals (ft_tx / ht_tx):
        pick_side == 'over'  => close_line - lock_line
        pick_side == 'under' => lock_line - close_line
    - For handicaps (ft_hdc / ht_hdc):
        lock_line and close_line are from the picked side's handicap perspective
        (e.g., +9.0 for underdog getting 9, -5.5 for favorite giving 5.5):
        clv_points = lock_line - close_line
    """
    lock_line = m.get("lock_line")
    close_line = m.get("close_line")
    side = (m.get("pick_side") or m.get("pick") or "").strip().lower()

    if not (is_finite_num(lock_line) and is_finite_num(close_line)):
        return None

    mk = market_key.lower()
    if "tx" in mk or "total" in mk:
        if side in ("over", "tai", "tài"):
            clv_pts = round(close_line - lock_line, 3)
        elif side in ("under", "xiu", "xỉu"):
            clv_pts = round(lock_line - close_line, 3)
        else:
            return None
    elif "hdc" in mk or "spread" in mk:
        clv_pts = round(lock_line - close_line, 3)
    else:
        return None

    lock_odds = m.get("lock_odds")
    close_odds = m.get("close_odds")
    odds_edge = None
    if is_finite_num(lock_odds) and is_finite_num(close_odds):
        odds_edge = round(lock_odds - close_odds, 4)

    beat_close = clv_pts > 0 or (clv_pts == 0 and odds_edge is not None and odds_edge > 0)
    return {
        "market": market_key,
        "pick_side": side,
        "lock_line": lock_line,
        "close_line": close_line,
        "clv_points": clv_pts,
        "odds_edge": odds_edge,
        "beat_close": beat_close,
    }


def validate_batch(doc, pipelines=None):
    if pipelines is None:
        pipelines = load_pipelines()

    errors = []
    warnings = []
    game_reports = []
    seen_pipelines = set()

    batch_id = doc.get("batch", "UNKNOWN")
    snap_dt = parse_iso_aware(doc.get("snapshot_at_iso"))
    if snap_dt is None:
        errors.append("MISSING_OR_NAIVE_BATCH_SNAPSHOT_AT_ISO")

    games = doc.get("games", [])
    if not isinstance(games, list) or not games:
        errors.append("EMPTY_GAMES_LIST")

    for g in games:
        gid = g.get("id", "UNKNOWN")
        lg = g.get("league")
        pid, cfg = resolve_pipeline(lg, pipelines)
        g_errors = []
        market_status = {}

        if pid is None:
            g_errors.append(f"UNMAPPED_LEAGUE:{lg}")
            game_reports.append({"id": gid, "status": "BLOCKED", "errors": g_errors, "markets": {}})
            errors.append(f"{gid}:UNMAPPED_LEAGUE")
            continue

        seen_pipelines.add(pid)
        tip_dt = parse_iso_aware(g.get("tipoff_iso"))
        cut_dt = parse_iso_aware(g.get("cutoff_iso"))

        if tip_dt is None or cut_dt is None:
            g_errors.append("MISSING_CUTOFF_TIMESTAMP")
        else:
            lead_min = (tip_dt - cut_dt).total_seconds() / 60.0
            req_lead = cfg.get("cutoff_lead_minutes", 15)
            if lead_min < req_lead:
                g_errors.append(f"CUTOFF_TOO_CLOSE_TO_TIPOFF({lead_min:.1f}m<{req_lead}m)")
            if snap_dt is not None and snap_dt >= cut_dt:
                g_errors.append("SNAPSHOT_AFTER_CUTOFF")

        obs = g.get("observed_history") or {}
        h_ft = obs.get("home_ft_games", 0)
        a_ft = obs.get("away_ft_games", 0)
        h_ht = obs.get("home_ht_games", 0)
        a_ht = obs.get("away_ht_games", 0)
        ht_verified = bool(obs.get("ht_observed_verified", False))

        ft_ready = (min(h_ft, a_ft) >= cfg.get("min_observed_ft_games", 5))
        ht_ready = (
            ht_verified
            and min(h_ht, a_ht) >= cfg.get("min_observed_ht_games", 5)
        )

        markets = g.get("markets") or {}
        for mk in ("ft_tx", "ft_hdc", "ht_tx", "ht_hdc"):
            m = markets.get(mk)
            is_ht = mk.startswith("ht_")
            if g_errors:
                market_status[mk] = {"status": "BLOCKED", "reason": g_errors[0]}
                continue
            if is_ht and not ht_ready:
                market_status[mk] = {"status": "NOT_READY", "reason": "UNOBSERVED_HT_HISTORY"}
                continue
            if (not is_ht) and not ft_ready:
                market_status[mk] = {"status": "NOT_READY", "reason": "INSUFFICIENT_FT_SAMPLE"}
                continue
            if not isinstance(m, dict) or not is_finite_num(m.get("lock_line")) or not is_finite_num(m.get("lock_odds")):
                market_status[mk] = {"status": "NOT_READY", "reason": "INCOMPLETE_MARKET_LINES"}
                continue
            if m["lock_odds"] <= 0:
                market_status[mk] = {"status": "BLOCKED", "reason": "INVALID_LOCK_ODDS"}
                continue
            obs_ts = parse_iso_aware(m.get("lock_observed_at"))
            if obs_ts is not None and cut_dt is not None and obs_ts >= cut_dt:
                market_status[mk] = {"status": "BLOCKED", "reason": "QUOTE_AT_OR_AFTER_CUTOFF"}
                continue
            market_status[mk] = {"status": "READY", "reason": "OK"}

        if g_errors:
            errors.extend([f"{gid}:{e}" for e in g_errors])

        game_reports.append({
            "id": gid,
            "league": lg,
            "pipeline": pid,
            "status": "BLOCKED" if g_errors else "VALIDATED",
            "errors": g_errors,
            "markets": market_status,
        })

    if len(seen_pipelines) > 1:
        errors.append(f"MIXED_PIPELINE_BATCH:{sorted(seen_pipelines)}")

    declared_pipeline = doc.get("pipeline")
    if declared_pipeline and len(seen_pipelines) == 1 and declared_pipeline not in seen_pipelines:
        warnings.append(f"DECLARED_PIPELINE_MISMATCH:{declared_pipeline}!={list(seen_pipelines)[0]}")

    return {
        "batch": batch_id,
        "ok": len(errors) == 0,
        "pipelines_detected": sorted(seen_pipelines),
        "errors": errors,
        "warnings": warnings,
        "games": game_reports,
    }


def summarize_clv(doc):
    rows = []
    for g in doc.get("games", []):
        gid = g.get("id", "UNKNOWN")
        for mk, m in (g.get("markets") or {}).items():
            if not isinstance(m, dict):
                continue
            res = compute_market_clv(mk, m)
            if res is not None:
                res["game_id"] = gid
                rows.append(res)
    n = len(rows)
    avg_clv = round(sum(r["clv_points"] for r in rows) / n, 3) if n else None
    beat_cnt = sum(1 for r in rows if r["beat_close"])
    beat_pct = round(beat_cnt / n * 100.0, 1) if n else None
    return {
        "batch": doc.get("batch", "UNKNOWN"),
        "markets_with_clv": n,
        "avg_clv_points": avg_clv,
        "beat_close_count": beat_cnt,
        "beat_close_pct": beat_pct,
        "details": rows,
    }


def run_self_test():
    pipelines = load_pipelines()

    # Test 1: Valid NBA game -> all 4 markets READY
    nba_batch = {
        "batch": "TEST-NBA",
        "date": "2027-01-02",
        "pipeline": "nba_primary",
        "snapshot_at_iso": "2027-01-02T00:00:00+07:00",
        "timezone": "Asia/Ho_Chi_Minh",
        "games": [{
            "id": "T-G01",
            "league": "NBA",
            "home": "CHA",
            "away": "SAS",
            "tipoff_iso": "2027-01-02T01:00:00+07:00",
            "cutoff_iso": "2027-01-02T00:45:00+07:00",
            "observed_history": {
                "home_ft_games": 10, "away_ft_games": 10,
                "home_ht_games": 10, "away_ht_games": 10,
                "ht_observed_verified": True
            },
            "markets": {
                "ft_tx": {"pick_side": "over", "lock_line": 206.5, "lock_odds": 0.95, "close_line": 208.5, "close_odds": 0.94, "lock_observed_at": "2027-01-02T00:00:00+07:00"},
                "ft_hdc": {"pick_side": "home", "lock_line": 9.0, "lock_odds": 0.96, "close_line": 7.5, "close_odds": 0.96, "lock_observed_at": "2027-01-02T00:00:00+07:00"},
                "ht_tx": {"pick_side": "under", "lock_line": 105.5, "lock_odds": 0.98, "close_line": 104.0, "close_odds": 0.96, "lock_observed_at": "2027-01-02T00:00:00+07:00"},
                "ht_hdc": {"pick_side": "away", "lock_line": -5.0, "lock_odds": 0.97, "close_line": -6.5, "close_odds": 0.95, "lock_observed_at": "2027-01-02T00:00:00+07:00"},
            }
        }]
    }
    r1 = validate_batch(nba_batch, pipelines)
    assert r1["ok"], f"Test 1 failed: {r1}"
    assert all(m["status"] == "READY" for m in r1["games"][0]["markets"].values()), f"Test 1 markets: {r1}"

    # Test 2: CBA game with unobserved HT -> FT READY, HT strictly NOT_READY
    cba_batch = {
        "batch": "TEST-CBA",
        "date": "2027-01-02",
        "pipeline": "intl_regional",
        "snapshot_at_iso": "2027-01-02T17:00:00+07:00",
        "timezone": "Asia/Ho_Chi_Minh",
        "games": [{
            "id": "T-G02",
            "league": "CBA",
            "home": "ZJ",
            "away": "FJ",
            "tipoff_iso": "2027-01-02T18:35:00+07:00",
            "cutoff_iso": "2027-01-02T18:15:00+07:00",
            "observed_history": {
                "home_ft_games": 8, "away_ft_games": 8,
                "home_ht_games": 0, "away_ht_games": 0,
                "ht_observed_verified": False
            },
            "markets": {
                "ft_tx": {"pick_side": "over", "lock_line": 170.0, "lock_odds": 0.97},
                "ft_hdc": {"pick_side": "away", "lock_line": 17.0, "lock_odds": 0.94},
                "ht_tx": {"pick_side": "over", "lock_line": 86.0, "lock_odds": 0.95},
                "ht_hdc": {"pick_side": "away", "lock_line": 9.5, "lock_odds": 0.91},
            }
        }]
    }
    r2 = validate_batch(cba_batch, pipelines)
    assert r2["ok"], f"Test 2 failed: {r2}"
    mkts2 = r2["games"][0]["markets"]
    assert mkts2["ft_tx"]["status"] == "READY" and mkts2["ft_hdc"]["status"] == "READY"
    assert mkts2["ht_tx"]["status"] == "NOT_READY" and mkts2["ht_tx"]["reason"] == "UNOBSERVED_HT_HISTORY"
    assert mkts2["ht_hdc"]["status"] == "NOT_READY" and mkts2["ht_hdc"]["reason"] == "UNOBSERVED_HT_HISTORY"

    # Test 3: Snapshot after cutoff -> hard BLOCKED
    late_batch = json.loads(json.dumps(nba_batch))
    late_batch["snapshot_at_iso"] = "2027-01-02T00:50:00+07:00"
    r3 = validate_batch(late_batch, pipelines)
    assert not r3["ok"] and any("SNAPSHOT_AFTER_CUTOFF" in e for e in r3["errors"]), f"Test 3 failed: {r3}"

    # Test 4: Mixed NBA + CBA in same batch -> hard BLOCKED
    mixed_batch = json.loads(json.dumps(nba_batch))
    mixed_batch["games"].append(cba_batch["games"][0])
    r4 = validate_batch(mixed_batch, pipelines)
    assert not r4["ok"] and any("MIXED_PIPELINE_BATCH" in e for e in r4["errors"]), f"Test 4 failed: {r4}"

    # Test 5: CLV math (Over +2.0, Underdog HDC +1.5, Under +1.5, Favorite HDC +1.5)
    clv = summarize_clv(nba_batch)
    assert clv["markets_with_clv"] == 4
    pts = {d["market"]: d["clv_points"] for d in clv["details"]}
    assert pts == {"ft_tx": 2.0, "ft_hdc": 1.5, "ht_tx": 1.5, "ht_hdc": 1.5}, f"Test 5 failed: {pts}"
    assert clv["beat_close_pct"] == 100.0

    print(json.dumps({
        "self_test": "PASSED",
        "tests_run": 5,
        "checks": [
            "nba_primary_ready",
            "intl_unobserved_ht_hard_not_ready",
            "snapshot_after_cutoff_blocked",
            "mixed_pipeline_batch_blocked",
            "clv_math_over_under_fav_dog"
        ]
    }))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--validate", help="Path to batch JSON to validate")
    parser.add_argument("--clv", help="Path to batch JSON to compute CLV summary")
    parser.add_argument("--self-test", action="store_true", help="Run built-in unit tests")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return

    if args.validate:
        with open(args.validate, "r", encoding="utf-8") as f:
            doc = json.load(f)
        res = validate_batch(doc)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        if not res["ok"]:
            sys.exit(1)
        return

    if args.clv:
        with open(args.clv, "r", encoding="utf-8") as f:
            doc = json.load(f)
        print(json.dumps(summarize_clv(doc), ensure_ascii=False, indent=2))
        return

    parser.print_help()
    sys.exit(2)


if __name__ == "__main__":
    main()
