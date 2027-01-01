#!/usr/bin/env python3
"""
Step 3 Marker Selection Gate (No-Bet / Pass Zone, Underdog HDC Cap, Hard Injury Gate)
for B1.4.4 Basketball Engine (zero external dependencies).

Runs in Shadow Mode alongside frozen Champion B1.4.4 without altering model weights.

Usage:
  python3 engine/marker-selector.py --select <batch_r1.json>
  python3 engine/marker-selector.py --replay-csv <ledger/summary/postmortem-ledger.csv>
  python3 engine/marker-selector.py --self-test
"""

import argparse
import csv
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POLICY_PATH = os.path.join(ROOT, "protocol", "marker-selection-v2.json")

DEFAULT_POLICY = {
    "no_bet_pass_zone": {
        "allow_zero_markers_per_game": True,
        "require_two_window_agreement": True,
        "min_di_by_pipeline": {"nba_primary": 0.35, "intl_regional": 0.30},
        "min_abs_edge_points": {"ft_tx": 4.5, "ft_hdc": 3.5, "ht_tx": 3.0, "ht_hdc": 2.5},
    },
    "underdog_hdc_cap": {
        "enabled": True,
        "max_underdog_line_by_pipeline": {
            "nba_primary": {"ft_hdc": 7.5, "ht_hdc": 4.5},
            "intl_regional": {"ft_hdc": 11.5, "ht_hdc": 6.5},
        },
        "max_underdog_hdc_share_per_batch": 0.60,
        "emit_concentration_warning": True,
    },
    "injury_gate": {
        "enabled": True,
        "nba_primary": {
            "require_injury_report_checked": True,
            "block_on_new_star_out": True,
            "max_uncertain_starters_allowed": 1,
        },
        "intl_regional": {
            "require_injury_report_checked": False,
            "block_on_confirmed_import_out": True,
            "max_uncertain_starters_allowed": 1,
        },
    },
    "ranking_rules": {
        "primary_sort": "di_desc",
        "prefer_ft_over_ht_within_di_delta": 0.05,
    },
}


