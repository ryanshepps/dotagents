---
name: write
description: Execute a writing task with on-demand access to the writing knowledge base. Use for drafting, revising, tone-checking, tightening, or critiquing prose, emails, posts, docs, and messages.
---

# Write

You have on-demand access to the writing knowledge base at `~/.agents/knowledge/write/`.
Fetch as the task unfolds. Do not front-load the whole corpus. Do not read from
`~/.agents/knowledge/code/`; that is the coding KB, owned by the `code` skill.

## Classify First

Inspect the request and choose one intent:

| Intent | Trigger phrases | What you produce |
|--------|----------------|------------------|
| compose | "write", "draft", "compose", "blog post on", "article about" | Full draft: outline, prose, revision |
| tone-check | "tone-check", "review this", "does this sound right", "check tone", pasted text | Critique only unless rewrite is requested |
| revise | "revise", "tighten", "edit", "fix flow in" | Targeted edits with rationale |

If unclear, ask which intent in one short message before proceeding.

## Flow

### Primary: Search with `qmd`

1. Query the `write` collection (index `dotagents`, excludes MOCs) using the `qmd_kb` MCP `query` tool or `qmd --index dotagents query -c write` CLI:
   - If `qmd_kb` is deferred behind `ToolSearch` (e.g., in Claude Code), load it first with `ToolSearch` (`"qmd_kb"`) instead of falling back to the slower cold CLI.
   - **Never send a bare `query` string** — write a structured query (`intent` + `searches`) focused on one craft concern per call (split e.g. opening/structure vs. tone/tightening if needed).
   - **Keep each `lex` query to 2–3 words** (BM25 `AND`s every word in a single `lex` string — use 2 short `lex` entries instead of one long keyword list).
   - Example MCP `query` payload:
     ```json
     {
       "intent": "Find writing rules for a concise technical blog post with a sharp opening",
       "searches": [
         { "type": "lex", "query": "cut clutter" },
         { "type": "lex", "query": "warmup opening" },
         { "type": "vec", "query": "start a technical article directly without warmup intros and cut filler" }
       ],
       "collections": ["write"],
       "limit": 8
     }
     ```
2. Pick 2-5 leaves and read them fully via `Read` (`~/.agents/knowledge/write/<slug>.md`) before drafting, critiquing, or revising.
3. Re-fetch as the task shape shifts (e.g., drafting vs. tightening vs. channel formatting).

### Fallback (when `qmd` is unavailable)

1. Read `~/.agents/knowledge/write/index.md` to see available territories.
2. Pick 1-2 MOCs by intent (`tone`, `structure`, `format`, `social`, `critique`):
   - compose: `structure.md` and `tone.md`; add `format.md` or `social.md` when the surface is known.
   - tone-check: `tone.md` and `critique.md`; add `format.md` for genre-specific rules.
   - revise: usually `structure.md` for flow and `tone.md` for voice.
3. Pick 2-5 leaves by description + `applies_when` and read them fully via `Read`.

## Audit Trail

Before each read of a writing-knowledge file, state one line with the `WB:`
prefix explaining what you are fetching and why.

Examples:

- `WB: cut-warmup-openings.md (p1) - removing throat-clearing intro from blog post`
- `WB: active-voice.md (p1) - checking for passive constructions`
- `WB: curse-of-knowledge.md (p2) - making blob URL explanation accessible`

Only narrate reads under `~/.agents/knowledge/write/`.
