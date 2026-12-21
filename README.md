# dotagents

Single-source [chezmoi](https://www.chezmoi.io/) configuration for Claude Code, Codex, and Gemini (Antigravity).

Shared instructions, skills, knowledge bases, and scripts live once in `~/.agents/`. Each runtime gets only the thin adapter it needs.

## Runtime Matrix

| Runtime | Instructions | Shared assets | Hooks | `qmd_kb` MCP |
| :--- | :--- | :--- | :--- | :--- |
| **Claude Code** | `~/.claude/CLAUDE.md` | Symlinks to `~/.agents/*` | `~/.claude/settings.json` | `~/.claude.json` (`--register-mcp`) |
| **Codex** | `~/.codex/AGENTS.md` | Direct (`~/.agents/skills`) | `~/.codex/hooks.json` | `~/.codex/config.toml` (managed) |
| **Gemini (Antigravity)** | `~/.gemini/config/AGENTS.md` | Direct (`~/.agents/skills`) | `~/.gemini/config/hooks.json` | `~/.gemini/config/mcp_config.json` (`--register-mcp`) |

All three instruction files render from [`src/dot_agents/AGENTS.md`](src/dot_agents/AGENTS.md). Project-level repo rules live in [`CLAUDE.md`](CLAUDE.md) (Claude) and [`AGENTS.md`](AGENTS.md) (Codex and Gemini).

## Layout

```text
src/
  .chezmoi.toml.tmpl                        init config (prompts for `work` bool)
  dot_agents/         -> ~/.agents/         canonical AGENTS.md, skills/, knowledge/, scripts/
  dot_claude/         -> ~/.claude/         CLAUDE.md.tmpl, commands/, hooks/, settings.json.tmpl, symlinks
  dot_codex/          -> ~/.codex/          AGENTS.md.tmpl, private_config.toml, hooks.json.tmpl
  dot_gemini/config/  -> ~/.gemini/config/  AGENTS.md.tmpl, hooks.json.tmpl
  dot_config/qmd/     -> ~/.config/qmd/     dotagents.yml.tmpl
```

## Setup & Sync

All chezmoi commands target `~/.config/chezmoi/dotagents.toml`:

```bash
alias ccm='chezmoi --config=$HOME/.config/chezmoi/dotagents.toml'
ccm diff      # preview changes
ccm apply     # sync ~/.agents/, ~/.claude/, ~/.codex/, ~/.gemini/, ~/.config/qmd/
ccm status    # verify runtime state
```

One-time `qmd` setup on a new machine (after `ccm apply`):

```bash
bun install -g @tobilu/qmd
python3 ~/.agents/scripts/sync_qmd.py --register-mcp
```

## Knowledge Base

`src/dot_agents/knowledge/` holds two corpora: `code/` (engineering laws, architecture, UX, testing, language guides) and `write/` (prose craft).

Local search runs through `qmd` (`--index dotagents`) across three non-overlapping collections: `code`, `languages` (`includeByDefault: false`), and `write`. Excluding MOCs and language guides from the default `code` collection keeps search results sharp.

```bash
# Regenerate MOCs and validate a corpus (code or write)
python3 src/dot_agents/scripts/gen_mocs.py --knowledge-dir src/dot_agents/knowledge/code
python3 src/dot_agents/scripts/validate_kb.py --knowledge-dir src/dot_agents/knowledge/code

# Refresh the qmd template after adding a language guide or MOC
python3 src/dot_agents/scripts/sync_qmd.py --write-template src/dot_config/qmd/dotagents.yml.tmpl

# Inspect qmd adoption, MOC fallback rates, and leaf fetch counts
python3 ~/.agents/scripts/kb_stats.py [--since YYYY-MM-DD]
```

## Invariants

- Put shared skills in `src/dot_agents/skills/<name>/SKILL.md` and knowledge leaves in `src/dot_agents/knowledge/<domain>/`.
- Keep runtime-specific config in `src/dot_claude/`, `src/dot_codex/`, or `src/dot_gemini/`.
- Pair every Claude slash command in `src/dot_claude/commands/` with a same-named shared skill so Codex and Gemini share the workflow.
- Run `python3 src/dot_agents/scripts/validate_dual_agent_repo.py` after structural changes.
