# Handoff

Last updated: 2026-12-27 by OMP/claude-opus-5-6
Branch: new-no-blanks
Task: standard
Environment: Linux

## Status

complete

## Completed

- AC-1, AC-5, AC-11: `newproj new` asks for every fact in a terminal (`src/newproj/facts.py`); commands only without Python
- AC-2, AC-3: the template renders answers, skips, and TODOs; the last lines printed summarize what is open
- AC-4: Python starter in `template/`, locked with `uv lock` before the initial commit
- AC-6: every answer is also an option; missing ones are listed and nothing is written
- AC-7: doctor reports placeholders and skipped items
- AC-8: adopt never renders the starter or a placeholder, and names the missing facts
- AC-9: `docs/ERRATA.md` E-028
- AC-10: tests for AC-1 to AC-8 and AC-11

## Current working area

- `copier.yml`, `template/`
- `src/newproj/`
- `scripts/behavior.py`
- `tests/`
- `docs/ERRATA.md`, `README.md`, `CHANGELOG.md`, `AGENTS.md`

## Validation

- PASS | uv run pytest | 685 passed, 1 skipped, covers AC-1 to AC-8, AC-10, AC-11 | Linux, uv 0.13.1 | implementer
- PASS | newproj new word-count in a pseudo-terminal with Python, then every command its AGENTS.md lists | all exit 0, working tree clean after them, covers AC-1 and AC-4 | Linux, uv 0.13.1 | implementer
- PASS | git diff 12712faf -- docs/spec.md | empty, covers AC-9 | Linux | implementer
- PASS | newproj new with 17 names special to uv, ruff, or the starter (foo-stubs, version, app, node-modules, ...), then the listed commands | all exit 0, covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new with 53 risky Python project names (ignored directories, standard library modules, tool names), then the listed commands | all exit 0, package committed, covers AC-4 | Linux, uv 0.13.1 | implementer
- NOT RUN | CI on macOS and Windows | runs after the user pushes | GitHub Actions | implementer
- PASS | uv run pytest | 675 passed, 1 skipped, covers AC-10 | Linux, uv 0.13.1, Python 3.13.5 | reviewer
- PASS | newproj new word-count in a pseudo-terminal with Python and MIT, empty answers, a TODO and a skip, then its five listed commands | asked again after empty answers, all commands exit 0, working tree clean, covers AC-1, AC-3, AC-4 | Linux, uv 0.13.1, project on Python 3.14.8 | reviewer
- PASS | newproj new gp in a pseudo-terminal with Go, answering none, skip, todo, and a command | asked for all four commands; files, summary, and doctor agree, covers AC-2, AC-3, AC-5, AC-11 | Linux | reviewer
- FAIL | newproj new <name> --language python,js-ts,java for 22 names, then the five listed commands | 21 names: all exit 0, src/ committed, working tree clean; foo-stubs: created and committed, but all five commands exit 2, AC-4 | Linux, uv 0.13.1, project on Python 3.14.8 | reviewer
- PASS | newproj new with uv lock failing (unreachable index), and with uv missing from PATH | exit 1; not committed, and the printed commands finish the project; nothing written without uv; covers AC-4 | Linux | reviewer
- PASS | newproj new without a terminal or options | exit 1, all options listed, nothing written, covers AC-6 | Linux | reviewer
- PASS | newproj doctor after skipping every item, then filling each in as its hint says, with the description "A linter for AGENTS.md files." | 8 INFO, then none, AC-7 | Linux | reviewer
- FAIL | newproj doctor after skipping the description and removing the "## Project" section, which holds only the name | the description of AGENTS.md is no longer listed although it is missing, AC-7 | Linux | reviewer
- PASS | newproj doctor on a render of the template at 12712faf | WARN with the right line for all 7 placeholders, AC-7 | Linux | reviewer
- PASS | newproj adopt on a repository with pyproject.toml, src/, tests/, a README.md that mentions AGENTS.md, and the downloaded Boost license; on one with an MIT text without a holder; and in a pseudo-terminal choosing Python | existing files unchanged, no starter, no placeholder, holder reported only for MIT, AC-8 | Linux | reviewer
- FAIL | newproj adopt with a README.md of only "App" underlined with "===", and with an AGENTS.md that has only a guidance sentence and commands | neither missing description is reported, AC-8 | Linux | reviewer
- PASS | copier update of a starter project whose tests/ was deleted, to a template with a changed starter | only template-owned files updated, starter not recreated, E-028 item 7 | Linux, Copier from uv.lock | reviewer
- PASS | git diff 12712faf -- docs/spec.md | empty, covers AC-9 | Linux | reviewer
- NOT RUN | CI on 009c3bd | environment: the commit is not pushed; the last two runs on the branch (52059992895, 52058044091), on earlier commits, failed within seconds | GitHub Actions | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/claude-opus-5-6, 2026-12-27
Reviewed at: 009c3bdf43457b8130bf102cd137a0f957a2e670
Contract: 24a1809dd3f52d76b1f345d9ae4c5aa195fcbcc4
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | pseudo-terminal runs with and without Python: every question shown, empty answers asked again, `skip` and `todo` on each text question; `test_terminal_asks_for_every_fact`
- AC-2: VERIFIED | templates read; `test_placeholders_match_the_answers` passes for each item answered, skipped, and todo, with and without the starter
- AC-3: VERIFIED | terminal runs: files and the last lines agree; `test_summary_*`
- AC-4: UNSATISFIED | works for 22 of the 23 project names created, and missing uv and a failed lock behave as required, but no listed command works for a name that ends in `-stubs` (finding 1)
- AC-5: VERIFIED | terminal run with Go: all four commands asked, `none` accepted
- AC-6: VERIFIED | run without options: all listed, exit 1, nothing written; `test_missing_options_*` and `test_invalid_options`
- AC-7: UNSATISFIED | placeholders are right, including earlier templates, and items filled in as the hints say are recognized, but a missing description can go unlisted (finding 2)
- AC-8: UNSATISFIED | no starter, overwrite, or placeholder, but the report omits a missing description in some files (finding 2)
- AC-9: VERIFIED | E-028 names sections 2.2, 9.3, 19.1, 20.1, and 20.7; `docs/spec.md` has no diff
- AC-10: VERIFIED | `uv run pytest` passes; tests read for AC-1 to AC-8 and AC-11
- AC-11: VERIFIED | `template/AGENTS.md.jinja` rules and generated files; `none` adds no line and is not in the summary

