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
- PASS | uv run newproj --help; uv run pytest | CLI help exited 0; 875 passed, 1 skipped, 1 expected dirty-template warning; covers AC-1 to AC-8 and AC-11 | isolated clone of 4cf6491, Linux, uv 0.13.1, Python 3.14.8 | reviewer
- PASS | Create word-count and go-tool in pseudo-terminals with --template-path; run every command in the Python project's AGENTS.md | empty answers retried; choices, hints, rules, TODO and skip summaries correct; all five commands exited 0, word-count 0.1.0 printed, uv.lock committed, tree clean (AC-1, AC-3, AC-4, AC-5, AC-11) | Linux, uv 0.13.1, Python 3.14.8 | reviewer
- PASS | newproj new with pipe input and no options, and with Python answers but no uv on PATH | exited 1, listed missing options or uv as appropriate, and created no target (AC-4, AC-6) | Linux | reviewer
- PASS | newproj new under a uv workspace with absolute member and absolute exclude patterns | refused the member before writing and committed the excluded starter with its own lockfile; neither modified the parent (AC-4) | Linux, real uv 0.13.1 | reviewer
- FAIL | newproj new with UV_OFFLINE=1, an empty uv cache, and an ampersand in the parent path | correctly left the project uncommitted and uv lock succeeded after restoring access; the printed cd command failed when pasted into Bash (AC-4) | Linux, uv 0.13.1 | reviewer
- FAIL | newproj new with --description=---, with three backticks plus --run todo, and with a bold TODO description | the rule-only answer was reported as complete; the fence hid the Run TODO and later sections; the bold TODO answer was correctly rejected (AC-2, AC-3, AC-7) | Linux | reviewer
- FAIL | newproj doctor on a baseline render and on edited generated project files | all seven legacy line numbers correct, ordinary filled descriptions stopped INFO, but valid Markdown fences produced false negatives and false positives, and an indented Name line hid a skipped description (AC-7) | Linux, baseline 12712faf and HEAD 4cf6491 | reviewer
- FAIL | newproj adopt --template-path on committed repositories with an existing source tree, styled or indented fact lines, and on EOF after git init | existing files preserved, no starter, earlier empty-label regression fixed; indented Name line concealed the missing AGENTS.md description; cancellation wrongly said nothing was written (AC-8) | Linux | reviewer
- PASS | git diff --check 12712faf...HEAD; inspect protected paths and added lines in the base diff | no whitespace errors; frozen spec, skills, protocol and state.py unchanged; errata and decisions append only (AC-9) | Git, Linux | reviewer
- NOT RUN | Linux, macOS and Windows CI on 4cf6491; live GitHub publication | environment: local branch is ahead of its tracking branch and no exact-commit CI result was available; only Linux available; skipped: deliberately did not publish a repository | local Git and GitHub Actions | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/gpt-6.2-sol, 2026-12-27
Reviewed at: 4cf6491d18aa4b9a88260848cd3a082d71d1f221
Contract: 24a1809dd3f52d76b1f345d9ae4c5aa195fcbcc4
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Python/MIT and Go/none pseudo-terminal runs asked for the applicable facts, showed skip/TODO hints, and retried blank language, license and text answers. The suite covers retries across the remaining text questions.
- AC-2: UNSATISFIED | Ordinary answer, skip and TODO combinations passed the render matrix, and the former bold TODO bypass is rejected. A description consisting only of a Markdown rule is still accepted and committed as a filled fact.
- AC-3: UNSATISFIED | Ordinary skip and TODO answers rendered and appeared separately in the final lines with their files. An accepted fence-only description hides an explicitly requested Run TODO and other sections from rendered Markdown, despite the summary listing it.
- AC-4: UNSATISFIED | The Python starter and lockfile were committed; all five commands exited 0, printed the expected name/version and left a clean tree. Missing uv and absolute workspace member handling worked. After real lock failure on a path containing an ampersand, the printed recovery command did not work.
- AC-5: VERIFIED | The Go terminal run asked for all four commands and accepted and rendered `none` for Build.
- AC-6: VERIFIED | An empty pipe listed all missing options, exited 1 and wrote no target. The suite also exercises conditional options and EOF at a terminal, which covers the error path for a Windows NUL device without requiring Windows to run that branch.
- AC-7: UNSATISFIED | The baseline render produced seven WARNs at the correct lines, and adding an ordinary description removed INFO. Valid fenced-code examples can hide real TODOs or produce false WARNs, and an indented Name line can incorrectly suppress skipped-description INFO.
- AC-8: UNSATISFIED | Adoption preserved existing files, added no starter or placeholder, and reported missing facts in ordinary cases. An indented Name line suppressed a missing description in the adoption report.
- AC-9: VERIFIED | E-028 is new and addresses all five required sections. The frozen spec has no diff.
- AC-10: VERIFIED | `uv run pytest` collected 876 tests: 875 passed and 1 skipped. The suite exercises all required criteria but does not catch the cases below.
- AC-11: VERIFIED | The Go session asked both questions and rendered the agent commit rule and payments rule. Python `none` produced no extra-care line and did not appear in the skip summary.

