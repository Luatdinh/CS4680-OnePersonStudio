# Independent QA — round 1

Review `runs/demo04/evidence/draft-r1.html` and `runs/demo04/output/team/index.html` against `runs/demo04/request.txt` and `roles/reviewer.md`. Run `python3 company.py --run runs/demo04 check team` and inspect the source. If a browser is available, test at 390 × 844 and 1440 × 900, including the hero CTA, keyboard focus, required and malformed form inputs, valid local-only feedback, and offline behavior. Distinguish browser observations from source inspection.

Write `runs/demo04/output/reviews/review-r1.md` with findings by requirement, evidence, impact, actionable fixes, and test limitations. Write `runs/demo04/output/reviews/review-r1.json` as an object with `verdict` set to `revise` and a nonempty `issues` array. For each genuine improvement supply `id`, `severity` (`major` or `minor`), `finding`, and `fix`. A real usability improvement is sufficient if the brief is otherwise satisfied. Save both files and run the assigned round 1 finish command.
