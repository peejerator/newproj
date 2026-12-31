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

- PASS | uv run pytest, with a space in the temporary path | 1049 passed, 12 skipped, covers AC-1 to AC-8, AC-10, AC-11 | Linux, uv 0.13.1 | implementer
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
- PASS | uv run pytest | 1049 passed, 12 Windows-only skips, 1 expected Copier dirty-template warning, 162.44 s (AC-10) | isolated checkout of 6cbf78d and temp directory in paths with spaces, Linux arm64, Python 3.14.8, uv 0.13.1 | reviewer
- PASS | newproj --help; newproj new word-count and tool in pseudo-terminals; run all five word-count/AGENTS.md commands | blanks were retried, all five commands exited 0, name and version printed, starter and uv.lock committed, working tree stayed clean; Go accepted none and separated TODO from skip (AC-1, AC-3 to AC-5, AC-11) | Linux, paths with spaces and ampersand | reviewer
- PASS | newproj new with UV_OFFLINE=1 and an empty cache, then run the printed recovery commands with sh | creation stopped without .git; recovery committed uv.lock (AC-4) | Linux, path with spaces and ampersand | reviewer
- PASS | create uv-build, uv, pip, and py-test with newproj new --language python; run all five listed commands | all exited 0 (AC-4) | Linux, uv 0.13.1 | reviewer
- PASS | newproj new with only --language go and closed stdin; newproj doctor on missing AGENTS.md without Git history | listed all applicable missing options and wrote nothing; restore hint now explains noninteractive options (AC-6) | Linux | reviewer
- FAIL | newproj new with backticked TODO and with a grep command that searches for TODO: | the first writes an unsummarized TODO; the second rejects an ordinary command (AC-2, AC-3, AC-6) | Linux | reviewer
- FAIL | newproj doctor and newproj adopt with wrapped commands containing a colon, legacy labels with code-formatted TODO, and a quoted description between horizontal rules | false missing command, missed placeholder, and missing uncertainty warning; adoption also lists a bare description TODO without naming the fact (AC-7, AC-8) | Linux, generated and existing projects | reviewer
- FAIL | render a shell-backtick command in Markdown; compare malformed d**o with real uv; cancel terminal adoption after approving git init | rendered command loses backticks; uv and newproj diagnose different errors; cancellation leaves .git | Linux | reviewer
- PASS | git diff --check 12712faf...HEAD and inspect protected paths and appended text | no whitespace violations; spec, skills, protocol, and state.py unchanged; decisions and errata append only (AC-9) | Git, Linux | reviewer
- PASS | uv run --no-project template/.agents/skills/resume/scripts/state.py check --neutral-dir template/.agents/skills/handoff/neutral | no violations | Linux | reviewer
- NOT RUN | native macOS and Windows; exact-commit CI; live GitHub publication | environment: Linux only and CI runs after push; skipped: live publication, mock remote covered by suite | Linux | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/gpt-6.2-sol, 2026-12-31
Reviewed at: 6cbf78dd7ac9f85b35585d9a63fd4296e1a04ae8
Contract: c780332cb93b8264a8de9330436dbae8153e06d0
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Python/Go and Go pseudo-terminals showed the required choices, blank retries, applicable questions, and skip/TODO hints; tests/test_new.py:307 checks every prompt.
- AC-2: UNSATISFIED | The render matrix passes and old fill-in instructions are gone, but a backticked TODO passed as a command is written as a placeholder without the TODO choice.
- AC-3: UNSATISFIED | Ordinary skips and TODOs render and summarize correctly, but a written backticked TODO is not named or listed in the summary.
- AC-4: VERIFIED | Five listed commands passed in the terminal-generated Python project; the starter and uv.lock were in HEAD and the tree stayed clean. Missing-uv tests passed, and real offline failure stopped before committing and the printed recovery worked.
- AC-5: VERIFIED | Go prompted for Build, Test, Run, and Lint and accepted none for Build; the render matrix covers none in each command.
- AC-6: UNSATISFIED | Missing options were listed together without writes, and skip/TODO options work, but the CLI rejects a grep command that searches for the literal TODO marker.
- AC-7: UNSATISFIED | Generated and legacy cases pass in the suite, but doctor still overlooks a code-formatted TODO under a recognized label, reports a filled wrapped command as missing, and fails to warn about a quoted description erased by front matter detection.
- AC-8: UNSATISFIED | Tests confirm preservation, no starter, and no invented placeholders. Adopt still misreports the same wrapped command and quoted description and does not name the description fact for a bare README TODO.
- AC-9: VERIFIED | E-028 records all five sections; the frozen spec and protected workflow files are unchanged, and decisions and errata are append only.
- AC-10: VERIFIED | 1049 passed, 12 Windows-only skips; inspected tests exercise AC-1 through AC-8 and AC-11, but not the counterexamples below.
- AC-11: VERIFIED | Both prompts appeared in the terminal projects. Go rendered the agent and payments rules; Python rendered the user rule and none produced neither a formal-area rule nor a skip.

Findings:
- P2 (blocking), `src/newproj/facts.py:237`, `template/AGENTS.md.jinja:28`: Create a non-Python project with ``--build '`TODO`'`` and answer the other questions normally. It writes a labeled placeholder that doctor warns about, but creation neither names it nor lists it as TODO.
- P2 (blocking), `src/newproj/facts.py:33,237`: Create a non-Python project with `--lint "grep -R 'TODO:' src"` and all other required options. The literal search pattern is mistaken for a placeholder and creation exits before rendering.
- P2 (blocking), `src/newproj/facts.py:39,129-136`: In a project with `--run skip`, write `- Run:` followed by an indented line containing `` `echo 'Status: ready'` ``. Doctor and adopt report the command as missing. The Markdown reader erases the code-span distinction and the wrapped-value guard mistakes the colon inside the command for a new label.
- P2 (blocking), `src/newproj/facts.py:32-37`: Put ``- Run tests: `TODO` `` in AGENTS.md and run doctor. It treats the line as a test command but gives no placeholder warning; the placeholder pattern does not cover the recognized `Run tests` label. Two-backtick spans under ordinary labels are also missed.
- P2 (blocking), `src/newproj/facts.py:44,146`: In a project with `--description skip`, use a README with an opening `---` horizontal rule, `# App`, `> Counts words.`, a closing `---` horizontal rule, then `## Install`, with blank lines between blocks. Doctor gives missing-description INFO and adopt gives an unqualified missing fact; front matter detection erases the title and the quote without checking for metadata.
- P2 (blocking), `src/newproj/facts.py:195-199`, `src/newproj/adopt.py:347-352`: Adopt a repository with a README containing `# App`, a blank line, then a bare `TODO`. The report lists `README.md:3: TODO` but does not name the missing description, because any in-section text (including the placeholder) is treated as a filled description.
- P3 (not blocking), `template/AGENTS.md.jinja:28-29`: Create a non-Python project with ``--run 'echo `date`'``. The raw file preserves the command, but rendered Markdown displays `echo date`, losing shell substitution when copied.
- P3 (not blocking), `src/newproj/new.py:127-146`: Put `members = ["d**o"]` under `[tool.uv.workspace]` above a Python project named `demo`. Newproj reports workspace membership, but real uv rejects the malformed recursive glob.
- P3 (not blocking), `src/newproj/adopt.py:98-102,423-427`: Adopt an empty directory, approve `git init`, then send EOF at the language question. Adoption exits 2 and says nothing was written although .git remains.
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
