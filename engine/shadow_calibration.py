"""Step 5: Market Probability Calibration, EV Gating & Shadow Mode Promotion Evaluator.

Converts point-model edge (pred - line) into calibrated win probability p_win = Phi(edge / sigma)
and Expected Value EV = p_win * net_odds - (1 - p_win), evaluates Brier/LogLoss/ECE,
and enforces the 5-gate prospective Shadow Mode promotion protocol (30-50 games).

Governance: Champion B1.4.4 remains frozen (weights_changed=false, grade=U) until all 5 gates pass
AND explicit user sign-off is recorded.
"""
import argparse
import glob
import json
import math
import os
import numpy as np


DEFAULT_PROTOCOL = {
    "schema_version": "shadow-calibration-v1",
    "champion_frozen": "B1.4.4",
    "challenger": "B1.5-dev",
    "grade": "U",
    "weights_changed": False,
    "calibrated_sigma": {
        "nba_primary": {
            "ft_tx": 17.18,
            "ft_hdc": 14.48,
            "ht_tx": 10.94,
            "ht_hdc": 10.97,
            "source": "Step 4 out-of-sample RMSE on 194 NBA walk-forward games (B1.5-dev)"
        },
        "intl_regional": {
            "ft_tx": 15.50,
            "ft_hdc": 13.50,
            "ht_tx": 9.80,
            "ht_hdc": 9.50,
            "source": "Empirical baseline from B022-B024 intl residuals (to be refined in Shadow Mode)"
        }
    },
    "ev_gate": {
        "min_ev": 0.020,
        "min_p_win": 0.535,
        "require_step3_guardrails": True
    },
    "promotion_gates": {
        "min_prospective_games": 30,
        "target_prospective_games": 50,
        "min_distinct_game_days": 10,
        "min_bootstrap_prob_better": 0.80,
        "max_ece": 0.050,
        "min_mean_clv_points": 0.0,
        "require_zero_unobserved_ht_leaks": True,
        "require_human_approval": True
    }
}


