#!/usr/bin/env python3
"""Log knowledge-base reads and qmd retrieval events across Claude, Codex, and Antigravity."""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import shlex
import sys
from datetime import datetime, timezone
from typing import Any

sys.dont_write_bytecode = True

KB_PATH_RE = re.compile(
    r"(?:~|\$HOME|/[^\s\"'`;|&]+)/(?:\.agents|\.claude)/knowledge/(code|write)/([a-z0-9._-]+\.md)"
)
QMD_URI_RE = re.compile(r"qmd://(code|languages|write)/([a-z0-9._-]+\.md)")
QMD_SUBCMDS = {"query", "search", "vsearch", "get", "multi-get", "status"}


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_json_if_str(val: Any) -> Any:
    if isinstance(val, str):
        text = val.strip()
        if text.startswith("{") or text.startswith("["):
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                return val
    return val


def unwrap_quoted_string(val: Any) -> str:
    if not isinstance(val, str):
        return ""
    text = val.strip()
    if len(text) >= 2 and text[0] == '"' and text[-1] == '"':
        try:
            unwrapped = json.loads(text)
            if isinstance(unwrapped, str):
                return unwrapped
        except json.JSONDecodeError:
            pass
    return text


def append_jsonl(path: pathlib.Path, row: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, separators=(",", ":"), ensure_ascii=False) + "\n")


def normalize_payload(raw: dict[str, Any], runtime: str) -> dict[str, Any]:
    if "toolCall" in raw and isinstance(raw["toolCall"], dict):
        tc = raw["toolCall"]
        raw_args = parse_json_if_str(tc.get("args", {}))
        args = raw_args if isinstance(raw_args, dict) else {}
        return {
            "runtime": runtime or "agy",
            "session_id": str(raw.get("conversationId", "")),
            "tool_name": str(tc.get("name", "")),
            "args": args,
            "had_error": bool(raw.get("error")),
        }

    raw_input = parse_json_if_str(raw.get("tool_input", {}))
    args = raw_input if isinstance(raw_input, dict) else {}
    resp = raw.get("tool_response")
    had_error = bool(resp.get("is_error")) if isinstance(resp, dict) else False
    return {
        "runtime": runtime or "claude",
        "session_id": str(raw.get("session_id", "")),
        "tool_name": str(raw.get("tool_name", "")),
        "args": args,
        "had_error": had_error,
    }


def extract_kb_paths_from_file_tool(args: dict[str, Any]) -> list[tuple[str, str]]:
    candidates = [
        args.get("file_path"),
        args.get("filePath"),
        args.get("Path"),
        args.get("AbsolutePath"),
        args.get("path"),
    ]
    found: list[tuple[str, str]] = []
    for raw_val in candidates:
        path_str = unwrap_quoted_string(raw_val)
        if not path_str:
            continue
        match = KB_PATH_RE.search(path_str)
        if match:
            found.append((match.group(1), match.group(2)))
    return found


def extract_kb_paths_from_command(cmd: str) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for match in KB_PATH_RE.finditer(cmd):
        key = (match.group(1), match.group(2))
        if key not in seen:
            seen.add(key)
            found.append(key)
    if not found:
        dir_match = re.search(r"(?:\.agents|\.claude)/knowledge/(code|write)\b", cmd)
        if dir_match:
            domain = dir_match.group(1)
            for fname_match in re.finditer(r"(?<![a-z0-9_/-])([a-z0-9][a-z0-9-]*\.md)\b", cmd):
                key = (domain, fname_match.group(1))
                if key not in seen:
                    seen.add(key)
                    found.append(key)
    return found


