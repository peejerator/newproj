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

- PASS | uv run pytest | 665 passed, 1 skipped, covers AC-1 to AC-8, AC-10, AC-11 | Linux, uv 0.13.1 | implementer
- PASS | newproj new word-count in a pseudo-terminal with Python, then every command its AGENTS.md lists | all exit 0, working tree clean after them, covers AC-1 and AC-4 | Linux, uv 0.13.1 | implementer
- PASS | git diff 12712faf -- docs/spec.md | empty, covers AC-9 | Linux | implementer
- PASS | newproj new with 17 names used in the starter's code or skipped by ruff (version, expected, capsys, app, node-modules, ...), then the listed commands | all exit 0, package linted, covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new with 53 risky Python project names (ignored directories, standard library modules, tool names), then the listed commands | all exit 0, package committed, covers AC-4 | Linux, uv 0.13.1 | implementer
- NOT RUN | CI on macOS and Windows | runs after the user pushes | GitHub Actions | implementer
- PASS | uv run pytest | 665 passed, 1 skipped, covers AC-10 | Linux, uv 0.13.1, Python 3.13.5 | reviewer
- PASS | newproj new wc in a pseudo-terminal with Python and Go, empty answers and a TODO, then its five listed commands | asked again after empty answers, all commands exit 0, working tree clean, covers AC-1, AC-3, AC-4 | Linux, uv 0.13.1, project on Python 3.14.8 | reviewer
- PASS | newproj new gp in a pseudo-terminal with Go, answering none, skip, todo, and a command | asked for all four commands; files, summary, and doctor agree, covers AC-2, AC-3, AC-5, AC-11 | Linux | reviewer
- PASS | newproj new <name> --language python for 18 names, including version, expected, capsys, test-main-prints-name-and-version, node-modules, uv, and activate, then the five listed commands | all exit 0, src/ committed and linted, working tree clean, covers AC-4 | Linux, uv 0.13.1, project on Python 3.14.8 | reviewer
- PASS | newproj new conflict in a pseudo-terminal with --build todo --test skip, answering python | exit 1 with both options named, nothing written | Linux | reviewer
- PASS | newproj new with uv lock failing (unreachable index), and with uv missing from PATH | exit 1; not committed, with the finishing commands printed; nothing written without uv; covers AC-4 | Linux | reviewer
- PASS | newproj new without a terminal or options | exit 1, all options listed, nothing written, covers AC-6 | Linux | reviewer
- PASS | newproj doctor after --run "make formal-proof" --commits skip --formal-areas skip | INFO for both skipped rules, AC-7 | Linux | reviewer
- FAIL | newproj doctor after --description skip, then adding "A linter for AGENTS.md files." where the hint says | the description is still reported as missing from both files, AC-7 | Linux | reviewer
- PASS | newproj doctor on a render of the template at 12712faf | WARN with the right line for all 7 placeholders, AC-7 | Linux | reviewer
- PASS | newproj adopt on a repository with pyproject.toml, src/, tests/, README.md, and an MIT LICENSE, and in a pseudo-terminal choosing Python and Apache-2.0 | existing files unchanged, no starter, no placeholder, no copyright holder reported, AC-8 | Linux | reviewer
- FAIL | newproj adopt with the Boost Software License 1.0, and with a README.md that says "A linter for AGENTS.md files." | the reports list "LICENSE: copyright holder" and "README.md: description" as still to fill in, AC-8 | Linux | reviewer
- PASS | copier update of a starter project whose tests/ was deleted, to a template with a changed starter | only template-owned files updated, starter not recreated, E-028 item 7 | Linux, Copier from uv.lock | reviewer
- PASS | git diff 12712faf -- docs/spec.md | empty, covers AC-9 | Linux | reviewer
- NOT RUN | CI on 8cc1217 | environment: the commit is not pushed; the last two runs on the branch (52059992895, 52058044091) failed within seconds, and the first shows jobs not started because the GitHub account is locked for billing | GitHub Actions | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/claude-opus-5-6, 2026-12-27
Reviewed at: 8cc12173c9a3c50cfcf590d72bb752addbcdf382
Contract: 24a1809dd3f52d76b1f345d9ae4c5aa195fcbcc4
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | pseudo-terminal runs with and without Python: every question shown, empty answers asked again, `skip` and `todo` on each text question; `test_terminal_asks_for_every_fact`
- AC-2: VERIFIED | templates read; `test_placeholders_match_the_answers` passes for each item answered, skipped, and todo, with and without the starter
- AC-3: VERIFIED | terminal runs: files and the last lines agree; `test_summary_*`
- AC-4: VERIFIED | all five listed commands exit 0 for 18 names, including the four that failed before; `uv.lock` and `src/` committed; missing uv and failed lock behave as required
- AC-5: VERIFIED | terminal run with Go: all four commands asked, `none` accepted
- AC-6: VERIFIED | run without options: all listed, exit 1, nothing written; `test_missing_options_*` and `test_invalid_options`
- AC-7: UNSATISFIED | placeholders are right, including earlier templates, but a filled-in description that mentions AGENTS.md is still reported (finding 1)
- AC-8: UNSATISFIED | no starter, overwrite, or placeholder, but the report names facts that need no filling in (findings 1 and 2)
- AC-9: VERIFIED | E-028 names sections 2.2, 9.3, 19.1, 20.1, and 20.7; `docs/spec.md` has no diff
- AC-10: VERIFIED | `uv run pytest` passes; tests read for AC-1 to AC-8 and AC-11
- AC-11: VERIFIED | `template/AGENTS.md.jinja` rules and generated files; `none` adds no line and is not in the summary

