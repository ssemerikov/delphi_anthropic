#!/usr/bin/env python3
"""Run one Delphi round over the panel.

HTTP panelists (ollama, omniroute) are queried concurrently and their replies
saved to raw/<id>__r<n>.json. Anthropic-native panelists are NOT called here;
instead their full prompt is written to anthropic_tasks/<id>__r<n>.txt to be
executed via the Agent tool, then folded back with ingest.py.

The archived replies are the study's evidence, so a run that would replace them stops
unless --overwrite is given. --dry-run writes nothing.

Usage (from this folder, whatever it is called):
    python3 run_round.py --round 1 [--dry-run] [--overwrite]
"""
from __future__ import annotations
import argparse
import datetime as dt
import json
import os
import sys
import concurrent.futures as cf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from lib import llm_clients, parsing  # noqa: E402

RAW = os.path.join(HERE, "raw")
TASKS = os.path.join(HERE, "anthropic_tasks")
OUT = os.path.join(HERE, "out")
PROMPTS = os.path.join(HERE, "prompts")
INSTR = os.path.join(HERE, "instrument")


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def load_panel():
    return json.load(open(os.path.join(HERE, "panel.json"), encoding="utf-8"))


def load_instrument(rnd):
    """v0 for round 1; the consolidated v1 for rounds 2-3 (fallback to v0)."""
    if rnd == 1:
        return json.load(open(os.path.join(INSTR, "v0_criteria.json"), encoding="utf-8"))
    p = os.path.join(INSTR, "v1_consolidated.json")
    if not os.path.exists(p):
        p = os.path.join(INSTR, "v0_criteria.json")
    return json.load(open(p, encoding="utf-8"))


def render_instrument(inst, aggregate=None):
    """Readable text rendering of the instrument; aggregate = {item_id: 'median/iqr/%'}."""
    lines = ["FRAMEWORK DIMENSIONS:"]
    for c in inst["dimensions"]:
        agg = f"  [R2: {aggregate[c['id']]}]" if aggregate and c["id"] in aggregate else ""
        lines.append(f"- {c['id']} — {c['name']}: {c['definition']}{agg}")
        lines.append(f"    Comparative question: {c['question']}")
        lines.append(f"    Western (Anglo-American) pole: {c['western_pole']}")
        lines.append(f"    Soviet / post-Soviet pole: {c['soviet_pole']}")
    return "\n".join(lines)


def load_round2_aggregate():
    """Read out/cvi_by_item.csv (round 2) -> {item_id: 'median=.. IQR=.. endorsed=..%'}."""
    import csv
    path = os.path.join(OUT, "cvi_by_item.csv")
    agg = {}
    if not os.path.exists(path):
        return agg
    for row in csv.DictReader(open(path, encoding="utf-8")):
        if row.get("round") != "2":
            continue
        agg[row["item_id"]] = (f"median_importance={row['median_imp']} IQR={row['iqr_imp']} "
                               f"endorsed={float(row['pct_agree'])*100:.0f}%")
    return agg


def system_prompt(rnd):
    """The system prompt was reworded between Rounds 2 and 3; use the one each round was run with."""
    return _read(os.path.join(PROMPTS, "system.md" if rnd == 3 else "system_rounds1-2.md"))


