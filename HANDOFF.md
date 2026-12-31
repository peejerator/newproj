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
- PASS | uv run newproj --help | exit 0 | isolated checkout of 70061e6, Linux, uv 0.13.1, Python 3.14.8 | reviewer
- PASS | uv run pytest -q --basetemp "../creation cases with spaces" tests/test_new.py -k 'terminal or missing_options or summary or lock_failure or without_uv or starter_commands_work or remote_failure' | 22 passed, including the recovery cases with spaces (AC-1, AC-3 to AC-6, AC-10, AC-11) | Linux | reviewer
- PASS | uv run pytest -q --basetemp "../fact cases with spaces" tests/test_adopt.py tests/test_doctor.py -k 'placeholder or skipped or filled or starter or cancelled or description or copyright' | 235 passed (AC-7, AC-8, AC-10) | Linux | reviewer
- PASS | uv run pytest -q --basetemp "../render cases with spaces" tests/test_render.py -k 'placeholders_match or project_owned_lists or choices_match or answers_are_not_templates' | 45 passed (AC-2, AC-3, AC-10, AC-11) | Linux | reviewer
- PASS | targeted pytest selections in tests/test_source.py, tests/test_cli.py, and tests/test_behavior.py | 47 passed in the consumer run; 4 passed in the retry and repack run (AC-10) | Linux, paths with spaces | reviewer
- PASS | create word-count and go-tool in pseudo-terminals with --template-path; run every command in word-count/AGENTS.md | blank inputs retried, hints visible, Go accepted none and listed TODO and skip separately; all five Python commands exited 0, starter and lockfile committed, and tree clean (AC-1, AC-3 to AC-5, AC-11) | Linux, uv offline with populated cache | reviewer
- PASS | newproj new with UV_OFFLINE=1 and empty cache, then run its printed recovery steps with populated cache | no commit or .git on failure; Bash steps created and committed uv.lock (AC-4) | Linux, parent path with spaces and ampersand | reviewer
- FAIL | newproj new with comment-only commit and formal-area answers; doctor with a fenced Run example, an inline code span containing an HTML comment opener, and two TODOs on one line | creation called the hidden rules complete; doctor accepted the sample as a real rule, missed a filled commit rule and emitted only one WARN for two TODOs (AC-7, AC-11) | Linux | reviewer
- FAIL | adopt a committed project with a fenced Run example and comment-only Commits; separately, approve git init for a plain directory then send EOF | files preserved with no starter, but the report omitted the missing Run fact; cancellation left .git while claiming no writes (AC-8) | Linux | reviewer
- PASS | git diff --check 12712faf...HEAD and inspect protected paths and appended text | no whitespace errors; spec, skills, protocol and state.py unchanged; decisions and errata append only (AC-9) | Git, Linux | reviewer
- NOT RUN | complete uv run pytest, exact-commit CI, native macOS and Windows, live GitHub publication | broader local selection timed out at 60 seconds; focused reruns passed, but do not prove the full suite. Environment: no native macOS or Windows and no exact-commit CI result checked. Skipped: no live publication | Linux | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/gpt-6.2-sol, 2026-12-27
Reviewed at: 70061e6a19237e3df055faadd947bf874869fdd6
Contract: 24a1809dd3f52d76b1f345d9ae4c5aa195fcbcc4
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Python/MIT and Go/none pseudo-terminals showed applicable questions, retry behavior and hints; targeted tests cover every text prompt.
- AC-2: VERIFIED | The render matrix covered all-answered, all-skip, all-TODO and single-field changes with and without the starter. Templates add TODOs only for the specified choices and remove the old fill-in instructions.
- AC-3: VERIFIED | Go emitted a Run TODO in Commands and omitted Lint, then listed both separately with their path. Python ended with the completion message; MIT and other fields are covered by the matrix and summary tests.
- AC-4: UNSATISFIED | Python committed the starter and uv.lock; all five listed commands passed and left the tree clean. Missing uv stopped before writing. Offline failure left no commit and Bash recovery worked. PowerShell recovery still treats bracketed directory names as wildcards.
- AC-5: VERIFIED | Go prompted for all four commands and accepted none for Build.
- AC-6: VERIFIED | Missing and conditional-option tests returned nonzero without creating the destination; summary tests exercised skip and TODO as options.
- AC-7: UNSATISFIED | Tests passed for legacy and marked-up TODOs and normal edits to skipped items. Doctor misreads fenced examples and comment syntax inside inline code, and collapses multiple TODOs on one line.
- AC-8: UNSATISFIED | Adoption preserved project-owned files and added no starter or placeholders. The report misses a missing command when its label occurs only in a fenced example.
- AC-9: VERIFIED | E-028 covers all five cited sections; the frozen spec and prior errata and decisions are unchanged.
- AC-10: NOT CHECKED | Focused tests passed with spaces in temporary paths and cover the required areas, but the complete suite was not run at this snapshot.
- AC-11: UNSATISFIED | Plain text rules render, and none adds no formal-area rule or skip. Comment-only answers leave both labels without an actual rule but are reported complete.

