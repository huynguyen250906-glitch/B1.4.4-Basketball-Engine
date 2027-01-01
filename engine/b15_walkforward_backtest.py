"""Walk-Forward Backtest Harness for Challenger B1.5-dev vs Frozen Champion B1.4.4.

Strictly zero-leakage: for each game date D, models fit ONLY on games with date < D.
Produces paired MAE/RMSE/Bias, day-cluster bootstrap 95% CIs, win-direction accuracy,
and sub-period stability diagnostics across both FT and observed HT.
"""
import argparse
from collections import defaultdict
from datetime import date
import json
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b15_point_model import (
    DEFAULT_SPEC,
    fit_weighted_opponent_ridge,
    predict_b15_period,
    predict_champion_b144,
)

TEAM_MAP = {
    "WSH": "WAS", "BRK": "BKN", "PHO": "PHX", "CHO": "CHA",
    "NO": "NOP", "GS": "GSW", "SA": "SAS", "NY": "NYK", "UTAH": "UTA",
    "Atlanta Hawks": "ATL", "Boston Celtics": "BOS", "Brooklyn Nets": "BKN",
    "Charlotte Hornets": "CHA", "Chicago Bulls": "CHI", "Cleveland Cavaliers": "CLE",
    "Dallas Mavericks": "DAL", "Denver Nuggets": "DEN", "Detroit Pistons": "DET",
    "Golden State Warriors": "GSW", "Houston Rockets": "HOU", "Indiana Pacers": "IND",
    "LA Clippers": "LAC", "Los Angeles Clippers": "LAC", "Los Angeles Lakers": "LAL",
    "Memphis Grizzlies": "MEM", "Miami Heat": "MIA", "Milwaukee Bucks": "MIL",
    "Minnesota Timberwolves": "MIN", "New Orleans Pelicans": "NOP",
    "New York Knicks": "NYK", "Oklahoma City Thunder": "OKC", "Orlando Magic": "ORL",
    "Philadelphia 76ers": "PHI", "Phoenix Suns": "PHX", "Portland Trail Blazers": "POR",
    "Sacramento Kings": "SAC", "San Antonio Spurs": "SAS", "Toronto Raptors": "TOR",
    "Utah Jazz": "UTA", "Washington Wizards": "WAS",
}


def norm_team(t):
    return TEAM_MAP.get(t, t)


def load_nba_dataset(repo_root):
    games = {}

    def add_game(dt, home, away, ft, ht=None):
        if not dt or not home or not away or not ft or len(ft) != 2:
            return
        h, a = norm_team(home), norm_team(away)
        if len(h) != 3 or len(a) != 3:
            return
        key = f"{dt}|{h}|{a}"
        if key not in games:
            games[key] = {
                "game_key": key,
                "date": dt,
                "league": "NBA",
                "home": h,
                "away": a,
                "FT": [int(ft[0]), int(ft[1])],
                "HT": [int(ht[0]), int(ht[1])] if ht and len(ht) == 2 else None,
            }
        elif games[key]["HT"] is None and ht and len(ht) == 2:
            games[key]["HT"] = [int(ht[0]), int(ht[1])]

    for rel in [
        "archive/research/B016/R1-history-assembly.json",
        "archive/research/B018/R1-history.json",
        "archive/research/B020/R1-history.json",
    ]:
        p = os.path.join(repo_root, rel)
        if not os.path.exists(p):
            continue
        with open(p, "r", encoding="utf-8") as f:
            d = json.load(f)
        for t, rows in d.get("teams", {}).items():
            for r in rows:
                dt, v, opp, ft, ht = r.get("date"), r.get("venue"), r.get("opp"), r.get("FT"), r.get("HT")
                if not (dt and opp and ft):
                    continue
                if v == "H":
                    add_game(dt, t, opp, ft, ht)
                elif v == "A":
                    add_game(dt, opp, t, [ft[1], ft[0]], [ht[1], ht[0]] if ht else None)

    p23_path = os.path.join(repo_root, "archive/research/B023/P23-paper-scoring-1.json")
    if os.path.exists(p23_path):
        with open(p23_path, "r", encoding="utf-8") as f:
            p23 = json.load(f)
        for g in p23.get("games", []):
            parts = g.get("match", "").split(" – ")
            if len(parts) == 2 and g.get("act_ft"):
                add_game(p23["date"], parts[0], parts[1], g["act_ft"], g.get("act_ht"))

    ordered = sorted(games.values(), key=lambda x: (x["date"], x["game_key"]))
    return ordered


