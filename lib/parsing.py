"""Extract and validate the JSON objects panelists return.

Models are asked to emit a single fenced ```json block, but not all comply,
so extract_json() falls back to scanning for the first balanced top-level
object (string-aware, so braces inside string values do not confuse it).
"""
from __future__ import annotations
import json
import re
from typing import Optional

_FENCE = re.compile(r"```(?:json)?\s*(\{.*\})\s*```", re.DOTALL | re.IGNORECASE)


def _first_balanced_object(text: str) -> Optional[str]:
    start = text.find("{")
    while start != -1:
        depth = 0
        in_str = False
        esc = False
        for i in range(start, len(text)):
            ch = text[i]
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
                continue
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return text[start:i + 1]
        start = text.find("{", start + 1)
    return None


def extract_json(text: str) -> Optional[dict]:
    """Return the first JSON object in *text*, or None if none parses."""
    if not text:
        return None
    m = _FENCE.search(text)
    if m:
        try:
            return json.loads(m.group(1))
        except json.JSONDecodeError:
            pass
    candidate = _first_balanced_object(text)
    if candidate:
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            return None
    return None


def validate_ratings(obj: dict, required_ids, lo: int = 1, hi: int = 4,
                     key: str = "criteria") -> None:
    """Validate a rating object in place; raise ValueError on any problem.

    Requires obj[key] to be a list of {id, relevance, clarity, feasibility}
    covering every id in required_ids, each score an int in [lo, hi].
    """
    items = obj.get(key)
    if not isinstance(items, list):
        raise ValueError(f"missing or non-list '{key}'")
    seen = {}
    for it in items:
        if not isinstance(it, dict) or "id" not in it:
            raise ValueError(f"malformed item in '{key}': {it!r}")
        for dim in ("relevance", "clarity", "feasibility"):
            v = it.get(dim)
            if not isinstance(v, int) or isinstance(v, bool) or not (lo <= v <= hi):
                raise ValueError(f"{it['id']}.{dim} = {v!r} out of range [{lo},{hi}]")
        seen[it["id"]] = it
    missing = [i for i in required_ids if i not in seen]
    if missing:
        raise ValueError(f"missing ratings for ids: {missing}")
