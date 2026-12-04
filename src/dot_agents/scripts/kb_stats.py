#!/usr/bin/env python3
"""Report knowledge-base fetch stats and qmd retrieval analytics."""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import sys
from collections import Counter, defaultdict
from typing import Any

sys.dont_write_bytecode = True


def load_jsonl(path: pathlib.Path, since: str | None) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if since and str(row.get("ts", "")) < since:
            continue
        rows.append(row)
    return rows


def load_domain_meta(domain_dir: pathlib.Path) -> dict[str, tuple[bool, int]]:
    meta: dict[str, tuple[bool, int]] = {}
    if not domain_dir.is_dir():
        return meta
    for md in sorted(domain_dir.glob("*.md")):
        text = md.read_text(encoding="utf-8", errors="replace")
        match = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
        is_moc = False
        priority = 3
        if match:
            fm = match.group(1)
            is_moc = bool(re.search(r"^type:\s*moc\s*$", fm, re.MULTILINE))
            pri = re.search(r"^priority:\s*(\d+)", fm, re.MULTILINE)
            if pri:
                priority = int(pri.group(1))
        meta[md.stem] = (is_moc, priority)
    return meta


def report_qmd(kb_root: pathlib.Path, since: str | None) -> None:
    qmd_log = kb_root / ".stats" / "qmd_events.jsonl"
    qmd_rows = load_jsonl(qmd_log, since)

    fetch_rows: list[dict[str, Any]] = []
    domain_meta: dict[str, dict[str, tuple[bool, int]]] = {}
    for dom in ("code", "write"):
        domain_meta[dom] = load_domain_meta(kb_root / dom)
        for row in load_jsonl(kb_root / dom / ".stats" / "fetches.jsonl", since):
            row.setdefault("domain", dom)
            fetch_rows.append(row)

    print("# QMD Retrieval Analytics")
    print()
    print(f"Source: {qmd_log}")
    if since:
        print(f"Filter: ts >= {since}")

    if not qmd_rows:
        print("No qmd events recorded yet.")
    else:
        timestamps = [str(r.get("ts", "")) for r in qmd_rows if r.get("ts")]
        print(f"Range: {min(timestamps)} -> {max(timestamps)}")
        print(f"Total qmd calls: {len(qmd_rows)}")
        by_runtime = Counter(str(r.get("runtime", "unknown")) for r in qmd_rows)
        by_channel = Counter(str(r.get("channel", "unknown")) for r in qmd_rows)
        by_tool = Counter(str(r.get("tool", "unknown")) for r in qmd_rows)
        by_collection: Counter[str] = Counter()
        for r in qmd_rows:
            cols = r.get("collections") or []
            if cols:
                for c in cols:
                    by_collection[str(c)] += 1
            else:
                by_collection["(unscoped)"] += 1

        query_calls = [r for r in qmd_rows if r.get("tool") == "query"]
        structured = sum(1 for r in query_calls if r.get("structured"))
        errors = sum(1 for r in qmd_rows if r.get("had_error"))

        print(f"By runtime: {dict(by_runtime.most_common())}")
        print(f"By channel: {dict(by_channel.most_common())}")
        print(f"By tool: {dict(by_tool.most_common())}")
        print(f"By collection: {dict(by_collection.most_common())}")
        if query_calls:
            pct = round(100.0 * structured / len(query_calls))
            print(f"Structured query rate: {structured}/{len(query_calls)} ({pct}%)")
        print(f"Errors: {errors}/{len(qmd_rows)}")

    sessions_qmd: set[str] = {
        str(r["session_id"]) for r in qmd_rows if r.get("session_id")
    }
    session_mocs: dict[str, set[str]] = defaultdict(set)
    session_leaves: dict[str, set[str]] = defaultdict(set)
    session_runtime: dict[str, str] = {}
    for r in fetch_rows:
        sid = str(r.get("session_id", ""))
        if not sid:
            continue
        dom = str(r.get("domain", "code"))
        slug = pathlib.Path(str(r.get("path", ""))).stem
        is_moc, _ = domain_meta.get(dom, {}).get(slug, (False, 3))
        if r.get("runtime"):
            session_runtime[sid] = str(r["runtime"])
        if is_moc:
            session_mocs[sid].add(f"{dom}/{slug}")
        elif slug:
            session_leaves[sid].add(f"{dom}/{slug}")

    all_sids = sessions_qmd | set(session_mocs.keys()) | set(session_leaves.keys())
    if all_sids:
        qmd_only = 0
        qmd_plus_moc = 0
        moc_fallback = 0
        direct_leaf = 0
        qmd_leaf_counts: list[int] = []
        moc_leaf_counts: list[int] = []
        for sid in all_sids:
            used_qmd = sid in sessions_qmd
            used_moc = bool(session_mocs.get(sid))
            leaf_n = len(session_leaves.get(sid, set()))
            if used_qmd and used_moc:
                qmd_plus_moc += 1
                qmd_leaf_counts.append(leaf_n)
            elif used_qmd:
                qmd_only += 1
                qmd_leaf_counts.append(leaf_n)
            elif used_moc:
                moc_fallback += 1
                moc_leaf_counts.append(leaf_n)
            else:
                direct_leaf += 1

        print()
        print("## Session Retrieval Modes (sessions with session_id)")
        print(f"- qmd only: {qmd_only}")
        print(f"- qmd + MOC: {qmd_plus_moc}")
        print(f"- MOC fallback (no qmd): {moc_fallback}")
        print(f"- Direct leaf read (no qmd, no MOC): {direct_leaf}")
        if qmd_leaf_counts:
            avg_q = sum(qmd_leaf_counts) / len(qmd_leaf_counts)
            print(f"- Avg leaves/session (qmd): {avg_q:.2f}")
        if moc_leaf_counts:
            avg_m = sum(moc_leaf_counts) / len(moc_leaf_counts)
            print(f"- Avg leaves/session (MOC fallback): {avg_m:.2f}")
    print()


