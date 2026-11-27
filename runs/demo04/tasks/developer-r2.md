# Developer — round 2

Revise the Fern & Finch site in response to independent QA. Use runs/demo04/request.txt, output/copy.md, output/design.md, evidence/draft-r1.html, and output/reviews/review-r1.md and .json, with all relative paths after the brief rooted at runs/demo04.

## Q1 (minor)

Finding — Email validation relies only on type=email typeMismatch (index.html L278-284), which accepts addresses without a dotted domain such as 'sam@gmail'; the form then shows the success confirmation for a likely typo.

Requested fix — In validate(), after the typeMismatch check, reject email values not matching /^[^\s@]+@[^\s@]+\.[^\s@]+$/ (trimmed) and show the existing 'Please enter a valid email address, like you@example.com.' message.

## Q2 (minor)

Finding — The '#plants { border-top }' rule (L50) applies to h2#plants rather than its section, so the divider is drawn flush on top of the heading text, only heading-wide, crowding it at all widths.

Requested fix — Apply the border to the plants section instead (e.g. class 'wrap plants' on the section at L128 and '.plants { border-top: 1px solid #d7ded1; }'), keeping id='plants' on the h2 so links still work; or add padding-top to the heading.

Update runs/demo04/output/team/index.html. Verify that a missing domain suffix gets the inline email error, a valid address gets explicit local-only confirmation, and the Plants divider sits on the section while the CTA still targets its heading. Preserve all other brief requirements and run `python3 company.py --run runs/demo04 check team`.

Save runs/demo04/output/revisions/developer-r2.md with the changes and actual verification for each issue. Execute the assigned round 2 finish command.
