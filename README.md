# codex-self-team

Scaffold a **four-role Codex agent team** in any repository with one command —
planner, worker, tester, reviewer — coordinated through files, not chat history.

[中文说明](README.zh-CN.md)

## Why

A single coding agent that plans, implements, tests, and reviews its own work
will rubber-stamp itself. This scaffold separates the four jobs three ways:

| Role | Writes code? | Job |
|---|---|---|
| **planner** | no | Turns a request into a task card: goal, acceptance criteria, allowed-files whitelist, test commands |
| **worker** | yes, whitelist only | Implements one task card, nothing outside the whitelist |
| **tester** | no (report only) | Actually runs tests/builds, writes `.ai-team/review/test-report.md` with evidence |
| **reviewer** | no (read-only) | Judges the diff against the task card **and the tester's report** → APPROVE / REQUEST CHANGES |

- **Session isolation** — each role is its own subagent session
- **Permission isolation** — tester can't edit source, reviewer is read-only
- **Evidence isolation** — the reviewer trusts the test report, not the worker's claims

Nothing merges to `main` without a tester report and a reviewer APPROVE.

## Install

```bash
pip install codex-self-team
# or, from a checkout:
pip install -e .
```

Requires Python 3.11+. No runtime dependencies.

## Usage

```bash
cd your-repo
codex-self-team init
```

This writes (and never touches your global `~/.codex/config.toml`):

```
.codex/config.toml            # [agents] max_threads = 4, max_depth = 1
.codex/agents/planner.toml    # role definitions: model, effort, sandbox, instructions
.codex/agents/worker.toml
.codex/agents/tester.toml
.codex/agents/reviewer.toml   # sandbox_mode = "read-only"
.ai-team/README.md            # the workflow, in one page
.ai-team/tasks/_template.md   # task card template
.ai-team/review/test-report-template.md
AGENTS.md                     # team rules appended (created if missing)
```

Pick a model per role — e.g. a strong model for planner/reviewer, a fast one
for tester, or a different model family for the reviewer so it doesn't share
the worker's blind spots:

```bash
codex-self-team init \
  --model-planner <strong-model> \
  --model-worker <strong-model> \
  --model-tester <fast-model> \
  --model-reviewer <different-family-model>
```

Verify an existing scaffold any time:

```bash
codex-self-team doctor
```

`init` refuses to overwrite existing scaffold files unless you pass `--force`.

## Workflow per task

1. Main session gives the request to **planner** → task card in `.ai-team/tasks/`
2. **worker** implements within the card's allowed-files whitelist
3. **tester** runs the card's commands → `.ai-team/review/test-report.md`
4. **reviewer** judges diff + report → APPROVE / REQUEST CHANGES
5. Main session merges only on APPROVE. One task per main session;
   state lives in `.ai-team/`, so sessions stay disposable.

## Existing projects

The scaffold is additive and project-local. For a repo already in production,
keep the red list intact: entry points, routers, config, dependency manifests,
database schemas, and shared libraries stay off the worker's whitelist unless a
task card explicitly moves them on. Work on a branch; only the main session
merges after review.

## Development

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