def report_domain(kb_root: pathlib.Path, domain: str, since: str | None) -> None:
    domain_dir = kb_root / domain
    log_path = domain_dir / ".stats" / "fetches.jsonl"
    rows = load_jsonl(log_path, since)
    meta = load_domain_meta(domain_dir)

    print(f"# Knowledge Fetch Stats — {domain}")
    print()
    print(f"Source: {log_path}")
    if not rows:
        print("No fetches recorded" + (f" since {since}." if since else "."))
        print()
        return

    timestamps = [str(r.get("ts", "")) for r in rows if r.get("ts")]
    print(f"Range: {min(timestamps)} -> {max(timestamps)}")
    print(f"Total fetches: {len(rows)}")

    runtimes = Counter(str(r.get("runtime", "legacy")) for r in rows)
    vias = Counter(str(r.get("via", "read")) for r in rows)
    print(f"By runtime: {dict(runtimes.most_common())} | By method: {dict(vias.most_common())}")

    leaf_counts: Counter[str] = Counter()
    moc_counts: Counter[str] = Counter()
    for r in rows:
        slug = pathlib.Path(str(r.get("path", ""))).stem
        if not slug:
            continue
        is_moc, _ = meta.get(slug, (False, 3))
        if is_moc:
            moc_counts[slug] += 1
        else:
            leaf_counts[slug] += 1

    all_leaves = {s: pri for s, (is_moc, pri) in meta.items() if not is_moc}
    print()
    print(f"## Leaves (top 20 of {len(all_leaves)} total)")
    print("| count | slug | priority |")
    print("|------:|------|---------:|")
    for slug, count in leaf_counts.most_common(20):
        print(f"| {count:5d} | {slug} | {all_leaves.get(slug, 0):8d} |")

    print()
    print("## MOCs")
    print("| count | name |")
    print("|------:|------|")
    for slug, count in moc_counts.most_common():
        print(f"| {count:5d} | {slug} |")

    never = sorted(
        [(pri, slug) for slug, pri in all_leaves.items() if slug not in leaf_counts],
        key=lambda x: (x[0], x[1]),
    )
    print()
    print(f"## Never fetched ({len(never)} entries)")
    for pri, slug in never:
        print(f"- {slug} (p{pri})")
    print()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("domain", nargs="?", choices=["code", "write", "qmd"])
    parser.add_argument("--since")
    parser.add_argument(
        "--knowledge-root",
        type=pathlib.Path,
        default=pathlib.Path(os.path.expanduser("~/.agents/knowledge")),
    )
    args = parser.parse_args()

    kb_root = args.knowledge_root.resolve()
    if args.domain == "qmd":
        report_qmd(kb_root, args.since)
    elif args.domain in ("code", "write"):
        report_domain(kb_root, args.domain, args.since)
    else:
        report_qmd(kb_root, args.since)
        report_domain(kb_root, "code", args.since)
        report_domain(kb_root, "write", args.since)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
