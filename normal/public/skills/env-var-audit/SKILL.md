---
name: env-var-audit
description: Find every environment variable the code reads and compare it with .env.example and docs - missing, undocumented and unused variables. Use when onboarding to a repo, before a deploy, when "works on my machine" config bugs appear, or when the user asks which env vars are needed.
license: MIT
compatibility: Requires Python 3.9+ (standard library only).
---

# Environment variable audit

## Run

```bash
python3 scripts/env_audit.py .                       # scan repo, compare with .env.example
python3 scripts/env_audit.py src --example .env.sample --json
```

The script scans source files (Python, JS/TS, Go, Ruby, Rust, PHP, shell, Dockerfiles, docker-compose and GitHub Actions YAML) for common access patterns such as `os.environ["X"]`, `os.getenv("X")`, `process.env.X`, `import.meta.env.X`, `os.Getenv("X")`, `ENV["X"]`, `env::var("X")`, `getenv('X')` and `${X}`. It skips `node_modules`, `.git`, virtualenvs and build folders. It never reads `.env` itself, only the example file you point it at.

Output has three lists:

- **missing_from_example** - used in code but not in the example file. New developers will hit these.
- **unused_in_code** - in the example file but never read. Possibly dead config.
- **used** - every variable with the files that read it.

## Then

1. Read the code around each missing variable to find out whether it is required, its default, and what it does.
2. Propose additions to `.env.example` with safe placeholder values (never real secrets) and a one-line comment each.
3. For unused variables, check deploy configs and infrastructure code before suggesting removal - they may be read by something outside this repo.
4. Variables read dynamically (`os.environ[name]`) cannot be found by pattern matching; mention that the list may be incomplete if you see such code.
