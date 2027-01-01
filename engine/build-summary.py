#!/usr/bin/env python3
"""Rebuild ledger/summary/postmortem-ledger.csv and ledger/summary/batch-overview.md
from archive/research/B*/ files (starting from B022 onward).
Zero external dependencies; safe for GitHub Actions and local execution.
"""
import argparse
import csv
import glob
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESEARCH_DIR = os.path.join(ROOT, "archive", "research")
SUMMARY_DIR = os.path.join(ROOT, "ledger", "summary")
CSV_PATH = os.path.join(SUMMARY_DIR, "postmortem-ledger.csv")
MD_PATH = os.path.join(SUMMARY_DIR, "batch-overview.md")

MIN_BATCH_NUM = 22


def fmt_vn(val, decimals=2, signed=False):
    if val is None:
        return "—"
    s = f"{abs(val):.{decimals}f}".replace(".", ",")
    if val < 0:
        return f"−{s}"
    if signed and val > 0:
        return f"+{s}"
    return s


def fmt_date_vn(iso_date):
    if not iso_date or len(iso_date) < 10:
        return "—"
    y, m, d = iso_date[:10].split("-")
    return f"{d}/{m}/{y}"


def batch_num(name):
    m = re.match(r"^B(\d+)$", name)
    return int(m.group(1)) if m else -1


def pick_label_b022(m):
    kind = m.get("kind", "")
    side = m.get("side", "")
    line = m.get("line")
    line_s = f"{line:g}".replace(".", ",") if line is not None else ""
    if kind == "TX":
        prefix = "Tài" if side == "OVER" else "Xỉu"
        return f"{prefix} {line_s}"
    if line is not None and line > 0:
        return f"{side} +{line_s}"
    return f"{side} {line_s}".replace("-", "−")


def norm_res(r):
    if not r:
        return "SKIP"
    u = str(r).upper()
    if u in ("W", "WIN"):
        return "W"
    if u in ("L", "LOSS"):
        return "L"
    if u in ("P", "PUSH", "VOID"):
        return "P"
    return "SKIP"


def find_postmortem_file(bdir):
    # Prefer Pxx-final-paper-scoring.json, else latest Pxx-paper-scoring-*.json
    finals = sorted(glob.glob(os.path.join(bdir, "P*-final-paper-scoring.json")))
    if finals:
        return finals[-1]
    regulars = sorted(glob.glob(os.path.join(bdir, "P*-paper-scoring-*.json")))
    if regulars:
        return regulars[-1]
    return None


