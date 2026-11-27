# Fern & Finch delivery

Published `output/final/index.html` locally after independent QA passed round 2. The complete site opens as a local file.

## Contributions

- Copy defined the shop introduction, plant descriptions and care tips, beginner guide, and contact messages in `output/copy.md`.
- Design specified the botanical palette, system typography, responsive layouts, illustration approach, and accessible form states in `output/design.md`.
- Development built the single-file page and recorded both fixes in `output/revisions/developer-r2.md`. The original and revised drafts are preserved under `evidence/`.
- Independent QA identified two improvements in round 1 and confirmed their resolution in round 2. The reports and verdicts are in `output/reviews/`.
- Coordination maintained the task briefs, dispatched handoffs, published the approved file, and ran the comparison.

## Revision

Q1 tightened validation to catch common missing-domain-suffix typos. In WebKit, the first draft and baseline accepted `a@b`, while the final page marked the field invalid and focused it without showing success. The final page still showed the explicit local-only confirmation for `viewer@example.com`.

Q2 moved the Plants divider from the heading to its section, allowing section padding to separate the rule from the heading. QA verified the selector and spacing in the source. WebKit confirmed the CTA still reaches `#plants`.

## Team and baseline

Both scored 9/9 on the static comparison in `comparison.md`. Source review confirmed the three exact prices and distinct care guidance in both. The baseline uses illustrated canvases with accessible names and includes a practical wooden-skewer tip for checking deeper soil. The team page uses inline SVG, gives a more detailed explanation of light levels, and provides persistent inline field errors. The baseline uses native browser validation and returned the same explicit local-only outcome for valid data.

Automated WebKit checks loaded both unchanged pages from disk with remote HTTP(S) resources blocked at 390 × 844 and 1440 × 900. Neither page had horizontal overflow at either size. Both had working Plants links, labeled required fields, rejection of empty fields and a plainly malformed email, and local confirmation with default submission prevented for valid input. No remote resources loaded.

The baseline took 2 minutes 9 seconds from its single prompt to recorded completion. The team took 6 minutes 16 seconds from first specialist dispatch to publication, covering six specialist dispatches including the revision and re-review. These are elapsed workflow times from the recorded timestamps.

There are no open QA issues. Browser checks were automated. Manual keyboard tabbing, screen-reader announcements, and a visual comparison of the rendered pages were unverified.
