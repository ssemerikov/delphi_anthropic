#!/usr/bin/env python3
"""Fold an Anthropic Agent-tool reply into raw/<id>__r<n>.json (same schema as HTTP panelists).

Usage:
    python3 delphi/ingest.py --id claude-opus-4.8 --round 1 --file /tmp/reply.txt
    echo '<json>' | python3 delphi/ingest.py --id claude-haiku-4.5 --round 2
"""
from __future__ import annotations
import argparse
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from delphi.lib import parsing  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True)
    ap.add_argument("--round", type=int, required=True, choices=[1, 2, 3])
    ap.add_argument("--file", help="file with the agent reply; if omitted, read stdin")
    args = ap.parse_args()

    panel = json.load(open(os.path.join(HERE, "panel.json"), encoding="utf-8"))["panel"]
    p = next((x for x in panel if x["id"] == args.id), None)
    if p is None:
        sys.exit(f"unknown panelist id: {args.id}")

    raw_text = open(args.file, encoding="utf-8").read() if args.file else sys.stdin.read()
    parsed = parsing.extract_json(raw_text)
    obj = {
        "id": p["id"], "round": args.round, "channel": p["channel"], "model": p["model"],
        "family": p["family"], "persona": p["persona"],
        "params": {"temperature": p["temperature"], "seed": p["seed"]},
        "raw_text": raw_text, "parsed": parsed,
        "ok": parsed is not None, "error": None if parsed else "no JSON parsed",
        "ts": dt.datetime.now().isoformat(timespec="seconds"),
    }
    out = os.path.join(HERE, "raw", f"{p['id']}__r{args.round}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    print(f"wrote {os.path.relpath(out, ROOT)} (parsed={'yes' if parsed else 'NO'})")


if __name__ == "__main__":
    main()
