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


# Top-level keys a complete reply must have, by round.
EXPECTED_KEYS = {1: ("additions",), 2: ("dimensions",), 3: ("dimensions",)}


def extract_json(text: str, required=()) -> Optional[dict]:
    """Return the first JSON object in *text* that has every key in *required*, or None.

    A reply cut off by the output limit has no parseable outer object, only complete inner
    ones. Pass `required` so that such a fragment is rejected, not mistaken for the reply.
    """
    if not text:
        return None
    m = _FENCE.search(text)
    for candidate in (m.group(1) if m else None, _first_balanced_object(text)):
        if not candidate:
            continue
        try:
            obj = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if all(k in obj for k in required):
            return obj
    return None


def repair_truncated(text: str) -> Optional[dict]:
    """Recover the complete elements of a reply that was cut off mid-object.

    Everything after the last closed object or list is dropped and the brackets still open
    are closed; no content is invented.
    """
    start = text.find("{") if text else -1
    if start == -1:
        return None
    closers, cut, tail = [], None, ""
    in_str = esc = False
    for i in range(start, len(text)):
        ch = text[i]
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch in "{[":
            closers.append("}" if ch == "{" else "]")
        elif ch in "}]":
            closers.pop()
            cut, tail = i + 1, "".join(reversed(closers))
            if not closers:
                break
    return json.loads(text[start:cut] + tail) if cut else None


def validate_ratings(obj: dict, required_ids, lo: int = 1, hi: int = 4,
                     key: str = "criteria") -> None:
    """Validate a rating object in place; raise ValueError on any problem.

    Inherited from the source harness and its scales; not used in this study, where
    analyze.collect() range-checks importance, clarity and distinctiveness itself.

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