def extract_qmd_mcp_call(tool_name: str, args: dict[str, Any]) -> tuple[str, dict[str, Any]] | None:
    if tool_name == "call_mcp_tool":
        server = unwrap_quoted_string(args.get("ServerName") or args.get("serverName"))
        if server != "qmd_kb":
            return None
        subtool = unwrap_quoted_string(args.get("ToolName") or args.get("toolName"))
        subargs = parse_json_if_str(args.get("Arguments") or args.get("arguments") or {})
        return subtool or "unknown", subargs if isinstance(subargs, dict) else {}

    for prefix in ("mcp__qmd_kb__", "mcp_qmd_kb_", "qmd_kb__"):
        if tool_name.startswith(prefix):
            return tool_name.removeprefix(prefix), args

    return None


def decode_ansi_c_quotes(cmd: str) -> str:
    def repl(match: re.Match[str]) -> str:
        body = match.group(1)
        body = (
            body.replace("\\\\", "\x00")
            .replace("\\n", "\n")
            .replace("\\t", "\t")
            .replace("\\'", "'")
            .replace('\\"', '"')
            .replace("\x00", "\\")
        )
        return shlex.quote(body)

    return re.sub(r"\$'((?:[^'\\]|\\.)*)'", repl, cmd)


def parse_qmd_cli_command(cmd: str) -> dict[str, Any] | None:
    if "qmd" not in cmd:
        return None
    if "--index dotagents" not in cmd and "--index=dotagents" not in cmd:
        if not re.search(r"\bqmd\b.*(?:-c|--collection)\s+(?:code|languages|write)\b", cmd):
            return None

    normalized_cmd = decode_ansi_c_quotes(cmd)
    try:
        tokens = shlex.split(normalized_cmd)
    except ValueError:
        tokens = normalized_cmd.split()

    qmd_idx = None
    for idx, tok in enumerate(tokens):
        if pathlib.Path(tok).name == "qmd":
            qmd_idx = idx
            break
    if qmd_idx is None:
        return None

    subcmd = ""
    collections: list[str] = []
    query_arg = ""
    no_rerank = False
    i = qmd_idx + 1
    while i < len(tokens):
        tok = tokens[i]
        if tok in ("&&", "||", ";", "|"):
            break
        if tok in ("--index", "-n", "--format", "--min-score", "-C", "--candidate-limit", "--filter", "--from", "-l"):
            i += 2
            continue
        if tok in ("-c", "--collection") and i + 1 < len(tokens):
            collections.append(tokens[i + 1])
            i += 2
            continue
        if tok == "--no-rerank":
            no_rerank = True
            i += 1
            continue
        if tok.startswith("-"):
            i += 1
            continue
        if not subcmd and tok in QMD_SUBCMDS:
            subcmd = tok
        elif subcmd and not query_arg:
            query_arg = tok
        i += 1

    if not subcmd:
        return None

    query_types: list[str] = []
    intent = ""
    if subcmd == "query":
        for line in query_arg.splitlines():
            stripped = line.strip()
            for prefix in ("intent:", "lex:", "vec:", "hyde:"):
                if stripped.startswith(prefix):
                    qtype = prefix[:-1]
                    if qtype not in query_types:
                        query_types.append(qtype)
                    if qtype == "intent" and not intent:
                        intent = stripped[len(prefix):].strip()[:160]
    elif subcmd == "search":
        query_types = ["lex"]
    elif subcmd == "vsearch":
        query_types = ["vec"]

    return {
        "channel": "cli",
        "tool": subcmd,
        "collections": sorted(set(collections)),
        "structured": bool(query_types and subcmd == "query"),
        "query_types": query_types,
        "intent": intent,
        "no_rerank": no_rerank,
        "raw_target": query_arg[:160] if subcmd in ("get", "multi-get") else "",
    }


