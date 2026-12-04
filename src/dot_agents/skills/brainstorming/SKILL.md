---
name: brainstorming
description: Use when creating or developing, before writing code or implementation plans - refines rough ideas into fully-formed designs through collaborative questioning, alternative exploration, incremental validation, and engineering review handoff. Don't use during clear 'mechanical' processes
---

# Brainstorming Ideas Into Designs

## Overview

Help turn ideas into fully formed designs and specs through natural collaborative dialogue.

Start by understanding the current project context, then ask questions one at a time to refine the idea. Once you understand what you're building, present only the meaningful tradeoffs and validate them incrementally. After the design is validated, write a concise design doc that is ready for `code-plan-eng-review`.

## Knowledge Base

Brainstorming is decision-heavy work — scope, alternatives, stop conditions. Use the **code knowledge base** at `~/.agents/knowledge/code/` to ground reasoning, following the same protocol as the `code` skill.

Entry points:
1. Read `~/.agents/knowledge/code/index.md` to discover territories.
2. Pick the MOCs that match the current brainstorm. Decide case by case; don't anchor on a default set.
3. Pick leaves by description + `applies_when`. Prefer priority 1 unless the task needs niche entries. Follow `related:` fields when adjacent leaves strengthen the reasoning.
4. Re-fetch as the brainstorm shape shifts — different phases (understanding, alternatives, design) often need different leaves.

Read each knowledge file via the `Read` tool — the PostToolUse hook auto-logs the fetch to `~/.agents/knowledge/code/.stats/fetches.jsonl`. Don't bypass with `cat`/`grep`; the stats only increment on `Read`.

If you traverse the KB during a brainstorm and no leaf covers the decision at hand, record the gap so `knowledge-reflect` can turn it into a new-leaf candidate — same convention as the `code` skill:

```bash
python3 ~/.agents/scripts/kb_gap.py --domain code --note "<what was missing, one line>" --task "<short brainstorm context>"
```

Record only genuine misses on substantive decisions, not when an adequate leaf exists.

### Audit trail (MANDATORY)

Before every Read of a knowledge file, emit one line with the `KB:` prefix stating WHAT and WHY in terms of THIS brainstorm. Same convention as the `code` skill.

Format:
- `KB: index.md — discovering territories`
- `KB: <moc>.md — <reason this MOC fits the current brainstorm>`
- `KB: <leaf>.md (pN) — <how it applies to this brainstorm decision>`

Rules:
- One line per Read, immediately before the tool call.
- Always include the priority tag for leaf files (not MOCs).
- Reason in terms of the current brainstorm, not the general topic of the entry.
- Only narrate Reads under `~/.agents/knowledge/code/` — not source code, project files, or design drafts.

## The Process

**Understanding the idea:**
- Check out the current project state first (files, docs, recent commits)
- Hit the KB before asking probing questions: read `index.md`, then pull whichever MOCs and leaves fit the task
- Ask questions one at a time to refine the idea
- Prefer multiple choice questions when possible, but open-ended is fine too
- Only one question per message - if a topic needs more exploration, break it into multiple questions
- Focus on understanding: purpose, constraints, success criteria

**Exploring approaches:**
- Propose 2-3 different approaches with trade-offs
- Re-fetch from the KB if the alternatives reach into new territories
- Present options conversationally with your recommendation and reasoning
- Lead with your recommended option and explain why — cite the leaves that shaped it by slug

**Presenting the design:**
- Once you believe you understand what you're building, present the tradeoffs of the design. Skip anything that is unambiguous and invariable.
- Break each tradeoff into 100-200 words.
- Your job is to let the user guide the design by understanding the tradeoffs they will be making.
- Cover architecture, components, data flow, error handling, or testing only when the user has a meaningful choice to make.
- Be ready to go back and clarify if something doesn't make sense

## After the Design

**Documentation:**
- Write the validated design to `docs/plans/YYYY-MM-DD-<topic>-design.md`
- Do not commit the design doc or any generated plan files unless the user explicitly asks for a commit.
- Use the penalty for getting a decision wrong to decide whether it belongs. Record choices that are expensive to reverse, risky, or important for coordination.
- Select sections with this guide:

  | Section | Include when | Omit when |
  | --- | --- | --- |
  | `# <Short name> Design Doc` | Always; make the project easy to name | Never |
  | Objective | Always; state the purpose in one plain-language sentence | Never |
  | Related Documents | Other specs, reports, or designs affect this work | There are no relevant documents |
  | Goals | Outcomes or success need clarification | The objective already defines success |
  | Non-goals | Readers could reasonably mistake something as in scope | No likely scope confusion exists |
  | Scenarios | A concrete workflow clarifies behavior or requirements | Interfaces and behavior are already obvious |
  | Diagrams | Relationships, dependencies, or data flow are hard to grasp in prose | A diagram would merely repeat simple prose |
  | Glossary | Necessary terms will be unfamiliar to some readers | Terms are familiar or can be defined inline |
  | Constraints | Budget, clients, infrastructure, or dependencies restrict the design | No material constraint shapes a decision |
  | SLOs | Availability, latency, or scale targets affect the design | No meaningful service target exists |
  | Monitoring / Alerting | Production behavior or SLO failures need detection | The system has no relevant operational behavior |
  | Dependencies / Infrastructure | Language, storage, hardware, services, or packages create lasting constraints | Dependencies are unchanged or easily replaced |
  | Architecture | Component boundaries and their rationale need review | Existing architecture is unchanged and sufficient |
  | Security | The design changes attack surfaces, trust boundaries, or access | The change has no material security implications |
  | Privacy | Sensitive data, retention, access, or protection changes | The change handles no sensitive data and alters no privacy behavior |
  | Legal Considerations | Regulation, contracts, licensing, or compliance shape the design | No legal constraint is relevant |
  | Logging | New critical events, diagnostics, retention, access, or redaction need design | Existing logging fully covers the change |
  | Open Issues | A decision or knowledge gap remains; give options and the next step | All material questions are resolved |
  | Resolved Issues | Reviewers need the context behind an important settled decision | The decision is already clear in its main section |
  | Alternatives Considered | Reviewers will likely ask about a credible rejected option | Alternatives were weak, obvious, or not investigated |

- Omit empty sections, `N/A` placeholders, a table of contents for a short doc, and facts already obvious from the repository.
- Put review questions and risks in Open Issues instead of a catch-all handoff section. Let the rest of the document carry accepted scope, interfaces, dependencies, and decisions in their relevant sections.
- Use elements-of-style:writing-clearly-and-concisely skill if available

## Key Principles

- **One question at a time** - Don't overwhelm with multiple questions
- **Multiple choice preferred** - Easier to answer than open-ended when possible
- **YAGNI ruthlessly** - Remove unnecessary features from all designs
- **Explore alternatives** - Always propose 2-3 approaches before settling
- **Incremental validation** - Present design in sections, validate each
- **Be flexible** - Go back and clarify when something doesn't make sense
- **Ground reasoning in the KB** - Pull at least one leaf early; cite by slug when it shapes a recommendation so the user can audit the reasoning