Findings:
- P2 (blocking), `src/newproj/facts.py:171-187`, `template/AGENTS.md.jinja:8-11`, `template/README.md.jinja:2-5`: Create a non-Python project with otherwise complete options and `--description=---`. The documents have only a Markdown rule where the description should be, but creation commits and says nothing is left. Pass three backticks as the description and `--run todo` instead: the answer opens a code block across the rest of AGENTS.md, hiding the Run TODO and subsequent sections in rendered Markdown. The summary lists the Run TODO but doctor says no TODOs remain. Reject or safely render description inputs that cannot serve as standalone Markdown prose.
- P2 (blocking), `src/newproj/new.py:49-51,182-192`: Create a Python project from a directory named `ordinary&review` with `UV_OFFLINE=1` and an empty `UV_CACHE_DIR`. The failed lock correctly leaves no commit, but the printed `cd .../ordinary&review/demo` splits at `&` in Bash and fails instead of entering the generated project. A manually quoted path works and uv can lock after restoring cache access.
- P2 (blocking), `src/newproj/facts.py:32,116-150`: In a managed README put an indented line of four spaces followed by three backticks and `text`, a blank line, an unindented `TODO: write documentation`, another blank line, then four spaces and three backticks. Markdown treats the two indented markers as separate indented code samples, but doctor suppresses the real TODO between them. Conversely, a quoted fence with lines `> ` plus three backticks and `text`, `> - Test: TODO`, and `> ` plus three backticks produces a false WARN for the code sample. Both are valid Markdown, not malformed unclosed list fences.
- P2 (blocking), `src/newproj/facts.py:41,158-160`, `src/newproj/adopt.py:340-350`: In a generated project with a skipped description, indent `Name:` in AGENTS.md by two spaces and leave the rest of `## Project` empty. Doctor stops reporting the missing AGENTS.md description, although the line is still just the name. Adopt a repository with the same AGENTS.md for the same omission in the adoption report.
- P3 (not blocking), `src/newproj/new.py:98-127`: Use `members = ["d**o"]` and try to create a Python project named `demo` below that parent. The preflight treats the invalid pattern as a match and reports workspace membership; real uv rejects the pattern itself because `**` must be a whole component. The preflight refusal avoids modifying the parent, but gives the wrong cause.
- P3 (not blocking), `src/newproj/adopt.py:98-102,407-422`: Run adopt in a plain empty directory, approve `git init`, then send EOF at the language question. It exits 2 and says nothing was written even though `.git` remains.
- The criteria were confirmed by the user on 2026-12-26. The implementing model was OMP/claude-opus-5-6; this independent review used a different model.
- No exact-commit CI, macOS, Windows or live GitHub publication result was available. CI remains an integration gate.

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
