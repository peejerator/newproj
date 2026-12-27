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

- PASS | uv run pytest | 773 passed, 1 skipped, covers AC-1 to AC-8, AC-10, AC-11 | Linux, uv 0.13.1 | implementer
- PASS | newproj new word-count in a pseudo-terminal with Python, then every command its AGENTS.md lists | all exit 0, working tree clean after them, covers AC-1 and AC-4 | Linux, uv 0.13.1 | implementer
- PASS | git diff 12712faf -- docs/spec.md | empty, covers AC-9 | Linux | implementer
- PASS | newproj new with 17 names special to uv, ruff, or the starter (foo-stubs, version, app, node-modules, ...), then the listed commands | all exit 0, covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new with 53 risky Python project names (ignored directories, standard library modules, tool names), then the listed commands | all exit 0, package committed, covers AC-4 | Linux, uv 0.13.1 | implementer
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

## Review

Outcome: FAIL
Reviewer: OMP/claude-opus-5-6, 2026-12-27
Reviewed at: 8ac6d0c4a8d15ac387d54d8ddf6e7855656bac0c
Contract: 24a1809dd3f52d76b1f345d9ae4c5aa195fcbcc4
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | pseudo-terminal runs with and without Python: every question shown, empty answers asked again, `skip` and `todo` on each text question; `test_terminal_asks_for_every_fact`
- AC-2: VERIFIED | templates read; `test_placeholders_match_the_answers` passes for each item answered, skipped, and todo, with and without the starter
- AC-3: VERIFIED | terminal runs: files and the last lines agree; `test_summary_*`
- AC-4: VERIFIED | all five listed commands exit 0 for 15 project names, including `foo-stubs`; `uv.lock` and the starter are committed; missing uv and a failed lock behave as required
- AC-5: VERIFIED | terminal run with Go: all four commands asked, `none` accepted
- AC-6: VERIFIED | run without options: all listed, exit 1, nothing written; `test_missing_options_*` and `test_invalid_options`
- AC-7: UNSATISFIED | placeholders are right, including earlier templates, but a description filled in as the hint says can stay listed as missing (finding 1)
- AC-8: UNSATISFIED | no starter, overwrite, or placeholder, but the report omits a missing description in some README.md files (finding 2) and lists a present one (finding 1)
- AC-9: VERIFIED | E-028 names sections 2.2, 9.3, 19.1, 20.1, and 20.7; `docs/spec.md` has no diff
- AC-10: VERIFIED | `uv run pytest` passes; tests read for AC-1 to AC-8 and AC-11
- AC-11: VERIFIED | `template/AGENTS.md.jinja` rules and generated files; `none` adds no line and is not in the summary

Findings:
- 1. P2, blocking, introduced by 8ac6d0c: `src/newproj/facts.py:32,131`: `ABOUT_THE_FILE` drops any paragraph that starts with "This file", "This document", "Instructions", "Guidance", or "Guidelines", in both files and even under `## Project`. Real descriptions start that way: "This file manager shows two panes.", "Guidelines for the Acme design system." Reproduce: `newproj new dd --description skip ...`, add the first sentence under `## Project` and below the README.md title, run `newproj doctor`: both stay listed. Or type the second as the description in `newproj adopt`: it is written, then reported as missing. Possible fix: count all prose in a describing section except the `Name:` line, and apply the pattern only below the title of AGENTS.md; for README.md exclude only the template's own sentence.
- 2. P2, blocking: `src/newproj/facts.py:33,42,131-132`: a README.md without a description still counts as described, so `newproj adopt` omits it. (a) `App` and `===` with CRLF line endings: the underline patterns do not allow `\r`, so the last fix works only for LF. (b) `# App` and `[![CI][ci-badge]][ci-url]`: only inline badges are removed. The function also accepts two links on one line and a `___` rule. Possible fix: normalize line endings first, and remove reference-style images and links.
- 3. P3, introduced by 8ac6d0c: `src/newproj/facts.py:43`: the closing `---` of YAML front matter is read as a heading underline. `has_description` returns False for one key of front matter, `# App`, and "Counts words.", and True for two keys and only `# App`. Found by calling the function.
- 4. P3: `src/newproj/facts.py:30`: `## Project Overview` and `## About the project` in AGENTS.md are not describing sections, so adopt lists a description that is there. The report says "in the template's form", so this is not blocking.
- 5. P3: `src/newproj/facts.py:89,91`: `- Run the app: ...` and `- Build the app: ...` stay listed as missing. Already an open question for the user.
- 6. P3: `src/newproj/new.py:118` (`lock`): inside a uv workspace whose members match the new directory, `uv lock` writes the parent's `uv.lock`. Not rerun; already listed as a known limitation.
- Findings 1 and 2 are again about guessing whether free text is a description. The user settled the same problem for the two rules by accepting only exact forms; ask whether a simple documented rule is enough here too, instead of more patterns.
- Findings of the previous review: 1 and 4 are fixed; 2 is fixed for the examples reported, but see findings 1 and 2; 3 is fixed for `- Lint & format:` only (finding 5); 5 is finding 6 here.
- CI cannot run until the billing lock on the GitHub account is resolved, and `TASK.md` requires CI to pass before merging.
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
- Decided by the user on 2026-12-27: a description is any text under `## Project` in `AGENTS.md` except the `Name:` line, and any text between the title and the first `##` heading in `README.md` except the template's own line. Accepted consequences: a `README.md` with only badges counts as described, and an `AGENTS.md` without `## Project` is always listed (E-028, item 5).
- Decided by the user on 2026-12-27: commands are recognized only by their labels (`- Run: ...`), so `- Run the app: ...` stays listed (E-028, item 5).

## Relevant decisions

- D-002 (Copier is the only runtime dependency), D-006 and D-007 (`newproj adopt`)
- E-028 (this change)
