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

- PASS | uv run pytest | 819 passed, 1 skipped, covers AC-1 to AC-8, AC-10, AC-11 | Linux, uv 0.13.1 | implementer
- PASS | newproj new word-count in a pseudo-terminal with Python, then every command its AGENTS.md lists | all exit 0, working tree clean after them, covers AC-1 and AC-4 | Linux, uv 0.13.1 | implementer
- PASS | git diff 12712faf -- docs/spec.md | empty, covers AC-9 | Linux | implementer
- PASS | newproj new with 17 names special to uv, ruff, or the starter (foo-stubs, version, app, node-modules, ...), then the listed commands | all exit 0, covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new with 53 risky Python project names (ignored directories, standard library modules, tool names), then the listed commands | all exit 0, package committed, covers AC-4; activate was among them and is refused since then | Linux, uv 0.13.1 | implementer
- PASS | newproj new inside a uv workspace as a member and as an excluded directory, and with the name activate | refused before writing with the parent uv.lock unchanged; created when excluded; name refused; covers AC-4 | Linux, uv 0.13.1 | implementer
- NOT RUN | CI on macOS and Windows | runs after the user pushes | GitHub Actions | implementer
- PASS | uv run pytest | 685 passed, 1 skipped, covers AC-10 | Linux, uv 0.13.1, Python 3.13 | reviewer
- PASS | newproj new word-count in a pseudo-terminal with Python and MIT, empty answers, a TODO and a skip, then its five listed commands | asked again after each empty answer, all commands exit 0, working tree clean, covers AC-1, AC-3, AC-4 | Linux, uv 0.13.1, project on Python 3.14.8 | reviewer
- PASS | newproj new gp in a pseudo-terminal with Go, answering none, skip, todo, and a command | asked for all four commands; files, summary, and doctor agree, covers AC-2, AC-3, AC-5, AC-11 | Linux | reviewer
- PASS | newproj new <name> --language python,js-ts,java for 15 names (foo-stubs, stubs, uv-build, 3d-stubs, activate, conftest, ...), then the five listed commands | all exit 0, package committed, working tree clean, covers AC-4 | Linux, uv 0.13.1, project on Python 3.14.8 | reviewer
- PASS | newproj new with uv lock failing (unreachable index), and with uv missing from PATH | exit 1; not committed, finishing commands and open items printed, uv lock then works; nothing written without uv; covers AC-4 | Linux | reviewer
- PASS | newproj new without a terminal or options | exit 1, all options listed, nothing written, covers AC-6 | Linux | reviewer
- FAIL | newproj doctor after skipping the description, then adding "This file manager shows two panes." where the hint says | still listed as missing from AGENTS.md and README.md; "A file manager that shows two panes." is recognized, AC-7 | Linux | reviewer
- PASS | newproj doctor after removing the "## Project" section of a project whose description was skipped | the description is listed as missing, AC-7 | Linux | reviewer
- PASS | newproj doctor on a render of the template at 12712faf | WARN with the right line for all 7 placeholders, AC-7 | Linux | reviewer
- PASS | newproj adopt on a repository with pyproject.toml, src/, tests/, a README.md, and an MIT text without a holder | existing files unchanged, no starter, no placeholder, holder reported, AC-8 | Linux | reviewer
- FAIL | newproj adopt with a README.md that has only a title and reference-style badges, and with one of only "App" underlined with "===" in CRLF | the missing description of README.md is not reported; the same title in LF is, AC-8 | Linux | reviewer
- FAIL | newproj adopt in a pseudo-terminal, answering the description with "Guidelines for the Acme design system." | written to AGENTS.md and README.md, then reported as missing from both, AC-8 | Linux | reviewer
- PASS | copier update of a starter project whose tests/ was deleted, to a template with a changed starter | only template-owned files updated, starter not recreated, E-028 item 7 | Linux, Copier from uv.lock | reviewer
- PASS | git diff 12712faf -- docs/spec.md | empty, covers AC-9 | Linux | reviewer
- NOT RUN | CI on 8ac6d0c | environment: the commit is not pushed; the last run on the branch (52059992895, on 514ddec) did not start its jobs because the GitHub account is locked for a billing issue | GitHub Actions | reviewer
- PASS | uv run pytest | 773 passed, 1 skipped, 1 Copier dirty-template warning; coverage for AC-1 to AC-8 and AC-11 | Linux, uv 0.13.1, Python 3.14.8, isolated archive of 46d0fa7 | reviewer
- PASS | newproj new word-count in a pseudo-terminal, then all five AGENTS.md commands; newproj new go-tool in a pseudo-terminal | required choices and empty-answer retries worked; TODO and skip summary matched answers; build, test, run, lint and format exited 0 with a clean tree; Go asked for four commands and accepted none (AC-1, AC-3, AC-4, AC-5, AC-11) | Linux, uv 0.13.1 | reviewer
- PASS | newproj new without options, without uv, and with uv lock failing offline against an empty cache | missing options all listed and no files written; missing uv stopped before rendering; offline lock failure left the starter uncommitted and printed recovery commands (AC-4, AC-6) | Linux, uv 0.13.1 | reviewer
- FAIL | newproj new activate followed by uv run pytest and source .venv/bin/activate; newproj new child inside a uv workspace with members matching child | activation script replaced; workspace lock changed without a child lock or commit (AC-4) | Linux, uv 0.13.1 | reviewer
- FAIL | newproj doctor on a baseline render and after filling a skipped description, deleting README.md, or adding a fenced TODO example | seven legacy warnings correct; prose recognized, but emoji-only text and files that are absent are mishandled; fenced TODO example falsely flagged (AC-7) | Linux, baseline 12712faf and HEAD 46d0fa7 | reviewer
- FAIL | newproj adopt on a committed repo with a pyproject.toml, src/, a described README.md, and an MIT LICENSE with a bare Copyright (c) line | original files unchanged; no starter or TODO added; missing AGENTS.md facts listed, but missing copyright holder omitted (AC-8) | Linux | reviewer
- PASS | git diff --check 12712faf...HEAD; git diff --name-only 12712faf...HEAD -- docs/spec.md docs/DECISIONS.md template/.agents template/docs/AGENT_PROTOCOL.md src/newproj/state.py | no whitespace errors or changes to protected paths (AC-9) | Git, Linux | reviewer
- NOT RUN | Linux, macOS, and Windows CI on 46d0fa7 | environment: reviewed commit is ahead of origin/new-no-blanks; no CI result on this commit | GitHub Actions | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/gpt-6.2-sol, 2026-12-27
Reviewed at: 46d0fa77d6acb06576a76110794e4dc99ee962aa
Contract: 24a1809dd3f52d76b1f345d9ae4c5aa195fcbcc4
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Python and Go pseudo-terminal runs and `test_terminal_asks_for_every_fact`; required choices, empty-answer retries, and skip/TODO instructions observed.
- AC-2: VERIFIED | Reviewed both Markdown templates and MIT template; render tests cover each answer, skip, and TODO state with and without the starter.
- AC-3: VERIFIED | Terminal runs and summary tests show separate TODO and skipped lists with paths; tests also cover an all-filled project.
- AC-4: UNSATISFIED | The Python starter, all five listed commands, initial commit, missing-uv handling, and offline lock failure worked in standalone cases. A workspace run changes the parent's lock and cannot finish as printed; a reserved activation name breaks the environment.
- AC-5: VERIFIED | Go terminal run prompted for all four commands and accepted `none` for build.
- AC-6: VERIFIED | A piped run without options listed all required and conditionally required answers, exited 1 and wrote nothing; option tests cover provided and invalid values.
- AC-7: UNSATISFIED | Baseline render produced seven correct line-numbered warnings; prose cleared the skip. A missing file drops skip INFO, an emoji-only description keeps it, and fenced TODO examples warn.
- AC-8: UNSATISFIED | Existing manifest, source, README and MIT license were unchanged; no starter or TODO written. A bare MIT copyright line suppresses the missing holder report; description and fenced-example detection are shared with doctor.
- AC-9: VERIFIED | E-028 explicitly records all five requested sections; `docs/spec.md` has no diff.
- AC-10: VERIFIED | `uv run pytest`: 773 passed, 1 skipped. Tests exercise AC-1 to AC-8 and AC-11; findings identify cases the passing suite misses.
- AC-11: VERIFIED | Terminal prompted for both rules; Go rendered both answers, and the Python run's `none` added no formal-tier line or summary item per render and CLI tests.

