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

- PASS | uv run pytest, with a space in the temporary path | 1097 passed, 12 skipped, covers AC-1 to AC-8, AC-10, AC-11 | Linux, uv 0.13.1 | implementer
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
- PASS | uv run pytest | 1097 passed, 12 Windows-only skips, 1 expected Copier dirty-template warning, 162.91 s (AC-10) | isolated checkout of a3e7476, checkout and TMPDIR with spaces, Linux arm64, Python 3.14.8, uv 0.13.1 | reviewer
- PASS | newproj --help; newproj new word-count and go-tool in pseudo-terminals; run all five word-count/AGENTS.md commands | blanks retried, Python/MIT commands exited 0, name and version printed, starter and uv.lock committed and tree stayed clean; Go accepted none and separated TODO from skip (AC-1, AC-3 to AC-5, AC-11) | Linux, paths with spaces and ampersand | reviewer
- PASS | newproj new with UV_OFFLINE=1 and an empty cache, then run the printed recovery commands with sh | lock failed before .git; the printed recovery committed uv.lock (AC-4) | Linux, path with spaces and ampersand | reviewer
- PASS | newproj new with only --language go and closed stdin; newproj new with a grep command that searches for TODO: | listed all missing options and wrote nothing in the first case; preserved the literal search in the second (AC-6) | Linux | reviewer
- FAIL | newproj new with a backticked description TODO, or with prose mentioning TODO: | wrote a hidden placeholder and claimed completion in the first case; refused ordinary prose in the second (AC-2, AC-3, AC-6) | Linux | reviewer
- FAIL | newproj doctor and adopt on wrapped TODOs, quoted Project sections, and a quoted description between horizontal rules; fact parser checks of labeled descriptions and loose list items | missed placeholders, unqualified missing facts, and a false filled description (AC-7, AC-8) | Linux, generated and existing project fixtures | reviewer
- FAIL | render a backtick shell command; compare malformed d**o to uv lock; inject EOF after answering terminal prompts in newproj new and adopt | Markdown loses backticks; wrong workspace diagnosis; creation lists inapplicable options and adoption leaves .git despite its message | Linux | reviewer
- PASS | git diff --check 12712faf...HEAD and inspect protected paths and appended text | no whitespace violations; spec, skills, protocol, and state.py unchanged; decisions and errata append only (AC-9) | Git, Linux | reviewer
- PASS | uv run --no-project template/.agents/skills/resume/scripts/state.py check --neutral-dir template/.agents/skills/handoff/neutral | no violations | Linux | reviewer
- NOT RUN | native macOS and Windows; exact-commit CI; live GitHub publication | environment: Linux only and CI runs after push; skipped: live publication, mock remote covered by suite | Linux | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/gpt-6.2-sol, 2026-12-31
Reviewed at: a3e7476b5fcac02135d26ff6327feb080377f884
Contract: c780332cb93b8264a8de9330436dbae8153e06d0
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Python/Go and Go pseudo-terminals showed applicable choices, blank retries, and skip/TODO hints; tests/test_new.py:307 checks every question.
- AC-2: UNSATISFIED | The render matrix passes and the old fill-in instructions are gone, but a backticked description TODO is accepted and written without the TODO choice.
- AC-3: UNSATISFIED | Explicit skips and TODOs render and summarize correctly, but the backticked description TODO is written to both files and creation claims nothing is left.
- AC-4: VERIFIED | All five listed commands ran successfully in the Python/MIT project, including the command printing the name/version. The starter and uv.lock were in HEAD and the tree stayed clean. Missing-uv tests passed; real offline lock failure did not commit, and executing the printed recovery worked.
- AC-5: VERIFIED | Go prompted for Build, Test, Run, and Lint and accepted none for Build; the render matrix covers none in each command.
- AC-6: UNSATISFIED | Missing options are listed together without writes; skip/TODO options and the prior grep command work. Ordinary prose mentioning the TODO: marker is still rejected as a placeholder.
- AC-7: UNSATISFIED | The suite covers generated/legacy TODOs and successful edits, but doctor misses standalone and wrapped code-formatted TODOs, considers some placeholders filled, and sometimes misses its could-not-check warning.
- AC-8: UNSATISFIED | Tests confirm preservation, no starter, and no invented placeholders. Adoption still treats placeholders as filled facts and misses the uncertainty warning for quoted descriptions.
- AC-9: VERIFIED | E-028 records all five sections; the frozen spec and protected workflow files are unchanged, and decisions and errata are append only.
- AC-10: VERIFIED | 1097 passed, 12 Windows-only skips; inspected automated coverage for AC-1 through AC-8 and AC-11.
- AC-11: VERIFIED | Both prompts appeared in the terminal projects. Go rendered the agent and payments rules; Python rendered the user rule and none produced neither a formal-area rule nor a skip.