def calc_metrics(actuals, preds):
    a = np.array(actuals, dtype=float)
    p = np.array(preds, dtype=float)
    err = a - p
    return {
        "n": int(len(a)),
        "mae": round(float(np.mean(np.abs(err))), 4),
        "rmse": round(float(np.sqrt(np.mean(err ** 2))), 4),
        "bias": round(float(np.mean(err)), 4),
    }


def day_cluster_bootstrap(records, actual_key, champ_key, chall_key, n_boot=2000, seed=20270101):
    grouped = defaultdict(list)
    for r in records:
        d = abs(r[actual_key] - r[chall_key]) - abs(r[actual_key] - r[champ_key])
        grouped[r["date"]].append(d)
    days = sorted(grouped.keys())
    sums = np.array([sum(grouped[d]) for d in days], dtype=float)
    sizes = np.array([len(grouped[d]) for d in days], dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(days), size=(n_boot, len(days)))
    diffs = sums[idx].sum(axis=1) / sizes[idx].sum(axis=1)
    point_est = float(sums.sum() / sizes.sum())
    ci_lo, ci_hi = [float(x) for x in np.quantile(diffs, [0.025, 0.975])]
    prob_better = float(np.mean(diffs < 0.0))
    return {
        "paired_mae_diff_challenger_minus_champion": round(point_est, 4),
        "ci_95": [round(ci_lo, 4), round(ci_hi, 4)],
        "prob_challenger_better": round(prob_better, 4),
        "date_clusters": len(days),
        "repetitions": n_boot,
    }


