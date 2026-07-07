"""Runtime reachability probe for the simulated-Delphi panel.

Self-contained (stdlib only) so it can run before llm_clients.py is imported.
Sends a tiny test message to each candidate Ollama-cloud model and reports which
ones actually generate text. Anthropic panelists (Agent-tool channel) are
assumed reachable and are not probed here.

Usage:
    python3 delphi/lib/roster.py --probe > delphi/out/reachability.json
"""
from __future__ import annotations
import json, sys, time, concurrent.futures as cf, urllib.request

OLLAMA_URL = "http://localhost:11434/api/chat"
TEST_MSG   = "In exactly two words, reply: OK READY"

# Candidate Ollama-cloud models (Anthropic native models handled separately).
CANDIDATES = {
    "ollama": [
        "gpt-oss:120b-cloud", "gemma4:31b-cloud", "nemotron-3-super:cloud",
        "nemotron-3-ultra:cloud", "qwen3-coder-next:cloud", "qwen3.5:397b-cloud",
        "minimax-m3:cloud", "minimax-m2.7:cloud", "glm-4.7:cloud", "glm-5.1:cloud",
        "glm-5.2:cloud", "deepseek-v4-flash:cloud", "deepseek-v4-pro:cloud",
        "kimi-k2.6:cloud", "kimi-k2.7-code:cloud",
    ],
}


def _post(url, payload, headers, timeout):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode()


def probe_one(channel: str, model: str, timeout: int = 90) -> dict:
    t0 = time.time()
    try:
        if channel == "ollama":
            body = _post(OLLAMA_URL,
                         {"model": model, "messages": [{"role": "user", "content": TEST_MSG}],
                          "stream": False, "think": False,
                          "options": {"temperature": 0, "num_predict": 24}},
                         {"Content-Type": "application/json"}, timeout)
            text = json.loads(body).get("message", {}).get("content", "").strip()
        else:
            return {"channel": channel, "model": model, "ok": False, "error": "unknown channel"}
        ok = bool(text)
        return {"channel": channel, "model": model, "ok": ok,
                "secs": round(time.time() - t0, 1), "sample": text[:60]}
    except Exception as e:
        return {"channel": channel, "model": model, "ok": False,
                "secs": round(time.time() - t0, 1), "error": str(e)[:80]}


def probe() -> list[dict]:
    jobs = [(ch, m) for ch, ms in CANDIDATES.items() for m in ms]
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(lambda j: probe_one(*j), jobs))
    return sorted(results, key=lambda r: (not r["ok"], r["channel"], r["model"]))


if __name__ == "__main__":
    if "--probe" in sys.argv:
        res = probe()
        ok = [r for r in res if r["ok"]]
        sys.stderr.write(f"reachable: {len(ok)}/{len(res)}\n")
        for r in res:
            mark = "OK  " if r["ok"] else "FAIL"
            sys.stderr.write(f"  [{mark}] {r['channel']:9} {r['model']:26} "
                             f"{r.get('sample') or r.get('error','')}\n")
        print(json.dumps(res, indent=2))
    else:
        print(__doc__)
