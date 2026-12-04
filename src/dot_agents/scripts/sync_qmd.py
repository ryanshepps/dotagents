#!/usr/bin/env python3
"""Generate qmd config for the shared knowledge base and sync the dotagents index."""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True

INDEX_NAME = "dotagents"
MCP_SERVER_NAME = "qmd_kb"

MODELS = {
    "embed": "hf:ggml-org/embeddinggemma-300M-GGUF/embeddinggemma-300M-Q8_0.gguf",
    "generate": "hf:tobil/qmd-query-expansion-1.7B-gguf/qmd-query-expansion-1.7B-q4_k_m.gguf",
    "rerank": "hf:ggml-org/Qwen3-Reranker-0.6B-Q8_0-GGUF/qwen3-reranker-0.6b-q8_0.gguf",
}

CONTEXTS = {
    "code": "Software engineering laws, architecture, design, UX, testing, style, and workflow principles (language-agnostic)",
    "languages": "Per-language coding rules and style guides (TypeScript/React, Python, Rust, C++, Elixir, Java, Kotlin, Ruby, Rails)",
    "write": "Prose craft rules: tone, structure, formatting, social writing, and critique",
}


def parse_frontmatter(path: pathlib.Path) -> tuple[bool, list[str]]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
    if not match:
        return False, []
    fm = match.group(1)
    is_moc = bool(re.search(r"^type:\s*moc\s*$", fm, re.MULTILINE))
    cats_match = re.search(r"^categories:\s*\[(.*?)\]\s*$", fm, re.MULTILINE)
    categories: list[str] = []
    if cats_match:
        categories = [c.strip() for c in cats_match.group(1).split(",") if c.strip()]
    return is_moc, categories


def classify_domain(knowledge_root: pathlib.Path) -> tuple[list[str], list[str], list[str]]:
    code_dir = knowledge_root / "code"
    write_dir = knowledge_root / "write"

    code_mocs: list[str] = []
    language_files: list[str] = []
    for path in sorted(code_dir.glob("*.md")):
        is_moc, categories = parse_frontmatter(path)
        if is_moc:
            code_mocs.append(path.name)
        elif "languages" in categories:
            language_files.append(path.name)

    write_mocs: list[str] = []
    for path in sorted(write_dir.glob("*.md")):
        is_moc, _ = parse_frontmatter(path)
        if is_moc:
            write_mocs.append(path.name)

    return code_mocs, language_files, write_mocs


def render_config(knowledge_root: pathlib.Path, path_prefix: str) -> str:
    code_mocs, language_files, write_mocs = classify_domain(knowledge_root)
    code_ignores = [".stats/**", *code_mocs, *language_files]
    write_ignores = [".stats/**", *write_mocs]
    language_stems = [name.removesuffix(".md") for name in language_files]
    language_pattern = (
        f"{{{','.join(language_stems)}}}.md"
        if len(language_stems) > 1
        else (language_files[0] if language_files else "*.md")
    )

    lines = [
        "collections:",
        "  code:",
        f"    path: {path_prefix}/code",
        '    pattern: "**/*.md"',
        "    ignore:",
        *[f'      - "{entry}"' for entry in code_ignores],
        "    context:",
        f'      "": "{CONTEXTS["code"]}"',
        "  languages:",
        f"    path: {path_prefix}/code",
        f'    pattern: "{language_pattern}"',
        "    includeByDefault: false",
        "    context:",
        f'      "": "{CONTEXTS["languages"]}"',
        "  write:",
        f"    path: {path_prefix}/write",
        '    pattern: "**/*.md"',
        "    ignore:",
        *[f'      - "{entry}"' for entry in write_ignores],
        "    context:",
        f'      "": "{CONTEXTS["write"]}"',
        "models:",
        f'  embed: {MODELS["embed"]}',
        f'  generate: {MODELS["generate"]}',
        f'  rerank: {MODELS["rerank"]}',
        "",
    ]
    return "\n".join(lines)


def run_command(cmd: list[str]) -> int:
    print("+", " ".join(cmd))
    return subprocess.run(cmd).returncode