Findings:
- P2 (blocking), `src/newproj/new.py:118-125,137-148`: In a uv workspace with `[tool.uv.workspace]` and `members = ["*"]`, run `uv lock`, then create a Python project named `child` there. Creation modifies the existing parent `uv.lock`, leaves no child lock or commit, and instructs the user to run the same `uv lock` again.
- P2 (blocking), `src/newproj/new.py:23,102` and `template/pyproject.toml.jinja:12-13`: Create a Python project named `activate`, then run `uv run pytest` and `source .venv/bin/activate`. uv warns that the entry point is reserved and overwrites the shell script with a Python launcher. The five listed commands still pass, but sourcing fails with status 2.
- P2 (blocking), `src/newproj/doctor.py:335-343`: Create a project with `--description skip` and delete `README.md`. Doctor warns about the optional file but stops reporting its skipped description as INFO, although it is still missing. The early return for each unreadable file suppresses all its skipped facts.
- P2 (blocking), `src/newproj/facts.py:111-122`: With a skipped description, add `🚀` under `## Project` or below the README title. Doctor still reports that description as missing: `\w` requires a word character even though E-028 says any text in the designated location counts. The same detector is used by adopt.
- P2 (blocking), `src/newproj/facts.py:76` and `src/newproj/adopt.py:340-348`: Adopt a clean repository with the MIT terms and a `Copyright (c)` line with no holder. The report omits `LICENSE: copyright holder`: the holder pattern accepts the literal copyright marker as its own value.
- P2 (blocking), `src/newproj/facts.py:29,104-108`: In a generated README, put `TODO: call Alex` between lines containing triple backticks under an `Example output` paragraph. The detector reports the example as a placeholder; its line-by-line scan does not distinguish fenced examples from project facts.
- Acceptance criteria were confirmed by the user on 2026-12-26. OMP/claude-opus-5-6 implemented the task; this review used a different model.
- macOS, Windows, and live GitHub publication were not exercised. CI remains an integration gate on the reviewed commit.

## Exact next steps

1. Review the task in a different agent with the `review` skill.
2. Push, wait for CI on Linux, macOS, and Windows, then accept.

## Blockers / open questions

- Decided by the user on 2026-12-27: doctor recognizes the commit and extra-care rules only by their exact labels, `- Commits: ...` and `- Always formal tier: ...` (E-028, item 5). A rule in other words stays listed as INFO.
- Unverified: the terminal questions and the starter on macOS and Windows; only CI's automated tests cover them there.
- `test_starter_commands_work` runs the real uv and downloads packages when uv's cache is empty.
- Decided by the user on 2026-12-27: a description is any text under `## Project` in `AGENTS.md` except the `Name:` line, and any text between the title and the first `##` heading in `README.md` except the template's own line. Accepted consequences: a `README.md` with only badges counts as described, and an `AGENTS.md` without `## Project` is always listed (E-028, item 5).
- Decided by the user on 2026-12-27: commands are recognized only by their labels (`- Run: ...`), so `- Run the app: ...` stays listed (E-028, item 5).

## Relevant decisions

- D-002 (Copier is the only runtime dependency), D-006 and D-007 (`newproj adopt`)
- E-028 (this change)
