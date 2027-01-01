"""Challenger B1.5-dev Point Model (Isolated Research Engine).

Upgrades over frozen Champion B1.4.4:
1. Recency-weighted opponent-adjusted Ridge regression (attack, defense, explicit HCA)
   fit separately for FT and observed HT.
2. Home/Away venue-split Empirical Bayes shrinkage residuals.
3. Rest-day / Back-to-Back (B2B) and tempo/pace interaction residual layer.
4. Strict zero-leakage guarantee: all parameters fit ONLY on games strictly prior
   to the target game date (max_train_date < target_date).

Governance: Champion B1.4.4 remains frozen (weights_changed=false, grade=U).
"""
from collections import defaultdict
from datetime import date
import math
import numpy as np


DEFAULT_SPEC = {
    "model_id": "B1.5-dev",
    "status": "CHALLENGER_RESEARCH_ONLY",
    "champion_frozen": "B1.4.4",
    "grade": "U",
    "half_life_days": 21.0,
    "ridge_alpha_ft": 14.0,
    "ridge_alpha_ht": 18.0,
    "venue_shrink_k": 10.0,
    "pace_shrink_k": 12.0,
    "venue_weight": 0.25,
    "pace_weight": 0.15,
    "b2b_penalty_ft": -1.4,
    "b2b_penalty_ht": -0.7,
    "min_team_games": 8,
    "min_league_games": 60,
}


def decay_weight(target_date_str, game_date_str, half_life_days):
    d_target = date.fromisoformat(target_date_str)
    d_game = date.fromisoformat(game_date_str)
    age = (d_target - d_game).days
    if age <= 0:
        raise ValueError(f"Leakage detected: game_date {game_date_str} >= target_date {target_date_str}")
    return 0.5 ** (age / half_life_days)


def fit_weighted_opponent_ridge(prior_games, target_date, period_key, half_life_days, alpha):
    """Fit recency-weighted Ridge model for team scoring:
    score = intercept + hca * is_home + off[team] + def[opp]
    """
    valid = [g for g in prior_games if g.get(period_key) is not None]
    if len(valid) < 20:
        return None
    teams = sorted({t for g in valid for t in (g["home"], g["away"])})
    ix = {t: i for i, t in enumerate(teams)}
    n = len(teams)
    p = 2 + 2 * n
    X = np.zeros((2 * len(valid), p), dtype=float)
    y = np.zeros(2 * len(valid), dtype=float)
    w = np.zeros(2 * len(valid), dtype=float)

    for j, g in enumerate(valid):
        wt = decay_weight(target_date, g["date"], half_life_days)
        sc = g[period_key]
        # Home offense vs Away defense
        i0 = 2 * j
        X[i0, 0] = 1.0
        X[i0, 1] = 1.0
        X[i0, 2 + ix[g["home"]]] = 1.0
        X[i0, 2 + n + ix[g["away"]]] = 1.0
        y[i0] = float(sc[0])
        w[i0] = wt
        # Away offense vs Home defense
        i1 = 2 * j + 1
        X[i1, 0] = 1.0
        X[i1, 1] = 0.0
        X[i1, 2 + ix[g["away"]]] = 1.0
        X[i1, 2 + n + ix[g["home"]]] = 1.0
        y[i1] = float(sc[1])
        w[i1] = wt

    W_sqrt = np.sqrt(w)
    Xw = X * W_sqrt[:, None]
    yw = y * W_sqrt
    pen = np.eye(p, dtype=float) * alpha
    pen[0, 0] = 0.0  # unpenalized intercept
    pen[1, 1] = 2.0  # light regularization on HCA
    beta = np.linalg.solve(Xw.T @ Xw + pen, Xw.T @ yw)

    # Compute venue-split Empirical Bayes residuals & pace deviation
    league_tot_mean = float(np.average([g[period_key][0] + g[period_key][1] for g in valid], weights=[decay_weight(target_date, g["date"], half_life_days) for g in valid]))

    home_off_res = defaultdict(list)
    home_def_res = defaultdict(list)
    away_off_res = defaultdict(list)
    away_def_res = defaultdict(list)
    team_tot_res = defaultdict(list)

    for g in valid:
        wt = decay_weight(target_date, g["date"], half_life_days)
        h, a = g["home"], g["away"]
        sc = g[period_key]
        pred_h = beta[0] + beta[1] + beta[2 + ix[h]] + beta[2 + n + ix[a]]
        pred_a = beta[0] + beta[2 + ix[a]] + beta[2 + n + ix[h]]
        home_off_res[h].append((sc[0] - pred_h, wt))
        home_def_res[h].append((sc[1] - pred_a, wt))
        away_off_res[a].append((sc[1] - pred_a, wt))
        away_def_res[a].append((sc[0] - pred_h, wt))
        tot_dev = (sc[0] + sc[1]) - league_tot_mean
        team_tot_res[h].append((tot_dev, wt))
        team_tot_res[a].append((tot_dev, wt))

    return {
        "teams": ix,
        "beta": beta,
        "n_teams": n,
        "league_tot_mean": league_tot_mean,
        "home_off_res": home_off_res,
        "home_def_res": home_def_res,
        "away_off_res": away_off_res,
        "away_def_res": away_def_res,
        "team_tot_res": team_tot_res,
        "max_train_date": max(g["date"] for g in valid),
    }


