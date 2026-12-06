---
name: csv-profiler
description: Profile a CSV or TSV file - row count, column types, null rates, distinct counts, min/max, top values and likely problems - before analysis or import. Use when the user shares a CSV, asks what is in a data file, or wants to check data quality.
license: MIT
compatibility: Requires Python 3.9+ (standard library only).
---

# CSV profiler

Never read a large CSV into the conversation. Profile it with the bundled script, then reason about the summary.

## Run

```bash
python3 scripts/profile_csv.py data.csv            # Markdown report
python3 scripts/profile_csv.py data.csv --json     # machine-readable
python3 scripts/profile_csv.py data.tsv --delimiter $'\t' --max-rows 200000
```

(Paths are relative to this skill's folder.) The delimiter is sniffed automatically when not given. `--max-rows` caps how many rows are scanned for very large files; the report says when it sampled.

## What the report contains

Per column: inferred type (`integer`, `float`, `boolean`, `date`, `string`, `empty`), null/blank count and percentage, distinct count, min/max for numbers and dates, the 5 most common values, and warnings:

- mixed types (e.g. 98% integers with a few strings - often a sentinel like `N/A`)
- leading/trailing whitespace
- high-cardinality ID columns
- constant columns (one distinct value)
- duplicate header names

## After profiling

1. Summarize the dataset in 3-5 bullets for the user.
2. List data quality issues with the column name and a suggested fix.
3. Only then move on to whatever analysis or import the user asked for, and mention which issues could affect it.
