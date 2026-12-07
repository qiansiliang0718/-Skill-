---
name: secret-scan
description: Scan files or a git diff for leaked secrets - API keys, private keys, tokens, passwords in URLs - before committing or publishing. Use before a commit, push, release or making a repo public, or when the user asks whether anything sensitive is in the code.
license: MIT
compatibility: Requires Python 3.9+ (standard library only). git is optional, for --staged.
---

# Secret scan

A fast, dependency-free first pass. It does not replace a dedicated scanner such as gitleaks or trufflehog in CI, and it cannot see secrets that were committed and later deleted (they are still in git history).

## Run

```bash
python3 scripts/scan_secrets.py .                 # whole tree
python3 scripts/scan_secrets.py --staged          # only what is about to be committed
python3 scripts/scan_secrets.py src config --json
```

Exit code is `1` when findings exist, so it works as a pre-commit check. Matches are printed **redacted** (first 4 characters only) so the scan itself does not leak the secret into logs or the conversation.

Detects: AWS access key IDs, GitHub tokens (`ghp_`, `gho_`, `ghu_`, `ghs_`, `ghr_`, `github_pat_`), Slack tokens, Stripe live keys, Google API keys, OpenAI-style `sk-` keys, Anthropic `sk-ant-` keys, private key blocks, JWTs, credentials in URLs (`scheme://user:pass@host`), and generic `password = "..."` / `api_key: ...` assignments with long literal values.

## When something is found

1. Do **not** print the full secret back to the user.
2. Tell the user the file, line and type of secret.
3. If it is real and was ever committed or pushed: it must be **rotated** at the provider first. Removing it from the code is not enough.
4. Replace the value with an environment variable or secret-manager lookup, and add a placeholder to `.env.example`.
5. Add an ignore for test fixtures with fake values by putting `secret-scan: allow` in a comment on that line.