def register_claude_mcp() -> int:
    claude_bin = shutil.which("claude")
    if not claude_bin:
        print("claude CLI not found on PATH; skipping Claude MCP registration", file=sys.stderr)
        return 0
    existing = subprocess.run(
        [claude_bin, "mcp", "get", MCP_SERVER_NAME],
        capture_output=True,
        text=True,
    )
    if existing.returncode == 0:
        print(f"Claude MCP server '{MCP_SERVER_NAME}' already configured")
        return 0
    return run_command(
        [
            claude_bin,
            "mcp",
            "add",
            "--scope",
            "user",
            MCP_SERVER_NAME,
            "--",
            "qmd",
            "--index",
            INDEX_NAME,
            "mcp",
        ]
    )


def build_mcp_path_env() -> str:
    dirs: list[str] = []
    for binary in ("qmd", "node", "bun"):
        resolved = shutil.which(binary)
        if resolved:
            parent = str(pathlib.Path(resolved).parent)
            if parent not in dirs:
                dirs.append(parent)
    for fallback in ("/opt/homebrew/bin", "/usr/local/bin", "/usr/bin", "/bin"):
        if fallback not in dirs:
            dirs.append(fallback)
    return os.pathsep.join(dirs)


def register_agy_mcp(config_path: pathlib.Path | None = None) -> int:
    target = config_path or (pathlib.Path.home() / ".gemini" / "config" / "mcp_config.json")
    data: dict[str, object] = {}
    if target.exists():
        try:
            parsed = json.loads(target.read_text(encoding="utf-8"))
            if isinstance(parsed, dict):
                data = parsed
        except json.JSONDecodeError as exc:
            print(f"FAIL: invalid JSON in {target}: {exc}", file=sys.stderr)
            return 1

    servers = data.get("mcpServers")
    if not isinstance(servers, dict):
        servers = {}
        data["mcpServers"] = servers

    qmd_cmd = shutil.which("qmd") or "qmd"
    desired = {
        "command": qmd_cmd,
        "args": ["--index", INDEX_NAME, "mcp"],
        "env": {
            "PATH": build_mcp_path_env(),
        },
    }
    if servers.get(MCP_SERVER_NAME) == desired:
        print(f"Antigravity MCP server '{MCP_SERVER_NAME}' already configured in {target}")
        return 0

    servers[MCP_SERVER_NAME] = desired
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Configured Antigravity MCP server '{MCP_SERVER_NAME}' in {target}")
    return 0


def main() -> int:
    script_dir = pathlib.Path(__file__).resolve().parent
    default_kb_root = script_dir.parent / "knowledge"

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--knowledge-root", type=pathlib.Path, default=default_kb_root)
    parser.add_argument("--write-template", type=pathlib.Path)
    parser.add_argument("--write-config", type=pathlib.Path)
    parser.add_argument("--no-reindex", action="store_true")
    parser.add_argument("--register-mcp", action="store_true")
    parser.add_argument("--register-claude-mcp", action="store_true")
    parser.add_argument("--register-agy-mcp", action="store_true")
    args = parser.parse_args()

    kb_root = args.knowledge_root.resolve()
    if not (kb_root / "code").is_dir() or not (kb_root / "write").is_dir():
        print(f"FAIL: expected code/ and write/ under {kb_root}", file=sys.stderr)
        return 1

    if args.write_template:
        rendered = render_config(kb_root, "{{ .chezmoi.homeDir }}/.agents/knowledge")
        args.write_template.parent.mkdir(parents=True, exist_ok=True)
        args.write_template.write_text(rendered, encoding="utf-8")
        print(f"Wrote template {args.write_template}")
        return 0

    config_path = args.write_config or (pathlib.Path.home() / ".config" / "qmd" / f"{INDEX_NAME}.yml")
    rendered = render_config(kb_root, str(kb_root))
    if not config_path.exists() or config_path.read_text(encoding="utf-8") != rendered:
        config_path.parent.mkdir(parents=True, exist_ok=True)
        config_path.write_text(rendered, encoding="utf-8")
        print(f"Wrote config {config_path}")

    if not args.no_reindex:
        qmd_bin = shutil.which("qmd")
        if not qmd_bin:
            print(
                "qmd not found on PATH. Install with `bun install -g @tobilu/qmd` or `npm install -g @tobilu/qmd`.",
                file=sys.stderr,
            )
            return 1
        for subcmd in ("update", "embed"):
            rc = run_command([qmd_bin, "--index", INDEX_NAME, subcmd])
            if rc != 0:
                return rc

    if args.register_mcp or args.register_claude_mcp:
        rc = register_claude_mcp()
        if rc != 0:
            return rc

    if args.register_mcp or args.register_agy_mcp:
        rc = register_agy_mcp()
        if rc != 0:
            return rc

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
