---
description: Execute a writing task with on-demand access to the writing knowledge base (tone, structure, format, social, critique).
argument-hint: "[task — e.g. 'compose blog post on X' or 'tone-check this email: <paste>']"
---

# /write $ARGUMENTS

You have on-demand access to the **writing knowledge base** at `~/.agents/knowledge/write/`. Fetch as the task unfolds — do NOT front-load everything. ⊥ Read from `~/.agents/knowledge/code/` — that's the coding KB, owned by `/code`.

## Knowledge Base Structure

- **Leaves** — atomic `.md` files, one per entry. Each has frontmatter with `slug`, `categories` (list), `priority` (1-5), `description`, `applies_when`, `related`.
- **`qmd` collection** — `write` in the `dotagents` index (exposed via the `qmd_kb` MCP server and `qmd --index dotagents`), indexing leaves only.
- **Category MOCs & Top-level index** — `index.md` and `<category>.md` files remain on disk as fallback navigation when `qmd` is unavailable.

## Classify First

Inspect `$ARGUMENTS`. Decide intent — affects which leaves you fetch and what shape you produce.

| Intent | Trigger phrases | What you produce |
|--------|----------------|------------------|
| **compose** | "write", "draft", "compose", "blog post on", "article about" | full draft (outline → prose → revise) |
| **tone-check** | "tone-check", "review this", "does this sound right", "check tone", "<pasted text>" | critique only — do NOT rewrite unless asked |
| **revise** | "revise", "tighten", "edit", "fix flow in" | targeted edits with rationale |

If unclear, ask which intent in one short message before proceeding.

## Flow

### Primary: Search with `qmd`

1. Query the `write` collection using the `qmd_kb` MCP `query` tool (load via `ToolSearch` with `"qmd_kb"` if deferred; otherwise `qmd --index dotagents query -c write` CLI) with a **structured query** (`intent` + `searches`, never a bare `query` string): focus on one concern per call and keep each `lex` entry to 2–3 words (multiple short `lex` entries beat one long keyword list).
2. Pick 2-5 leaves and read them fully via `Read` (`~/.agents/knowledge/write/<slug>.md`) before writing or critiquing.
3. Re-fetch as the task shape shifts.

### Fallback (when `qmd` is unavailable)

1. Read `~/.agents/knowledge/write/index.md` to see available territories.
2. Pick MOCs by intent (`tone`, `structure`, `format`, `social`, `critique`):
   - compose → `structure.md` (always), `tone.md` (always), `format.md` or `social.md` (when surface known)
   - tone-check → `tone.md` (always), `critique.md`, `format.md` (genre-specific rules)
   - revise → depends on what's broken — usually `structure.md` for flow, `tone.md` for voice
3. Read MOCs, pick 2-5 leaves by description + `applies_when` match (prefer priority 1), and read them fully via `Read`.

## Audit Trail (MANDATORY)

Before each Read of a writing-knowledge file, state in one line WHAT you're fetching and WHY. Use the `WB:` prefix (writing-base) so the user can scan for these lines.

Format:
- `WB: cut-warmup-openings.md (p1) — drafting intro for technical post`
- `WB: active-voice.md (p1) — checking for passive constructions`
- `WB: curse-of-knowledge.md (p2) — ensuring jargon is explained for readers`

Rules:
- One line per Read, immediately before the tool call.
- Always include the priority tag for leaf files (not MOCs).
- State the reason in terms of THIS task, not the general topic of the entry.
- Do NOT narrate non-writing-knowledge Reads — only files under `~/.agents/knowledge/write/`.

## Priority

- **1** — foundational/universal (active voice, lead with the news, audience-first)
- **2** — widely applicable within a category
- **3** — situationally important
- **4** — niche
- **5** — narrow applicability

Default to higher priority unless the task specifically needs niche entries.

## Task

$ARGUMENTS

## Execution

Classify intent. Query `qmd_kb` (`collections: ["write"]`) with structured `intent`/`lex`/`vec`. Read 2-5 leaves via `Read` with `WB:` lines. Apply (compose | critique | revise). Iterate.
