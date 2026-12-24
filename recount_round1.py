#!/usr/bin/env python3
"""Recount the Round 1 proposals from the verbatim replies in raw/.

One reply (minimax-m3) was cut off by the output limit, so its archived `parsed` field holds
only an inner fragment and the original tally missed its proposals. This script reads
`raw_text` for all eleven panelists, repairs that one reply, and writes
out/r1_proposals.csv (one row per proposal).

Usage:
    python3 recount_round1.py
"""
from __future__ import annotations
import csv
import glob
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib import parsing  # noqa: E402

CLUSTER = {"D1", "D2", "D3"}
# An addition counts as a governance proposal if its NAME says who fixes or controls the curriculum.
GOVERNANCE = re.compile(r"govern|codif|authority|control|regime", re.I)
FIELDS = ["panelist", "persona", "reply", "kind", "target", "text"]


def proposals():
    rows = []
    for path in sorted(glob.glob(os.path.join(HERE, "raw", "*__r1.json"))):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        reply, status = parsing.extract_json(data["raw_text"], parsing.EXPECTED_KEYS[1]), "complete"
        if reply is None:
            reply, status = parsing.repair_truncated(data["raw_text"]), "truncated"

        def add(kind, target, text):
            rows.append(dict(zip(FIELDS, (data["id"], data["persona"], status, kind, target, text))))
        for x in reply.get("additions") or []:
            add("addition", x["name"], x.get("definition", ""))
        for x in reply.get("merges") or reply.get("mergers") or []:
            add("merge", "+".join(sorted(x["ids"])), x.get("rationale", ""))
        for x in reply.get("splits") or []:
            add("split", x["id"], x.get("rationale", ""))
        for x in reply.get("rewrites") or []:
            add("rewrite", x["id"], x.get("rationale", ""))
        for x in reply.get("missing") or []:
            add("missing", x["construct"], x.get("why", ""))
    return rows


def tally(rows):
    inside = [r for r in rows if r["kind"] == "merge" and set(r["target"].split("+")) <= CLUSTER]
    return {
        "merges": dict(Counter(r["target"] for r in inside)),
        "any_merge_within_D1_D3": len({r["panelist"] for r in inside}),
        "governance": len({r["panelist"] for r in rows
                           if r["kind"] == "addition" and GOVERNANCE.search(r["target"])}),
    }


def main():
    rows = proposals()
    with open(os.path.join(HERE, "out", "r1_proposals.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    t, n = tally(rows), len({r["panelist"] for r in rows})
    print(f"{len(rows)} proposals from {n} panelists "
          f"({len({r['panelist'] for r in rows if r['reply'] == 'truncated'})} reply truncated)")
    print("merges within D1-D3:", t["merges"], f"-> {t['any_merge_within_D1_D3']} of {n} panelists")
    print(f"curriculum governance proposed as a new dimension: {t['governance']} of {n}")


if __name__ == "__main__":
    main()
