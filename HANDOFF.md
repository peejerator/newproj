# Handoff

Last updated: 2026-12-31 by OMP/claude-opus-5-6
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

- PASS | uv run pytest, with a space in the temporary path | 1035 passed, 12 skipped, covers AC-1 to AC-8, AC-10, AC-11 | Linux, uv 0.13.1 | implementer
- PASS | newproj new word-count in a pseudo-terminal with Python, then every command its AGENTS.md lists | all exit 0, working tree clean after them, covers AC-1 and AC-4 | Linux, uv 0.13.1 | implementer
- PASS | git diff 12712faf -- docs/spec.md | empty, covers AC-9 | Linux | implementer
- PASS | newproj new with 17 names special to uv, ruff, or the starter (foo-stubs, version, app, node-modules, ...), then the listed commands | all exit 0, covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new with 53 risky Python project names (ignored directories, standard library modules, tool names), then the listed commands | all exit 0, package committed, covers AC-4; activate was among them and is refused since then | Linux, uv 0.13.1 | implementer
- PASS | newproj new inside a uv workspace as a member and as an excluded directory, and with the name activate | refused before writing with the parent uv.lock unchanged; created when excluded; name refused; covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | the uv workspace check compared with the real uv for 164 combinations of members, exclude, and directory, absolute patterns included | same result in 162; in the other 2 uv fails and newproj refuses; covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new, doctor, and adopt with comment-only answers, facts inside code blocks, and a description in HTML | answers refused with nothing written; doctor warned and adopt marked the facts as not checked; covers AC-7, AC-8, AC-11 | Linux | implementer
- PASS | newproj new and newproj adopt without --template-path | stop with an error, nothing written (D-010) | Linux | implementer
- NOT RUN | the PowerShell quoting and cd tests | need Windows; CI runs them | Linux | implementer
- NOT RUN | CI on macOS and Windows | runs after the user pushes | GitHub Actions | implementer
- PASS | uv run --offline pytest | full suite: 1035 passed, 12 Windows-only skips, 1 Copier warning from the dirty-template test, in 155.92 seconds (AC-10) | isolated checkout of 8082100 in a path with spaces, Linux arm64, Python 3.14.8, uv 0.13.1 | reviewer
- PASS | newproj --help; create word-count and go-tool with newproj new in pseudo-terminals and run every word-count/AGENTS.md command | blanks retried and hints shown; Go accepted none and listed TODO and skip separately; all five Python commands exited 0, the starter and uv.lock were in HEAD, and the tree stayed clean (AC-1, AC-3 to AC-5, AC-11) | Linux, paths with spaces, populated uv cache | reviewer
- PASS | newproj new with UV_OFFLINE=1 and an empty cache, then execute its printed recovery steps with the populated cache | failure had no .git; Bash recovery created and committed uv.lock (AC-4) | Linux, path with spaces and ampersand | reviewer
- FAIL | doctor and adopt with wrapped labels, an HTML-wrapped Project section, inline-code TODOs, and TODO in prose | false missing facts, missing could-not-check warning, two missed placeholders, and a false TODO warning; new also refused the prose as a description (AC-7, AC-8) | Linux, fresh generated and adopted projects | reviewer
- FAIL | follow doctor's fallback for missing AGENTS.md with no Git history and stdin closed; cancel adoption after approving git init | the restore command lacked required answers, and cancelled adoption left .git | Linux | reviewer
- FAIL | render a shell-backtick command in Markdown and compare the malformed workspace pattern d**o with real uv | the rendered command loses the backticks; uv rejects the invalid glob while newproj instead reports workspace membership | Linux, markdown-it-py, uv 0.13.1 | reviewer
- PASS | git diff --check 12712faf...HEAD and inspect protected paths and appended text | no whitespace violations; spec, skills, protocol, and state.py unchanged; decisions and errata append only (AC-9) | Git, Linux | reviewer
- NOT RUN | native macOS and Windows, exact-commit CI, live GitHub publication | environment: Linux only, CI is an integration gate after push; skipped: live publication, mock remote exercised by the suite | Linux | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/gpt-6.2-sol, 2026-12-31
Reviewed at: 80821005db5c6b652cc1c2e6c955439d59bbffcf
Contract: c780332cb93b8264a8de9330436dbae8153e06d0
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Python/MIT and Go/none pseudo-terminals showed applicable questions, empty-answer retries, required choices, and skip/TODO hints; tests/test_new.py:307 covers every prompt.
- AC-2: VERIFIED | The template branches and tests/test_render.py:446 cover answered, skipped, TODO, and mixed inputs, with and without the starter. The old fill-in instructions were removed.
- AC-3: VERIFIED | Go omitted Lint, put a named Run TODO under Commands, and ended with both items separately and their paths. Python ended with the completion message; the render and summary tests cover the other fields.
- AC-4: VERIFIED | The Python starter and uv.lock were in the initial commit; all five generated commands exited 0, the Run command printed the name and version, and the tree was clean. Missing-uv tests passed; real offline lock failure did not commit, and the printed Bash recovery worked.
- AC-5: VERIFIED | Go prompted for Build, Test, Run, and Lint and accepted none for Build; the render matrix covers none in each command.
- AC-6: UNSATISFIED | Tests confirmed complete missing-option reporting, no writes on omission, and skip/TODO options. An ordinary noninteractive description starting with TODO followed by a parenthetical is rejected even when it is prose, not a placeholder.
- AC-7: UNSATISFIED | The passing suite covers legacy TODOs, fenced examples, and normal edits. Doctor still misses code-formatted placeholders, warns on ordinary TODO prose, treats wrapped facts as missing, and gives no uncertainty warning for an HTML-wrapped Project section.
- AC-8: UNSATISFIED | Tests confirm preservation, no starter, and no invented placeholders. Adoption still misreports wrapped facts as missing and does not mark the HTML-wrapped description as unchecked.
- AC-9: VERIFIED | E-028 records all five cited sections; the frozen spec, protected workflow files, and prior errata and decisions are unchanged.
- AC-10: VERIFIED | Full suite at HEAD: 1035 passed, 12 Windows-only skips. Independently inspected tests cover AC-1 through AC-8 and AC-11, though the counterexamples below are not covered.
- AC-11: VERIFIED | Both rules were requested and rendered in the terminal projects; none produced neither a formal-area rule nor a skip. Tests also cover comment-only rule rejection.

