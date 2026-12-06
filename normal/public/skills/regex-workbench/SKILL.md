---
name: regex-workbench
description: Build, explain and test a regular expression against examples that must match and must not match, before it goes into code. Use when the user asks for a regex, a regex is failing, or a pattern needs to be explained or ported between languages.
license: MIT
compatibility: Requires Python 3.9+ (standard library only). Tests use Python's re module.
---

# Regex workbench

Never hand over an untested regex. Write the examples first, then the pattern, then prove it.

## Workflow

1. **Collect examples.** At least 5 strings that must match and 5 that must not, including edge cases (empty string, extra whitespace, unicode, the longest realistic input). Ask the user for real samples if possible.
2. **Write the pattern.** Prefer readable over clever: anchors (`^...$` or `\b`), explicit character classes, non-greedy only when needed, named groups for anything you extract.
3. **Test it** with the bundled script:

   ```bash
   python3 scripts/regex_check.py '^(?P<year>\d{4})-(?P<month>0[1-9]|1[0-2])-(?P<day>0[1-9]|[12]\d|3[01])$' \
     --match 2026-12-01 1999-01-31 \
     --no-match 2026-13-01 26-12-01 "2026-12-01 " ""
   ```

   It prints PASS/FAIL per example, the captured groups, and exits non-zero on any failure. Add `--flags i` for case-insensitive, `--flags m` for multiline, `--fullmatch` to require the whole string.
4. **Explain it** token by token in a short table for the user.
5. **Port it** if needed. Mention dialect differences that bite:
   - JavaScript: named groups are `(?<name>...)`, no possessive quantifiers or atomic groups in older engines, use the `u` flag for unicode; `\d` is ASCII-only unless `v`/`u` semantics apply to properties.
   - Go (RE2): no backreferences or lookarounds.
   - POSIX grep/sed: use `grep -E` for `+ ? |`, no `\d` (use `[0-9]`).
   - Python: `re.fullmatch` vs `re.match` vs `re.search` matters.

## Safety

Watch for catastrophic backtracking: nested quantifiers like `(a+)+`, `(.*)*`, or alternations that overlap (`(a|aa)+`) on untrusted input. If the pattern will see user input, keep quantifiers unambiguous or use a linear-time engine (RE2). Test with a long non-matching string (`--stress 50000`) to check it returns quickly.

Some jobs should not be regexes: parsing HTML, JSON, full email RFC validation, or dates with calendar rules. Say so and suggest a parser.