def run_walkforward(games, spec=None):
    spec = spec or DEFAULT_SPEC
    by_date = defaultdict(list)
    for g in games:
        by_date[g["date"]].append(g)

    prior_games = []
    team_history = defaultdict(list)
    ft_records = []
    ht_records = []

    for ds in sorted(by_date.keys()):
        day_games = by_date[ds]
        d_cur = date.fromisoformat(ds)

        if len(prior_games) >= spec["min_league_games"]:
            fit_ft = fit_weighted_opponent_ridge(
                prior_games, ds, "FT", spec["half_life_days"], spec["ridge_alpha_ft"]
            )
            fit_ht = fit_weighted_opponent_ridge(
                prior_games, ds, "HT", spec["half_life_days"], spec["ridge_alpha_ht"]
            )
            if fit_ft is not None:
                assert fit_ft["max_train_date"] < ds, "Zero-leakage violated on FT"
            if fit_ht is not None:
                assert fit_ht["max_train_date"] < ds, "Zero-leakage violated on HT"

            lg_ft_tot = float(np.mean([g["FT"][0] + g["FT"][1] for g in prior_games]))
            lg_ft_mgn = float(np.mean([g["FT"][0] - g["FT"][1] for g in prior_games]))
            ht_prior = [g for g in prior_games if g["HT"] is not None]
            lg_ht_tot = float(np.mean([g["HT"][0] + g["HT"][1] for g in ht_prior])) if ht_prior else 0.0
            lg_ht_mgn = float(np.mean([g["HT"][0] - g["HT"][1] for g in ht_prior])) if ht_prior else 0.0

            for g in day_games:
                h, a = g["home"], g["away"]
                if len(team_history[h]) < spec["min_team_games"] or len(team_history[a]) < spec["min_team_games"]:
                    continue
                rest_h = min(7, (d_cur - date.fromisoformat(team_history[h][-1]["date"])).days)
                rest_a = min(7, (d_cur - date.fromisoformat(team_history[a][-1]["date"])).days)

                # FT evaluation
                c_ft = predict_champion_b144(team_history, h, a, "FT")
                b_ft = predict_b15_period(fit_ft, h, a, rest_h, rest_a, spec, is_ht=False) if fit_ft else None
                if c_ft and b_ft:
                    act_tot = g["FT"][0] + g["FT"][1]
                    act_mgn = g["FT"][0] - g["FT"][1]
                    ft_records.append({
                        "game_key": g["game_key"],
                        "date": ds,
                        "act_tot": act_tot,
                        "act_mgn": act_mgn,
                        "lg_tot": lg_ft_tot,
                        "lg_mgn": lg_ft_mgn,
                        "b144_tot": c_ft["total"],
                        "b144_mgn": c_ft["margin"],
                        "opp_tot": b_ft["base_opp_total"],
                        "opp_mgn": b_ft["base_opp_margin"],
                        "b15_tot": b_ft["total"],
                        "b15_mgn": b_ft["margin"],
                        "rest_h": rest_h,
                        "rest_a": rest_a,
                    })

                # HT evaluation (only on games with verified observed HT)
                if g["HT"] is not None and fit_ht is not None:
                    c_ht = predict_champion_b144(team_history, h, a, "HT")
                    b_ht = predict_b15_period(fit_ht, h, a, rest_h, rest_a, spec, is_ht=True)
                    if c_ht and b_ht:
                        ht_records.append({
                            "game_key": g["game_key"],
                            "date": ds,
                            "act_tot": g["HT"][0] + g["HT"][1],
                            "act_mgn": g["HT"][0] - g["HT"][1],
                            "lg_tot": lg_ht_tot,
                            "lg_mgn": lg_ht_mgn,
                            "b144_tot": c_ht["total"],
                            "b144_mgn": c_ht["margin"],
                            "opp_tot": b_ht["base_opp_total"],
                            "opp_mgn": b_ht["base_opp_margin"],
                            "b15_tot": b_ht["total"],
                            "b15_mgn": b_ht["margin"],
                        })

        # Append day's games ONLY AFTER all predictions for day ds are complete
        for g in day_games:
            prior_games.append(g)
            team_history[g["home"]].append(g)
            team_history[g["away"]].append(g)

    def summarize(records):
        models = {
            "league_average": ("lg_tot", "lg_mgn"),
            "champion_B1.4.4": ("b144_tot", "b144_mgn"),
            "b15_opp_ridge_only": ("opp_tot", "opp_mgn"),
            "challenger_B1.5_dev": ("b15_tot", "b15_mgn"),
        }
        res = {"n_games": len(records), "date_range": [records[0]["date"], records[-1]["date"]] if records else []}
        res["total"] = {m: calc_metrics([r["act_tot"] for r in records], [r[tk] for r in records]) for m, (tk, _) in models.items()}
        res["margin"] = {m: calc_metrics([r["act_mgn"] for r in records], [r[mk] for r in records]) for m, (_, mk) in models.items()}
        res["win_direction_accuracy"] = {
            m: round(float(np.mean([(r["act_mgn"] > 0) == (r[mk] > 0) for r in records if r["act_mgn"] != 0])), 4)
            for m, (_, mk) in models.items()
        }
        res["bootstrap_total_b15_minus_b144"] = day_cluster_bootstrap(records, "act_tot", "b144_tot", "b15_tot")
        res["bootstrap_margin_b15_minus_b144"] = day_cluster_bootstrap(records, "act_mgn", "b144_mgn", "b15_mgn")
        # Sub-period stability (first half vs second half)
        mid = len(records) // 2
        h1, h2 = records[:mid], records[mid:]
        res["subperiod_stability"] = {
            "first_half": {
                "n": len(h1),
                "dates": [h1[0]["date"], h1[-1]["date"]],
                "b144_tot_mae": calc_metrics([r["act_tot"] for r in h1], [r["b144_tot"] for r in h1])["mae"],
                "b15_tot_mae": calc_metrics([r["act_tot"] for r in h1], [r["b15_tot"] for r in h1])["mae"],
                "b144_mgn_mae": calc_metrics([r["act_mgn"] for r in h1], [r["b144_mgn"] for r in h1])["mae"],
                "b15_mgn_mae": calc_metrics([r["act_mgn"] for r in h1], [r["b15_mgn"] for r in h1])["mae"],
            },
            "second_half": {
                "n": len(h2),
                "dates": [h2[0]["date"], h2[-1]["date"]],
                "b144_tot_mae": calc_metrics([r["act_tot"] for r in h2], [r["b144_tot"] for r in h2])["mae"],
                "b15_tot_mae": calc_metrics([r["act_tot"] for r in h2], [r["b15_tot"] for r in h2])["mae"],
                "b144_mgn_mae": calc_metrics([r["act_mgn"] for r in h2], [r["b144_mgn"] for r in h2])["mae"],
                "b15_mgn_mae": calc_metrics([r["act_mgn"] for r in h2], [r["b15_mgn"] for r in h2])["mae"],
            },
        }
        return res

    return {
        "spec": spec,
        "dataset": {
            "total_unique_nba_games": len(games),
            "observed_ht_games": sum(1 for g in games if g["HT"] is not None),
            "date_range": [games[0]["date"], games[-1]["date"]],
            "teams": len({t for g in games for t in (g["home"], g["away"])}),
        },
        "walkforward_ft": summarize(ft_records),
        "walkforward_ht": summarize(ht_records),
        "governance": {
            "champion_frozen": "B1.4.4",
            "weights_changed": False,
            "grade": "U",
            "promotion_eligible": False,
            "next_gate": "Step 5 Shadow Mode (30-50 prospective games) + market probability calibration",
        },
    }