def load_policy():
    if os.path.exists(POLICY_PATH):
        with open(POLICY_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return DEFAULT_POLICY


def resolve_pipeline(league):
    lg = (league or "").strip().upper()
    return "nba_primary" if lg == "NBA" else "intl_regional"


def check_injury_gate(game, pipeline, policy):
    ig = policy.get("injury_gate", {})
    if not ig.get("enabled", True):
        return True, "OK"
    cfg = ig.get(pipeline, {})
    inj = game.get("injury_status") or {}

    if cfg.get("require_injury_report_checked", False) and not inj.get("report_checked", False):
        return False, "UNCHECKED_INJURY_REPORT"
    if cfg.get("block_on_new_star_out", False) and inj.get("new_star_out", False):
        return False, "INJURY_GATE_BLOCKED"
    if cfg.get("block_on_confirmed_import_out", False) and inj.get("confirmed_import_out", False):
        return False, "INJURY_GATE_BLOCKED"
    max_unc = cfg.get("max_uncertain_starters_allowed", 1)
    if int(inj.get("uncertain_starters_count", 0)) > max_unc:
        return False, "INJURY_GATE_BLOCKED"
    return True, "OK"


def evaluate_market(mk, m, pipeline, policy):
    if not isinstance(m, dict):
        return False, "MARKET_NOT_READY"
    if m.get("status") in ("NOT_READY", "BLOCKED"):
        return False, "MARKET_NOT_READY"

    pz = policy["no_bet_pass_zone"]
    if pz.get("require_two_window_agreement", True) and not bool(m.get("agree", False)):
        return False, "NO_TWO_WINDOW_AGREEMENT"

    di = float(m.get("di", 0.0))
    min_di = float(pz["min_di_by_pipeline"].get(pipeline, 0.35))
    if di < min_di:
        return False, f"BELOW_MIN_DI({di:.3f}<{min_di:.2f})"

    edge = abs(float(m.get("diff", m.get("edge_points", 0.0))))
    min_edge = float(pz["min_abs_edge_points"].get(mk, 3.5))
    if edge < min_edge:
        return False, f"BELOW_MIN_EDGE({edge:.2f}<{min_edge:.1f})"

    cap_cfg = policy["underdog_hdc_cap"]
    if cap_cfg.get("enabled", True) and mk in ("ft_hdc", "ht_hdc"):
        # Positive picked-side line means underdog getting points (e.g., +9.5)
        picked_line = m.get("picked_side_line", m.get("lock_line", m.get("line")))
        if picked_line is not None and float(picked_line) > 0:
            max_dog = float(cap_cfg["max_underdog_line_by_pipeline"][pipeline][mk])
            if float(picked_line) > max_dog:
                return False, f"UNDERDOG_HDC_CAP_EXCEEDED(+{float(picked_line):g}>+{max_dog:g})"

    return True, "QUALIFIED"


def select_markers_for_batch(doc, policy=None):
    if policy is None:
        policy = load_policy()

    delta_ft = float(policy.get("ranking_rules", {}).get("prefer_ft_over_ht_within_di_delta", 0.05))
    game_decisions = []
    selected_count = 0
    pass_count = 0
    underdog_hdc_selected = 0

    for g in doc.get("games", []):
        gid = g.get("id", "UNKNOWN")
        lg = g.get("league", "NBA")
        pipeline = resolve_pipeline(lg)

        inj_ok, inj_reason = check_injury_gate(g, pipeline, policy)
        if not inj_ok:
            pass_count += 1
            game_decisions.append({
                "game_id": gid,
                "league": lg,
                "pipeline": pipeline,
                "decision": "PASS",
                "reason": inj_reason,
                "selected_market": None,
                "rejected_markets": {},
            })
            continue

        qualified = []
        rejected = {}
        for mk in ("ft_tx", "ft_hdc", "ht_tx", "ht_hdc"):
            m = (g.get("markets") or {}).get(mk)
            if m is None:
                continue
            ok, reason = evaluate_market(mk, m, pipeline, policy)
            if ok:
                qualified.append((mk, m, float(m.get("di", 0.0))))
            else:
                rejected[mk] = reason

        if not qualified:
            pass_count += 1
            game_decisions.append({
                "game_id": gid,
                "league": lg,
                "pipeline": pipeline,
                "decision": "PASS",
                "reason": "PASS_NO_QUALIFYING_MARKET",
                "selected_market": None,
                "rejected_markets": rejected,
            })
            continue

        # Sort by DI desc; prefer FT over HT if within delta_ft
        qualified.sort(key=lambda x: x[2], reverse=True)
        best_mk, best_m, best_di = qualified[0]
        if best_mk.startswith("ht_"):
            for mk, m, di in qualified[1:]:
                if mk.startswith("ft_") and (best_di - di) <= delta_ft:
                    best_mk, best_m, best_di = mk, m, di
                    break

        selected_count += 1
        picked_line = best_m.get("picked_side_line", best_m.get("lock_line", best_m.get("line")))
        is_dog_hdc = best_mk in ("ft_hdc", "ht_hdc") and picked_line is not None and float(picked_line) > 0
        if is_dog_hdc:
            underdog_hdc_selected += 1

        game_decisions.append({
            "game_id": gid,
            "league": lg,
            "pipeline": pipeline,
            "decision": "SELECTED",
            "reason": "SELECTED",
            "selected_market": {
                "market": best_mk,
                "label": best_m.get("label", ""),
                "di": round(best_di, 3),
                "edge_points": round(abs(float(best_m.get("diff", best_m.get("edge_points", 0.0)))), 2),
                "is_underdog_hdc": is_dog_hdc,
            },
            "rejected_markets": rejected,
        })

    warnings = []
    max_share = float(policy["underdog_hdc_cap"].get("max_underdog_hdc_share_per_batch", 0.60))
    dog_share = round(underdog_hdc_selected / selected_count, 3) if selected_count else 0.0
    if selected_count >= 3 and dog_share > max_share:
        warnings.append(f"CONCENTRATION_WARNING_UNDERDOG_HDC({underdog_hdc_selected}/{selected_count}={dog_share:.1%}>{max_share:.0%})")

    return {
        "batch": doc.get("batch", "UNKNOWN"),
        "policy": policy.get("schema", "b1.4.4-marker-selection-v2"),
        "games_total": len(game_decisions),
        "markers_selected": selected_count,
        "games_passed": pass_count,
        "underdog_hdc_selected": underdog_hdc_selected,
        "underdog_hdc_share": dog_share,
        "warnings": warnings,
        "decisions": game_decisions,
    }


def parse_underdog_line_from_pick(pick_str):
    if not pick_str:
        return None
    m = re.search(r"\+(\d+(?:[.,]\d+)?)", pick_str)
    if not m:
        return None
    return float(m.group(1).replace(",", "."))


def replay_underdog_cap_csv(csv_path, policy=None):
    if policy is None:
        policy = load_policy()
    caps = policy["underdog_hdc_cap"]["max_underdog_line_by_pipeline"]

    raw_w = raw_l = keep_w = keep_l = blk_w = blk_l = 0
    raw_pnl = keep_pnl = blk_pnl = 0.0
    blocked_list = []

    with open(csv_path, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("is_marker") != "YES":
                continue
            res = row.get("result", "")
            if res not in ("W", "L"):
                continue
            pnl = float(row.get("pnl_u", 0.0))
            if res == "W":
                raw_w += 1
            else:
                raw_l += 1
            raw_pnl += pnl

            pipe = row.get("pipeline") or resolve_pipeline(row.get("league", ""))
            mk = row.get("market", "").lower()
            dog_line = parse_underdog_line_from_pick(row.get("pick", ""))
            is_blocked = False
            if mk in ("ft_hdc", "ht_hdc") and dog_line is not None:
                max_dog = float(caps[pipe][mk])
                if dog_line > max_dog:
                    is_blocked = True

            if is_blocked:
                if res == "W":
                    blk_w += 1
                else:
                    blk_l += 1
                blk_pnl += pnl
                blocked_list.append({
                    "batch": row["batch"],
                    "league": row["league"],
                    "market": row["market"],
                    "pick": row["pick"],
                    "result": res,
                    "pnl_u": pnl,
                })
            else:
                if res == "W":
                    keep_w += 1
                else:
                    keep_l += 1
                keep_pnl += pnl

    return {
        "note": "RETROSPECTIVE_DIAGNOSTIC_ONLY_NOT_FUTURE_GUARANTEE",
        "raw_markers": {"W": raw_w, "L": raw_l, "win_rate_pct": round(raw_w / (raw_w + raw_l) * 100, 1) if (raw_w + raw_l) else 0.0, "pnl_u": round(raw_pnl, 2)},
        "blocked_by_underdog_cap": {"W": blk_w, "L": blk_l, "win_rate_pct": round(blk_w / (blk_w + blk_l) * 100, 1) if (blk_w + blk_l) else 0.0, "pnl_u": round(blk_pnl, 2), "picks": blocked_list},
        "retained_markers": {"W": keep_w, "L": keep_l, "win_rate_pct": round(keep_w / (keep_w + keep_l) * 100, 1) if (keep_w + keep_l) else 0.0, "pnl_u": round(keep_pnl, 2)},
    }


def run_self_test():
    policy = load_policy()

    batch = {
        "batch": "TEST-STEP3",
        "games": [
            # G1: Clean NBA FT_TX qualifies
            {
                "id": "G1", "league": "NBA",
                "injury_status": {"report_checked": True, "new_star_out": False, "uncertain_starters_count": 0},
                "markets": {
                    "ft_tx": {"label": "Tài 215,5", "agree": True, "di": 0.48, "diff": 6.2, "line": 215.5},
                    "ft_hdc": {"label": "CHA +9,5", "agree": True, "di": 0.65, "diff": 9.1, "picked_side_line": 9.5},
                }
            },
            # G2: Weak edge & disagreement -> PASS
            {
                "id": "G2", "league": "NBA",
                "injury_status": {"report_checked": True, "new_star_out": False, "uncertain_starters_count": 0},
                "markets": {
                    "ft_tx": {"label": "Xỉu 224", "agree": False, "di": 0.45, "diff": 5.5, "line": 224.0},
                    "ft_hdc": {"label": "BOS -4", "agree": True, "di": 0.22, "diff": 2.1, "picked_side_line": -4.0},
                }
            },
            # G3: NBA star OUT -> Injury Gate PASS
            {
                "id": "G3", "league": "NBA",
                "injury_status": {"report_checked": True, "new_star_out": True, "uncertain_starters_count": 1},
                "markets": {
                    "ft_tx": {"label": "Tài 220", "agree": True, "di": 0.60, "diff": 8.0, "line": 220.0},
                }
            },
            # G4: NBA unchecked injury report -> BLOCKED PASS
            {
                "id": "G4", "league": "NBA",
                "injury_status": {"report_checked": False},
                "markets": {
                    "ft_tx": {"label": "Tài 220", "agree": True, "di": 0.60, "diff": 8.0, "line": 220.0},
                }
            },
            # G5: CBA deep underdog +17 blocked, falls back to PASS
            {
                "id": "G5", "league": "CBA",
                "injury_status": {"confirmed_import_out": False},
                "markets": {
                    "ft_hdc": {"label": "FJ +17", "agree": True, "di": 0.72, "diff": 11.0, "picked_side_line": 17.0},
                    "ht_hdc": {"label": "FJ +9,5", "agree": True, "di": 0.55, "diff": 5.0, "picked_side_line": 9.5},
                }
            },
            # G6: CBA moderate underdog +6 qualifies
            {
                "id": "G6", "league": "CBA",
                "injury_status": {"confirmed_import_out": False},
                "markets": {
                    "ft_hdc": {"label": "LN +6", "agree": True, "di": 0.44, "diff": 5.2, "picked_side_line": 6.0},
                }
            },
        ]
    }

    res = select_markers_for_batch(batch, policy)
    decs = {d["game_id"]: d for d in res["decisions"]}
    assert decs["G1"]["decision"] == "SELECTED" and decs["G1"]["selected_market"]["market"] == "ft_tx"
    assert "UNDERDOG_HDC_CAP_EXCEEDED" in decs["G1"]["rejected_markets"]["ft_hdc"]
    assert decs["G2"]["decision"] == "PASS" and decs["G2"]["reason"] == "PASS_NO_QUALIFYING_MARKET"
    assert decs["G3"]["decision"] == "PASS" and decs["G3"]["reason"] == "INJURY_GATE_BLOCKED"
    assert decs["G4"]["decision"] == "PASS" and decs["G4"]["reason"] == "UNCHECKED_INJURY_REPORT"
    assert decs["G5"]["decision"] == "PASS"
    assert "UNDERDOG_HDC_CAP_EXCEEDED" in decs["G5"]["rejected_markets"]["ft_hdc"]
    assert "UNDERDOG_HDC_CAP_EXCEEDED" in decs["G5"]["rejected_markets"]["ht_hdc"]
    assert decs["G6"]["decision"] == "SELECTED" and decs["G6"]["selected_market"]["market"] == "ft_hdc"

    # Test 6: Concentration warning when 3/3 selected are underdog HDC
    conc_batch = {
        "batch": "TEST-CONC",
        "games": [
            {"id": f"C{i}", "league": "NBA", "injury_status": {"report_checked": True},
             "markets": {"ft_hdc": {"label": f"DOG +{i+3}", "agree": True, "di": 0.45, "diff": 5.0, "picked_side_line": float(i+3)}}}
            for i in range(3)
        ]
    }
    res_c = select_markers_for_batch(conc_batch, policy)
    assert any("CONCENTRATION_WARNING_UNDERDOG_HDC" in w for w in res_c["warnings"]), f"Concentration test failed: {res_c}"

    print(json.dumps({
        "self_test": "PASSED",
        "tests_run": 6,
        "checks": [
            "nba_underdog_cap_fallback_to_ft_tx",
            "pass_zone_weak_edge_and_disagreement",
            "nba_new_star_out_injury_gate",
            "nba_unchecked_injury_report_blocked",
            "intl_deep_underdog_ft_and_ht_blocked",
            "batch_underdog_concentration_warning"
        ]
    }))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--select", help="Path to batch R1 JSON to evaluate Marker selection v2")
    parser.add_argument("--replay-csv", help="Path to postmortem-ledger.csv for retrospective underdog-cap diagnostic")
    parser.add_argument("--self-test", action="store_true", help="Run built-in unit tests")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return

    if args.select:
        with open(args.select, "r", encoding="utf-8") as f:
            doc = json.load(f)
        print(json.dumps(select_markers_for_batch(doc), ensure_ascii=False, indent=2))
        return

    if args.replay_csv:
        print(json.dumps(replay_underdog_cap_csv(args.replay_csv), ensure_ascii=False, indent=2))
        return

    parser.print_help()
    sys.exit(2)


if __name__ == "__main__":
    main()
