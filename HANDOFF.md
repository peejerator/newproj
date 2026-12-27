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

- PASS | uv run pytest | 875 passed, 1 skipped, covers AC-1 to AC-8, AC-10, AC-11 | Linux, uv 0.13.1 | implementer
- PASS | newproj new word-count in a pseudo-terminal with Python, then every command its AGENTS.md lists | all exit 0, working tree clean after them, covers AC-1 and AC-4 | Linux, uv 0.13.1 | implementer
- PASS | git diff 12712faf -- docs/spec.md | empty, covers AC-9 | Linux | implementer
- PASS | newproj new with 17 names special to uv, ruff, or the starter (foo-stubs, version, app, node-modules, ...), then the listed commands | all exit 0, covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new with 53 risky Python project names (ignored directories, standard library modules, tool names), then the listed commands | all exit 0, package committed, covers AC-4; activate was among them and is refused since then | Linux, uv 0.13.1 | implementer
- PASS | newproj new inside a uv workspace as a member and as an excluded directory, and with the name activate | refused before writing with the parent uv.lock unchanged; created when excluded; name refused; covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | the uv workspace check compared with the real uv for 164 combinations of members, exclude, and directory, absolute patterns included | same result in 162; in the other 2 uv fails and newproj refuses; covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | code blocks found by `plain_lines` compared with markdown-it-py for 20000 random documents | 217 differ in a TODO line, the ones looked at with unclosed or misaligned fences around list items or indented text; covers AC-7 | Linux | implementer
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
- PASS | uv run pytest | 836 passed, 1 skipped, 1 expected Copier dirty-template warning (AC-10) | Linux, Python 3.14.8, uv 0.13.1, isolated clone of dffde6a | reviewer
- PASS | Create word-count and go-game with newproj new in pseudo-terminals; run all five Python AGENTS.md commands | empty answers retried, TODO and skip summaries matched, Go accepted none and both rules; all Python commands exited 0, name/version printed, starter and lockfile in HEAD, tree clean (AC-1, AC-3, AC-4, AC-5, AC-11) | Linux, uv 0.13.1 | reviewer
- PASS | newproj new with pipe input and no fact options; newproj new without uv; newproj new with UV_OFFLINE=1 and an empty uv cache | listed all missing options; no target created in the first two cases; failed lock left no commit and its printed recovery commands worked (AC-4, AC-6) | Linux, uv 0.13.1 | reviewer
- PASS | newproj new and newproj adopt without --template-path, using an isolated clone with no development-version tag | stopped without rendering the old template or modifying the existing Git target, as specified by D-010 | Linux, local Git cache | reviewer
- FAIL | newproj new with an absolute uv workspace member; compare real uv lock against the preflight with an absolute exclude | parent lock changed without a child lock or commit; absolute exclusion was ignored by the preflight (AC-4) | Linux, uv 0.13.1 | reviewer
- FAIL | newproj new with --description '**TODO:** describe the project.'; newproj doctor on that project, a baseline render, a skipped MIT holder with LICENSE deleted, and README heading and fence examples | formatted TODO silently committed and missed; seven legacy WARNs and deleted LICENSE INFO correct; indented Markdown examples caused missed WARN or INFO (AC-2, AC-3, AC-7) | Linux, baseline 12712faf and HEAD dffde6a | reviewer
- FAIL | newproj adopt with an existing starter-like source tree and bare MIT holder, with indented README headings and emphasized command labels, and with prompt cancellation after git init | normal adoption preserved tracked files, reported the holder and added no starter; styled inputs suppressed missing facts and cancellation left .git (AC-8) | Linux | reviewer
- PASS | git diff --check 12712faf2f4a3952f5b90f226dbc307b8fab26c8...HEAD; inspect protected path diff | no whitespace errors or changes to the frozen spec, skills, protocol, or state.py; decisions and errata append only (AC-9) | Git, Linux | reviewer
- NOT RUN | Linux, macOS, and Windows CI on dffde6a; live GitHub publication | environment: no CI result for this local snapshot, origin/new-no-blanks points at 514ddec, only Linux available; publication deliberately not attempted | local Git and GitHub Actions | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/gpt-6.2-sol, 2026-12-27
Reviewed at: dffde6a3aaf61d70e6aba847df55f23c79d02533
Contract: 24a1809dd3f52d76b1f345d9ae4c5aa195fcbcc4
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Real Python/MIT and Go/none terminal sessions covered both choices, all text facts and their hints, and a retry after each empty answer.
- AC-2: UNSATISFIED | Render matrix passed for ordinary answers, skips and TODOs; an accepted bold Markdown TODO answer generated placeholders without an explicit `todo` answer.
- AC-3: UNSATISFIED | Ordinary skip/TODO combinations rendered in place and the last lines listed both with files. A formatted description TODO was committed in both files while the summary said nothing was left.
- AC-4: UNSATISFIED | Standalone Python terminal creation committed the starter and `uv.lock`; all five commands passed and run printed `word-count 0.1.0`. Missing uv and lock failure recovery passed. Absolute workspace patterns still misroute or prevent creation.
- AC-5: VERIFIED | A Go terminal session asked all four commands, accepted `none`, and rendered it under Commands.
- AC-6: UNSATISFIED | Linux pipe input listed every required or conditional option, exited 1, and wrote nothing; option and sentinel tests passed. On Windows, `NUL` input is treated as a terminal by the same `isatty()` call the fixture runner documents avoiding.
- AC-7: UNSATISFIED | Seven legacy WARNs had correct lines, and a deleted MIT LICENSE retained skipped-holder INFO. Formatted TODOs, an indented-code boundary and an indented README heading still suppress required reports.
- AC-8: UNSATISFIED | Adoption preserved existing tracked files, reported a missing MIT holder, and added no starter or TODO. An indented README heading or an empty emphasized command label caused missing facts to be omitted.
- AC-9: VERIFIED | E-028 is new and covers all five sections; the frozen spec has no diff.
- AC-10: VERIFIED | `uv run pytest` ran 837 cases: 836 passed and 1 skipped. The suite exercises AC-1 to AC-8 and AC-11, but does not cover the failing cases below.
- AC-11: VERIFIED | Both rules were prompted and rendered for Go. In the Python terminal run, `none` produced no extra-care rule and was absent from the skip summary.