def run_tests(repo_root):
    games = load_nba_dataset(repo_root)
    assert len(games) >= 300, f"Expected >=300 NBA games, got {len(games)}"
    # Test 1: Leakage guard raises on same-day or future game
    from b15_point_model import decay_weight
    try:
        decay_weight("2026-12-20", "2026-12-20", 21.0)
        raise AssertionError("Leakage guard failed to reject same-day game")
    except ValueError:
        pass
    # Test 2: Determinism across two identical runs
    r1 = run_walkforward(games)
    r2 = run_walkforward(games)
    assert r1["walkforward_ft"]["total"]["challenger_B1.5_dev"] == r2["walkforward_ft"]["total"]["challenger_B1.5_dev"]
    assert r1["walkforward_ft"]["margin"]["challenger_B1.5_dev"] == r2["walkforward_ft"]["margin"]["challenger_B1.5_dev"]
    # Test 3: Governance lock preserved
    assert r1["governance"]["weights_changed"] is False
    assert r1["governance"]["promotion_eligible"] is False
    assert r1["governance"]["grade"] == "U"
    # Test 4: Observed HT handled cleanly without crashing on None HT rows
    assert r1["walkforward_ht"]["n_games"] > 100
    # Test 5: HCA effect is positive (home advantage captured)
    fit = fit_weighted_opponent_ridge(games[:200], "2026-12-25", "FT", 21.0, 14.0)
    assert fit["beta"][1] > 0.0, f"Expected positive HCA, got {fit['beta'][1]}"
    print(f"ALL 5 B1.5-DEV TESTS PASSED (HCA_FT=+{fit['beta'][1]:.2f} pts, n_ft={r1['walkforward_ft']['n_games']}, n_ht={r1['walkforward_ht']['n_games']})")
    return r1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--out-json", default=None)
    args = ap.parse_args()
    if args.test:
        res = run_tests(args.repo)
    else:
        games = load_nba_dataset(args.repo)
        res = run_walkforward(games)
    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
    print(json.dumps({
        "dataset": res["dataset"],
        "ft_total": res["walkforward_ft"]["total"],
        "ft_margin": res["walkforward_ft"]["margin"],
        "ft_win_acc": res["walkforward_ft"]["win_direction_accuracy"],
        "ft_boot_tot": res["walkforward_ft"]["bootstrap_total_b15_minus_b144"],
        "ft_boot_mgn": res["walkforward_ft"]["bootstrap_margin_b15_minus_b144"],
        "ft_subperiod": res["walkforward_ft"]["subperiod_stability"],
        "ht_total": res["walkforward_ht"]["total"],
        "ht_margin": res["walkforward_ht"]["margin"],
        "ht_win_acc": res["walkforward_ht"]["win_direction_accuracy"],
        "ht_boot_tot": res["walkforward_ht"]["bootstrap_total_b15_minus_b144"],
        "ht_boot_mgn": res["walkforward_ht"]["bootstrap_margin_b15_minus_b144"],
    }, ensure_ascii=False, indent=2))
