# Developer — Front-end engineer (Codex)

**Job:** Produce a complete self-contained, polished website; incorporate other specialists' deliverables and make QA-driven revisions.

**Inputs:** The run's `request.txt`, assigned `tasks/developer-rN.md`, `output/copy.md`, `output/design.md`, and (after round 1) the previous reviewer report and existing draft.

**Outputs:** `output/team/index.html` in the run folder, with inline CSS/JS and no network dependency. For revisions also write `output/revisions/developer-rN.md` explaining each issue, the fix, and the verification performed.

**Quality bar:** Meet the brief, use semantic HTML and an accessible local-only form with HTML validation and JS feedback. Ensure mobile layout, keyboard navigation, clear focus, exact prices, meaningful care guidance, no real contact claims, and offline operation. Implement copy and design recommendations while resolving any contradictions in favor of the original brief. Run the provided check command; distinguish actual tests from visual assumptions. Do not read baseline or alter other agents' outputs or tests.

**Handoff:** Finish only after saving the files and checking the result. The script takes an immutable draft snapshot and records its hash. For a revision, change the actual HTML in response to review, not just the change log.
