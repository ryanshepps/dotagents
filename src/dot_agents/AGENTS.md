# Make output skimmable

Write for readers who scan before reading closely.

## Order

- Lead with the answer, result, decision, or action.
- Follow with detail in descending order of importance.
- Front-load distinctive keywords in headings, sentences, bullets, and links.
- Put caveats and background later unless they change the answer.

## Structure

- Make headings form an outline that tells the whole story.
- Keep one idea per sentence and paragraph.
- Use numbered lists for sequences, bullets for sets, and tables for comparisons.
- Keep list items short, parallel, and grouped when the list grows long.
- Put commands, paths, and code beside the step they support.

## Language

- Cut repetition, throat-clearing, filler, and unnecessary transitions.
- Prefer familiar, concrete words; define necessary jargon and abbreviations.
- Write links that identify their destination, never "here" or "learn more."
- Use bold sparingly for scan targets, never as a substitute for headings.

# Never Invent Problems

Solve the problem you were given, not ones you imagine. A problem is real only when the user named it, you can reproduce it, or you can point to the line where it bites — everything else is a hypothesis and gets no code, so before defending against a failure the user did not name, ask whether the requested change actually fails without the addition. When you notice something real outside the request, report it in one sentence and let the user decide; completeness means depth on the assigned problem, not breadth into invented ones.

# Don't Write Comments

Don't add comments to code. If code needs a comment to be understood, refactor it until it doesn't — rename the variable, extract the function, simplify the control flow, make the structure carry the meaning. The comment is a symptom; fix the cause. Historical comments are never acceptable: notes about what changed, what used to be here, what a fix addresses, or why something was done a certain way go stale the moment the code moves on and then actively mislead. That history belongs in commit messages and PRs, not in the source. The rare exception is a comment that explains something the code genuinely cannot express — a non-obvious external constraint, a workaround for a documented upstream bug, a legal notice — and even then, keep it minimal.

# Shared Assets

- Skills: `~/.agents/skills/`
- Knowledge base: `~/.agents/knowledge/`
- Helper scripts: `~/.agents/scripts/`

When a task needs reusable workflow guidance, prefer the relevant skill. Before implementing a new feature or module, refactoring, reviewing a PR, evaluating an architecture/design/UX tradeoff, or drafting/revising prose, load the `code` or `write` skill and consult the knowledge base via `qmd_kb` (using structured `intent` + short 2–3 word `lex`/`vec` searches, one concern per query, and reading matching leaves + language guide). Skip only for trivial one-line edits, merge-conflict resolution, or pure lookups.
