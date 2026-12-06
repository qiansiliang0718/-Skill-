#!/usr/bin/env python3
"""Infer a JSON Schema (2020-12) from sample JSON documents (stdlib only)."""
import argparse
import json
import re
import sys

FORMATS = [
    ("date-time", re.compile(r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:?\d{2})?$")),
    ("date", re.compile(r"^\d{4}-\d{2}-\d{2}$")),
    ("uuid", re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")),
    ("email", re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")),
    ("uri", re.compile(r"^https?://\S+$")),
]


def type_of(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    return "object"


def infer(value):
    t = type_of(value)
    schema = {"type": t}
    if t == "string":
        for name, rx in FORMATS:
            if rx.match(value):
                schema["format"] = name
                break
    elif t == "object":
        schema["properties"] = {k: infer(v) for k, v in value.items()}
        schema["required"] = sorted(value.keys())
    elif t == "array":
        items = None
        for item in value:
            items = infer(item) if items is None else merge(items, infer(item))
        if items is not None:
            schema["items"] = items
    return schema


def _types(s):
    t = s.get("type", [])
    return set(t if isinstance(t, list) else [t])


def merge(a, b):
    types = _types(a) | _types(b)
    if {"integer", "number"} <= types:
        types.discard("integer")
    out = {}
    if "object" in types:
        pa, pb = a.get("properties", {}), b.get("properties", {})
        props = {}
        for key in pa.keys() | pb.keys():
            if key in pa and key in pb:
                props[key] = merge(pa[key], pb[key])
            else:
                props[key] = pa.get(key) or pb.get(key)
        out["properties"] = dict(sorted(props.items()))
        ra = set(a.get("required", [])) if "object" in _types(a) else set()
        rb = set(b.get("required", [])) if "object" in _types(b) else set()
        out["required"] = sorted(ra & rb)
    if "array" in types:
        ia, ib = a.get("items"), b.get("items")
        if ia and ib:
            out["items"] = merge(ia, ib)
        elif ia or ib:
            out["items"] = ia or ib
    fa, fb = a.get("format"), b.get("format")
    if fa and fa == fb:
        out["format"] = fa
    order = ["object", "array", "string", "number", "integer", "boolean", "null"]
    ordered = [t for t in order if t in types]
    out = {"type": ordered[0] if len(ordered) == 1 else ordered, **out}
    return out


def infer_many(docs, title=None, required=True):
    schema = None
    for doc in docs:
        s = infer(doc)
        schema = s if schema is None else merge(schema, s)
    schema = schema or {}
    if not required:
        _strip_required(schema)
    result = {"$schema": "https://json-schema.org/draft/2020-12/schema"}
    if title:
        result["title"] = title
    result.update(schema)
    return result


def _strip_required(s):
    s.pop("required", None)
    for p in s.get("properties", {}).values():
        _strip_required(p)
    if isinstance(s.get("items"), dict):
        _strip_required(s["items"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="+", help="JSON files, or - for stdin")
    ap.add_argument("--title")
    ap.add_argument("--no-required", action="store_true")
    a = ap.parse_args(argv)
    docs = []
    for f in a.files:
        docs.append(json.load(sys.stdin) if f == "-" else json.load(open(f, encoding="utf-8")))
    print(json.dumps(infer_many(docs, a.title, not a.no_required), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