Findings:
- P2 (blocking), `src/newproj/facts.py:78-82,106-110,122-132`: In a project created with `--run skip --commits skip`, add `- Run:` followed by an indented line containing the command, and `- Commits:` followed by an indented rule. Both values are in their ordinary Markdown list items, but doctor still lists them as missing and adopt does the same. The parser retains the line break, which the label patterns do not accept.
- P2 (blocking), `src/newproj/facts.py:159-176`: Replace the Project section in a project created with `--description skip` with a multiline HTML `div` containing `<h2>Project</h2>` and `<p>Counts words.</p>`. Doctor claims the AGENTS.md description is missing and adopt lists it without qualification, instead of warning that the unparsed HTML could contain it.
- P2 (blocking), `src/newproj/facts.py:31-34,199-204`: Add ``- Build: `TODO` `` and ``- Test: `TODO: add the test command` `` to AGENTS.md. Neither labeled placeholder gets a doctor WARN because the pattern excludes markers immediately after a backtick.
- P2 (blocking), `src/newproj/facts.py:31-34,230-231`: Put `TODO (the task tracker) exports JSON.` in README.md, or pass it to `newproj new` as `--description`. Doctor reports a placeholder and creation rejects the answer, although the sentence is ordinary prose describing the project.
- P2 (blocking), `src/newproj/doctor.py:181-191`: Run doctor on a directory with a Copier answers file, no Git history, and missing AGENTS.md. Its fallback still recommends `newproj new <name> --no-remote` without mentioning the terminal or required options. From noninteractive stdin it fails before rendering, even with a valid template path.
- P3 (not blocking), `template/AGENTS.md.jinja:25-32`: Create a non-Python project with ``--run 'echo `date`'``. The raw file preserves the command, but the rendered Markdown displays `echo date`, losing shell substitution when copied.
- P3 (not blocking), `src/newproj/new.py:114-146`: Put `members = ["d**o"]` under `[tool.uv.workspace]` above a Python project named `demo`. Newproj reports workspace membership, but real uv rejects the malformed recursive glob.
- P3 (not blocking), `src/newproj/adopt.py:98-102,422-427`: Adopt an empty directory, approve `git init`, then send EOF at the language question. Adoption exits 2 and says nothing was written although .git remains.
- The criteria were confirmed by the user on 2026-12-26. The implementing model was OMP/claude-opus-5-6; this independent review used OMP/gpt-6.2-sol.
- Native macOS and Windows, live publication, and exact-commit CI were not verified.

## Exact next steps

1. Review the task in a different agent with the `review` skill.
2. Push, wait for CI on Linux, macOS, and Windows, then accept.

## Blockers / open questions

- Decided by the user on 2026-12-27: doctor recognizes the commit and extra-care rules only by their exact labels, `- Commits: ...` and `- Always formal tier: ...` (E-028, item 5). A rule in other words stays listed as INFO.
- Unverified: the terminal questions and the starter on macOS and Windows; only CI's automated tests cover them there.
- `test_starter_commands_work` runs the real uv and downloads packages when uv's cache is empty.
- Decided by the user on 2026-12-27: a description is any text under `## Project` in `AGENTS.md` except the `Name:` line, and any text between the title and the first `##` heading in `README.md` except the template's own line. Accepted consequences: a `README.md` with only badges counts as described, and an `AGENTS.md` without `## Project` is always listed (E-028, item 5).
- Decided by the user on 2026-12-27: commands are recognized only by their labels (`- Run: ...`, in a list item or paragraph), so `- Run the app: ...` stays listed (E-028, item 5).
- Decided by the user on 2026-12-27: the version is `0.2.0.dev0` until the user releases `0.2.0` (D-010). Without `--template-path` this checkout stops with an error, as intended.
- Decided by the user on 2026-12-27: every TODO placeholder is reported, also in code examples. Accepted consequence: an occasional unnecessary WARN, which never makes doctor fail (E-028, item 5).
- Known limitation: printed commands are quoted for POSIX shells, and for PowerShell on Windows. In cmd.exe a path containing the name of a set variable between percent signs is expanded; cmd.exe has no quoting for that.
- Decided by the user on 2026-12-31 (`TASK.md`, Context): doctor and adopt use a Markdown parser, and warn that a fact could not be checked when it is not found and the file has code blocks, tables, quotes, or HTML where it could be (D-011, E-028, item 5). The same entry limits which findings block.
- Accepted consequence: for labeled items the whole file is the relevant part, so one code block anywhere in `AGENTS.md` turns "still missing" into "could not check".

## Relevant decisions

- D-002 and D-011 (runtime dependencies), D-006 and D-007 (`newproj adopt`)
- D-010 (development version between releases)
- E-028 (this change)
