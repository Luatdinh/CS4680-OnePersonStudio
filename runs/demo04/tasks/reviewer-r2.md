# Independent QA — round 2

Verify the revised Fern & Finch page against all requirements in `runs/demo04/request.txt` and `roles/reviewer.md`. Compare `runs/demo04/evidence/draft-r1.html`, `runs/demo04/evidence/draft-r2.html`, and `runs/demo04/output/team/index.html`. Read `runs/demo04/output/reviews/review-r1.md` and `.json` and `runs/demo04/output/revisions/developer-r2.md`.

Verify Q1 (a missing dotted domain displays an inline error, a valid address still yields local-only confirmation) and Q2 (divider separates sections, the CTA still targets the Plants heading). Check for regressions and run `python3 company.py --run runs/demo04 check team`. Test in a browser if available and report limitations accurately.

Save `runs/demo04/output/reviews/review-r2.md` with per-issue evidence, brief coverage, verdict and limitations. Save `runs/demo04/output/reviews/review-r2.json` with a `verdict` of `pass` and empty `issues` only if all criteria and prior findings are satisfied. Otherwise use `revise` and a nonempty `issues` array with `id`, `severity`, `finding`, and `fix`. Use the assigned round 2 finish command.
