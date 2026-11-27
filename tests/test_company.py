"""Synthetic test fixtures ONLY: no actual AI or Herdr session is claimed."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import company as c


HTML = '''<!doctype html><html lang="en"><head><title>Fern & Finch</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>body{max-width:100%;}</style></head>
<body><main><h1>Fern &amp; Finch</h1><a href="#plants">Plants</a><section id="plants"><h2>Plants</h2>
<p>Snake Plant $24, Pothos $18, ZZ Plant $32. Light and water.</p></section>
<section><h2>Contact</h2><form><label for="name">Name</label><input id="name" required>
<label for="email">Email</label><input type="email" id="email" required><button>Submit</button></form>
<p>No email is sent.</p></section></main><footer>Fern &amp; Finch</footer>
<script>document.querySelector('form').addEventListener('submit',e=>e.preventDefault());</script></body></html>'''


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.run = self.root / "runs/test"
        self.root_patch = patch.object(c, "ROOT", self.root)
        self.root_patch.start()
        self.addCleanup(self.root_patch.stop)
        (self.root / "briefs").mkdir()
        (self.root / "briefs/client.txt").write_text("Test brief")
        c.initialize(self.run)
        c.write_json(self.run / "layout.json", {"panes": {r: r for r in c.ROLES}})

    def write(self, rel, contents):
        path = self.run / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents)
        return path

    def task(self, role, n):
        task = self.write(f"tasks/{role}-r{n}.md", "Synthetic test task")
        c.write_json(self.run / "evidence" / f"dispatch-{role}-r{n}.json", {"task_sha256": c.digest(task)})

    def deliver(self, role, n):
        self.task(role, n)
        if role in ("copy", "design"):
            self.write(f"output/{role}.md", "Synthetic fixture")
        elif role == "developer":
            self.write("output/team/index.html", HTML + (f"<!-- Revision {n} -->" if n > 1 else ""))
            if n > 1:
                self.write(f"output/revisions/developer-r{n}.md", "Synthetic revision note")
        elif role == "reviewer":
            self.write(f"output/reviews/review-r{n}.md", "Synthetic review")
            self.write(f"output/reviews/review-r{n}.json", json.dumps(
                {"verdict": "revise", "issues": [{"id": "T1", "severity": "minor", "finding": "test", "fix": "test"}]}
                if n == 1 else {"verdict": "pass", "issues": []}))
        c.finish(self.run, role, n)

    def baseline(self):
        file = self.write("baseline/index.html", HTML)
        c.write_json(self.run / "baseline/completed.json", {"sha256": c.digest(file)})

    def through_first_review(self):
        self.deliver("copy", 1)
        self.deliver("design", 1)
        self.deliver("developer", 1)
        self.deliver("reviewer", 1)

    def full_review(self):
        self.through_first_review()
        self.deliver("developer", 2)
        self.deliver("reviewer", 2)
        self.baseline()

    def test_same_brief_and_no_outside_run_path(self):
        self.assertEqual(c.digest(self.run / "request.txt"), c.digest(self.run / "baseline/request.txt"))
        with self.assertRaises(ValueError):
            c.run_path("../outside")

    def test_static_signals(self):
        path = self.write("baseline/index.html", HTML)
        self.assertTrue(all(c.check_html(path).values()))
        path.write_text(HTML.replace("$24", "$1").replace('type="email"', 'type="text"'))
        result = c.check_html(path)
        self.assertFalse(result["three products and exact prices"])
        self.assertFalse(result["labeled required name and email"])

    def test_missing_dependency(self):
        self.task("developer", 1)
        with self.assertRaises(ValueError):
            c.dispatch(self.run, "developer", 1)

    def test_single_prompt_baseline(self):
        self.write("baseline/index.html", HTML)
        with patch.object(c, "herdr") as mocked:
            c.baseline(self.run)
            with self.assertRaises(ValueError):
                c.baseline(self.run)
        mocked.assert_called_once()
        self.assertIn("Test brief", mocked.call_args.args[3])

    def test_revision_cannot_only_change_notes(self):
        self.through_first_review()
        self.task("developer", 2)
        self.write("output/revisions/developer-r2.md", "Not changed")
        with self.assertRaisesRegex(ValueError, "Revision did not change"):
            c.finish(self.run, "developer", 2)

    def test_publish_requires_multiple_rounds(self):
        self.through_first_review()
        with self.assertRaises(ValueError):
            c.publish(self.run, 1)

    def test_publish_then_complete(self):
        self.full_review()
        c.publish(self.run, 2)
        self.assertTrue((self.run / "comparison.md").exists())
        self.assertEqual(c.digest(self.run / "output/final/index.html"), c.digest(self.run / "evidence/draft-r2.html"))
        self.assertFalse((self.run / "done/coordinator.json").exists())
        self.write("summary.md", "Synthetic summary")
        c.complete(self.run)
        self.assertTrue((self.run / "done/coordinator.json").exists())

    def test_tampering_after_review_prevents_publish(self):
        self.full_review()
        self.write("output/team/index.html", HTML + "unreviewed")
        with self.assertRaisesRegex(ValueError, "differs from reviewed"):
            c.publish(self.run, 2)

    def test_setup_allocates_six_distinct_panes_with_two_tools(self):
        run = self.root / "runs/setup-test"
        counter = 0
        def mock_herdr(*args):
            nonlocal counter
            if args[:2] == ("workspace", "create"):
                return {"result": {"workspace": {"workspace_id": "w1"}, "root_pane": {"pane_id": "w1:p0"}}}
            if args[:2] in (("pane", "split"), ("tab", "create")):
                counter += 1
                return {"result": {"pane": {"pane_id": f"w1:p{counter}"}, "root_pane": {"pane_id": f"w1:p{counter}"}}}
            return {"result": {}}
        with patch.object(c, "herdr", side_effect=mock_herdr) as call, \
                patch.object(c.shutil, "which", return_value="/fake/bin"), \
                patch.object(c.subprocess, "run"):
            c.setup(run)
        layout = c.get_json(run / "layout.json")
        self.assertEqual(len(set(layout["panes"].values())), 6)
        starts = [x.args for x in call.call_args_list if x.args[:2] == ("agent", "start")]
        self.assertEqual(len(starts), 6)
        self.assertEqual({x[x.index("--kind") + 1] for x in starts}, {"codex", "claude"})


if __name__ == "__main__":
    unittest.main()
