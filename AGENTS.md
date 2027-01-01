# newproj

`newproj` is a cross-platform Python CLI and Copier template that creates and adopts projects whose state lives in repository files (`AGENTS.md`, `TASK.md`, `HANDOFF.md`) instead of AI chat history, so work can move between AI tools and between macOS and Windows. The design is specified in `docs/spec.md` (revision 10, frozen).

## Agent protocol

At the start of every session, read and follow `template/docs/AGENT_PROTOCOL.md`.

This repository is built with the workflow it implements (spec section 2.5), so it follows the protocol it ships. Paths the protocol and skills name under `.agents/skills/` and `docs/AGENT_PROTOCOL.md` are under `template/` here; `TASK.md`, `HANDOFF.md`, `docs/DECISIONS.md`, and `docs/ERRATA.md` are at the repository root. The neutral copies live under `template/` here too, so wherever a skill runs `state.py`, run the template copy with `--neutral-dir` from the repository root instead:

- Report: `uv run --no-project template/.agents/skills/handoff/scripts/state.py --neutral-dir template/.agents/skills/handoff/neutral`
- Check: `uv run --no-project template/.agents/skills/handoff/scripts/state.py check --neutral-dir template/.agents/skills/handoff/neutral`

Each milestone in `docs/ROADMAP.md` is a standard task. Read only the spec sections that `TASK.md` cites; never load all of `docs/spec.md`.

## Spec changes

`docs/spec.md` is frozen. Never edit it. If implementation shows the spec is wrong, ambiguous, or incomplete, record the problem in `HANDOFF.md` blockers and ask the user. Accepted changes are recorded as entries in `docs/ERRATA.md` (append only).

## Commands

- Install dependencies: `uv sync`
- Run tests: `uv run pytest` (in parallel, one worker per CPU core; add `-n 0` for one process, for example to debug; `test_starter_commands_work` runs the real uv and needs the network when uv's cache is empty)
- Run the CLI from source: `uv run newproj --help`
- Copy `src/newproj/state.py` into the template after changing it (a test asserts the copies are byte-identical, D-002): `uv run python scripts/sync_state.py`
- Create a project from the working tree, for development: `uv run newproj new <name> --no-remote --template-path <path to this repository>` (E-002). Without a terminal, also pass every answer as an option; the command lists the missing ones (E-028)
- Adopt an existing repository from the working tree, for development: `uv run newproj adopt [path] --template-path <path to this repository>` (it never commits; run the `bootstrap` skill afterwards)
- Check a project: `uv run newproj doctor [path]`
- Set up a behavioral fixture (spec 23.2, D-008): `uv run python scripts/behavior.py setup <id> <dir>`, where `<id>` is `B1`, `B4`, `B5`, `B6`, `B9`, `B10`, or `B11` and `<dir>` is a new directory outside any Git repository; then follow `tests/fixtures/behavior/<id>/notes.md`
- Check it after the agent session: `uv run python scripts/behavior.py check <id> <dir>` (prints PASS, FAIL, or JUDGE with the items to judge from the transcript)
- Install `/implement` and its reviewer agents from `omp/` into `~/.omp/agent/`, for every project on this computer (D-013): `uv run python scripts/install_omp.py`. Other sessions use the installed copies, so install only reviewed versions.

(Update this section when commands change.)

## Environment

- Development machine: one Linux machine, reached over SSH from macOS and Windows (docs/ERRATA.md, E-023). Every change must still work on macOS (Apple Silicon) and Windows; CI checks both.
- Python is managed by `uv`. Requires Python 3.11 or newer.
- CI runs on GitHub Actions on Linux, macOS, and Windows for every push and pull request (docs/DECISIONS.md, D-003). The repository is public: never commit secrets, private data, or personal paths.
- Copier 9.18.2 is the tested minimum version (docs/ERRATA.md, E-001).

## Conventions

- Source in `src/newproj/` (src layout); tests in `tests/`; the Copier template in `template/` with `copier.yml` at the root.
- Standard library only for anything copied into generated projects (for example `state.py`); `newproj` itself depends only on Copier (D-002, D-012).
- One branch and one pull request per milestone (`docs/ROADMAP.md`). CI must pass on macOS and Windows before merging.
- LF line endings everywhere (`.gitattributes`).
- No em dashes or en dashes in prose or generated text.

## Rules

- Never commit secrets or credentials.
- Do not edit `docs/spec.md`.
- Do not rewrite accepted entries in `docs/DECISIONS.md` or `docs/ERRATA.md`; supersede them with new entries.
- Ask before adding a dependency.
- The agent may commit on a task branch while it works on an active task: the implementation, with `TASK.md` in its first commit, and fixes. `HANDOFF.md`, with the review record, stays uncommitted until acceptance (E-029). The user makes every other commit, including acceptance and anything on `main`; for those, stage the work and print the commit commands. The agent never pushes, merges, rebases, or opens a pull request.
- Print the commands left for the user, ending with `git push`, as one block joined with `&&`. Open the pull request only at acceptance, after every commit is pushed, so pushes before it run CI once rather than once for the push and once for the pull request: the `accept` block inserts `gh pr create --base main --title "<milestone title>"` (for example `"M5: newproj new and doctor"`) right after its first `git push`, before `git switch main`.
- Never add Co-Authored-By trailers, "Generated with" footers, or other AI attribution to commits or pull requests.

## Where to find more

- `TASK.md`: the tracked task, if there is one.
- `HANDOFF.md`: progress on it.
- `template/docs/AGENT_PROTOCOL.md`: the operating protocol.
- `omp/`: the `/implement` command and its reviewer agents, the only source of the copies in `~/.omp/agent/`.
- `template/.agents/skills/`: the `handoff`, `accept`, and `bootstrap` procedures. Root `.agents/skills/` and `.claude/skills/` hold only pointers to them (ERRATA E-014); edit the canonical skill under `template/` and keep the pointers' frontmatter identical.
- `docs/ROADMAP.md`: all Phase 1 milestones.
- `docs/DECISIONS.md`: implementation decisions.
- `docs/ERRATA.md`: changes to the frozen spec.
- `docs/spec.md`: the specification (read cited sections only).
