"""Dry-run an explicit leaf-to-leaf harness configuration migration."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "ConfigRouteFolio"
TAGLINE = "Dry-run an explicit leaf-to-leaf harness configuration migration."


def _pointer(s):
    import re

    if not isinstance(s, str) or not s.startswith("/") or re.search(r"~(?![01])", s):
        raise ValueError("invalid JSON Pointer")
    if s.count("/") > 60:
        raise ValueError("pointer depth limit")
    return [part.replace("~1", "/").replace("~0", "~") for part in s[1:].split("/")]


def _exceptions(data, leaves, used, targets, errors):
    """Keep explicit retirements and destination defaults separate from mappings."""
    retired = data.get("retire", {})
    defaults = data.get("defaults", {})
    if not isinstance(retired, dict) or not isinstance(defaults, dict):
        raise ValueError("retire and defaults must be objects")
    audit = {"retired": {}, "defaulted": []}
    for name, reason in sorted(retired.items()):
        _pointer(name)
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("retired leaves need a reason")
        if name not in leaves:
            errors.append({"from": name, "reason": "unknown_retirement"})
        elif name in used:
            errors.append({"from": name, "reason": "mapped_and_retired"})
        else:
            audit["retired"][name] = reason
    for name, value in sorted(defaults.items()):
        _pointer(name)
        if isinstance(value, dict) and value:
            raise ValueError("defaults must target leaves")
        if name not in targets:
            targets[name] = value
            audit["defaulted"].append(name)
    return audit


def analyze(data, base_dir):
    def pointer(p, k):
        return p + "/" + k.replace("~", "~0").replace("/", "~1")

    def flatten(v, p, out, depth):
        if depth > 60:
            raise ValueError("depth limit")
        if isinstance(v, dict) and v:
            for k, x in sorted(v.items()):
                flatten(x, pointer(p, k), out, depth + 1)
        else:
            out[p] = v

    source = data["source"]
    if not isinstance(source, dict) or not source:
        raise ValueError("need source object")
    leaves = {}
    flatten(source, "", leaves, 0)
    required = data.get("required", [])
    if not isinstance(required, list):
        raise ValueError("invalid required")
    for p in required:
        _pointer(p)
    seen = set()
    targets = {}
    errors = []
    used = set()
    for r in rows(data, "mappings"):
        a = r["from"]
        b = r["to"]
        _pointer(a)
        _pointer(b)
        if a in seen:
            errors.append({"from": a, "to": b, "reason": "duplicate_source"})
            continue
        seen.add(a)
        if a not in leaves:
            errors.append({"from": a, "to": b, "reason": "unknown_source"})
            continue
        if b in targets:
            errors.append({"from": a, "to": b, "reason": "target_collision"})
            continue
        targets[b] = leaves[a]
        used.add(a)
    mapped = len(targets)
    audit = _exceptions(data, leaves, used, targets, errors)
    layout = {}
    for p, v in sorted(targets.items()):
        path = _pointer(p)
        node = layout
        if any(
            pointer_prefix in targets
            for pointer_prefix in [
                "/" + "/".join(p[1:].split("/")[:i]) for i in range(1, len(path))
            ]
        ):
            errors.append({"to": p, "reason": "target_prefix_collision"})
            continue
        for k in path[:-1]:
            node = node.setdefault(k, {})
        node[path[-1]] = v
    missing = sorted(set(required) - targets.keys())
    omitted = sorted(leaves.keys() - used - audit["retired"].keys())
    ok = not (errors or missing or omitted)
    result = report(
        ok,
        {
            "source_leaves": len(leaves),
            "mapped_leaves": mapped,
            "errors": len(errors),
            "omitted": len(omitted),
            "required_missing": len(missing),
        },
        {
            "preview": layout if ok else None,
            "errors": errors,
            "omitted": omitted,
            "required_missing": missing,
        },
    )

    if "retire" in data or "defaults" in data:
        result["details"].update(audit)
        result["summary"].update(retired=len(audit["retired"]), defaulted=len(audit["defaulted"]))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, OverflowError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
