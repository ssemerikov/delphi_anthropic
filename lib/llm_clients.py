"""LLM channel clients for the simulated Delphi.

One HTTP channel is used in this study (stdlib only):
  * ollama -> POST /api/chat   (JSON; think:false; seed honoured)

The Anthropic-native channel ("anthropic_agent") is NOT handled here: those
panelists are driven via the Claude Code Agent tool by the orchestrator, which
writes their replies into raw/<id>__r<n>.json using the same schema.

The source harness (Sokolyuk 2026) also supported an OpenAI-compatible
"omniroute" gateway; it is deliberately omitted here so that no third-party
credential ships with this data-availability package. `parse_sse_content` is
retained as a utility.
"""
from __future__ import annotations
import json
import time
import urllib.request

OLLAMA_URL = "http://localhost:11434/api/chat"


def parse_sse_content(raw: str) -> str:
    """Accumulate assistant text from an OpenAI-style SSE stream."""
    out = []
    for line in raw.splitlines():
        line = line.strip()
        if not line.startswith("data:"):
            continue
        payload = line[len("data:"):].strip()
        if payload == "[DONE]":
            break
        try:
            chunk = json.loads(payload)
        except json.JSONDecodeError:
            continue
        for ch in chunk.get("choices", []):
            piece = (ch.get("delta") or {}).get("content")
            if piece:
                out.append(piece)
    return "".join(out)


def _post(url, payload, headers, timeout):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(), headers=headers, method="POST"
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode()


def call_ollama(model, messages, temperature=0.3, seed=7, num_predict=4096, timeout=600):
    body = _post(
        OLLAMA_URL,
        {
            "model": model,
            "messages": messages,
            "stream": False,
            "think": False,
            "options": {"temperature": temperature, "seed": seed, "num_predict": num_predict},
        },
        {"Content-Type": "application/json"},
        timeout,
    )
    return json.loads(body).get("message", {}).get("content", "")


def call(channel, model, messages, temperature=0.3, seed=7, retries=4):
    """Dispatch to an HTTP channel with backoff. Returns assistant text.

    Ollama-cloud endpoints rate-limit aggressively (HTTP 429); the backoff is
    lengthened accordingly (5, 10, 15, 20 s).
    """
    last = None
    for attempt in range(retries + 1):
        try:
            if channel == "ollama":
                return call_ollama(model, messages, temperature, seed)
            raise ValueError(f"channel {channel!r} is not HTTP-callable here")
        except Exception as e:  # noqa: BLE001 - want resilient retry on any transport error
            last = e
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"call failed for {channel}:{model}: {last}")
