#!/usr/bin/env python3
"""How far does Aiken's V depend on any one model family?

Several families supply more than one panelist, so the eleven ratings are not independent.
For each dimension this reports V over all panelists, V with one vote per family (the family
mean), and the range of V when each family is left out in turn. The figures describe this
panel; they are not inferential statistics. Writes out/robustness.csv.

Usage:
    python3 robustness.py
"""
from __future__ import annotations
import csv
import os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))


def v(scores):
    return sum(s - 1 for s in scores) / (3 * len(scores))


def rows(ratings):
    """ratings: (panelist, family, item_id, score) tuples for one round and one scale."""
    by_item = defaultdict(lambda: defaultdict(list))
    for _, family, item, score in ratings:
        by_item[item][family].append(score)
    out = []
    for item, fam in sorted(by_item.items()):
        every = [s for f in fam for s in fam[f]]
        without = [v([s for g in fam if g != f for s in fam[g]]) for f in fam] if len(fam) > 1 else [v(every)]
        out.append({
            "item_id": item, "n_panelists": len(every), "n_families": len(fam),
            "v_all": round(v(every), 3),
            "v_one_vote_per_family": round(v([sum(x) / len(x) for x in fam.values()]), 3),
            "v_min_leave_one_family_out": round(min(without), 3),
            "v_max_leave_one_family_out": round(max(without), 3),
        })
    return out


def main():
    with open(os.path.join(HERE, "out", "ratings_long.csv"), encoding="utf-8") as f:
        data = list(csv.DictReader(f))
    result = []
    for rnd in ("2", "3"):
        for scale in ("importance", "distinctiveness"):
            sel = [(r["panelist"], r["family"], r["item_id"], int(r["score"]))
                   for r in data if r["round"] == rnd and r["dimension"] == scale]
            result += [{"round": rnd, "scale": scale, **row} for row in rows(sel)]
    with open(os.path.join(HERE, "out", "robustness.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(result[0]))
        w.writeheader()
        w.writerows(result)
    for r in result:
        if r["round"] == "3" and r["scale"] == "distinctiveness":
            print(f"{r['item_id']}  all={r['v_all']:.2f}  one vote per family={r['v_one_vote_per_family']:.2f}  "
                  f"leave-one-family-out={r['v_min_leave_one_family_out']:.2f}-{r['v_max_leave_one_family_out']:.2f}")


if __name__ == "__main__":
    main()