def norm_cdf(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def calibrated_win_prob(abs_diff, sigma):
    if sigma <= 0:
        raise ValueError("sigma must be positive")
    return norm_cdf(abs(abs_diff) / sigma)


def compute_ev(p_win, net_odds):
    """Expected net return per 1u stake for Asian/Hong Kong net odds (e.g. 0.95)."""
    return p_win * float(net_odds) - (1.0 - p_win) * 1.0


def brier_score(probs, outcomes):
    p = np.array(probs, dtype=float)
    y = np.array(outcomes, dtype=float)
    return float(np.mean((p - y) ** 2))


def log_loss(probs, outcomes, eps=1e-6):
    p = np.clip(np.array(probs, dtype=float), eps, 1.0 - eps)
    y = np.array(outcomes, dtype=float)
    return float(-np.mean(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))


def expected_calibration_error(probs, outcomes, n_bins=5):
    p = np.array(probs, dtype=float)
    y = np.array(outcomes, dtype=float)
    if len(p) == 0:
        return 0.0
    bins = np.linspace(0.5, 1.0, n_bins + 1)
    ece = 0.0
    n = len(p)
    for i in range(n_bins):
        lo, hi = bins[i], bins[i + 1]
        mask = (p >= lo) & (p <= hi if i == n_bins - 1 else p < hi)
        if np.any(mask):
            ece += (np.sum(mask) / n) * abs(float(np.mean(p[mask])) - float(np.mean(y[mask])))
    return float(ece)


def load_settled_markets_from_repo(repo_root, protocol=None):
    protocol = protocol or DEFAULT_PROTOCOL
    scale_map = {"ft_tx": 18.0, "ft_hdc": 14.0, "ht_tx": 12.0, "ht_hdc": 9.5}
    rows = []

    def add_row(batch, league, mkt, di, diff, odds, res, pnl, is_marker):
        res_u = (res or "").upper()
        if res_u in ("WIN", "W"):
            y = 1.0
        elif res_u in ("LOSS", "L"):
            y = 0.0
        else:
            return
        mkt_l = mkt.lower()
        if mkt_l not in scale_map:
            return
        pipeline = "nba_primary" if (league or "").upper() == "NBA" else "intl_regional"
        sigma = protocol["calibrated_sigma"][pipeline][mkt_l]
        if diff is not None:
            abs_diff = abs(float(diff))
        elif di is not None:
            abs_diff = abs(float(di)) * scale_map[mkt_l]
        else:
            abs_diff = 0.0
        p_win = calibrated_win_prob(abs_diff, sigma)
        od = float(odds) if odds is not None else 0.95
        ev = compute_ev(p_win, od)
        rows.append({
            "batch": batch,
            "pipeline": pipeline,
            "market": mkt_l,
            "di": round(float(di or (abs_diff / scale_map[mkt_l])), 4),
            "abs_diff": round(abs_diff, 3),
            "p_win": round(p_win, 4),
            "odds": od,
            "ev": round(ev, 4),
            "y": y,
            "pnl": float(pnl),
            "is_marker": bool(is_marker),
        })

    # P22 (flat markets list)
    p22_path = os.path.join(repo_root, "archive/research/B022/P22-final-paper-scoring.json")
    if os.path.exists(p22_path):
        with open(p22_path, "r", encoding="utf-8") as f:
            d = json.load(f)
        marker_codes = {m.get("code") for m in d.get("markers", []) if isinstance(m, dict) and m.get("code")}
        for m in d.get("markets", []):
            mkt = f"{m.get('period','')}_{m.get('kind','')}".lower()
            is_mk = (m.get("code") in marker_codes) or bool(m.get("is_marker", False))
            add_row("B022", m.get("league"), mkt, m.get("DI"), None, m.get("hk"), m.get("result"), m.get("pnl_1u", 0.0), is_mk)

    # P23 & P24 (games -> markets dict; enrich with R1 diff/di if present)
    for rel, r1_rel, batch in [
        ("archive/research/B023/P23-paper-scoring-1.json", "archive/research/B023/R1-paper-engine-analysis.json", "B023"),
        ("archive/research/B024/P24-paper-scoring-1.json", "archive/research/B024/R1-paper-engine-analysis.json", "B024"),
    ]:
        p = os.path.join(repo_root, rel)
        if not os.path.exists(p):
            continue
        with open(p, "r", encoding="utf-8") as f:
            d = json.load(f)
        r1_map = {}
        r1p = os.path.join(repo_root, r1_rel)
        if os.path.exists(r1p):
            with open(r1p, "r", encoding="utf-8") as f:
                r1d = json.load(f)
            for rg in r1d.get("games", []):
                r1_map[rg.get("id")] = rg.get("markets", {})
        for g in d.get("games", []):
            lg = g.get("league") or d.get("league")
            mk_info = g.get("marker") or {}
            mk_mkt = (mk_info.get("market") or "").lower() if isinstance(mk_info, dict) else ""
            r1_mkts = r1_map.get(g.get("id"), {})
            for mk_name, mv in g.get("markets", {}).items():
                r1m = r1_mkts.get(mk_name, {})
                di = mv.get("di") if mv.get("di") is not None else r1m.get("di")
                diff = mv.get("diff") if mv.get("diff") is not None else r1m.get("diff")
                odds = mv.get("odds") or r1m.get("odds") or (mv.get("pnl") if mv.get("res") == "W" and mv.get("pnl", 0) > 0 else 0.95)
                add_row(batch, lg, mk_name, di, diff, odds, mv.get("res"), mv.get("pnl", 0.0), mk_name.lower() == mk_mkt)
    return rows


def audit_historical_calibration(repo_root, protocol=None):
    protocol = protocol or DEFAULT_PROTOCOL
    rows = load_settled_markets_from_repo(repo_root, protocol)

    def summarize(sub):
        if not sub:
            return {"n": 0}
        probs = [x["p_win"] for x in sub]
        ys = [x["y"] for x in sub]
        wins = int(sum(ys))
        losses = len(ys) - wins
        return {
            "n": len(sub),
            "W": wins,
            "L": losses,
            "win_rate": round(wins / len(sub), 4),
            "pnl_1u": round(sum(x["pnl"] for x in sub), 2),
            "mean_pred_prob": round(float(np.mean(probs)), 4),
            "brier": round(brier_score(probs, ys), 4),
            "log_loss": round(log_loss(probs, ys), 4),
            "ece": round(expected_calibration_error(probs, ys), 4),
        }

    ev_min = protocol["ev_gate"]["min_ev"]
    p_min = protocol["ev_gate"]["min_p_win"]
    ev_qualified = [x for x in rows if x["ev"] >= ev_min and x["p_win"] >= p_min]
    markers = [x for x in rows if x["is_marker"]]
    markers_ev = [x for x in markers if x["ev"] >= ev_min and x["p_win"] >= p_min]

    return {
        "total_settled_non_push": len(rows),
        "all_markets": summarize(rows),
        "all_markers": summarize(markers),
        "ev_gate_all_markets": summarize(ev_qualified),
        "ev_gate_markers": summarize(markers_ev),
        "by_pipeline": {
            "nba_primary": summarize([x for x in rows if x["pipeline"] == "nba_primary"]),
            "intl_regional": summarize([x for x in rows if x["pipeline"] == "intl_regional"]),
        },
    }


def evaluate_promotion_gate(shadow_summary, protocol=None):
    """Evaluate the 5 mandatory Shadow Mode promotion gates."""
    gates_cfg = (protocol or DEFAULT_PROTOCOL)["promotion_gates"]
    checks = {
        "gate_1_sample_size": (
            shadow_summary.get("prospective_games", 0) >= gates_cfg["min_prospective_games"]
            and shadow_summary.get("distinct_game_days", 0) >= gates_cfg["min_distinct_game_days"]
        ),
        "gate_2_point_accuracy": (
            shadow_summary.get("challenger_mae", 999.0) < shadow_summary.get("champion_mae", 0.0)
            and shadow_summary.get("bootstrap_prob_better", 0.0) >= gates_cfg["min_bootstrap_prob_better"]
        ),
        "gate_3_probability_calibration": (
            shadow_summary.get("challenger_brier", 1.0) <= shadow_summary.get("champion_brier", 0.0)
            and shadow_summary.get("challenger_ece", 1.0) <= gates_cfg["max_ece"]
        ),
        "gate_4_market_value": (
            shadow_summary.get("mean_clv_points", -1.0) >= gates_cfg["min_mean_clv_points"]
            and shadow_summary.get("challenger_marker_pnl", -999.0) >= shadow_summary.get("champion_marker_pnl", 0.0)
        ),
        "gate_5_safety_and_governance": (
            shadow_summary.get("unobserved_ht_leaks", 1) == 0
            and shadow_summary.get("unflagged_underdog_traps", 1) == 0
            and shadow_summary.get("human_approval", False) is True
        ),
    }
    all_passed = all(checks.values())
    return {
        "decision": "ELIGIBLE_FOR_PROMOTION" if all_passed else "HOLD_CHAMPION_B1.4.4",
        "passed_count": sum(checks.values()),
        "total_gates": len(checks),
        "gates": checks,
    }


def run_tests(repo_root):
    assert abs(calibrated_win_prob(0.0, 15.0) - 0.5) < 1e-9
    assert calibrated_win_prob(15.0, 15.0) > 0.84
    assert abs(compute_ev(0.5, 0.95) - (-0.025)) < 1e-9
    assert abs(brier_score([0.5, 0.5], [1.0, 0.0]) - 0.25) < 1e-9
    assert expected_calibration_error([0.6, 0.6, 0.6, 0.6, 0.6], [1, 1, 1, 0, 0]) < 1e-9

    g_small = evaluate_promotion_gate({
        "prospective_games": 15, "distinct_game_days": 5,
        "challenger_mae": 13.0, "champion_mae": 13.5, "bootstrap_prob_better": 0.95,
        "challenger_brier": 0.22, "champion_brier": 0.24, "challenger_ece": 0.02,
        "mean_clv_points": 0.4, "challenger_marker_pnl": 3.0, "champion_marker_pnl": 1.0,
        "unobserved_ht_leaks": 0, "unflagged_underdog_traps": 0, "human_approval": True,
    })
    assert g_small["decision"] == "HOLD_CHAMPION_B1.4.4" and not g_small["gates"]["gate_1_sample_size"]

    g_bad = evaluate_promotion_gate({
        "prospective_games": 40, "distinct_game_days": 14,
        "challenger_mae": 13.0, "champion_mae": 13.5, "bootstrap_prob_better": 0.92,
        "challenger_brier": 0.22, "champion_brier": 0.24, "challenger_ece": 0.08,
        "mean_clv_points": -0.3, "challenger_marker_pnl": 3.0, "champion_marker_pnl": 1.0,
        "unobserved_ht_leaks": 0, "unflagged_underdog_traps": 0, "human_approval": True,
    })
    assert g_bad["decision"] == "HOLD_CHAMPION_B1.4.4"
    assert not g_bad["gates"]["gate_3_probability_calibration"]
    assert not g_bad["gates"]["gate_4_market_value"]

    g_ok = evaluate_promotion_gate({
        "prospective_games": 42, "distinct_game_days": 15,
        "challenger_mae": 13.1, "champion_mae": 13.5, "bootstrap_prob_better": 0.91,
        "challenger_brier": 0.225, "champion_brier": 0.242, "challenger_ece": 0.031,
        "mean_clv_points": 0.35, "challenger_marker_pnl": 4.2, "champion_marker_pnl": 1.5,
        "unobserved_ht_leaks": 0, "unflagged_underdog_traps": 0, "human_approval": True,
    })
    assert g_ok["decision"] == "ELIGIBLE_FOR_PROMOTION" and g_ok["passed_count"] == 5

    audit = audit_historical_calibration(repo_root)
    print("ALL 6 STEP-5 CALIBRATION & PROMOTION-GATE TESTS PASSED")
    print(json.dumps(audit, ensure_ascii=False, indent=2))
    return audit


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--out-json", default=None)
    args = ap.parse_args()
    audit = run_tests(args.repo) if args.test else audit_historical_calibration(args.repo)
    report = {
        "protocol": DEFAULT_PROTOCOL,
        "historical_calibration_audit_B022_B024": audit,
        "prospective_shadow_tracker": {
            "status": "INITIALIZED_ACTIVE",
            "starting_from_batch": "B027",
            "prospective_games": 0,
            "target_range": "30-50",
            "current_gate_decision": evaluate_promotion_gate({"prospective_games": 0})["decision"],
        },
    }
    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