Findings:
- 1. P2, blocking: `src/newproj/facts.py:114` (`has_description`) ignores every line that contains "AGENTS.md", in order to skip the template's own pointer line. A one-line description that mentions the file is therefore never recognized. Reproduce: `newproj new ds --description skip ...`, add "A linter for AGENTS.md files." below `Name:` in `AGENTS.md` and below the title of `README.md`, and run `newproj doctor ds`: both files are still reported. With "agent files" instead, nothing is reported. `newproj adopt` has the same error; it also reports the description of this repository's own `AGENTS.md`. Ignoring only the template's exact lines would fix it.
- 2. P2, blocking: `src/newproj/facts.py:70` (`applies`) detects MIT by "Permission is hereby granted, free of charge", which the Boost Software License 1.0 also contains. That license has no copyright line, so `newproj adopt` on a repository with its standard text reports `LICENSE: copyright holder`. E-028 item 6 says the fact applies only to an MIT license. The MIT text continues with "to any person obtaining", Boost's with "to any person or organization".
- 3. P3: `src/newproj/new.py:118` (`lock`): inside a uv workspace whose members match the new directory, `uv lock` writes the parent's `uv.lock`, and the printed recovery repeats the same `uv lock`, which cannot create the missing file. Already listed as a known limitation.
- Findings of the previous review: 1, 2, 3, and 5 are fixed for the examples reported. 4 is settled by the user's decision on exact labels (E-028 item 5). 6 is finding 3 here.
- The acceptance criteria were confirmed by the user on 2026-12-26.
- Same-model review: OMP/claude-opus-5-6 also implemented the work, so this is weaker evidence than a review by a different model.
- Not checked: macOS and Windows behavior; CI has not run on the reviewed commit, and the account's billing lock must be cleared before it can.

## Exact next steps

1. Review the task in a different agent with the `review` skill.
2. Push, wait for CI on Linux, macOS, and Windows, then accept.

## Blockers / open questions

- Decided by the user on 2026-12-27: doctor recognizes the commit and extra-care rules only by their exact labels, `- Commits: ...` and `- Always formal tier: ...` (E-028, item 5). A rule in other words stays listed as INFO.
- Unverified: the terminal questions and the starter on macOS and Windows; only CI's automated tests cover them there.
- `test_starter_commands_work` runs the real uv and downloads packages when uv's cache is empty.
- Known limitation: inside a uv workspace whose members match the new directory, `uv lock` writes the workspace's `uv.lock`, so `newproj new` stops without committing.

## Relevant decisions

- D-002 (Copier is the only runtime dependency), D-006 and D-007 (`newproj adopt`)
- E-028 (this change)
