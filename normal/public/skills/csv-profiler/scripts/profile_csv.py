#!/usr/bin/env python3
"""Profile a CSV file using only the Python standard library."""
import argparse
import csv
import json
import re
import sys
from collections import Counter
from datetime import datetime

NULLS = {"", "null", "none", "na", "n/a", "nan", "-"}
BOOLS = {"true", "false", "yes", "no"}
DATE_FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%m/%d/%Y", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S")
INT_RE = re.compile(r"^[+-]?\d+$")
LEADING_ZERO_RE = re.compile(r"^[+-]?0\d")
FLOAT_RE = re.compile(r"^[+-]?(\d+\.\d*|\.\d+|\d+)([eE][+-]?\d+)?$")


def classify(value: str) -> str:
    v = value.strip()
    if v.lower() in NULLS:
        return "null"
    if INT_RE.match(v.replace(",", "")):
        return "integer"
    if FLOAT_RE.match(v.replace(",", "")):
        return "float"
    if v.lower() in BOOLS:
        return "boolean"
    for fmt in DATE_FORMATS:
        try:
            datetime.strptime(v, fmt)
            return "date"
        except ValueError:
            pass
    return "string"


def to_number(v: str) -> float:
    return float(v.strip().replace(",", ""))


def profile_rows(header, rows, sampled=False):
    cols = []
    total = len(rows)
    dup_headers = [h for h, c in Counter(header).items() if c > 1]
    for i, name in enumerate(header):
        values = [r[i] if i < len(r) else "" for r in rows]
        kinds = Counter(classify(v) for v in values)
        nulls = kinds.pop("null", 0)
        non_null = total - nulls
        if not kinds:
            ctype = "empty"
        else:
            ctype, top_count = kinds.most_common(1)[0]
            if ctype == "integer" and kinds.get("float"):
                ctype = "float"
        present = [v for v in values if v.strip().lower() not in NULLS]
        leading_zero = ctype == "integer" and any(LEADING_ZERO_RE.match(v.strip()) for v in present)
        distinct = len(set(v.strip() for v in present))
        col = {"name": name, "type": ctype, "nulls": nulls,
               "null_pct": round(100 * nulls / total, 2) if total else 0.0,
               "distinct": distinct,
               "top_values": Counter(v.strip() for v in present).most_common(5),
               "warnings": []}
        if leading_zero:
            ctype = col["type"] = "string"
            col["warnings"].append("numeric codes with leading zeros (zip, ID) - kept as text")
        if ctype in ("integer", "float"):
            nums = []
            for v in present:
                try:
                    nums.append(to_number(v))
                except ValueError:
                    pass
            if nums:
                lo, hi = min(nums), max(nums)
                if ctype == "integer":
                    lo, hi = int(lo), int(hi)
                col["min"], col["max"] = lo, hi
                col["mean"] = round(sum(nums) / len(nums), 4)
        if ctype == "date":
            col["min"], col["max"] = min(v.strip() for v in present), max(v.strip() for v in present)
        main = kinds.get(ctype, 0) + (kinds.get("integer", 0) if ctype == "float" else 0)
        if leading_zero:
            main = non_null
        if non_null and main < non_null:
            others = {k: c for k, c in kinds.items() if k != ctype and not (ctype == "float" and k == "integer")}
            if others:
                col["warnings"].append(f"mixed types: {others}")
        if any(v != v.strip() for v in present):
            col["warnings"].append("leading/trailing whitespace")
        if non_null and distinct == 1 and total > 1:
            col["warnings"].append("constant column")
        if total > 20 and distinct == non_null and ctype in ("string", "integer"):
            col["warnings"].append("all values unique (likely an ID)")
        if name in dup_headers:
            col["warnings"].append("duplicate header name")
        cols.append(col)
    return {"rows": total, "columns": len(header), "sampled": sampled, "profile": cols}


def profile_file(path, delimiter=None, max_rows=None):
    with open(path, newline="", encoding="utf-8-sig") as f:
        sample = f.read(65536)
        f.seek(0)
        if delimiter is None:
            try:
                delimiter = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
            except csv.Error:
                delimiter = ","
        reader = csv.reader(f, delimiter=delimiter)
        header = next(reader, [])
        rows, sampled = [], False
        for row in reader:
            if max_rows and len(rows) >= max_rows:
                sampled = True
                break
            rows.append(row)
    return profile_rows(header, rows, sampled)


def to_markdown(result) -> str:
    out = [f"Rows: {result['rows']}{' (sampled)' if result['sampled'] else ''} | Columns: {result['columns']}", "",
           "| column | type | nulls | distinct | min | max | top values | warnings |",
           "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for c in result["profile"]:
        top = ", ".join(f"{v} ({n})" for v, n in c["top_values"][:3])
        out.append(f"| {c['name']} | {c['type']} | {c['nulls']} ({c['null_pct']}%) | {c['distinct']} | "
                   f"{c.get('min', '')} | {c.get('max', '')} | {top} | {'; '.join(c['warnings'])} |")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path")
    ap.add_argument("--delimiter")
    ap.add_argument("--max-rows", type=int)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    result = profile_file(a.path, a.delimiter, a.max_rows)
    print(json.dumps(result, indent=2, default=str) if a.json else to_markdown(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
