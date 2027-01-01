# newproj

Create and adopt projects whose state lives in the repository, not in an AI chat, so work can move between AI tools (Claude Code, Codex, GitHub Copilot, and others) and between macOS and Windows.

Status: in use on the author's own projects. Before v1.0.0, any release may change how it works; see `CHANGELOG.md`.

## What it does

- `newproj new <name>` asks for the project's facts, creates a project from a Copier template, initializes Git, and creates a private GitHub repository. A Python project starts with a working package, test, and lint setup (uv, pytest, ruff).
- `newproj adopt [path]` adds the same structure to an existing repository without overwriting its files, reports what needs review, and leaves the changes uncommitted for the `bootstrap` skill and the user.
- `newproj doctor` checks the machine and the project for problems.

Generated projects carry `AGENTS.md` (project instructions), `TASK.md` (intended work), and `HANDOFF.md` (reported progress), plus a shared agent protocol and skills that any repo-aware AI tool can follow.

## Install

Needs `git` and `uv`, and `gh` to create GitHub repositories.

```bash
uv tool install git+https://github.com/peejerator/newproj@v0.2.0
newproj doctor
```

Run the same install command with a newer version to upgrade.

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