Findings:
- P2 (blocking), `src/newproj/new.py:108-127,162-169`: In a uv parent project, set `[tool.uv.workspace]` with `members = ["/absolute/path/to/parent/demo"]`. Run `uv lock` in the parent, then `newproj new demo --language python` from the parent with the other required options. It rewrites the parent's lock and leaves the child without a lock or commit. With `members = ["demo"]` and that absolute path instead in `exclude`, `newproj` refuses a project real uv locks standalone.
- P2 (blocking), `src/newproj/facts.py:29,126-130,152-167`: Create with `--description '**TODO:** describe the project.'` and otherwise filled answers. The formatted placeholder is committed in both project documents, the creation summary says nothing is left, and doctor reports no TODOs. In a managed AGENTS.md, `- **Run:** TODO: add the command.` is likewise not warned about.
- P2 (blocking), `src/newproj/facts.py:30,109-123`: Put a line with four spaces and three backticks followed by `text` in a managed README, then a blank line and an unindented `TODO: real item`. The indented line is a literal indented code sample, not a fence opener, but doctor suppresses the real TODO which follows.
- P2 (blocking), `src/newproj/facts.py:35,133-146`: Use a README consisting of `# App`, a blank line, `  ## Install`, a blank line, then `Run make.`. Adopt a clean repository with that README, or put it in a generated project whose description was skipped and run doctor. Both treat the installation prose as the description because the valid indented heading does not stop the scan.
- P2 (blocking), `src/newproj/facts.py:65-69`, `src/newproj/adopt.py:340-350`: Adopt a clean repository whose only Test entry is `- **Test:**`. The report omits the missing test command because the matcher backtracks and counts a closing asterisk as the value. Doctor uses the same matcher to suppress skipped-item INFO.
- P2 (blocking), `src/newproj/facts.py:261-262`, `src/newproj/new.py:251-275`, `scripts/behavior.py:61-64`: On Windows, run `newproj new demo --no-remote --template-path <checkout> < NUL` from cmd.exe, with Git identity set and no fact options. CPython reports the NUL character device as a TTY, so the code prompts and cancels on EOF instead of listing every missing option. Code-supported; Windows was not available to execute it.
- P3 (not blocking), `src/newproj/adopt.py:98-102,408-422`: In an empty directory, run `newproj adopt`, approve `git init`, then send EOF at the language prompt. `.git` remains even though cancellation says nothing was written.
- The user confirmed the criteria on 2026-12-26. The implementing model was OMP/claude-opus-5-6; this independent review used a different model.
- No macOS, Windows, or exact-commit CI result was available. Live GitHub publication was not exercised; CI remains an integration gate.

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
- Known limitation: doctor and adopt read Markdown with patterns, not a parser, because Copier is the only dependency (D-002). In malformed documents, such as an unclosed code block in a list item, a TODO placeholder can be missed or an example reported.

## Relevant decisions

- D-002 (Copier is the only runtime dependency), D-006 and D-007 (`newproj adopt`)
- D-010 (development version between releases)
- E-028 (this change)