Findings:
- P2 (blocking), `src/newproj/facts.py:151-170`, `template/AGENTS.md.jinja:62-67`: Create with `--commits='<!-- decide later -->' --formal-areas='<!-- pick areas later -->'` and otherwise complete options. The rendered rules have no visible answers, and the CLI says nothing is left. The shared missing-fact logic already treats comments as non-answers.
- P2 (blocking), `src/newproj/facts.py:68-74,80-82`, `src/newproj/doctor.py:331-345`, `src/newproj/adopt.py:340-350`: Put `- Run: example-only` only inside a fenced `md` example. Doctor suppresses the missing Run INFO after `--run skip`, and adopt omits Run from the missing-items list in an existing project with the same example.
- P2 (blocking), `src/newproj/facts.py:33,68-74`: Create with `--commits skip`, then add a Run value containing literal `<!--` inside a backtick code span, followed on a new line by `- Commits: the user commits.` The comment stripper removes the remainder and doctor still reports the real commit rule as missing.
- P2 (blocking), `src/newproj/facts.py:126-130`, `src/newproj/doctor.py:331-339`: Add `TODO: document setup. TODO: document testing.` as one README line. Doctor prints one WARN although both markers satisfy the placeholder definition.
- P2 (blocking), `src/newproj/new.py:50-59,194-205`: On Windows, create from a parent such as `C:\work\client[1]`, force a lock failure with offline mode and an empty uv cache, and paste the printed `cd` in PowerShell. `cd` uses wildcard-aware `Set-Location -Path` even with quotes; it can fail or select `client1`. Subsequent recovery commands can run in the wrong directory. Supported by code and PowerShell 5.1 `Set-Location` documentation; not executed natively.
- P3 (not blocking), `template/AGENTS.md.jinja:25-32`: Create a non-Python project with ``--run 'echo `date`'``. The raw Markdown preserves the command, but the rendered view treats the backticks as code delimiters. Copying it gives `echo date` instead of command substitution.
- P3 (not blocking), `src/newproj/new.py:110-139`: Put `members = ["d**o"]` under `[tool.uv.workspace]` above a project named `demo`. Newproj reports workspace membership; uv rejects the malformed recursive wildcard.
- P3 (not blocking), `src/newproj/adopt.py:98-102,415-422`: Adopt an empty plain directory, approve `git init`, and send EOF at the language question. It exits 2 and says nothing was written although `.git` remains.
- The criteria were confirmed by the user on 2026-12-26. The implementing model was OMP/claude-opus-5-6; this independent review used a different model.
- Full-suite evidence for this snapshot is missing. Native macOS and Windows, live publication and exact-commit CI were not verified.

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
