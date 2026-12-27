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

- PASS | uv run pytest | 836 passed, 1 skipped, covers AC-1 to AC-8, AC-10, AC-11 | Linux, uv 0.13.1 | implementer
- PASS | newproj new word-count in a pseudo-terminal with Python, then every command its AGENTS.md lists | all exit 0, working tree clean after them, covers AC-1 and AC-4 | Linux, uv 0.13.1 | implementer
- PASS | git diff 12712faf -- docs/spec.md | empty, covers AC-9 | Linux | implementer
- PASS | newproj new with 17 names special to uv, ruff, or the starter (foo-stubs, version, app, node-modules, ...), then the listed commands | all exit 0, covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new with 53 risky Python project names (ignored directories, standard library modules, tool names), then the listed commands | all exit 0, package committed, covers AC-4; activate was among them and is refused since then | Linux, uv 0.13.1 | implementer
- PASS | newproj new inside a uv workspace as a member and as an excluded directory, and with the name activate | refused before writing with the parent uv.lock unchanged; created when excluded; name refused; covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | the uv workspace check compared with the real uv for 148 combinations of members, exclude, and directory | same result in 146; in the other 2 uv fails and newproj refuses; covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new and newproj adopt without --template-path | stop with an error, nothing written (D-010) | Linux | implementer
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
- PASS | uv run pytest | 819 passed, 1 skipped, 1 expected Copier dirty-template warning; covers AC-1 to AC-8 and AC-11 | isolated clone of c3bf479, Linux, uv 0.13.1, Python 3.14.8 | reviewer
- PASS | uv run newproj --help; uv run newproj new --help | both exit 0; all project fact options visible | Linux | reviewer
- PASS | Create Python and Go projects in pseudo-terminals with --template-path; run every command in the Python project's AGENTS.md | retries, required choices, TODO and skip summaries, command questions and rules observed; all five commands exit 0; starter and lockfile committed, clean after running the commands | Linux, uv 0.13.1, Python 3.14.8 | reviewer
- PASS | newproj new with no options, with no uv on PATH, with the name activate, and with uv lock offline against an empty cache | missing options listed and nothing written; missing uv and reserved name refused before writing; failing lock did not commit, and the printed recovery commands succeeded after restoring access to packages | Linux | reviewer
- FAIL | newproj new and newproj adopt without --template-path, using a local cache of the shipped v0.1.0 tag | Go committed unrequested TODOs and omitted rules; Python wrote no starter and could not lock or commit; adopt wrote seven TODOs | Linux, isolated local template cache | reviewer
- FAIL | Python creation inside uv workspaces using demo/../demo, demo/**, and a non-table workspace setting | first modified the parent's lock and left the child uncommitted; second refused a standalone project; non-table setting raised AttributeError | Linux, real uv 0.13.1 | reviewer
- FAIL | newproj doctor on a baseline render, after filling skips, after deleting a skipped MIT LICENSE, and with a mixed-character fence example | seven legacy warnings correct; filled values cleared INFO; missing LICENSE lost holder INFO; fenced sample produced a false warning | Linux | reviewer
- FAIL | newproj adopt with --template-path on clean repositories and when cancelled after agreeing to git init | existing files preserved, no starter or TODO written, bare MIT holder reported; 45 existing TODOs hid a missing README description, and cancellation said nothing was written despite .git remaining | Linux | reviewer
- PASS | git diff --check 12712faf...HEAD; git diff --name-only 12712faf...HEAD on protected paths | no whitespace errors or changes to the spec, decisions, skills, protocol, or state.py; E-028 is append-only | Git, Linux | reviewer
- NOT RUN | Linux, macOS, and Windows CI on c3bf479; live GitHub publication | environment: no CI results verified on this snapshot; local origin/new-no-blanks points at 514ddec; only Linux available; publication deliberately not attempted | local Git and GitHub Actions | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/gpt-6.2-sol, 2026-12-27
Reviewed at: c3bf4792e5fe478526a6e5db5f6649e122a02b73
Contract: 24a1809dd3f52d76b1f345d9ae4c5aa195fcbcc4
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Python/MIT terminal run retried empty answers for both choices and all text facts; Go terminal run and `test_terminal_asks_for_every_fact` covered the four non-Python commands and their skip/TODO hints.
- AC-2: UNSATISFIED | Current templates pass the answer/skip/TODO render tests, but the default template at this commit adds legacy placeholders and a fill-in instruction without any `todo` answers.
- AC-3: UNSATISFIED | With the working-tree template, mixed answers produce separate, correctly labeled summary lists with file names. Without the override, Go reports nothing left to fill in even though the committed files contain legacy placeholders and omit supplied facts.
- AC-4: UNSATISFIED | With the working-tree template in a standalone project, all five listed commands passed, the run printed `word-count 0.1.0`, and the initial commit included `uv.lock`. Missing uv and failed lock recovery passed. Default tag creation has no starter; some workspace patterns still misroute or prevent creation.
- AC-5: VERIFIED | Go terminal creation asked all four command questions, accepted `none`, and correctly rendered it with the working-tree template.
- AC-6: VERIFIED | Without a terminal and options, the command listed all the required and conditional options, exited 1, and did not create a project. Passing CLI option tests cover explicit answers, skips and TODOs.
- AC-7: UNSATISFIED | Baseline render gave seven correctly numbered WARNs and filling skipped items cleared INFO. A deleted MIT LICENSE hides the skipped holder, and mixed-character pseudo-closers cause false WARNs for fenced examples.
- AC-8: UNSATISFIED | Working-tree adoption preserved the existing manifest, README and license, reported a bare MIT copyright line, and added no starter. Default adoption writes old placeholders, and the report can omit missing facts after 40 entries.
- AC-9: VERIFIED | Append-only E-028 describes all five requested sections; the frozen spec and other protected paths have no diff.
- AC-10: VERIFIED | `uv run pytest`: 819 passed, 1 skipped. The suite exercises AC-1 to AC-8 and AC-11, but does not catch the default version mismatch or the edge cases below.
- AC-11: UNSATISFIED | Both rules were prompted and correctly rendered with `--template-path`; `none` adds no line and is not skipped in that path. Default Go creation ignores both answers and writes the legacy formal-tier placeholder.

Findings:
- P1 (blocking), `src/newproj/source.py:26-27,129-131`, `pyproject.toml:3`: Build or run this commit with its existing `v0.1.0` template cached. Without `--template-path`, run `newproj new demo --no-remote` and supply all answers. Go commits the old TODOs and omits the new rules while saying nothing is left; Python renders no `pyproject.toml`, fails to lock, and cannot finish with the printed commands. `newproj adopt` without the override likewise writes legacy TODOs. The CLI and tag agree on the version but not the template contract.
- P2 (blocking), `src/newproj/new.py:96-119,154-161`: Create and lock a parent uv project, then add `[tool.uv.workspace]` with `members = ["demo/../demo"]` and create a Python `demo` using the working-tree template. Preflight misses the member, uv changes the parent's lock, and no child lock or commit is made. Conversely, `members = ["demo/**"]` falsely refuses `demo`, which real uv locks standalone.
- P2 (blocking), `src/newproj/new.py:113-118,244`: In a directory whose `pyproject.toml` has `[tool.uv]` and `workspace = false`, run `newproj new` with Python and the required answers. It crashes with `AttributeError` rather than reporting invalid workspace settings.
- P2 (blocking), `src/newproj/doctor.py:334-344`, `src/newproj/facts.py:57-60,77-84`: Create with `--license MIT --copyright-holder skip` and otherwise filled answers, then delete `LICENSE`. Doctor warns the file is absent but drops the skipped holder INFO and prints `No TODO placeholders or skipped items left to fill in`. The applicability check needs MIT text even though the answers still record the license and skip.
- P2 (blocking), `src/newproj/facts.py:31,110-119`: In a managed README, put four consecutive lines consisting of three backticks plus `text`, three backticks plus `~`, `TODO: sample output`, and three backticks. The second line is not a Markdown closing fence. Doctor nevertheless reports the TODO inside the example because the regex accepts mixed delimiters.
- P2 (blocking), `src/newproj/adopt.py:76-79,340-349,375-376`: Adopt a clean repository with 45 `TODO: ...` lines in its AGENTS.md and a title-only README.md. Existing TODOs push `README.md: description` past the 40-line display cap. The report prints an ellipsis instead of naming that missing fact.
- P3 (not blocking), `src/newproj/adopt.py:98-102,407-420`: Adopt a plain directory in a terminal, approve `git init`, then cancel at the language prompt. The initialized `.git` remains, but the message says nothing was written.
- Acceptance criteria were confirmed by the user on 2026-12-26. The implementing model was OMP/claude-opus-5-6; the reviewer used a different model.
- macOS, Windows, and live GitHub publication were not exercised. CI on this commit remains an integration gate.

## Exact next steps

1. Review the task in a different agent with the `review` skill.
2. Push, wait for CI on Linux, macOS, and Windows, then accept.

## Blockers / open questions

- Decided by the user on 2026-12-27: doctor recognizes the commit and extra-care rules only by their exact labels, `- Commits: ...` and `- Always formal tier: ...` (E-028, item 5). A rule in other words stays listed as INFO.
- Unverified: the terminal questions and the starter on macOS and Windows; only CI's automated tests cover them there.
- `test_starter_commands_work` runs the real uv and downloads packages when uv's cache is empty.
- Decided by the user on 2026-12-27: a description is any text under `## Project` in `AGENTS.md` except the `Name:` line, and any text between the title and the first `##` heading in `README.md` except the template's own line. Accepted consequences: a `README.md` with only badges counts as described, and an `AGENTS.md` without `## Project` is always listed (E-028, item 5).
- Decided by the user on 2026-12-27: commands are recognized only by their labels (`- Run: ...`), so `- Run the app: ...` stays listed (E-028, item 5).
- Decided by the user on 2026-12-27: the version is `0.2.0.dev0` until the user releases `0.2.0` (D-010). Without `--template-path` this checkout stops with an error, as intended.

## Relevant decisions

- D-002 (Copier is the only runtime dependency), D-006 and D-007 (`newproj adopt`)
- D-010 (development version between releases)
- E-028 (this change)
