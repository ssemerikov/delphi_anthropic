#!/usr/bin/env python3
"""Aggregate raw/ Delphi ratings into out/ statistics.

Scans every raw/<id>__r<n>.json, builds a long rating table, and computes
per-item content-validity statistics (I-CVI, Aiken's V, modified kappa,
%-agreement, median/IQR), scale-level S-CVI/Ave, round-to-round convergence,
and an optional family breakdown. Emits CSVs + pgfplots .dat files and prints
a consensus summary.

Usage:
    python3 delphi/analyze.py [--round N] [--family-breakdown]
"""
from __future__ import annotations
import argparse
import csv
import glob
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from delphi.lib import metrics  # noqa: E402

RAW = os.path.join(HERE, "raw")
OUT = os.path.join(HERE, "out")
INSTR = os.path.join(HERE, "instrument")
ITEM_TYPES = ["dimensions"]
CONSENSUS_ICVI = 0.78
DIMS = ["importance", "clarity", "distinctiveness"]


def load_names():
    p = os.path.join(INSTR, "v1_consolidated.json")
    if not os.path.exists(p):
        p = os.path.join(INSTR, "v0_criteria.json")
    inst = json.load(open(p, encoding="utf-8"))
    names = {c["id"]: c["name"] for c in inst["dimensions"]}
    return names


def collect():
    """Return long records: (panelist, family, persona, round, item_type, item_id, dim, score)."""
    records = []
    meta = {}
    for path in sorted(glob.glob(os.path.join(RAW, "*__r*.json"))):
        data = json.load(open(path, encoding="utf-8"))
        meta[(data["id"], data["round"])] = data["ok"] and data["parsed"] is not None
        parsed = data.get("parsed")
        if not parsed:
            continue
        for it_type in ITEM_TYPES:
            for it in parsed.get(it_type, []) or []:
                iid = it.get("id")
                if not iid:
                    continue
                for dim in DIMS:
                    v = it.get(dim)
                    if isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 4:
                        records.append((data["id"], data["family"], data["persona"],
                                        data["round"], it_type, iid, dim, v))
    return records, meta


def scores_by(records, rnd, it_type, iid, dim):
    return [r[7] for r in records
            if r[3] == rnd and r[4] == it_type and r[5] == iid and r[6] == dim]