def build_mcp_qmd_event(subtool: str, subargs: dict[str, Any]) -> dict[str, Any]:
    collections_raw = subargs.get("collections") or subargs.get("collection") or []
    if isinstance(collections_raw, str):
        collections = [collections_raw]
    elif isinstance(collections_raw, list):
        collections = [str(c) for c in collections_raw if c]
    else:
        collections = []

    query_types: list[str] = []
    searches = subargs.get("searches")
    if isinstance(searches, list):
        for item in searches:
            if isinstance(item, dict) and item.get("type"):
                qtype = str(item["type"])
                if qtype not in query_types:
                    query_types.append(qtype)

    intent = str(subargs.get("intent", "")).strip()[:160]
    if intent and "intent" not in query_types:
        query_types.insert(0, "intent")

    structured = bool(isinstance(searches, list) and len(searches) > 0)
    raw_target = str(subargs.get("path") or subargs.get("pattern") or "")[:160]

    return {
        "channel": "mcp",
        "tool": subtool,
        "collections": sorted(set(collections)),
        "structured": structured,
        "query_types": query_types,
        "intent": intent,
        "raw_target": raw_target,
    }


def record_event(payload: dict[str, Any], kb_root: pathlib.Path, runtime: str) -> None:
    norm = normalize_payload(payload, runtime)
    ts = utc_now()
    tool_name = norm["tool_name"]
    args = norm["args"]
    session_id = norm["session_id"]
    had_error = norm["had_error"]
    rt = norm["runtime"]

    def log_fetch(domain: str, filename: str, via: str) -> None:
        target_path = str(kb_root / domain / filename)
        append_jsonl(
            kb_root / domain / ".stats" / "fetches.jsonl",
            {
                "ts": ts,
                "path": target_path,
                "domain": domain,
                "runtime": rt,
                "via": via,
                "session_id": session_id,
            },
        )

    if tool_name in ("Read", "read_file", "view_file"):
        for domain, filename in extract_kb_paths_from_file_tool(args):
            log_fetch(domain, filename, "read")
        return

    mcp_call = extract_qmd_mcp_call(tool_name, args)
    if mcp_call is not None:
        subtool, subargs = mcp_call
        ev = build_mcp_qmd_event(subtool, subargs)
        append_jsonl(
            kb_root / ".stats" / "qmd_events.jsonl",
            {
                "ts": ts,
                "runtime": rt,
                "session_id": session_id,
                "had_error": had_error,
                **ev,
            },
        )
        if subtool in ("get", "multi_get") and ev["raw_target"]:
            for match in QMD_URI_RE.finditer(ev["raw_target"]):
                col, fname = match.group(1), match.group(2)
                dom = "code" if col in ("code", "languages") else "write"
                log_fetch(dom, fname, f"qmd_{subtool}")
        return

    if tool_name in ("Bash", "run_command"):
        cmd = unwrap_quoted_string(args.get("command") or args.get("CommandLine"))
        if not cmd:
            return
        cli_ev = parse_qmd_cli_command(cmd)
        if cli_ev is not None:
            append_jsonl(
                kb_root / ".stats" / "qmd_events.jsonl",
                {
                    "ts": ts,
                    "runtime": rt,
                    "session_id": session_id,
                    "had_error": had_error,
                    **cli_ev,
                },
            )
            if cli_ev["tool"] in ("get", "multi-get") and cli_ev["raw_target"]:
                for match in QMD_URI_RE.finditer(cli_ev["raw_target"]):
                    col, fname = match.group(1), match.group(2)
                    dom = "code" if col in ("code", "languages") else "write"
                    log_fetch(dom, fname, f"qmd_{cli_ev['tool']}")
        for domain, filename in extract_kb_paths_from_command(cmd):
            log_fetch(domain, filename, "bash")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", default="claude")
    parser.add_argument(
        "--knowledge-root",
        type=pathlib.Path,
        default=pathlib.Path(os.path.expanduser("~/.agents/knowledge")),
    )
    args = parser.parse_args()

    raw_text = sys.stdin.read().strip()
    if not raw_text:
        return 0
    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError:
        return 0
    if not isinstance(payload, dict):
        return 0

    record_event(payload, args.knowledge_root, args.runtime)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