def parse_batch(bname, bdir):
    pfile = find_postmortem_file(bdir)
    r1file = os.path.join(bdir, "R1-paper-engine-analysis.json")
    rows = []

    if pfile:
        with open(pfile, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Schema A: B022 style (markets list + actuals dict)
        if isinstance(data.get("markets"), list) and isinstance(data.get("actuals"), dict):
            date_iso = str(data.get("as_of_vn", "2026-12-30"))[:10]
            marker_codes = {m.get("market_code") for m in data.get("markers", [])}
            leagues = sorted({m.get("league", "") for m in data.get("markets", []) if m.get("league")})
            actuals = data["actuals"]
            for m in data["markets"]:
                res = norm_res(m.get("result"))
                if res == "SKIP":
                    continue
                fid = m.get("fixture", "")
                act = actuals.get(fid, {})
                ht = act.get("HT")
                ft = act.get("FT")
                ht_s = f"{ht[0]}-{ht[1]}" if isinstance(ht, list) and len(ht) == 2 else "N/A"
                ft_s = f"{ft[0]}-{ft[1]}" if isinstance(ft, list) and len(ft) == 2 else "N/A"
                mkt = f"{m.get('period','')}_{m.get('kind','')}"
                rows.append({
                    "batch": bname,
                    "date": date_iso,
                    "league": m.get("league", ""),
                    "game_id": fid,
                    "match": fid,
                    "market": mkt,
                    "is_marker": "YES" if m.get("code") in marker_codes else "NO",
                    "pick": pick_label_b022(m),
                    "actual_ht": ht_s,
                    "actual_ft": ft_s,
                    "result": res,
                    "pnl_u": round(float(m.get("pnl_1u", 0.0)), 4),
                })

            sm = data.get("summary_markets", {})
            smk = data.get("summary_markers", {})
            fd = data.get("forecast_diagnostics", {})
            parlays = data.get("parlays", [])
            pw = sum(1 for p in parlays if norm_res(p.get("result")) == "W")
            pl = len(parlays) - pw
            overview = {
                "batch": bname,
                "date": fmt_date_vn(date_iso),
                "leagues": " · ".join(leagues) if leagues else "—",
                "games": len(actuals),
                "mW": int(smk.get("W", 0)),
                "mL": int(smk.get("L", 0)),
                "mP": int(smk.get("P", 0)),
                "mPnl": float(smk.get("PnL_1u", 0.0)),
                "aW": int(sm.get("W", 0)),
                "aL": int(sm.get("L", 0)),
                "aP": int(sm.get("P", 0)),
                "aPnl": float(sm.get("PnL_1u", 0.0)),
                "pW": pw,
                "pL": pl,
                "pPnl": sum(float(p.get("pnl_1u", 0.0)) for p in parlays),
                "pDesc": f"{pw}/{len(parlays)}",
                "ftTotMae": fd.get("ft_total_mae"),
                "ftMgnMae": fd.get("ft_margin_mae"),
                "status": f"Đã hậu kiểm ({data.get('postmortem_id', 'Pxx')})",
                "settled": True,
            }
            return overview, rows

        # Schema B: B023/B024+ style (games list with nested markets)
        date_iso = data.get("date", "")
        leagues_list = data.get("leagues") or ([data.get("league")] if data.get("league") else [])
        for g in data.get("games", []):
            lg = g.get("league") or (leagues_list[0] if leagues_list else "")
            ht = g.get("act_ht")
            ft = g.get("act_ft")
            ht_s = f"{ht[0]}-{ht[1]}" if isinstance(ht, list) and len(ht) == 2 else "N/A"
            ft_s = f"{ft[0]}-{ft[1]}" if isinstance(ft, list) and len(ft) == 2 else "N/A"
            mk_obj = g.get("marker") or {}
            mk_label = mk_obj.get("label") or mk_obj.get("pick") or ""
            mk_market = (mk_obj.get("market") or "").upper()
            for mkey, mval in (g.get("markets") or {}).items():
                res = norm_res(mval.get("res"))
                if res == "SKIP":
                    continue
                mkt_code = mkey.upper()
                pick = mval.get("pick") or ""
                is_mk = "YES" if (mk_market and mkt_code == mk_market) or (pick and pick in mk_label) or (mkt_code == "FT_HDC" and mk_label.startswith("FT ") and not pick) else "NO"
                if not pick and is_mk == "YES":
                    pick = mk_label.replace("FT ", "").replace("HT ", "")
                rows.append({
                    "batch": bname,
                    "date": date_iso,
                    "league": lg,
                    "game_id": g.get("id", ""),
                    "match": g.get("match", ""),
                    "market": mkt_code,
                    "is_marker": is_mk,
                    "pick": pick,
                    "actual_ht": ht_s,
                    "actual_ft": ft_s,
                    "result": res,
                    "pnl_u": round(float(mval.get("pnl", 0.0)), 4),
                })

        mk = data.get("markers", {})
        am = data.get("all_markets") or data.get("all_markets_scored") or {}
        err = data.get("errors", {})
        parlays = data.get("parlays", [])
        pw = sum(1 for p in parlays if norm_res(p.get("status")) == "W")
        pl = len(parlays) - pw
        p_parts = [f"{p.get('id','').split('-')[-1]} {p.get('wins',0)}/3" for p in parlays]
        p_desc = f"{pw}/{len(parlays)}" + (f" ({' · '.join(p_parts)})" if p_parts else "")
        overview = {
            "batch": bname,
            "date": fmt_date_vn(date_iso),
            "leagues": " · ".join(leagues_list) if leagues_list else "—",
            "games": len(data.get("games", [])),
            "mW": int(mk.get("W", 0)),
            "mL": int(mk.get("L", 0)),
            "mP": int(mk.get("P", 0)),
            "mPnl": float(mk.get("pnl", 0.0)),
            "aW": int(am.get("W", 0)),
            "aL": int(am.get("L", 0)),
            "aP": int(am.get("P", 0)),
            "aPnl": float(am.get("pnl", 0.0)),
            "pW": pw,
            "pL": pl,
            "pPnl": sum(float(p.get("pnl", 0.0)) for p in parlays),
            "pDesc": p_desc,
            "ftTotMae": err.get("ft_tot_mae"),
            "ftMgnMae": err.get("ft_mgn_mae"),
            "status": f"Đã hậu kiểm ({data.get('postmortem', 'Pxx')})",
            "settled": True,
        }
        return overview, rows

    # Pending R1-only batch (e.g. B025)
    if os.path.exists(r1file):
        with open(r1file, "r", encoding="utf-8") as f:
            r1 = json.load(f)
        games = r1.get("games", [])
        mkts = sum(len(g.get("markets", {})) for g in games)
        pnum = batch_num(bname)
        overview = {
            "batch": bname,
            "date": fmt_date_vn(r1.get("date", "")),
            "leagues": " · ".join(
                r1.get("leagues")
                or ([r1.get("league")] if r1.get("league") else [])
                or sorted({g.get("league") for g in games if g.get("league")})
                or (["NBA"] if r1.get("pipeline") == "nba_primary" or all("home" in g for g in games) else ["—"])
            ),
            "games": len(games),
            "mW": 0, "mL": 0, "mP": 0, "mPnl": 0.0,
            "aW": 0, "aL": 0, "aP": 0, "aPnl": 0.0,
            "pW": 0, "pL": 0, "pPnl": 0.0,
            "pDesc": "Chờ kết quả",
            "ftTotMae": None,
            "ftMgnMae": None,
            "status": f"Đã khóa R1 (chờ P{pnum})",
            "settled": False,
            "pending_markets": mkts,
        }
        return overview, []

    return None, []


def render_outputs():
    batch_dirs = []
    if os.path.isdir(RESEARCH_DIR):
        for entry in os.listdir(RESEARCH_DIR):
            bn = batch_num(entry)
            if bn >= MIN_BATCH_NUM and os.path.isdir(os.path.join(RESEARCH_DIR, entry)):
                batch_dirs.append((bn, entry, os.path.join(RESEARCH_DIR, entry)))
    batch_dirs.sort()

    overviews = []
    all_rows = []
    for _, bname, bdir in batch_dirs:
        ov, rows = parse_batch(bname, bdir)
        if ov:
            overviews.append(ov)
            all_rows.extend(rows)

    def classify_pipeline(league_str):
        lg = (league_str or "").strip().upper()
        return "nba_primary" if lg == "NBA" else "intl_regional"

    for r in all_rows:
        r.setdefault("pipeline", classify_pipeline(r.get("league", "")))
        r.setdefault("clv_points", "")

    # Build CSV in memory
    fieldnames = [
        "batch", "date", "pipeline", "league", "game_id", "match", "market",
        "is_marker", "pick", "actual_ht", "actual_ft", "result", "pnl_u", "clv_points"
    ]
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for r in all_rows:
        writer.writerow({k: r.get(k, "") for k in fieldnames})
    csv_text = buf.getvalue()

    # Build Markdown overview
    lines = [
        "# Tổng hợp thống kê hậu kiểm B1.4.4 (Từ B022 trở đi)",
        "",
        "Tệp này được tạo tự động bởi engine/build-summary.py từ các hồ sơ hậu kiểm trong archive/research/. Chi tiết từng kèo nằm trong ledger/summary/postmortem-ledger.csv.",
        "",
        "| Batch | Ngày | Giải | Trận | Marker W–L | PnL Marker | Toàn bộ thị trường | PnL Tổng | Xiên 3 | FT Tổng MAE | FT Cách biệt MAE | Trạng thái |",
        "| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]

    tot_games = tot_mW = tot_mL = tot_aW = tot_aL = tot_aP = tot_pW = tot_pL = 0
    tot_mPnl = tot_aPnl = tot_pPnl = 0.0
    settled_batches = []

    for ov in overviews:
        if ov["settled"]:
            settled_batches.append(ov["batch"])
            tot_games += ov["games"]
            tot_mW += ov["mW"]
            tot_mL += ov["mL"]
            tot_mPnl += ov["mPnl"]
            tot_aW += ov["aW"]
            tot_aL += ov["aL"]
            tot_aP += ov["aP"]
            tot_aPnl += ov["aPnl"]
            tot_pW += ov["pW"]
            tot_pL += ov["pL"]
            tot_pPnl += ov["pPnl"]
            m_rate = (ov["mW"] / (ov["mW"] + ov["mL"]) * 100.0) if (ov["mW"] + ov["mL"]) else 0.0
            a_rate = (ov["aW"] / (ov["aW"] + ov["aL"]) * 100.0) if (ov["aW"] + ov["aL"]) else 0.0
            a_str = f"{ov['aW']}W–{ov['aL']}L" + (f"–{ov['aP']}P" if ov["aP"] else "") + f" ({fmt_vn(a_rate, 1)}%)"
            m_str = f"{ov['mW']}W–{ov['mL']}L ({fmt_vn(m_rate, 1)}%)"
            lines.append(
                f"| {ov['batch']} | {ov['date']} | {ov['leagues']} | {ov['games']} | "
                f"{m_str} | {fmt_vn(ov['mPnl'], 2, True)}u | {a_str} | {fmt_vn(ov['aPnl'], 2, True)}u | "
                f"{ov['pDesc']} | {fmt_vn(ov['ftTotMae'], 2)} | {fmt_vn(ov['ftMgnMae'], 2)} | {ov['status']} |"
            )
        else:
            lines.append(
                f"| {ov['batch']} | {ov['date']} | {ov['leagues']} | {ov['games']} | "
                f"Chờ | — | Chờ ({ov.get('pending_markets', 0)} kèo) | — | "
                f"{ov['pDesc']} | — | — | {ov['status']} |"
            )

    tot_mkts = tot_aW + tot_aL + tot_aP
    m_all_rate = (tot_mW / (tot_mW + tot_mL) * 100.0) if (tot_mW + tot_mL) else 0.0
    a_all_rate = (tot_aW / (tot_aW + tot_aL) * 100.0) if (tot_aW + tot_aL) else 0.0
    b_range = f"{settled_batches[0]}–{settled_batches[-1]}" if len(settled_batches) >= 2 else (settled_batches[0] if settled_batches else "—")

    # Pipeline split breakdown (NBA vs Quốc tế CBA·KBL·NBL)
    pipe_stats = {
        "nba_primary": {"label": "NBA (luồng chính)", "games": 0, "mW": 0, "mL": 0, "mPnl": 0.0, "aW": 0, "aL": 0, "aP": 0, "aPnl": 0.0},
        "intl_regional": {"label": "Quốc tế (CBA · KBL · NBL)", "games": 0, "mW": 0, "mL": 0, "mPnl": 0.0, "aW": 0, "aL": 0, "aP": 0, "aPnl": 0.0},
    }
    for ov in overviews:
        if not ov["settled"]:
            continue
        pk = "nba_primary" if ov["leagues"].strip().upper() == "NBA" else "intl_regional"
        ps = pipe_stats[pk]
        ps["games"] += ov["games"]
        ps["mW"] += ov["mW"]
        ps["mL"] += ov["mL"]
        ps["mPnl"] += ov["mPnl"]
        ps["aW"] += ov["aW"]
        ps["aL"] += ov["aL"]
        ps["aP"] += ov["aP"]
        ps["aPnl"] += ov["aPnl"]

    lines.extend([
        "",
        f"**Tích lũy {b_range} ({tot_games} trận · {tot_mkts} thị trường đã chấm):**",
        f"- **Marker chắt lọc:** {tot_mW}W – {tot_mL}L ({fmt_vn(m_all_rate, 1)}% · PnL {fmt_vn(tot_mPnl, 2, True)}u)",
        f"- **Toàn bộ thị trường:** {tot_aW}W – {tot_aL}L – {tot_aP}P ({fmt_vn(a_all_rate, 1)}% · PnL {fmt_vn(tot_aPnl, 2, True)}u)",
        f"- **Xiên 3:** {tot_pW}W – {tot_pL}L (PnL {fmt_vn(tot_pPnl, 2, True)}u)",
        "",
        "## Phân tách hiệu suất theo luồng giải đấu",
        "",
        "| Luồng giải đấu | Trận | Marker W–L | PnL Marker | Toàn bộ thị trường | PnL Tổng |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ])
    for pk in ("nba_primary", "intl_regional"):
        ps = pipe_stats[pk]
        if ps["games"] == 0:
            continue
        mr = (ps["mW"] / (ps["mW"] + ps["mL"]) * 100.0) if (ps["mW"] + ps["mL"]) else 0.0
        ar = (ps["aW"] / (ps["aW"] + ps["aL"]) * 100.0) if (ps["aW"] + ps["aL"]) else 0.0
        astr = f"{ps['aW']}W–{ps['aL']}L" + (f"–{ps['aP']}P" if ps["aP"] else "") + f" ({fmt_vn(ar, 1)}%)"
        mstr = f"{ps['mW']}W–{ps['mL']}L ({fmt_vn(mr, 1)}%)"
        lines.append(
            f"| {ps['label']} | {ps['games']} | {mstr} | {fmt_vn(ps['mPnl'], 2, True)}u | {astr} | {fmt_vn(ps['aPnl'], 2, True)}u |"
        )
    lines.append("")
    md_text = "\n".join(lines)
    return csv_text, md_text, len(all_rows), len(overviews)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Verify summary files are up to date without writing")
    args = parser.parse_args()

    csv_text, md_text, nrows, nbatches = render_outputs()

    if args.check:
        ok = True
        for path, expected in [(CSV_PATH, csv_text), (MD_PATH, md_text)]:
            if not os.path.exists(path):
                print(f"MISSING: {path}", file=sys.stderr)
                ok = False
                continue
            with open(path, "r", encoding="utf-8") as f:
                actual = f.read()
            if actual != expected:
                print(f"OUT_OF_DATE: {path}", file=sys.stderr)
                ok = False
        if not ok:
            sys.exit(1)
        print(json.dumps({"status": "OK", "batches": nbatches, "settled_rows": nrows}))
        return

    os.makedirs(SUMMARY_DIR, exist_ok=True)
    with open(CSV_PATH, "w", encoding="utf-8") as f:
        f.write(csv_text)
    with open(MD_PATH, "w", encoding="utf-8") as f:
        f.write(md_text)
    print(json.dumps({"status": "UPDATED", "batches": nbatches, "settled_rows": nrows}))


if __name__ == "__main__":
    main()