Findings:
- 1. P2, blocking: `template/pyproject.toml.jinja:21` writes `module-name` only when the package differs from the project name with underscores. For a name that ends in `-stubs`, uv_build then expects a type stub package. Reproduce: `newproj new foo-stubs --language python ...` succeeds and commits, then `uv build`, `uv run pytest`, and the other three listed commands exit 2 with "Expected a Python module at: src/foo-stubs/__init__.pyi". Adding `module-name = "foo_stubs"` under `[tool.uv.build-backend]` made build, test, and run work, so writing it always would fix this.
- 2. P2, blocking: `src/newproj/facts.py:114-119` (`has_description`) accepts text that is not a description, so a missing one is silently left out. (a) A README.md of only `App` and `===`: the underlined title counts as prose, and `newproj adopt` does not list `README.md: description`; with `# App` it does. (b) An AGENTS.md without a section such as `## Project`: any line below the title counts. After `newproj new d --description skip ...`, removing the `## Project` section, which holds only the name, makes doctor stop listing the description, because the template's own "Project instructions for AI agents..." line counts. `newproj adopt` does the same for "This file provides guidance to coding agents...". E-028 item 5 says prose "of the project's own below the title".
- 3. P3: `src/newproj/facts.py:63,79`: the last fix narrowed the command labels, so `- Run the app: ...`, `- Build the app: ...`, and `- Lint & format: ...` no longer count, and doctor and adopt list those commands as missing. All three counted at 8cc1217. The messages name the exact form and E-028 item 5 documents it, so this is not blocking, but the user's decision on exact labels covered only the two rules: ask whether it also covers commands.
- 4. P3: `src/newproj/new.py:251-253`: when `uv lock` fails, the TODO and skipped items are not printed, neither then nor by the finishing commands. Doctor still reports them.
- 5. P3: `src/newproj/new.py:118` (`lock`): inside a uv workspace whose members match the new directory, `uv lock` writes the parent's `uv.lock`, and the printed recovery repeats the same `uv lock`, which cannot create the missing file. Reproduced; already listed as a known limitation.
- Findings of the previous review: 1 and 2 are fixed for the examples reported; 3 is finding 5 here.
- The acceptance criteria were confirmed by the user on 2026-12-26.
- Same-model review: OMP/claude-opus-5-6 also implemented the work, so this is weaker evidence than a review by a different model.
- Not checked: macOS and Windows behavior; CI has not run on the reviewed commit.

## Exact next steps

1. Review the task in a different agent with the `review` skill.
2. Push, wait for CI on Linux, macOS, and Windows, then accept.

## Blockers / open questions

- Decided by the user on 2026-12-27: doctor recognizes the commit and extra-care rules only by their exact labels, `- Commits: ...` and `- Always formal tier: ...` (E-028, item 5). A rule in other words stays listed as INFO.
- Unverified: the terminal questions and the starter on macOS and Windows; only CI's automated tests cover them there.
- `test_starter_commands_work` runs the real uv and downloads packages when uv's cache is empty.
- Known limitation: inside a uv workspace whose members match the new directory, `uv lock` writes the workspace's `uv.lock`, so `newproj new` stops without committing.
- Question for the user, not blocking: commands are recognized by their labels (`- Run: ...`), so `- Run the app: ...` stays listed (E-028, item 5).

## Relevant decisions

- D-002 (Copier is the only runtime dependency), D-006 and D-007 (`newproj adopt`)
- E-028 (this change)
