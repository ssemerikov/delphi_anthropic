#!/usr/bin/env python3
"""Fold an Anthropic Agent-tool reply into raw/<id>__r<n>.json (same schema as HTTP panelists).

Usage:
    python3 ingest.py --id claude-opus-4.8 --round 1 --file /tmp/reply.txt
    echo '<json>' | python3 ingest.py --id claude-haiku-4.5 --round 2

Stops if a reply is already archived for that panelist and round, unless --overwrite is given.
"""
from __future__ import annotations
import argparse
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib import parsing  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True)
    ap.add_argument("--round", type=int, required=True, choices=[1, 2, 3])
    ap.add_argument("--file", help="file with the agent reply; if omitted, read stdin")
    ap.add_argument("--overwrite", action="store_true", help="replace an archived reply")
    args = ap.parse_args()

    panel = json.load(open(os.path.join(HERE, "panel.json"), encoding="utf-8"))["panel"]
    p = next((x for x in panel if x["id"] == args.id), None)
    if p is None:
        sys.exit(f"unknown panelist id: {args.id}")
    out = os.path.join(HERE, "raw", f"{p['id']}__r{args.round}.json")
    if os.path.exists(out) and not args.overwrite:
        sys.exit(f"{os.path.relpath(out, HERE)} is already archived. Work in a copy, or pass --overwrite.")

    raw_text = open(args.file, encoding="utf-8").read() if args.file else sys.stdin.read()
    parsed = parsing.extract_json(raw_text, parsing.EXPECTED_KEYS[args.round])
    obj = {
        "id": p["id"], "round": args.round, "channel": p["channel"], "model": p["model"],
        "family": p["family"], "persona": p["persona"],
        "params": {"temperature": p["temperature"], "seed": p["seed"]},
        "raw_text": raw_text, "parsed": parsed,
        "ok": parsed is not None, "error": None if parsed else "no JSON parsed",
        "ts": dt.datetime.now().isoformat(timespec="seconds"),
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    print(f"wrote {os.path.relpath(out, HERE)} (parsed={'yes' if parsed else 'NO'})")


if __name__ == "__main__":
    main()