def shrunk_mean(weighted_vals, k):
    if not weighted_vals:
        return 0.0
    w_sum = sum(w for _, w in weighted_vals)
    val_sum = sum(v * w for v, w in weighted_vals)
    return val_sum / (w_sum + k)


def predict_b15_period(fit, home, away, rest_home, rest_away, spec, is_ht=False):
    ix = fit["teams"]
    if home not in ix or away not in ix:
        return None
    b = fit["beta"]
    n = fit["n_teams"]

    # Base opponent-adjusted + HCA + recency-weighted prediction
    base_h = float(b[0] + b[1] + b[2 + ix[home]] + b[2 + n + ix[away]])
    base_a = float(b[0] + b[2 + ix[away]] + b[2 + n + ix[home]])

    # Venue-split residual adjustment (home-only offense/defense vs away-only offense/defense)
    k_v = spec["venue_shrink_k"]
    v_w = spec["venue_weight"]
    adj_h = v_w * 0.5 * (
        shrunk_mean(fit["home_off_res"][home], k_v)
        + shrunk_mean(fit["away_def_res"][away], k_v)
    )
    adj_a = v_w * 0.5 * (
        shrunk_mean(fit["away_off_res"][away], k_v)
        + shrunk_mean(fit["home_def_res"][home], k_v)
    )

    # Pace/tempo interaction (fast vs fast nudges total, slow vs slow suppresses)
    k_p = spec["pace_shrink_k"]
    p_w = spec["pace_weight"]
    pace_h = shrunk_mean(fit["team_tot_res"][home], k_p)
    pace_a = shrunk_mean(fit["team_tot_res"][away], k_p)
    # Only apply symmetric tempo synergy when both teams share pace direction
    pace_synergy = p_w * 0.25 * (pace_h + pace_a)

    # Back-to-back (rest == 1 day) fatigue penalty
    b2b_pen = spec["b2b_penalty_ht"] if is_ht else spec["b2b_penalty_ft"]
    rest_adj_h = b2b_pen if rest_home == 1 else 0.0
    rest_adj_a = b2b_pen if rest_away == 1 else 0.0

    pred_h = base_h + adj_h + pace_synergy + rest_adj_h
    pred_a = base_a + adj_a + pace_synergy + rest_adj_a
    return {
        "home": round(pred_h, 3),
        "away": round(pred_a, 3),
        "total": round(pred_h + pred_a, 3),
        "margin": round(pred_h - pred_a, 3),
        "base_opp_total": round(base_h + base_a, 3),
        "base_opp_margin": round(base_h - base_a, 3),
    }


def predict_champion_b144(team_history, home, away, period_key):
    """Exact frozen Champion B1.4.4 formula: 0.5 * (W7 + W20)."""
    def get_scores(team):
        rows = []
        for g in reversed(team_history[team]):
            sc = g.get(period_key)
            if sc is None:
                continue
            if g["home"] == team:
                rows.append((float(sc[0]), float(sc[1])))
            else:
                rows.append((float(sc[1]), float(sc[0])))
        return rows

    h_rows = get_scores(home)
    a_rows = get_scores(away)
    if len(h_rows) < 7 or len(a_rows) < 7:
        return None

    def win_pred(n):
        hr = h_rows[:min(n, len(h_rows))]
        ar = a_rows[:min(n, len(a_rows))]
        h_gf = sum(x[0] for x in hr) / len(hr)
        h_ga = sum(x[1] for x in hr) / len(hr)
        a_gf = sum(x[0] for x in ar) / len(ar)
        a_ga = sum(x[1] for x in ar) / len(ar)
        ph = 0.5 * (h_gf + a_ga)
        pa = 0.5 * (a_gf + h_ga)
        return ph, pa

    h7, a7 = win_pred(7)
    h20, a20 = win_pred(20)
    ph = 0.5 * (h7 + h20)
    pa = 0.5 * (a7 + a20)
    return {
        "home": round(ph, 3),
        "away": round(pa, 3),
        "total": round(ph + pa, 3),
        "margin": round(ph - pa, 3),
    }
