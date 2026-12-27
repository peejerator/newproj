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

- PASS | uv run pytest, with a space in the temporary path | 930 passed, 9 skipped, covers AC-1 to AC-8, AC-10, AC-11 | Linux, uv 0.13.1 | implementer
- PASS | newproj new word-count in a pseudo-terminal with Python, then every command its AGENTS.md lists | all exit 0, working tree clean after them, covers AC-1 and AC-4 | Linux, uv 0.13.1 | implementer
- PASS | git diff 12712faf -- docs/spec.md | empty, covers AC-9 | Linux | implementer
- PASS | newproj new with 17 names special to uv, ruff, or the starter (foo-stubs, version, app, node-modules, ...), then the listed commands | all exit 0, covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new with 53 risky Python project names (ignored directories, standard library modules, tool names), then the listed commands | all exit 0, package committed, covers AC-4; activate was among them and is refused since then | Linux, uv 0.13.1 | implementer
- PASS | newproj new inside a uv workspace as a member and as an excluded directory, and with the name activate | refused before writing with the parent uv.lock unchanged; created when excluded; name refused; covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | the uv workspace check compared with the real uv for 164 combinations of members, exclude, and directory, absolute patterns included | same result in 162; in the other 2 uv fails and newproj refuses; covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new and newproj adopt without --template-path | stop with an error, nothing written (D-010) | Linux | implementer
- NOT RUN | CI on macOS and Windows | runs after the user pushes | GitHub Actions | implementer
- PASS | uv run newproj --help; uv run pytest -q | CLI help exited 0; 910 passed, 1 skipped, 1 expected dirty-template warning; first run hit its 120-second cutoff, rerun completed in 152.55 s; covers AC-1 to AC-8 and AC-11 | isolated clone of 1ae4617, Linux, uv 0.13.1, Python 3.14.8 | reviewer
- FAIL | uv run pytest -q --basetemp "<path with a space>" tests/test_new.py::test_starter_lock_failure_is_not_committed | 1 failed; assertion rejects the correctly quoted recovery path (AC-10) | Linux | reviewer
- PASS | Create word-count and go-tool in pseudo-terminals with --template-path; run every command in word-count/AGENTS.md | empty answers retried, choices and hints shown; Go accepted none and listed TODO and skip separately; all five Python commands exited 0, word-count 0.1.0 printed, starter and lockfile committed, tree clean (AC-1, AC-3, AC-4, AC-5, AC-11) | Linux, uv 0.13.1, Python 3.14.8 | reviewer
- PASS | newproj new with empty pipe input and no options, with no uv on PATH, and inside a uv workspace | missing options or uv reported before writing; member refused, excluded project committed with its own lockfile and parent lockfile unchanged (AC-4, AC-6) | Linux, uv 0.13.1 | reviewer
- PASS | newproj new with UV_OFFLINE=1, an empty uv cache, and an ampersand in the parent path; paste printed recovery steps into Bash with cache access restored | lock failure left rendered files but no commit; printed steps created the lockfile and committed (AC-4) | Linux, uv 0.13.1 | reviewer
- FAIL | newproj new with a rule, a code fence, an empty Markdown link, a checked TODO task, and whitespace HTML entities as answers | rule and fence rejected; visually empty descriptions and rules and the checked TODO were accepted and called complete (AC-2, AC-11) | Linux | reviewer
- FAIL | newproj doctor on a baseline render and on edited generated project files | seven legacy WARNs at correct lines; reports ordinary and quoted TODOs and stops INFO after a real description is added; misses checked and HTML-styled TODOs and accepts comment-only fact values (AC-7) | Linux | reviewer
- FAIL | newproj adopt --template-path on a committed repository with source files, missing facts, and comment-only commands and commit rules; repeat on a plain directory and send EOF after agreeing to git init | existing files retained without a starter or new TODOs; blank labeled values omitted from report; cancellation left .git while claiming nothing was written (AC-8) | Linux | reviewer
- PASS | git diff --check 12712faf...HEAD; inspect protected paths and baseline additions | no whitespace errors; frozen spec, skills, protocol and state.py unchanged; errata and decisions append only (AC-9) | Git, Linux | reviewer
- PASS | uv run --no-project template/.agents/skills/resume/scripts/state.py check --neutral-dir template/.agents/skills/handoff/neutral | no violations | Linux | reviewer
- NOT RUN | Linux, macOS and Windows CI on 1ae4617; native Windows recovery commands; live GitHub publication | environment: no exact-commit CI available and only Linux available locally; skipped: deliberately did not publish a repository | local Git and GitHub Actions | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/gpt-6.2-sol, 2026-12-27
Reviewed at: 1ae4617fafe5c72ce5d417b740172fa4b3180b93
Contract: 24a1809dd3f52d76b1f345d9ae4c5aa195fcbcc4
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Python/MIT and Go/none pseudo-terminals asked the applicable questions, displayed the hints, and retried blank languages, license and text answers; the suite exercises all applicable text prompts.
- AC-2: UNSATISFIED | The render matrix passed and rule-only and fence-only descriptions are now refused. Empty links and only-invisible text still produce blank descriptions, and a checked Markdown TODO can be generated without answering `todo`.
- AC-3: VERIFIED | The Go run emitted a Run TODO in Commands, omitted Lint, and listed the two separately with AGENTS.md. The Python run ended with the completion message. The render matrix and MIT summary test cover the other fields.
- AC-4: UNSATISFIED | The Python project committed the starter and uv.lock; all five listed commands passed, printed the expected name/version where applicable, and left the tree clean. Missing uv and workspace membership stopped before writing. Offline failure left no commit and Bash recovery worked; the emitted Windows command still expands literal path characters in supported shells.
- AC-5: VERIFIED | The Go terminal asked for Build, Test, Run and Lint and accepted `none` for Build.
- AC-6: VERIFIED | An empty pipe listed the applicable missing options and wrote nothing; the suite covers conditional options and terminal EOF.
- AC-7: UNSATISFIED | Seven legacy WARNs pointed to the correct lines; ordinary TODOs and an indented Name line are handled; a filled description removed its INFO. Checked and HTML-styled placeholders are missed, and a labeled Markdown comment falsely suppresses skipped-item INFO.
- AC-8: UNSATISFIED | Adoption preserved existing files, added no starter or placeholder, and listed ordinary missing facts. Comment-only Run and Commits values are incorrectly treated as filled.
- AC-9: VERIFIED | E-028 is new and covers all five cited sections; docs/spec.md and prior decision and errata entries are unchanged.
- AC-10: UNSATISFIED | The default full suite passed (910 passed, 1 skipped) with coverage of all requested criteria. A new test fails when pytest's temporary directory has a space.
- AC-11: UNSATISFIED | Real answers render both rules, and `none` emits no extra-care rule or skip. Whitespace-only HTML entities are also accepted as answers and produce rules with no visible values.