def write_long(records):
    with open(os.path.join(OUT, "ratings_long.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["panelist", "family", "persona", "round", "item_type", "item_id", "dimension", "score"])
        w.writerows(records)


def compute_cvi(records, names):
    rounds = sorted({r[3] for r in records})
    rows = []
    scvi = {}
    for rnd in rounds:
        items = [(t, i) for (t, i) in
                 sorted({(r[4], r[5]) for r in records if r[3] == rnd},
                        key=lambda ti: (ITEM_TYPES.index(ti[0]), ti[1]))]
        icvis = []
        for it_type, iid in items:
            imp = scores_by(records, rnd, it_type, iid, "importance")
            cla = scores_by(records, rnd, it_type, iid, "clarity")
            dist = scores_by(records, rnd, it_type, iid, "distinctiveness")
            if not imp:
                continue
            icvi = metrics.i_cvi(imp)
            icvis.append(icvi)
            rows.append({
                "round": rnd, "item_type": it_type, "item_id": iid,
                "item_name": names.get(iid, ""), "n": len(imp),
                "icvi": round(icvi, 3), "aiken_v": round(metrics.aiken_v(imp), 3),
                "mod_kappa": round(metrics.modified_kappa(icvi, len(imp)), 3),
                "pct_agree": round(metrics.pct_agreement(imp), 3),
                "median_imp": metrics.median(imp), "iqr_imp": metrics.iqr(imp),
                "median_clar": metrics.median(cla) if cla else "",
                "aiken_v_dist": round(metrics.aiken_v(dist), 3) if dist else "",
                "median_dist": metrics.median(dist) if dist else "",
                "iqr_dist": metrics.iqr(dist) if dist else "",
            })
        scvi[rnd] = round(sum(icvis) / len(icvis), 3) if icvis else 0.0
    with open(os.path.join(OUT, "cvi_by_item.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else
                           ["round", "item_type", "item_id", "item_name", "n", "icvi",
                            "aiken_v", "mod_kappa", "pct_agree", "median_imp", "iqr_imp",
                            "median_clar", "aiken_v_dist", "median_dist", "iqr_dist"])
        w.writeheader()
        w.writerows(rows)
    return rows, scvi


def compute_convergence(records, rows):
    """Per-item R2->R3 change in IQR and I-CVI, plus rating stability."""
    by = {(r["round"], r["item_type"], r["item_id"]): r for r in rows}
    conv = []
    items = sorted({(t, i) for (_, t, i) in by}, key=lambda ti: (ITEM_TYPES.index(ti[0]), ti[1]))
    for it_type, iid in items:
        r2, r3 = by.get((2, it_type, iid)), by.get((3, it_type, iid))
        if not (r2 and r3):
            continue
        imp2 = {r[0]: r[7] for r in records
                if r[3] == 2 and r[4] == it_type and r[5] == iid and r[6] == "importance"}
        imp3 = {r[0]: r[7] for r in records
                if r[3] == 3 and r[4] == it_type and r[5] == iid and r[6] == "importance"}
        dist2 = {r[0]: r[7] for r in records
                 if r[3] == 2 and r[4] == it_type and r[5] == iid and r[6] == "distinctiveness"}
        dist3 = {r[0]: r[7] for r in records
                 if r[3] == 3 and r[4] == it_type and r[5] == iid and r[6] == "distinctiveness"}
        both = set(imp2) & set(imp3)
        stability = round(sum(1 for p in both if imp2[p] == imp3[p]) / len(both), 3) if both else ""
        both_d = set(dist2) & set(dist3)
        stability_dist = round(sum(1 for p in both_d if dist2[p] == dist3[p]) / len(both_d), 3) if both_d else ""
        conv.append({
            "item_type": it_type, "item_id": iid,
            "icvi_r2": r2["icvi"], "icvi_r3": r3["icvi"],
            "iqr_imp_r2": r2["iqr_imp"], "iqr_imp_r3": r3["iqr_imp"],
            "delta_iqr_imp": round(r3["iqr_imp"] - r2["iqr_imp"], 3), "stability_imp": stability,
            "median_dist_r2": r2["median_dist"], "median_dist_r3": r3["median_dist"],
            "iqr_dist_r2": r2["iqr_dist"], "iqr_dist_r3": r3["iqr_dist"],
            "stability_dist": stability_dist,
        })
    if conv:
        with open(os.path.join(OUT, "convergence.csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(conv[0].keys()))
            w.writeheader()
            w.writerows(conv)
    return conv


def write_dats(rows, scvi):
    final = max(scvi) if scvi else None
    fr = [r for r in rows if r["round"] == final]
    with open(os.path.join(OUT, "final_by_item.dat"), "w", encoding="utf-8") as f:
        f.write("idx item_id icvi aiken_v_imp aiken_v_dist median_dist\n")
        for k, r in enumerate(fr, 1):
            f.write(f"{k} {r['item_id']} {r['icvi']} {r['aiken_v']} "
                    f"{r['aiken_v_dist']} {r['median_dist']}\n")
    with open(os.path.join(OUT, "convergence.dat"), "w", encoding="utf-8") as f:
        f.write("round scvi mean_iqr_imp mean_iqr_dist\n")
        for rnd in sorted(scvi):
            imp = [r["iqr_imp"] for r in rows if r["round"] == rnd]
            dst = [r["iqr_dist"] for r in rows if r["round"] == rnd and r["iqr_dist"] != ""]
            mean_imp = round(sum(imp) / len(imp), 3) if imp else 0
            mean_dst = round(sum(dst) / len(dst), 3) if dst else 0
            f.write(f"{rnd} {scvi[rnd]} {mean_imp} {mean_dst}\n")


def family_breakdown(records):
    fam_imp, fam_dist = defaultdict(list), defaultdict(list)
    for r in records:
        if r[6] == "importance":
            fam_imp[r[1]].append(r[7])
        elif r[6] == "distinctiveness":
            fam_dist[r[1]].append(r[7])
    rows = [{"family": fam, "n_ratings": len(v),
             "mean_importance": round(sum(v) / len(v), 3),
             "mean_distinctiveness": (round(sum(fam_dist[fam]) / len(fam_dist[fam]), 3)
                                      if fam_dist.get(fam) else "")}
            for fam, v in sorted(fam_imp.items())]
    with open(os.path.join(OUT, "family_breakdown.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["family", "n_ratings", "mean_importance", "mean_distinctiveness"])
        w.writeheader()
        w.writerows(rows)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", type=int, default=None)
    ap.add_argument("--family-breakdown", action="store_true")
    args = ap.parse_args()

    os.makedirs(OUT, exist_ok=True)
    names = load_names()
    records, meta = collect()
    if not records:
        print("No parsed ratings found in raw/. (Round 1 is generative — no ratings.)")
        # still report response coverage
        for (pid, rnd), ok in sorted(meta.items()):
            print(f"  {pid:26} r{rnd}: {'ok' if ok else 'NO-JSON'}")
        return
    write_long(records)
    rows, scvi = compute_cvi(records, names)
    conv = compute_convergence(records, rows)
    write_dats(rows, scvi)

    print("S-CVI/Ave by round:", {k: scvi[k] for k in sorted(scvi)})
    target = args.round or max(scvi)
    print(f"\nConsensus check (round {target}, I-CVI >= {CONSENSUS_ICVI}):")
    below = [r for r in rows if r["round"] == target and r["icvi"] < CONSENSUS_ICVI]
    for r in [x for x in rows if x["round"] == target]:
        flag = "  <-- BELOW" if r["icvi"] < CONSENSUS_ICVI else ""
        print(f"  {r['item_id']:4} icvi={r['icvi']:.2f} aikenV_imp={r['aiken_v']:.2f} "
              f"IQRimp={r['iqr_imp']} aikenV_dist={r['aiken_v_dist']} "
              f"medDist={r['median_dist']} endorse={r['pct_agree']*100:.0f}%{flag}")
    print(f"{len(below)} item(s) below threshold." if below else "All items meet consensus.")
    if conv:
        print("\nConvergence R2->R3 (mean |delta IQR importance|):",
              round(sum(abs(c["delta_iqr_imp"]) for c in conv) / len(conv), 3))
    if args.family_breakdown:
        print("\nFamily breakdown (mean importance / mean distinctiveness):")
        for r in family_breakdown(records):
            print(f"  {r['family']:10} n={r['n_ratings']:4} "
                  f"importance={r['mean_importance']} distinctiveness={r['mean_distinctiveness']}")


if __name__ == "__main__":
    main()