Findings:
- P2 (blocking), `src/newproj/facts.py:201-216,253`: Create a Go project with the otherwise complete options and ``--description '`TODO: describe the project`'``. Both files get a placeholder, creation says nothing is left, and doctor gives no WARN. A standalone code span is ignored even when its entire content is a fill-in instruction; the same placeholder is missed in a fenced Markdown example.
- P2 (blocking), `src/newproj/facts.py:31,253`: With the other required options, pass `--description 'Searches for TODO: comments.'`. Creation rejects ordinary descriptive prose as a placeholder instead of accepting it.
- P2 (blocking), `src/newproj/facts.py:77-80,211-216`: Create with `--run skip`, then add a list item `- Run:` followed by an indented line containing `` `TODO: add the run command` ``. Doctor treats the run command as filled and gives no TODO WARN; adoption of the same instructions neither names the missing run command nor lists the placeholder.
- P2 (blocking), `src/newproj/facts.py:77-80,160-165`: After `--run skip`, add `- Run:`, a blank line, then two spaces and `` `make run` ``. The code is a second paragraph within the same list item, but doctor and adopt still report a missing command. They also miss an explicit command in a heading, such as `` ### Run: `make run` ``, although TASK.md includes ordinary Markdown headings.
- P2 (blocking), `src/newproj/facts.py:152-157,185-186`: After `--description skip`, put `> ## Project`, `>`, and `> Counts words.` on consecutive lines instead of the ordinary Project section. Doctor reports missing description INFO and adopt reports a definite absence, even though an uninterpreted blockquote contains the section and its description.
- P2 (blocking), `src/newproj/facts.py:41,149`: After `--description skip`, use a README beginning with `---`, then `Notes: this is not YAML front matter.`, a blank line, `# Demo`, a blank line, `> Counts words.`, a blank line, `---`, and `## Install`. The initial `Notes:` fools front matter detection into deleting the title and quote; doctor and adopt report a definite absence instead of warning that the description could not be checked.
- P2 (blocking), `src/newproj/facts.py:201-202`, `src/newproj/adopt.py:347-352`: Adopt with `# App`, a blank line, then `Description: TODO` in README.md. The report lists the TODO by line but does not name the missing description; the placeholder counts as a filled description because the line starts with its label.
- P3 (not blocking), `template/AGENTS.md.jinja:28-29`: Create a non-Python project with ``--run 'echo `date`'``. The raw file preserves the command, but rendered Markdown displays `echo date`, losing shell substitution when copied.
- P3 (not blocking), `src/newproj/new.py:127-146`: Put `members = ["d**o"]` under `[tool.uv.workspace]` above a Python project named `demo`. Newproj reports workspace membership, but real uv rejects the malformed recursive glob.
- P3 (not blocking), `src/newproj/adopt.py:98-102,423-427`: Adopt an empty directory, approve `git init`, then end input at the language question. Adoption exits 2 and says nothing was written although .git remains.
- P3 (not blocking), `src/newproj/new.py:265-271,297-299`: Start new with no fact options, answer Python and no license, then end input at the description prompt. No files are written, but the diagnostic forgets the selections and lists non-Python commands and the MIT holder as conditionally required.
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