Findings:
- P2 (blocking), `src/newproj/facts.py:44,148-168`, `template/AGENTS.md.jinja:62-67`: Create with otherwise complete options and `--description='[](https://example.invalid)'` or a description consisting of U+200B; both render with no visible description. Pass `--commits='&nbsp;' --formal-areas='&#32;'` to get empty-looking rules. Creation commits and reports that nothing is left in each case.
- P2 (blocking), `src/newproj/facts.py:30,123-127,166-168`: Create with `--description='- [x] TODO: replace this description'` and otherwise complete options, or add `<strong>TODO: write documentation</strong>` to a managed README. Creation accepts the checked TODO as filled and doctor gives no WARN for either markup form. The matching rule skips unchecked box punctuation but not a checked box or an opening tag.
- P2 (blocking), `src/newproj/facts.py:65-72,77,105-109`, `src/newproj/adopt.py:340-350`, `src/newproj/doctor.py:331-345`: Create with `--run skip --commits skip`, then add `- Run: <!-- add this later -->` and `- Commits: <!-- decide who commits -->` to their normal AGENTS.md sections. Doctor reports the two missing items as filled although only hidden comments follow the labels. Adopting a repository with the same file likewise omits both missing facts.
- P2 (blocking), `src/newproj/new.py:50-55,191-202`: On Windows, create a Python project from a parent directory whose literal name contains `%USERNAME%` in cmd.exe or `$HOME` in PowerShell. Force a lock failure with an empty uv cache and offline mode, then paste the printed `cd` command into the same shell. The Windows branch emits a double-quoted argument, which expands the variable instead of preserving the real directory name. Identified by code inspection; native Windows execution was unavailable.
- P2 (blocking), `tests/test_new.py:543`: Run `uv run pytest -q --basetemp "<path with a space>" tests/test_new.py::test_starter_lock_failure_is_not_committed`. The test expects a bare `cd` argument and fails on the correct quoted command, so the suite cannot pass with that temporary directory layout.
- P3 (not blocking), `template/AGENTS.md.jinja:25-32`: Create a non-Python project with ``--run 'echo `date`'``. The raw Markdown preserves the command, but the rendered Markdown treats the backticks as code delimiters and displays `echo date` rather than a shell command substitution.
- P3 (not blocking), `src/newproj/new.py:108-136`: Use `members = ["d**o"]` above a Python project named `demo`. Newproj refuses before writing but incorrectly reports workspace membership; real uv rejects the invalid glob because `**` must be a whole component.
- P3 (not blocking), `src/newproj/adopt.py:98-102,415-422`: Adopt a plain directory, approve `git init`, then send EOF at the language question. It exits 2 and says nothing was written even though `.git` remains.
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
- Decided by the user on 2026-12-27: every TODO placeholder is reported, also in code examples. Accepted consequence: an occasional unnecessary WARN, which never makes doctor fail (E-028, item 5).
- Rejected review finding (review at 1ae4617, finding 1): answers such as `&nbsp;` or `[](https://example.invalid)` are accepted. They are explicit answers the user typed, not blanks or skips, and the user decided that any text counts and that its content is not judged (E-028, item 5). Refusing them would need an HTML and Markdown renderer.
- Known limitation: printed commands are quoted for POSIX shells, and for PowerShell on Windows. In cmd.exe a path containing the name of a set variable between percent signs is expanded; cmd.exe has no quoting for that.

## Relevant decisions

- D-002 (Copier is the only runtime dependency), D-006 and D-007 (`newproj adopt`)
- D-010 (development version between releases)
- E-028 (this change)