def build_messages(rnd, persona_text, inst):
    system = system_prompt(rnd).replace("{{PERSONA}}", persona_text)
    if rnd == 1:
        user = _read(os.path.join(PROMPTS, "round1.md")).replace(
            "{{INSTRUMENT}}", render_instrument(inst))
    elif rnd == 2:
        user = _read(os.path.join(PROMPTS, "round2.md")).replace(
            "{{INSTRUMENT}}", render_instrument(inst))
    else:
        aggregate = load_round2_aggregate()
        dissent_path = os.path.join(OUT, "r2_dissent.md")
        dissent = _read(dissent_path) if os.path.exists(dissent_path) else "(no dissent digest available)"
        user = (_read(os.path.join(PROMPTS, "round3.md"))
                .replace("{{INSTRUMENT_WITH_AGGREGATE}}", render_instrument(inst, aggregate))
                .replace("{{DISSENT}}", dissent))
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def save_raw(panelist, rnd, raw_text, error=None):
    obj = {
        "id": panelist["id"], "round": rnd, "channel": panelist["channel"],
        "model": panelist["model"], "family": panelist["family"], "persona": panelist["persona"],
        "params": {"temperature": panelist["temperature"], "seed": panelist["seed"]},
        "raw_text": raw_text,
        "parsed": parsing.extract_json(raw_text or "", parsing.EXPECTED_KEYS[rnd]),
        "ok": bool(raw_text) and error is None, "error": error,
        "ts": dt.datetime.now().isoformat(timespec="seconds"),
    }
    with open(os.path.join(RAW, f"{panelist['id']}__r{rnd}.json"), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    return obj


def run_http(panelist, rnd, messages):
    try:
        text = llm_clients.call(panelist["channel"], panelist["model"], messages,
                                temperature=panelist["temperature"], seed=panelist["seed"])
        o = save_raw(panelist, rnd, text)
        return (panelist["id"], "OK" if o["ok"] and o["parsed"] else
                ("EMPTY" if not text else "NO-JSON"))
    except Exception as e:  # noqa: BLE001
        save_raw(panelist, rnd, "", error=str(e)[:200])
        return (panelist["id"], f"FAIL: {str(e)[:60]}")


def task_body(panelist, rnd, messages):
    return (f"# Delphi panelist task — {panelist['id']} (round {rnd})\n"
            f"# model={panelist['model']} persona={panelist['persona']}\n"
            f"# Run via the Agent tool with model override; the agent must reply with ONLY the JSON.\n\n"
            f"===== SYSTEM =====\n{messages[0]['content']}\n\n"
            f"===== USER =====\n{messages[1]['content']}\n")


def task_path(panelist, rnd):
    return os.path.join(TASKS, f"{panelist['id']}__r{rnd}.txt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", type=int, required=True, choices=[1, 2, 3])
    ap.add_argument("--dry-run", action="store_true", help="show the plan; write nothing, call nothing")
    ap.add_argument("--overwrite", action="store_true", help="replace the archived replies and prompts")
    args = ap.parse_args()
    rnd = args.round

    panel_data = load_panel()
    panel, personas = panel_data["panel"], panel_data["personas"]
    inst = load_instrument(rnd)

    http = [p for p in panel if p["channel"] in ("ollama", "omniroute")]
    agent = [p for p in panel if p["channel"] == "anthropic_agent"]

    tasks = {task_path(p, rnd): task_body(p, rnd, build_messages(rnd, personas[p["persona"]], inst))
             for p in agent}
    print(f"Round {rnd}: {len(http)} HTTP panelists, {len(agent)} Anthropic-agent panelists")
    print("Anthropic task files (run via Agent tool, then ingest.py):")
    for path in tasks:
        print("  ", os.path.relpath(path, HERE))

    if args.dry_run:
        print("\n[dry-run] nothing written, no panelist called. Sample plan:")
        for p in http:
            print(f"  would call {p['channel']:9} {p['model']:24} as {p['persona']}")
        return

    archived = [f for f in [os.path.join(RAW, f"{p['id']}__r{rnd}.json") for p in http] + list(tasks)
                if os.path.exists(f)]
    if archived and not args.overwrite:
        sys.exit(f"{len(archived)} archived Round {rnd} files would be replaced. "
                 "Work in a copy, or pass --overwrite.")
    for path, body in tasks.items():
        with open(path, "w", encoding="utf-8") as f:
            f.write(body)

    results = []
    with cf.ThreadPoolExecutor(max_workers=2) as ex:
        futs = {ex.submit(run_http, p, rnd, build_messages(rnd, personas[p["persona"]], inst)): p for p in http}
        for fut in cf.as_completed(futs):
            results.append(fut.result())

    print("\nHTTP results:")
    for pid, status in sorted(results):
        print(f"  {pid:26} {status}")
    ok = sum(1 for _, s in results if s == "OK")
    print(f"\n{ok}/{len(http)} HTTP panelists returned valid JSON. "
          f"Now run the {len(agent)} Anthropic tasks via Agent tool + ingest.py.")


if __name__ == "__main__":
    main()
