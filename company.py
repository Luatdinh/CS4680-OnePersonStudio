#!/usr/bin/env python3
"""One-person studio: real Herdr orchestration and auditable file handoffs."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROLES = {"coordinator": "codex", "copy": "claude", "design": "codex",
         "developer": "codex", "reviewer": "claude", "baseline": "codex"}
WORKERS = ("copy", "design", "developer", "reviewer")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    require(path.is_file() and path.stat().st_size > 0, f"Missing or empty: {path}")
    return path.read_text(encoding="utf-8")


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def get_json(path):
    return json.loads(read(path))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def relative(path):
    return str(path.relative_to(ROOT))


def run_path(value):
    path = (ROOT / value).resolve()
    require(path.parent == ROOT / "runs", "Run must be a direct child of runs/")
    require(re.fullmatch(r"[A-Za-z0-9_-]+", path.name), "Use only letters, numbers, underscores or hyphens in a run name")
    return path


def herdr(*args):
    cmd = ["herdr", *map(str, args)]
    print("Herdr:", " ".join(cmd[:4]), flush=True)
    result = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(f"Herdr failed: {result.stderr.strip() or result.stdout.strip()}\n"
                           "Inspect the affected pane before retrying; input may have been submitted.")
    return json.loads(result.stdout)


def initialize(run):
    require(not run.exists(), f"Run already exists: {run.name}. Choose a new name.")
    for folder in ("tasks", "done", "evidence", "output/team", "output/reviews",
                   "output/revisions", "output/final", "baseline"):
        (run / folder).mkdir(parents=True)
    shutil.copyfile(ROOT / "briefs/client.txt", run / "request.txt")
    shutil.copyfile(run / "request.txt", run / "baseline/request.txt")


def setup(run):
    for binary in ("herdr", "codex", "claude"):
        require(shutil.which(binary), f"Install and authenticate {binary} first; see README.")
    subprocess.run(["herdr", "status", "server"], cwd=ROOT, check=True)
    initialize(run)
    created = herdr("workspace", "create", "--cwd", ROOT, "--label", f"Studio {run.name}", "--focus")["result"]
    workspace = created["workspace"]["workspace_id"]
    panes = {"coordinator": created["root_pane"]["pane_id"]}
    layout_file = run / "layout.json"
    def save_layout():
        write_json(layout_file, {"workspace": workspace, "panes": panes, "tools": ROLES})
    save_layout()
    # Two-column team tab; another tab keeps the one-prompt baseline separate.
    for role, source, direction in (("copy", "coordinator", "right"),
                                    ("design", "copy", "down"),
                                    ("developer", "coordinator", "down"),
                                    ("reviewer", "developer", "down")):
        panes[role] = herdr("pane", "split", panes[source], "--direction", direction,
                            "--cwd", ROOT, "--no-focus")["result"]["pane"]["pane_id"]
        save_layout()
    base = herdr("tab", "create", "--workspace", workspace, "--cwd", run / "baseline",
                 "--label", "Single AI baseline", "--no-focus")["result"]
    panes["baseline"] = base["root_pane"]["pane_id"]
    save_layout()
    print(f"Layout created: {relative(layout_file)}", flush=True)
    for role in ROLES:
        start(run, role)
    print(f"Next: python3 company.py --run {relative(run)} boss")


def pane_for(run, role):
    return get_json(run / "layout.json")["panes"][role]


def start(run, role):
    pane = pane_for(run, role)
    name = f"{role}-{hashlib.sha256(run.name.encode()).hexdigest()[:6]}"
    herdr("pane", "rename", pane, f"{role} · {ROLES[role]}")
    herdr("agent", "start", name, "--kind", ROLES[role], "--pane", pane, "--timeout", 120000)


def boss(run):
    # Exactly one boss request, delivered only to the coordinator.
    require(not (run / "boss-submitted.json").exists(), "Boss request already submitted. Inspect coordinator pane.")
    prompt = (f"You are my coordinator. Read roles/coordinator.md and README.md. Run folder: {relative(run)}. "
              f"Here is my client request, preserved verbatim in {relative(run / 'request.txt')}:\n\n"
              f"{read(run / 'request.txt')}\n\nExecute the workflow in your role file using company.py; report the final outcome to me.")
    write_json(run / "boss-submitted.json", {"at": now(), "request_sha256": digest(run / "request.txt")})
    herdr("agent", "prompt", pane_for(run, "coordinator"), prompt)
    print("Boss request submitted to the coordinator. Watch the Herdr workspace.")


def baseline(run):
    marker = run / "baseline/submitted.json"
    require(not marker.exists(), "Baseline already submitted. Never send a second baseline prompt.")
    require(digest(run / "request.txt") == digest(run / "baseline/request.txt"), "Baseline brief differs")
    prompt = read(run / "baseline/request.txt") + "\nSave your deliverable as index.html in your current directory. Use only this request; do not inspect the team or other folders."
    write_json(marker, {"at": now(), "prompt": prompt, "tool": "codex"})
    herdr("agent", "prompt", pane_for(run, "baseline"), prompt, "--wait", "--timeout", 600000)
    read(run / "baseline/index.html")
    write_json(run / "baseline/completed.json", {"at": now(), "sha256": digest(run / "baseline/index.html")})
    print("Baseline completed; keep it separate from the team.")


def task_file(run, role, round_):
    return run / "tasks" / f"{role}-r{round_}.md"


def marker_file(run, role, round_):
    return run / "done" / f"{role}-r{round_}.json"


def validate_round(role, round_):
    require(role in WORKERS and 1 <= round_ <= 5, "Invalid worker or round (1–5)")
    require(role not in ("copy", "design") or round_ == 1, "Copy/design each have one round")


def review_result(run, round_):
    path = run / "output/reviews" / f"review-r{round_}.json"
    obj = get_json(path)
    verdict, issues = obj.get("verdict"), obj.get("issues")
    require(verdict in ("pass", "revise") and isinstance(issues, list), "Invalid reviewer schema")
    require((verdict == "pass" and not issues) or (verdict == "revise" and issues), "Verdict and issues disagree")
    require(round_ != 1 or verdict == "revise", "First review must request a real improvement")
    for issue in issues:
        require(isinstance(issue, dict) and issue.get("severity") in ("major", "minor") and
                all(isinstance(issue.get(k), str) and issue[k].strip() for k in ("id", "finding", "fix")),
                "Each issue needs id, severity, finding, fix")
    return obj


def dependencies(run, role, round_):
    if role == "developer" and round_ == 1:
        for name in ("copy", "design"):
            get_json(marker_file(run, name, 1))
    if role == "developer" and round_ > 1:
        get_json(marker_file(run, "reviewer", round_ - 1))
        require(review_result(run, round_ - 1)["verdict"] == "revise", "No revision requested")
    if role == "reviewer":
        dev = get_json(marker_file(run, "developer", round_))
        require(dev["website_sha256"] == digest(run / "output/team/index.html"), "Draft changed after developer completion")


def dispatch(run, role, round_):
    validate_round(role, round_)
    task = task_file(run, role, round_)
    read(task)
    dependencies(run, role, round_)
    done = marker_file(run, role, round_)
    require(not done.exists(), f"Already done: {done.name}")
    sent = run / "evidence" / f"dispatch-{role}-r{round_}.json"
    require(not sent.exists(), "Task already sent; inspect pane and completion marker before any manual recovery")
    command = f"python3 company.py --run {relative(run)}"
    prompt = (f"Read roles/{role}.md, {relative(run / 'request.txt')}, and {relative(task)}. "
              f"Work only within {relative(run)} on your assigned outputs. Do not read baseline files. "
              f"For website checks use {command} check team. When saved and verified, run {command} finish {role} {round_}. "
              "Do the work now, not just describe it.")
    write_json(sent, {"at": now(), "role": role, "round": round_, "tool": ROLES[role],
                      "task_sha256": digest(task), "prompt": prompt})
    herdr("agent", "prompt", pane_for(run, role), prompt, "--wait", "--timeout", 600000)
    get_json(done)
    print(f"DONE {role} r{round_} — {relative(done)}")


def finish(run, role, round_):
    validate_round(role, round_)
    task = task_file(run, role, round_)
    read(task)
    sent = get_json(run / "evidence" / f"dispatch-{role}-r{round_}.json")
    require(sent["task_sha256"] == digest(task), "Task was modified after dispatch")
    done = marker_file(run, role, round_)
    require(not done.exists(), "Already marked done")
    dependencies(run, role, round_)
    outputs = []
    extra = {}
    if role in ("copy", "design"):
        outputs = [run / "output" / f"{role}.md"]
    elif role == "developer":
        website = run / "output/team/index.html"
        read(website)
        if round_ > 1:
            require(digest(website) != digest(run / "evidence" / f"draft-r{round_-1}.html"), "Revision did not change HTML")
            revision = run / "output/revisions" / f"developer-r{round_}.md"
            read(revision)
            outputs.append(revision)
        snapshot = run / "evidence" / f"draft-r{round_}.html"
        require(not snapshot.exists(), "Draft snapshot already exists")
        shutil.copyfile(website, snapshot)
        outputs.append(snapshot)
        extra["website_sha256"] = digest(snapshot)
    else:
        review = review_result(run, round_)
        outputs = [run / "output/reviews" / f"review-r{round_}.{ext}" for ext in ("md", "json")]
        extra.update(verdict=review["verdict"], website_sha256=digest(run / "output/team/index.html"))
        if review["verdict"] == "pass":
            require(all(check_html(run / "output/team/index.html").values()), "Cannot pass while static checks fail")
    for output in outputs:
        read(output)
    write_json(done, {"role": role, "round": round_, "status": "done", "at": now(),
                     "tool": ROLES[role], "task": relative(task), "task_sha256": digest(task),
                     "outputs": {relative(p): digest(p) for p in outputs}, **extra})
    print(f"Marked {role} r{round_} done.")


class Inspector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.texts = []
        self.hidden = None

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        if tag in ("style", "script"):
            self.hidden = tag

    def handle_endtag(self, tag):
        if tag == self.hidden:
            self.hidden = None

    def handle_data(self, data):
        if not self.hidden:
            self.texts.append(data)


def check_html(path):
    html = read(path)
    p = Inspector()
    p.feed(html)
    visible = " ".join(p.texts).lower()
    tags = [t for t, _ in p.tags]
    elements = [a for t, a in p.tags if t == "input"]
    labels = {a.get("for") for t, a in p.tags if t == "label" and a.get("for")}
    ids = {a.get("id") for _, a in p.tags if a.get("id")}
    required_email = any(a.get("type") == "email" and "required" in a and a.get("id") in labels for a in elements)
    required_name = any(a.get("type", "text") == "text" and "required" in a and a.get("id") in labels for a in elements)
    offline = not any(str(a.get(k, "")).lower().startswith(("http:", "https:", "//"))
                      for t, a in p.tags for k in ("src", "href", "action", "srcset") if t != "a")
    offline = offline and not any(token in html.lower() for token in ("@import", "fetch(", "xmlhttprequest", "url(http", "url('http", 'url("http'))
    return {
        "shop name": "fern" in visible and "finch" in visible,
        "three products and exact prices": all(x in visible for x in ("snake plant", "$24", "pothos", "$18", "zz plant", "$32")),
        "care light and watering terms": "light" in visible and "water" in visible,
        "semantic landmarks and headings": all(t in tags for t in ("main", "h1", "h2", "section", "footer")),
        "valid internal section link": any(a.get("href", "").startswith("#") and a["href"][1:] in ids for t, a in p.tags if t == "a"),
        "responsive viewport and styles": any(a.get("name") == "viewport" for t, a in p.tags if t == "meta") and "style" in tags,
        "labeled required name and email": "form" in tags and required_name and required_email,
        "local-only form and inline script": "script" in tags and "preventdefault" in html.lower() and any(x in visible for x in ("not sent", "no email", "not send", "local-only", "local only", "demo form", "nothing is sent", "not be sent")),
        "no obvious remote dependencies": offline,
    }


def comparison(run, round_):
    team = check_html(run / "output/team/index.html")
    baseline_path = run / "baseline/index.html"
    base = check_html(baseline_path) if baseline_path.is_file() else None
    lines = ["# Single AI vs. multi-agent team", "", "Both received the exact same client brief (baseline: one prompt, Codex).",
             "These are static checks, not a full browser/accessibility audit.", "", "| Static check | Single AI | Reviewed team |", "|---|---|---|"]
    for name, result in team.items():
        lines.append(f"| {name} | {('PASS' if base[name] else 'FAIL') if base is not None else 'Not produced'} | {'PASS' if result else 'FAIL'} |")
    lines.extend(["", f"Team: {sum(team.values())}/{len(team)} checks. " + (f"Baseline: {sum(base.values())}/{len(base)} checks." if base is not None else "Baseline unavailable; do not claim a win."),
                  "", f"First draft: evidence/draft-r1.html. Final reviewed draft: evidence/draft-r{round_}.html.",
                  "Review reports and revision notes record qualitative differences. Inspect both pages at phone/desktop widths, test the form, and report any tradeoffs (quality, latency, effort); a tie is valid."])
    (run / "comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_json(run / "evidence/checks.json", {"team": team, "baseline": base, "first_draft": check_html(run / "evidence/draft-r1.html")})


def publish(run, round_):
    require(2 <= round_ <= 5, "Publish requires at least two rounds")
    website = run / "output/team/index.html"
    for role in ("copy", "design"):
        get_json(marker_file(run, role, 1))
    for n in range(1, round_ + 1):
        dev = get_json(marker_file(run, "developer", n))
        reviewer = get_json(marker_file(run, "reviewer", n))
        require(dev["website_sha256"] == reviewer["website_sha256"] == digest(run / "evidence" / f"draft-r{n}.html"), "Evidence mismatch")
        require(reviewer["verdict"] == ("pass" if n == round_ else "revise"), "Invalid review sequence")
        for record in (dev, reviewer):
            for name, sha in record["outputs"].items():
                require(digest(ROOT / name) == sha, f"Changed artifact: {name}")
    require(digest(website) == reviewer["website_sha256"], "Current HTML differs from reviewed draft")
    require(all(check_html(website).values()), "Static checks failed")
    baseline_record = get_json(run / "baseline/completed.json")
    require(digest(run / "baseline/index.html") == baseline_record["sha256"], "Baseline changed since completion")
    shutil.copyfile(website, run / "output/final/index.html")
    comparison(run, round_)
    write_json(run / "evidence/publication.json", {"at": now(), "approved_round": round_, "website_sha256": digest(website)})
    print(f"PUBLISHED: {relative(run / 'output/final/index.html')}")


def complete(run):
    publication = get_json(run / "evidence/publication.json")
    summary = run / "summary.md"
    read(summary)
    require(digest(run / "output/final/index.html") == publication["website_sha256"], "Final website was modified")
    write_json(run / "done/coordinator.json", {"status": "done", **publication, "summary_sha256": digest(summary)})
    print("Coordinator complete.")


def status(run):
    print("RUN", relative(run))
    for role in WORKERS:
        for task in sorted((run / "tasks").glob(f"{role}-r*.md")):
            suffix = task.stem
            done = run / "done" / f"{suffix}.json"
            sent = run / "evidence" / f"dispatch-{suffix}.json"
            print(f"  {suffix:20} {'DONE' if done.exists() else 'SENT' if sent.exists() else 'READY'}")
    print("  baseline:", "DONE" if (run / "baseline/completed.json").exists() else "not completed")
    print("  publication:", "DONE" if (run / "done/coordinator.json").exists() else "not completed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, help="runs/NAME (choose a fresh name for setup)")
    subs = parser.add_subparsers(dest="cmd", required=True)
    for name in ("setup", "boss", "baseline", "status", "complete"):
        subs.add_parser(name)
    subs.add_parser("start").add_argument("role", choices=ROLES)
    for name in ("dispatch", "finish"):
        sub = subs.add_parser(name)
        sub.add_argument("role", choices=WORKERS)
        sub.add_argument("round", type=int)
    subs.add_parser("check").add_argument("target", choices=("team", "baseline", "final"))
    subs.add_parser("publish").add_argument("round", type=int)
    args = parser.parse_args()
    run = run_path(args.run)
    if args.cmd != "setup":
        require(run.is_dir(), "Run not found. Execute setup first.")
    if args.cmd in ("setup", "boss", "baseline", "status", "complete"):
        globals()[args.cmd](run)
    elif args.cmd == "start":
        start(run, args.role)
    elif args.cmd in ("dispatch", "finish"):
        globals()[args.cmd](run, args.role, args.round)
    elif args.cmd == "publish":
        publish(run, args.round)
    else:
        path = run / ("baseline/index.html" if args.target == "baseline" else f"output/{args.target}/index.html")
        results = check_html(path)
        print(json.dumps(results, indent=2))
        print(f"{sum(results.values())}/{len(results)} static checks passed")
        return 0 if all(results.values()) else 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, KeyError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
