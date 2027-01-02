# Changelog

All notable changes to `newproj` are recorded here, one section per release (spec section 25).

## Unreleased

- Reviews by `/implement` use much less of your limits. Reviewers never start AI sessions: the implementer runs each test that needs one once, and saves the output for the reviewer. A review after a fix checks only what the fix touches, and keeps the earlier results.

## v0.3.0

A shorter workflow for one person working mostly in OMP.

- Ordinary requests use no workflow files. `TASK.md` and `HANDOFF.md` are only for a tracked task you ask for, or for unfinished work that moves to another tool. The workflow now assumes one computer, so nothing is committed just to move work. Their formats are unchanged.
- The agent protocol is about a quarter of its former length. OMP gives it to the main agent and to subagents from `.omp/RULES.md`.
- `/implement` and its reviewer agents now live in this repository (`omp/`). `uv run python scripts/install_omp.py` installs them for every project. `/implement plan <request>` starts a tracked task, and `/implement` carries it out. Any other request is ordinary work, so an instruction for the active task now starts with `task`. It does not support tracked tasks in projects that still have the workflow of v0.1.0 or v0.2.0.
- Three skills instead of six: `handoff` now also covers resuming, and `/implement` replaces `start-task` and `review`. `docs/PROMPTS.md` is gone.
- A tracked task adds one commit that is only bookkeeping, the acceptance commit. It states the review's outcome and the reviewing model. The review record stays uncommitted in `HANDOFF.md` until then.
- OMP lists each project skill once, without collision warnings.
- `newproj doctor` checks the new files, and gives a project made with an earlier version one warning that it has the older workflow.

## v0.2.0

Projects are complete as soon as they are created.

- `newproj new` leaves nothing blank silently. It asks for every project fact that `AGENTS.md` and `README.md` contain, including who makes commits and which areas always need extra care. Answer `skip` to leave an item out or `todo` to keep it as a TODO; the last lines it prints list both.
- `newproj new` without a terminal now needs every answer as an option (`--language`, `--license`, `--description`, and so on; see `newproj new --help`). It lists all missing options and writes nothing. Before, it used default answers.
- Python projects start with a working uv, pytest, and ruff setup: a `src/` package, a command that prints the project name and version, a test, and `uv.lock`. This needs `uv`.
- `newproj doctor` warns about each TODO placeholder in `AGENTS.md`, `README.md`, and `LICENSE`, including those of earlier versions, and lists project facts that are missing or not in the standard format. The generated `AGENTS.md` describes that format, so agents keep it.
- `newproj adopt` lists the project facts that are not in the standard format, with the line to write, instead of writing TODO placeholders. It never adds the Python starter.
- `newproj new` and `newproj adopt` no longer fail intermittently when Git maintenance repacks the local template repository during Copier's clone: they wait for a running maintenance or `gc` to finish, and retry the copy once if a Git command fails (issue #35).

## v0.1.0

Phase 1, the minimal working system (spec sections 2.3 and 28.1).

- `newproj new <name>`: creates a project from the Copier template, initializes Git, makes the first commit, and creates a private GitHub repository.
- `newproj adopt [path]`: adds the template to an existing repository without overwriting its files, reports collisions and line-ending renormalization, refuses a dirty working tree, and never commits.
- `newproj doctor [path]`: Phase 1 machine and project checks.
- The Copier template: `AGENTS.md`, `CLAUDE.md`, `TASK.md`, `HANDOFF.md`, `docs/AGENT_PROTOCOL.md`, `docs/PROMPTS.md`, `docs/DECISIONS.md`, `README.md`, `.env.example`, hygiene files (`.gitattributes`, `.gitignore`, `.editorconfig`), a `commit-msg` hook that rejects AI attribution, and an optional license.
- Six skills under `.agents/skills/`, with Claude Code pointers under `.claude/skills/`: `resume`, `handoff`, `bootstrap`, `start-task`, `review`, and `accept`.
- `state.py`: a standard-library report of task, working-tree, and history signals, with a `check` mode for the mechanical rules of `TASK.md` and `HANDOFF.md`.
