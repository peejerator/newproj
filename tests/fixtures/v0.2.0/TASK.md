# Task

Status: active
Tier: standard
Task ID:
Base commit: 12712faf2f4a3952f5b90f226dbc307b8fab26c8
Target branch: main
Issue:
PR:

## Goal

`newproj new` produces a finished project: every project fact is filled in unless the user explicitly skipped it or marked it as a TODO, nothing is left blank silently, and the commands it lists work immediately.

## Context

Agreed task branch: `new-no-blanks`. Agreed target: `main`.

Acceptance criteria confirmed by the user: 2026-12-26

Decided by the user on 2026-12-26:

- There are no blanks after `newproj new`, except where the user explicitly chooses one. For each text question the user can answer, type `skip` to leave the item out, or type `todo` to keep it as a TODO to fix later. Doctor points out what remains.
- The project moves toward OMP in small steps. OMP comes first; Claude Code and Codex must still be able to work in a generated project.
- The smaller plan replaces the plugin and migration design. This task covers only `newproj new`.
- Only Python gets a working starter now. For other languages, `newproj new` asks for the commands.
- The Python starter uses uv, pytest, and ruff, with a `src/` package, a small command that prints the project name and version, and one passing test.
- `newproj new` asks who makes commits and which areas always need extra care (`none` is valid). Conventions come from the starter and are not asked.
- On this task the agent commits on the task branch, so the implement and review loop can run without stopping. The user approved this change to the contract and to the commit rules in `AGENTS.md` after the task was first committed. The acceptance criteria did not change.

Facts established from the repository on 2026-12-26:

- `template/AGENTS.md.jinja` writes `TODO` for the description (when empty), the build, test, run, and lint commands, the conventions, and the formal-tier areas. Its Environment section is an instruction to fill it in later.
- `copier.yml` asks only for the description, languages, license, and MIT copyright holder. An empty description is accepted.
- Without a terminal, `source.render` prints a notice and uses the default answers.
- `newproj doctor` does not report placeholders. `pokemon-content` still has one at `AGENTS.md:57` after bootstrap and five accepted tasks.
- `newproj adopt` renders the same template, so template changes affect it.
- `tests/test_render.py` and `tests/fixtures/behavior/shared.py` depend on the current `TODO` lines.
- The user's other local projects with a build manifest: four use Python with uv (`ohm-manager`, `plunj`, `pokemon-content`, `w101`) and one uses Java with Maven (`brewbot`).
- Spec 2.2 excludes language-specific bootstrapping and spec 9.3 allows placeholders. `docs/spec.md` is frozen, so both changes need an entry in `docs/ERRATA.md`.

- Decided by the user on 2026-12-31: `newproj` is only for the user's own projects, and agents make nearly all edits. The project facts in `AGENTS.md` and `README.md` have one standard format, which the generated `AGENTS.md` tells agents to keep. Doctor and adopt check only for that format and report anything else as not in the standard format; they do not interpret other wording or Markdown, and `newproj` does not depend on a Markdown parser. A finding blocks only if it affects creating a project with ordinary answers, the files `newproj` generates, or files that follow the standard format. Everything else is P3. This replaces the earlier decisions on how facts and TODO placeholders are recognized.

## Scope

In scope: the questions, the generated project-owned files, a language starter, non-interactive answers, the final summary, the doctor check, tests, `docs/ERRATA.md`, `README.md`, `CHANGELOG.md`, and `AGENTS.md` commands if they change.

Out of scope: the OMP plugin, `newproj migrate` and `newproj update`, changes to the skills or protocol, reducing the task and handoff files, and editing existing projects.

The agent commits the implementation, fixes, and review records on the task branch. The user makes every other commit and every push.

## Acceptance criteria

- AC-1: In a terminal, `newproj new` asks for every project fact that `AGENTS.md` and `README.md` contain and that it cannot derive. Each text question shows that `skip` leaves the item out and `todo` keeps it as a TODO. An empty answer is asked again. Languages and license are choices and must be chosen.
- AC-2: A generated project contains a `TODO` placeholder only for items the user marked `todo`, and no other instruction to fill something in later, for any combination of answers, skips, and TODOs.
- AC-3: A skipped item is absent from the generated files. An item marked `todo` appears in its normal place as a `TODO` that names what is missing. The last lines `newproj new` prints list the TODO items and the skipped items separately, each with its file, or say that nothing is left to fill in.
- AC-4: When Python is among the chosen languages, the project gets the Python starter (uv, pytest, ruff, a `src/` package, a command that prints the project name and version, and one test). Its listed test and lint commands pass and its run command exits 0 immediately after creation, with no edits. The initial commit contains the starter and `uv.lock`. If uv is missing, `newproj new` stops before writing anything; if creating the lockfile fails, it stops before committing and prints how to finish.
- AC-5: When Python is not among the chosen languages, `newproj new` asks for the build, test, run, and lint commands, and `none` is a valid answer.
- AC-6: Without a terminal, `newproj new` takes answers, skips, and TODOs from command-line options. If any are missing it lists all of them, exits nonzero, and writes nothing.
- AC-7: `newproj doctor` gives a WARN for each `TODO` placeholder left in `AGENTS.md` or `README.md`, with its file and line number, including placeholders written by earlier template versions. It lists each skipped item that is still missing as INFO. Neither makes doctor fail, and a filled-in item is no longer reported.
- AC-8: `newproj adopt` never adds starter files or overwrites project-owned files. Its report names each project fact that still needs filling in, instead of writing a placeholder.
- AC-9: `docs/ERRATA.md` has a new entry that records the changes to spec sections 2.2, 9.3, 19.1, 20.1, and 20.7. `docs/spec.md` is unchanged.
- AC-10: `uv run pytest` passes, with tests covering AC-1 to AC-8 and AC-11.
- AC-11: `newproj new` asks who makes commits and which areas always need extra care, and `AGENTS.md` states both answers as rules. Answering `none` for the areas adds no line and does not count as skipped.

## Relevant areas

- `copier.yml`, `template/AGENTS.md.jinja`, `template/README.md.jinja`
- `src/newproj/new.py`, `source.py`, `adopt.py`, `doctor.py`
- `tests/test_new.py`, `test_render.py`, `test_adopt.py`, `test_doctor.py`, `test_behavior.py`, `tests/fixtures/behavior/shared.py`

## Validation

- `uv run pytest`
- Create a Python project in a terminal and run every command its `AGENTS.md` lists (AC-1, AC-4).
- CI on Linux, macOS, and Windows must pass before merging. It runs after the user pushes, so it is an integration check and not an acceptance criterion.

## Do not change

- `docs/spec.md`, and accepted entries in `docs/DECISIONS.md` and `docs/ERRATA.md`
- The skills, the protocol, and `state.py`
- The repositories of existing projects

## Open questions

None.
