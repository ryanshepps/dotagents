---
name: code-write-pr-body
description: Write or update a pull request body that reduces review pressure. Use after a PR or merge request exists so its review path can link directly to changed files and lines in the hosted diff. Explain the change up front and use collapsible sections for useful depth on multi-part changes.
---

# Code Write PR Body

Write the full PR body after the PR exists. Reduce the work a reviewer must do to understand the change and decide where to focus.

## Gather the story

Read the hosted PR diff and the linked issue or request when available. Check the same base-to-head diff locally when needed to copy exact excerpts. Read surrounding code where needed to explain existing behavior or verify an impact claim. Identify:

- The problem and previous behavior.
- The resulting behavior and who or what it affects.
- The few logical parts of the change and how they fit together.
- Material tradeoffs or known limits supported by the change.

Do not invent behavior, impact, or rationale. Omit uncertain claims or identify the specific missing fact needed to write them accurately.

## Write for a reviewer

Lead with one or two visible sentences explaining why the change exists and what will be different. Give one concrete before-and-after case when behavior changes. A reviewer should understand the outcome without opening a collapsed section.

Choose sections for the actual change:

- **Summary:** Keep the purpose, resulting behavior, and necessary context visible at the top.
- **Review path:** For a multi-part PR, show the few logical changes in the order a reviewer should read them, with short diff excerpts that show what changed at each substantive step.
- **Performance considerations:** Explain a measured or code-supported performance change or tradeoff when it matters.
- **Production readiness:** Explain relevant operational changes, such as alerts, metrics, or logs, when they are part of the PR.
- **Risk assessment:** State a material deployment risk and its mitigation when the change creates one. Keep the risk visible; put supporting detail in a collapsible section if useful.

Omit sections that add no information. Do not fill them with generic assurances.

Order the review path by purpose or dependency. For each substantive step, link directly to a representative changed line in the hosted PR diff, explain the before-and-after behavior, and show a short `diff` fenced block copied from that hunk. Preserve the `-` and `+` lines and any context needed to understand them. Choose the smallest representative hunk or contiguous part of one; do not replace it with new-code-only snippets, pseudocode, invented diff lines, entire functions, or secrets. For an addition without removed lines, include nearby unchanged context when it helps locate the change. Omit a diff excerpt only when there is no useful textual change to show. Explain how the steps connect.

Get each link from the hosted diff:

- **GitHub:** In **Files changed**, click the relevant changed line number. Use the resulting PR `/files#diff-...R<line>` URL for an added line or `/files#diff-...L<line>` for a removed line. A `#diff-...` file anchor without a line suffix is insufficient. Do not use **View file → Copy permalink**, which points to the resulting file contents.
- **GitLab:** In **Changes**, copy the link from the exact changed line number. A link that selects only the file is insufficient.

Open each URL to confirm it selects or scrolls to the intended changed line. Do not link to a repository file, blob permalink, branch snapshot, file-level diff anchor, or the generic diff tab. If a working changed-line link cannot be obtained, use a plain file path beside the diff excerpt and report the missing link; do not substitute a broader link. Refresh and recheck links and excerpts when later pushes change the diff.

Put the review path and other supporting explanation in focused collapsible `<details>` sections with specific `<summary>` labels. Keep each section focused on one question a reviewer is likely to have, such as how a flow works or why a boundary changed.

````markdown
<One or two sentences explaining the problem and resulting behavior.>

<details>
<summary>Review path</summary>

1. **<Foundational change>** — [<changed file>](<verified PR diff link>): <what these lines do and why they matter>.
   ```diff
   -<old line copied from the diff>
   +<new line copied from the diff>
   ```
2. **<Dependent change>** — [<changed file>](<verified PR diff link>): <how it uses the first change>.
   ```diff
   -<old line copied from the diff>
   +<new line copied from the diff>
   ```

</details>
````

Keep material risks or known limits visible when they affect the review decision. Keep issue references visible. Occasionally include a simple, high-level Mermaid diagram inside a collapsible section when a changed flow, state transition, or component relationship is easier to grasp visually. Label it in plain language and include only the parts needed to explain the change. Skip the diagram when a sentence or short list is clearer. Do not repeat the opening summary inside the sections or list every file merely because it changed.

Keep the body proportional to the change. A small PR may need only two sentences and no collapsible sections. Follow the repository's PR body conventions, including any exclusions on testing details or agent attribution.

## Finish

Read the body as a reviewer who has not seen the implementation. Check that the visible text answers why the change exists and what behavior changes, and that every review-path link lands on the exact changed line discussed in that step. Return the complete PR body and any specific missing fact or line link needed to make it accurate. Do not create or update the PR; `code-create-pr` handles publication.
