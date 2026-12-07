#!/usr/bin/env python3
"""Test a regex against must-match and must-not-match examples."""
import argparse
import re
import sys
import time

FLAG_MAP = {"i": re.IGNORECASE, "m": re.MULTILINE, "s": re.DOTALL, "x": re.VERBOSE, "a": re.ASCII}


def compile_pattern(pattern, flags=""):
    value = 0
    for ch in flags:
        if ch not in FLAG_MAP:
            raise ValueError(f"unknown flag {ch!r}; use any of {''.join(FLAG_MAP)}")
        value |= FLAG_MAP[ch]
    return re.compile(pattern, value)


def check(rx, must_match, must_not, fullmatch=False):
    fn = rx.fullmatch if fullmatch else rx.search
    results = []
    for s in must_match:
        m = fn(s)
        results.append(("match", s, bool(m), m.groupdict() if m and m.groupdict() else (m.groups() if m else ())))
    for s in must_not:
        m = fn(s)
        results.append(("no-match", s, not m, ()))
    return results


def stress(rx, length, fullmatch=False):
    probe = "a" * length + "!"
    start = time.perf_counter()
    (rx.fullmatch if fullmatch else rx.search)(probe)
    return time.perf_counter() - start


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pattern")
    ap.add_argument("--match", nargs="*", default=[])
    ap.add_argument("--no-match", nargs="*", default=[])
    ap.add_argument("--flags", default="")
    ap.add_argument("--fullmatch", action="store_true")
    ap.add_argument("--stress", type=int, default=0, help="time a long non-matching probe of this length")
    a = ap.parse_args(argv)
    try:
        rx = compile_pattern(a.pattern, a.flags)
    except (re.error, ValueError) as e:
        print(f"INVALID PATTERN: {e}")
        return 2
    failures = 0
    for kind, s, ok, groups in check(rx, a.match, a.no_match, a.fullmatch):
        failures += not ok
        extra = f"  groups={groups}" if groups else ""
        print(f"{'PASS' if ok else 'FAIL'}  [{kind}] {s!r}{extra}")
    if a.stress:
        secs = stress(rx, a.stress, a.fullmatch)
        print(f"stress: {a.stress} chars in {secs:.4f}s{'  (SLOW - check for backtracking)' if secs > 0.5 else ''}")
    print(f"{failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
