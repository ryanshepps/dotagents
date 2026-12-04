#!/usr/bin/env python3
"""Validate that this chezmoi source supports both Claude and Codex."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

try:
    import tomllib
except ModuleNotFoundError:
    tomllib = None

import sync_qmd


ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "src"
SHARED = SRC / "dot_agents"
CLAUDE = SRC / "dot_claude"
CODEX = SRC / "dot_codex"
GEMINI = SRC / "dot_gemini"
QMD_TEMPLATE = SRC / "dot_config" / "qmd" / "dotagents.yml.tmpl"


def fail(message: str) -> None:
    print(f"ERROR: {message}")
    raise SystemExit(1)


def require(path: Path) -> None:
    if not path.exists():
        fail(f"missing {path.relative_to(ROOT)}")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def validate_required_paths() -> None:
    for path in [
        ROOT / "CLAUDE.md",
        ROOT / "AGENTS.md",
        SHARED / "AGENTS.md",
        SHARED / "skills",
        SHARED / "knowledge",
        SHARED / "scripts",
        SHARED / "scripts" / "sync_qmd.py",
        SHARED / "scripts" / "log_kb_event.py",
        SHARED / "scripts" / "log_kb_event.sh",
        SHARED / "scripts" / "kb_stats.py",
        CLAUDE / "CLAUDE.md.tmpl",
        CLAUDE / "settings.json.tmpl",
        CLAUDE / "symlink_skills",
        CLAUDE / "symlink_knowledge",
        CLAUDE / "symlink_scripts",
        CODEX / "AGENTS.md.tmpl",
        CODEX / "private_config.toml",
        CODEX / "hooks.json.tmpl",
        GEMINI / "config" / "AGENTS.md.tmpl",
        GEMINI / "config" / "hooks.json.tmpl",
        QMD_TEMPLATE,
    ]:
        require(path)


def validate_symlink_sources() -> None:
    expected = {
        CLAUDE / "symlink_skills": "../.agents/skills",
        CLAUDE / "symlink_knowledge": "../.agents/knowledge",
        CLAUDE / "symlink_scripts": "../.agents/scripts",
    }
    for path, target in expected.items():
        actual = read(path).strip()
        if actual != target:
            fail(f"{path.relative_to(ROOT)} points to {actual!r}, expected {target!r}")


def validate_skill_frontmatter() -> None:
    for skill in sorted((SHARED / "skills").iterdir()):
        if not skill.is_dir():
            continue
        skill_md = skill / "SKILL.md"
        require(skill_md)
        text = read(skill_md)
        if not text.startswith("---\n"):
            fail(f"{skill_md.relative_to(ROOT)} missing YAML frontmatter")
        if not re.search(r"^name:\s*.+$", text, re.M):
            fail(f"{skill_md.relative_to(ROOT)} missing name")
        if not re.search(r"^description:\s*.+$", text, re.M):
            fail(f"{skill_md.relative_to(ROOT)} missing description")


def validate_command_skill_parity() -> None:
    commands = {path.stem for path in (CLAUDE / "commands").glob("*.md")}
    skills = {path.name for path in (SHARED / "skills").iterdir() if path.is_dir()}
    missing = sorted(commands - skills)
    if missing:
        fail(
            "Claude commands without matching shared Codex-visible skills: "
            + ", ".join(missing)
        )


def validate_no_stale_shared_paths() -> None:
    stale_patterns = [
        "~/.claude/knowledge",
        "~/.claude/scripts",
        "src/dot_claude/knowledge",
        "src/dot_claude/scripts",
    ]
    for path in sorted(SHARED.rglob("*")):
        if not path.is_file():
            continue
        if path == Path(__file__).resolve():
            continue
        try:
            text = read(path)
        except UnicodeDecodeError:
            continue
        for pattern in stale_patterns:
            if pattern in text:
                fail(f"{path.relative_to(ROOT)} contains stale shared path {pattern}")


def validate_root_instruction_contract() -> None:
    marker = "## Dual-Agent Contract"
    sections: dict[str, str] = {}
    for path in [ROOT / "CLAUDE.md", ROOT / "AGENTS.md"]:
        text = read(path)
        if marker not in text:
            fail(f"{path.name} missing {marker}")
        after_marker = text.split(marker, 1)[1]
        section_body = after_marker.split("\n## ", 1)[0].strip()
        sections[path.name] = section_body
    if sections["CLAUDE.md"] != sections["AGENTS.md"]:
        fail("CLAUDE.md and AGENTS.md Dual-Agent Contract sections differ")


def validate_global_instruction_parity() -> None:
    expected = '{{ include "dot_agents/AGENTS.md" }}'
    for stale in [CLAUDE / "CLAUDE.md", CODEX / "AGENTS.md", GEMINI / "config" / "AGENTS.md"]:
        if stale.exists():
            fail(f"remove duplicate static file {stale.relative_to(ROOT)}; use .tmpl include instead")
    for tmpl in [
        CLAUDE / "CLAUDE.md.tmpl",
        CODEX / "AGENTS.md.tmpl",
        GEMINI / "config" / "AGENTS.md.tmpl",
    ]:
        actual = read(tmpl).strip()
        if actual != expected:
            fail(f"{tmpl.relative_to(ROOT)} has {actual!r}, expected {expected!r}")


def validate_qmd_config() -> None:
    expected = sync_qmd.render_config(
        SHARED / "knowledge",
        "{{ .chezmoi.homeDir }}/.agents/knowledge",
    )
    actual = read(QMD_TEMPLATE)
    if actual != expected:
        fail(
            f"{QMD_TEMPLATE.relative_to(ROOT)} is out of sync with knowledge frontmatter; "
            "run: python3 src/dot_agents/scripts/sync_qmd.py --write-template src/dot_config/qmd/dotagents.yml.tmpl"
        )


def validate_codex_config() -> None:
    config_path = CODEX / "private_config.toml"
    text = read(config_path)
    if tomllib is not None:
        try:
            parsed = tomllib.loads(text)
        except Exception as exc:
            fail(f"{config_path.relative_to(ROOT)} invalid TOML: {exc}")
        servers = parsed.get("mcp_servers", {})
        if "qmd_kb" not in servers:
            fail(f"{config_path.relative_to(ROOT)} missing [mcp_servers.qmd_kb]")
    elif "[mcp_servers.qmd_kb]" not in text:
        fail(f"{config_path.relative_to(ROOT)} missing [mcp_servers.qmd_kb]")


def validate_hook_templates() -> None:
    for path in [CODEX / "hooks.json.tmpl", GEMINI / "config" / "hooks.json.tmpl"]:
        rendered = read(path).replace("{{ .chezmoi.homeDir }}", "/tmp/home")
        try:
            json.loads(rendered)
        except json.JSONDecodeError as exc:
            fail(f"{path.relative_to(ROOT)} renders invalid JSON: {exc}")


def main() -> int:
    validate_required_paths()
    validate_symlink_sources()
    validate_skill_frontmatter()
    validate_command_skill_parity()
    validate_no_stale_shared_paths()
    validate_root_instruction_contract()
    validate_global_instruction_parity()
    validate_qmd_config()
    validate_codex_config()
    validate_hook_templates()
    print("dual-agent repository validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
