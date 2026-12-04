---
name: knowledge-stats
description: Report fetch frequency and qmd retrieval analytics for the shared knowledge base from PostToolUse hook logs at ~/.agents/knowledge/.stats/qmd_events.jsonl and ~/.agents/knowledge/<domain>/.stats/fetches.jsonl. Use when reviewing qmd adoption, MOC fallback rates, or which leaves are read most/least. Read-only.
---

# Knowledge Stats

## Purpose

Aggregates cross-runtime `PostToolUse` hook logs (Claude Code, Codex, and Antigravity) written by `~/.agents/scripts/log_kb_event.py`:

- `~/.agents/knowledge/.stats/qmd_events.jsonl` — `qmd_kb` MCP calls and `qmd --index dotagents` CLI calls (runtime, channel, tool, collections, structured vs. bare queries, errors).
- `~/.agents/knowledge/<domain>/.stats/fetches.jsonl` — leaf and MOC reads (across `Read`/`read_file`, `Bash`/`run_command`, and `qmd get`).

Read-only — never edits priorities or knowledge files.

## When to Use

- User asks how `qmd` retrieval is doing (`qmd` vs. MOC fallback rate, errors, query quality)
- User asks for knowledge fetch stats / metrics / "what gets fetched most"
- Periodic review to inform manual priority bumps, demotions, or never-fetched pruning

## Inputs

Optional arguments:
- `[domain]` — `qmd`, `code`, `write`, or omitted (report `qmd` analytics followed by `code` and `write`).
- `[--since YYYY-MM-DD]` — filter stats to a date window (e.g., since the `qmd` rollout).

## Method

Run the shared stats script:

```bash
python3 ~/.agents/scripts/kb_stats.py [qmd|code|write] [--since YYYY-MM-DD]
```

Present the output directly without modifying any files.

## Rules

- Do NOT recommend priority changes unless asked. The user reads the stats and decides.
- Do NOT edit any files. Report only.
- If a log is missing or empty, state that plainly and continue with the remaining sections.
- Truncate leaf tables to top 20 by default; mention total leaf count.
