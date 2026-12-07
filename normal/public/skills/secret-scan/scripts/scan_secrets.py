#!/usr/bin/env python3
"""Dependency-free secret scanner. Prints redacted findings; exit 1 if any."""
import argparse
import json
import os
import re
import subprocess
import sys

RULES = [
    ("aws-access-key-id", r"\b(AKIA|ASIA)[0-9A-Z]{16}\b"),
    ("github-token", r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b"),
    ("github-fine-grained-pat", r"\bgithub_pat_[A-Za-z0-9_]{60,}\b"),
    ("slack-token", r"\bxox[abposr]-[A-Za-z0-9-]{10,}\b"),
    ("stripe-live-key", r"\b(sk|rk)_live_[A-Za-z0-9]{20,}\b"),
    ("google-api-key", r"\bAIza[0-9A-Za-z_\-]{35}\b"),
    ("anthropic-api-key", r"\bsk-ant-[A-Za-z0-9_\-]{20,}\b"),
    ("openai-style-key", r"\bsk-(?!ant-)(proj-)?[A-Za-z0-9_\-]{32,}\b"),
    ("private-key", r"-----BEGIN (RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY( BLOCK)?-----"),
    ("jwt", r"\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b"),
    ("credentials-in-url", r"\b[a-z][a-z0-9+.\-]*://[^\s/:@'\"]+:[^\s/@'\"]{3,}@[^\s'\"]+"),
    ("generic-secret-assignment",
     r"(?i)\b(password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token)\b\s*[:=]\s*['\"]([^'\"\s]{12,})['\"]"),
]
COMPILED = [(n, re.compile(p)) for n, p in RULES]
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".next", "target", "vendor"}
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".gz", ".woff", ".woff2",
            ".ttf", ".mp4", ".mp3", ".lock", ".min.js", ".svg"}
PLACEHOLDER = re.compile(r"(?i)(example|user:pass|username:password|placeholder|changeme|your[_-]|xxxx|dummy|fake|<[^>]+>|\*{4})")


def redact(s):
    return s[:4] + "..." + f"({len(s)} chars)"


def scan_line(line):
    if "secret-scan: allow" in line:
        return []
    hits = []
    for name, rx in COMPILED:
        for m in rx.finditer(line):
            value = m.group(m.lastindex) if name == "generic-secret-assignment" else m.group(0)
            if PLACEHOLDER.search(value):
                continue
            hits.append((name, value))
    return hits


def scan_text(text, path):
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for name, value in scan_line(line):
            findings.append({"file": path, "line": lineno, "rule": name, "match": redact(value)})
    return findings


def iter_files(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
            continue
        for dirpath, dirnames, filenames in os.walk(p):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in filenames:
                if any(fn.endswith(e) for e in SKIP_EXT):
                    continue
                yield os.path.join(dirpath, fn)


def scan_paths(paths):
    out = []
    for f in iter_files(paths):
        try:
            with open(f, encoding="utf-8", errors="strict") as fh:
                text = fh.read()
        except (UnicodeDecodeError, OSError):
            continue
        out.extend(scan_text(text, f))
    return out


def scan_staged():
    diff = subprocess.run(["git", "diff", "--cached", "-U0", "--no-color"],
                          capture_output=True, text=True, check=True).stdout
    findings, current, lineno = [], None, 0
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            current = line[6:]
        elif line.startswith("@@"):
            m = re.search(r"\+(\d+)", line)
            lineno = int(m.group(1)) if m else 0
        elif line.startswith("+") and not line.startswith("+++"):
            for name, value in scan_line(line[1:]):
                findings.append({"file": current, "line": lineno, "rule": name, "match": redact(value)})
            lineno += 1
    return findings


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="*", default=["."])
    ap.add_argument("--staged", action="store_true", help="scan staged git changes only")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    findings = scan_staged() if a.staged else scan_paths(a.paths)
    if a.json:
        print(json.dumps(findings, indent=2))
    else:
        for f in findings:
            print(f"{f['file']}:{f['line']}  {f['rule']}  {f['match']}")
        print(f"{len(findings)} potential secret(s) found." if findings else "No secrets found.")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
