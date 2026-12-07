#!/usr/bin/env python3
"""List environment variables used in code and compare with an example env file."""
import argparse
import json
import os
import re
import sys

PATTERNS = [
    r"os\.environ\[\s*['\"]([A-Z][A-Z0-9_]*)['\"]\s*\]",
    r"os\.environ\.get\(\s*['\"]([A-Z][A-Z0-9_]*)['\"]",
    r"os\.getenv\(\s*['\"]([A-Z][A-Z0-9_]*)['\"]",
    r"process\.env\.([A-Z][A-Z0-9_]*)",
    r"process\.env\[\s*['\"]([A-Z][A-Z0-9_]*)['\"]\s*\]",
    r"import\.meta\.env\.([A-Z][A-Z0-9_]*)",
    r"os\.(?:Getenv|LookupEnv)\(\s*\"([A-Z][A-Z0-9_]*)\"",
    r"ENV\[\s*['\"]([A-Z][A-Z0-9_]*)['\"]\s*\]",
    r"ENV\.fetch\(\s*['\"]([A-Z][A-Z0-9_]*)['\"]",
    r"env::var\(\s*\"([A-Z][A-Z0-9_]*)\"",
    r"getenv\(\s*['\"]([A-Z][A-Z0-9_]*)['\"]",
    r"\$\{([A-Z][A-Z0-9_]*)(?::?[-?=][^}]*)?\}",
    r"\$\{\{\s*(?:env|secrets|vars)\.([A-Z][A-Z0-9_]*)\s*\}\}",
]
COMPILED = [re.compile(p) for p in PATTERNS]
EXTS = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".go", ".rb", ".rs", ".php",
        ".sh", ".bash", ".zsh", ".yml", ".yaml", ".toml", ".vue", ".svelte"}
NAMES = {"Dockerfile", "docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml", "Makefile"}
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "env", "__pycache__", "dist", "build", ".next",
             "target", "vendor", ".tox", ".mypy_cache", "coverage"}
IGNORE = {"HOME", "PATH", "PWD", "USER", "SHELL", "TERM", "LANG", "TMPDIR", "CI", "GITHUB_TOKEN",
          "GITHUB_WORKSPACE", "GITHUB_SHA", "GITHUB_REF", "RUNNER_OS"}


def scan_text(text):
    found = set()
    for rx in COMPILED:
        found.update(rx.findall(text))
    return found


def scan_tree(root):
    used = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if fn.startswith(".env"):
                continue
            if os.path.splitext(fn)[1] not in EXTS and fn not in NAMES:
                continue
            path = os.path.join(dirpath, fn)
            try:
                with open(path, encoding="utf-8", errors="ignore") as f:
                    names = scan_text(f.read())
            except OSError:
                continue
            for n in names - IGNORE:
                used.setdefault(n, []).append(os.path.relpath(path, root))
    return used


def parse_example(path):
    names = set()
    if not path or not os.path.exists(path):
        return names
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[7:]
            key = line.split("=", 1)[0].strip()
            if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
                names.add(key)
    return names


def audit(root, example=None):
    if example is None:
        for cand in (".env.example", ".env.sample", ".env.template", "example.env"):
            p = os.path.join(root, cand)
            if os.path.exists(p):
                example = p
                break
    used = scan_tree(root)
    documented = parse_example(example)
    return {
        "example_file": example,
        "missing_from_example": sorted(set(used) - documented),
        "unused_in_code": sorted(documented - set(used)),
        "used": {k: sorted(v) for k, v in sorted(used.items())},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--example")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    r = audit(a.root, a.example)
    if a.json:
        print(json.dumps(r, indent=2))
        return 0
    print(f"Example file: {r['example_file'] or '(none found)'}")
    print("\nMissing from example:")
    for n in r["missing_from_example"]:
        print(f"  {n}  <- {', '.join(r['used'][n][:3])}")
    print("\nIn example but unused in code:")
    for n in r["unused_in_code"]:
        print(f"  {n}")
    print(f"\n{len(r['used'])} variables used in code.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
