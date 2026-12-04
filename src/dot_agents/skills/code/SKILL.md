---
name: code
description: Fetch domain knowledge from the code knowledge base (laws, language rules, workflow guides) before starting non-trivial coding work. Use when implementing a new file/function/feature, refactoring, making a design or architecture decision, choosing a language idiom, writing tests, or addressing PR review comments. Skip for one-line edits, typo fixes, comment tweaks, pure file reads, or trivial exploration without changes. Auto-triggers on substantive coding tasks; the user can also invoke explicitly by saying "fetch knowledge" or "consult the KB".
---

# Code Knowledge

You have on-demand access to the **code knowledge base** at `~/.agents/knowledge/code/`. Fetch as the task unfolds — do NOT front-load everything. ⊥ Read from `~/.agents/knowledge/write/` — that's the writing KB, owned by the `write` skill.

## Trigger Discipline

Before fetching, confirm the work is substantive enough to pay the KB-traversal tax:

| Substantive — fetch | Trivial — skip |
|---------------------|----------------|
| New module, file, or function | Renaming a single variable |
| Refactor touching 3+ files | Fixing a typo or comment |
| Architecture / design decision | Removing dead imports |
| Choosing language idiom or pattern | Reverting a one-line change |
| Writing or restructuring tests | Updating a string literal |
| Responding to PR review comments | Pure code reading / answering "what does this do?" |
| Resolving a non-obvious bug | Re-running a command |

If the task is trivial, skip the fetch entirely. Do not narrate. Do not explain.

## Knowledge Base Structure

- **Leaves** — atomic `.md` files, one per entry. Each has frontmatter with `slug`, `categories` (list), `priority` (1-5), `description`, `applies_when`, `related`.
- **`qmd` collections** (index `dotagents`, exposed via the `qmd_kb` MCP server and `qmd --index dotagents`):
  - `code` — language-agnostic laws, architecture, design, UX, testing, style, quality, planning, teams, scale, decisions, PRs, communication (excludes MOCs and language guides so unrelated language docs never pollute results).
  - `languages` (`includeByDefault: false`) — per-language guides: `writing-front-end`, `writing-react-hooks`, `writing-react-native`, `writing-python`, `writing-rust`, `writing-cpp`, `designing-testable-cpp-robotics`, `writing-elixir`, `writing-java`, `writing-kotlin`, `writing-ruby`, `writing-rails`.
- **Category MOCs & Top-level index** — `index.md` and `<category>.md` files remain on disk as fallback navigation when `qmd` is unavailable.

## Flow

### Primary: Search with `qmd`

1. **Query general principles in `code`** using the `qmd_kb` MCP `query` tool (preferred, warm models) or `qmd --index dotagents query -c code` CLI:
   - If `qmd_kb` is deferred behind `ToolSearch` (e.g., in Claude Code), load it first with `ToolSearch` (`"qmd_kb"`) instead of falling back to the slower cold CLI.
   - **Never send a bare `query` string** — always write a structured query (`intent` + `searches` with `lex` and `vec`). Bare queries trigger local query expansion (3× slower) and drop precision.
   - **One concern per query:** when a task spans distinct areas (e.g., UX + backward-compatible schema, or architecture + testing), run 2–3 focused parallel queries instead of combining them into one.
   - **Keep each `lex` query to 2–3 words:** BM25 `AND`s every word in a single `lex` string, so 6+ words return 0 lexical hits. Use 2 short `lex` entries in `searches` instead of one long keyword list.
   - Example MCP `query` payload:
     ```json
     {
       "intent": "Find principles for temporary feature flag rollouts that stay easy to delete",
       "searches": [
         { "type": "lex", "query": "feature flag" },
         { "type": "lex", "query": "gradual rollout" },
         { "type": "vec", "query": "runtime flag guarding gradual rollout without accumulating debt" }
       ],
       "collections": ["code"],
       "limit": 8
     }
     ```
   - CLI equivalent when MCP is unavailable:
     ```bash
     qmd --index dotagents query -c code $'intent: ...\nlex: feature flag\nlex: gradual rollout\nvec: ...' -n 8
     ```
   - For exact 1–2 word lookups when speed matters, `qmd --index dotagents search "<term>" -c code` runs pure BM25 with no model overhead.
2. **Always fetch language-specific rules separately** when writing or reviewing code in a supported language:
   - Read the matching guide directly (e.g., `~/.agents/knowledge/code/writing-front-end.md` + `writing-react-hooks.md` for TypeScript/React, `writing-python.md` for Python, `writing-rust.md` for Rust), or run a targeted `qmd_kb` query scoped to `collections: ["languages"]` naming the language to jump to the relevant section (e.g., `get` with line range `writing-front-end.md:120:60`).
   - Never ask `collections: ["code"]` about language- or framework-specific syntax (React, CSS, TypeScript, Python); it only holds language-agnostic leaves.
   - When writing or changing tests, also include `writing-tests.md` (or run a focused testing query).
3. **Read 3-7 selected leaves via `Read`** (`~/.agents/knowledge/code/<slug>.md`) before making decisions — snippets are leads, not the full entry, and `Read` keeps fetch stats (`fetches.jsonl`) accurate. Follow `related:` slugs when adjacent entries strengthen reasoning.
4. **Re-fetch as task shape shifts** — different subtasks need different entries. Knowledge is cheap to re-read.

### Fallback (when `qmd` is unavailable)

1. Read `~/.agents/knowledge/code/index.md` to see available territories.
2. Pick 1-2 relevant category MOCs:
   - Task territories: `architecture`, `design`, `teams`, `planning`, `quality`, `scale`, `decisions`
   - UX & Design: `ux`
   - Languages: `languages`
   - Cross-cutting: `testing`, `prs`, `style`, `communication`
3. Pick 3-7 leaves by description + `applies_when` match (prefer priority 1 unless task needs niche entries) and read them via `Read`.

## Audit Trail (MANDATORY)

Before each Read of a knowledge file, state in one line WHAT you're fetching and WHY. Use the exact `KB:` prefix so the user can scan for these lines.

Format:
- `KB: feature-toggles.md (p3) — guarding single-org rollout so it is easy to rip out`
- `KB: conways-law.md (p1) — applying to team-vs-module split`
- `KB: writing-front-end.md (p1) — TypeScript/React conventions for this component`

Rules:
- One line per Read, immediately before the tool call.
- Always include the priority tag for leaf files (not MOCs).
- State the reason in terms of THIS task, not the general topic of the entry.
- Do NOT narrate non-knowledge Reads (source code, configs, etc.) — only files under `~/.agents/knowledge/code/`.

This audit trail lets the user pause you if the wrong knowledge is entering context.

## Priority

- **1** — foundational/universal (Conway, DRY, KISS, coding-style, chatting-with-user-about-code)
- **2** — widely applicable within a category
- **3** — situationally important
- **4** — niche
- **5** — narrow applicability

Default to higher priority unless the task specifically needs niche entries.

## Execution

Query `qmd_kb` (`collections: ["code"]`) with structured `intent`/`lex`/`vec`. Fetch matching language guide(s) separately if writing code. Read 3-7 leaves via `Read` with `KB:` lines. Apply. Iterate.
