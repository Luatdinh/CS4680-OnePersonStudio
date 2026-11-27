# OnePerson Studio

**CS4680 Prompt Engineering — Assignment 5: Your One-Person Company**

OnePerson Studio is a fictional web development agency operated by one human boss and a team of AI agents. The first client, Fern & Finch, is a fictional plant shop that needs a responsive landing page. The team produces the site through file-based collaboration, independent QA and revision. A fresh single-agent session receives the same request once as a baseline.

## 1. Team

| Role | Tool | Job | Output |
|---|---|---|---|
| Coordinator / PM | Codex | Only interface with boss; creates and delegates tasks | Task files, summary |
| Copywriter | Claude Code | Client-facing content | `copy.md` |
| UX designer | Codex | Visual and interaction specifications | `design.md` |
| Developer | Codex | Builds and revises page | `team/index.html`, revision notes |
| QA reviewer | Claude Code | Independent review and re-review | Review reports and verdict JSON |

The sixth terminal is an independent single-agent Codex baseline, not a team member. All six terminals are contained within one Herdr workspace. See `roles/` for each team's job, inputs, outputs and quality bar.

```mermaid
flowchart TD
    B[Human boss] --> C[Coordinator]
    C --> W[Copywriter]
    C --> D[UX designer]
    W --> F[Developer]
    D --> F
    F --> Q[QA reviewer]
    Q -->|Revision request| C
    C -->|Revision task| F
    Q -->|Pass after revision| P[Published website]
    C --> S[Single AI baseline]
    P --> R[Comparison]
    S --> R
```

## 2. Install and authenticate (macOS)

You need Python 3.9+, Git, Node/npm for Codex, Herdr, and access to both Codex and Claude Code. The project itself uses only the Python standard library. AI subscriptions or API billing are separate; check your accounts before running. No API key is stored by this repo.

With Homebrew already installed:

```bash
brew install herdr
npm install -g @openai/codex
```

Install Claude Code following its official [setup page](https://code.claude.com/docs/en/setup) (if already installed, skip). See [Herdr installation](https://herdr.dev/tui/docs/install/) and [Codex CLI](https://developers.openai.com/codex/cli/) for their official instructions. Open each CLI once and log in using your account before launching the project:

```bash
codex
# Exit after successful login (Ctrl+C or the CLI exit command).
claude
# Exit after successful login.
```

Verify:

```bash
python3 --version
herdr --version
codex --version
claude --version
herdr agent --help
```

Use a Herdr version supporting `agent start`, `agent prompt`, `pane split` and `workspace create`. CLI commands follow [the official agent automation guide](https://herdr.dev/tui/docs/agent-automation/) and [CLI reference](https://herdr.dev/tui/docs/cli-reference/). If your installed version is older, update using the same installation method.

## 3. Run the company (real AI run)

Extract the project, open its folder in VS Code, and open a terminal at the **repository root**. Initialize Git if needed before starting agent CLIs:

```bash
git init -b main
python3 -m unittest discover -s tests -v
```

**Terminal 1:** start Herdr and leave it open.

```bash
herdr
```

**Terminal 2:** run the setup script (same repository root):

```bash
python3 company.py --run runs/demo01 setup
```

This makes a new Herdr workspace, five team terminals and a separate baseline tab. It starts real interactive Codex/Claude sessions. Authentication or folder-trust prompts may need your attention. Approve only expected project-folder operations; never disable sandboxing globally. If a startup fails, inspect the named pane in Herdr; finish login/trust there. If the agent never started and the pane is back at a shell, retry with `python3 company.py --run runs/demo01 start ROLE`. Do not restart an agent that is already running. Once all six agents are ready, submit your only boss request:

```bash
python3 company.py --run runs/demo01 boss
```

The exact client request is in `briefs/client.txt`. Edit it *before* setup if desired, but the checker is specific to Fern & Finch. The boss submission includes instructions to the coordinator to perform the workflow. Watch the PM pane and the other terminals in Herdr. The coordinator autonomously creates the tasks and calls the dispatch commands. The workers read/write shared files, so no manual copy/paste of work is needed.

```bash
python3 company.py --run runs/demo01 status
```

If an agent gets blocked, inspect the actual pane, approve only the expected local operations, and ask the coordinator to continue from the existing state. The `dispatch` and `baseline` commands guard against accidentally sending duplicate prompts. If a dispatch times out but work eventually completes, the coordinator can inspect its done marker and proceed; if the agent has failed without completing, report the failed run and start a fresh run name rather than falsifying evidence. Do not manually mark tasks complete on behalf of agents.

## 4. Results and evidence

During a successful run the folder contains:

```text
runs/demo01/
  request.txt                 # original brief
  tasks/                      # tasks written by coordinator
  done/                       # worker-written completion markers
  evidence/                   # dispatch records, draft snapshots, checks
  baseline/                   # independent one-prompt result
    index.html
    submitted.json            # exact baseline prompt
  output/
    copy.md
    design.md
    team/index.html           # working draft
    reviews/review-r1.md      # feedback
    reviews/review-r1.json
    revisions/developer-r2.md # how issues were addressed
    reviews/review-r2.md      # re-review; further rounds if needed
    final/index.html          # only produced after QA pass
  comparison.md               # objective side-by-side static checks
  summary.md                  # coordinator's qualitative assessment
```

Open both results in a browser (macOS):

```bash
open runs/demo01/output/final/index.html
open runs/demo01/baseline/index.html
python3 company.py --run runs/demo01 check final
python3 company.py --run runs/demo01 check baseline
```

The checker verifies nine static signals; it cannot prove the page looks good, all contrast ratios pass, or interaction works in a browser. Use `docs/browser-checklist.md` to test both versions using the same rubric, then record actual observations. Do not claim the team is superior if the baseline ties or wins. Record elapsed time and tradeoffs from the actual run.

## 5. Prompt engineering

- **Persona Pattern:** distinct role instructions with duties and boundaries (copywriter, designer, engineer, QA, coordinator).
- **Task Decomposition:** coordinator turns the boss brief into small dependent task files, each with acceptance criteria.
- **Structured Output:** fixed file locations, round identifiers, completion JSON, and a QA verdict schema allow reliable handoffs.
- **Iterative Refinement:** QA returns a concrete improvement; coordinator sends a revision task and developer changes the actual HTML before independent re-review.
- **Constraints / Critic Pattern:** exact client requirements and independent critical checks reduce drift and encourage evidence-based quality.

## 6. Submission

After an actual run and browser check, review the repo for secrets or personal details, then commit source and real run artifacts (layout IDs are ignored):

```bash
git status --short
git add .
git commit -m "Implement and demonstrate OnePerson Studio agent workflow"
```

Create a new GitHub repository, then set its actual URL and push:

```bash
git remote add origin https://github.com/YOUR-USERNAME/CS4680-OnePerson-Studio.git
git push -u origin main
```

Record a 1–2 minute video showing your real Herdr workspace, boss request, file handoffs, QA rejection/revision/pass, both sites, and measured comparison. Use `docs/demo-script.md` for a 100-second outline. Publish the video (e.g. an unlisted YouTube video accessible to the instructor) and submit both links via the course form: https://forms.gle/nMHp5owwYidszwt58. Verify the deadline in Canvas.

## Verification status

The code and local workflow tests can be run without AI accounts. They use test fixtures and mocked Herdr responses, not a claimed live agent run. The **actual** assignment evidence requires running Herdr with both authenticated CLIs, creating the real outputs and recording the video. No pre-generated results or invented comparison scores are included.
