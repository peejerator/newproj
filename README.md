# newproj

Create and adopt projects whose state lives in the repository, not in an AI chat, so work can move between AI tools (Claude Code, Codex, GitHub Copilot, and others) and between macOS and Windows.

Status: in use on the author's own projects. Before v1.0.0, any release may change how it works; see `CHANGELOG.md`.

## What it does

- `newproj new <name>` asks for the project's facts, creates a project from a Copier template, initializes Git, and creates a private GitHub repository. A Python project starts with a working package, test, and lint setup (uv, pytest, ruff).
- `newproj adopt [path]` adds the same structure to an existing repository without overwriting its files, reports what needs review, and leaves the changes uncommitted for the `bootstrap` skill and the user.
- `newproj doctor` checks the machine and the project for problems.

Generated projects carry `AGENTS.md` (project instructions), a short agent protocol, and three skills that any repo-aware AI tool can follow: `handoff`, `accept`, and `bootstrap`. `TASK.md` (intended work) and `HANDOFF.md` (reported progress) stay empty unless you ask for a tracked task, or unfinished work has to move to another tool or computer.

## Working in a project

In OMP, `/implement` is the normal way to work:

- `/implement <request>` plans, implements, and proves a change, has another model review it, and fixes what blocks. It uses no workflow files and leaves the change uncommitted.
- `/implement plan <request>` starts a tracked task, for work that spans sessions or needs a recorded review. It asks its questions, shows the acceptance criteria, and after you confirm them writes `TASK.md` on a new branch and stops.
- `/implement` without a request carries out the tracked task, with at most three reviews. `/implement task <instruction>` does the same with an instruction for it. Then `/skill:accept` prepares the acceptance commit, the only one that is just bookkeeping.

The first word, `plan` or `task`, selects the form. Every other request is ordinary work, also while a task is active. In Claude Code and Codex, ask for a change as usual; `/handoff` and `/accept` (`$handoff` and `$accept` in Codex) work there too.

## Install

Needs `git` and `uv`, and `gh` to create GitHub repositories.

```bash
uv tool install git+https://github.com/peejerator/newproj@v0.2.0
newproj doctor
```

Run the same install command with a newer version to upgrade.

`/implement` and its two reviewer agents are installed once for all projects, from a checkout of this repository. Run it again after an update:

```bash
uv run python scripts/install_omp.py
```

## Answers for `newproj new`

In a terminal, `newproj new` asks for the languages, a description, the license, the build, test, run, and lint commands (Python projects get them from the starter), who makes commits, and which areas always need extra care. For every text question, `skip` leaves the item out and `todo` keeps it as a TODO to fill in later. The last lines it prints list both, and `newproj doctor` reports what is still open.

Without a terminal, give every answer as an option; if any are missing, `newproj new` lists them and writes nothing:

```bash
newproj new my-app --language python --license MIT --copyright-holder "Ann Example" \
  --description "Counts words in drafts." --commits user --formal-areas none
newproj new my-tool --language go --license none --description todo \
  --build "go build" --test "go test ./..." --run skip --lint none --commits agent --formal-areas "payments"
```

## Development

See `AGENTS.md` for commands and conventions, `docs/ROADMAP.md` for milestones, and `docs/spec.md` for the full specification.
