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
- AC-7: doctor reports placeholders, skipped items, and facts that are not in the standard format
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

- PASS | uv run pytest, with a space in the temporary path | 781 passed, 12 skipped, covers AC-1 to AC-8, AC-10, AC-11 | Linux, uv 0.13.1 | implementer
- PASS | newproj new word-count in a pseudo-terminal with Python, then every command its AGENTS.md lists | all exit 0, working tree clean after them, covers AC-1 and AC-4 | Linux, uv 0.13.1 | implementer
- PASS | git diff 12712faf -- docs/spec.md | empty, covers AC-9 | Linux | implementer
- PASS | newproj new with 17 names special to uv, ruff, or the starter (foo-stubs, version, app, node-modules, ...), then the listed commands | all exit 0, covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new with 53 risky Python project names (ignored directories, standard library modules, tool names), then the listed commands | all exit 0, package committed, covers AC-4; activate was among them and is refused since then | Linux, uv 0.13.1 | implementer
- PASS | newproj new inside a uv workspace as a member and as an excluded directory, and with the name activate | refused before writing with the parent uv.lock unchanged; created when excluded; name refused; covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | the uv workspace check compared with the real uv for 164 combinations of members, exclude, and directory, absolute patterns included | same result in 162; in the other 2 uv fails and newproj refuses; covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new and newproj adopt without --template-path | stop with an error, nothing written (D-010) | Linux | implementer
- PASS | newproj adopt on a repository with a few facts in the standard format | lists each other fact with the line to write, and the TODO by line, covers AC-8 | Linux | implementer
- PASS | the fact check on the user's eight local projects that have these files, read only | no crash; the two TODOs from the old template found; reworded or absent facts listed | Linux | implementer
- NOT RUN | the PowerShell quoting and cd tests | need Windows; CI runs them | Linux | implementer
- NOT RUN | CI on macOS and Windows | runs after the user pushes | GitHub Actions | implementer
- PASS | uv run pytest | 776 passed, 12 skipped, one expected Copier dirty-template warning, 154.91 s (AC-10) | isolated checkout of 657c4a1, checkout and TMPDIR with spaces, Linux arm64, Python 3.14.8, uv 0.13.1 | reviewer
- PASS | newproj --help; newproj new word-count and go-tool in pseudo-terminals; run all five commands from word-count/AGENTS.md | blanks retried; Python build, test, run, lint, and format all exited 0, run printed word-count 0.1.0, starter and uv.lock committed, tree stayed clean; Go accepted none and separated TODO from skip (AC-1, AC-3 to AC-5, AC-11) | Linux, paths with spaces and ampersand | reviewer
- PASS | newproj new with UV_OFFLINE=1 and an empty cache, then sh with the printed recovery steps | lock failure left no .git; running the printed steps committed uv.lock (AC-4) | Linux, path with spaces and ampersand | reviewer
- PASS | newproj new with only --language go and closed stdin; newproj new with prose mentioning TODO: | all applicable missing options listed, no directory created; ordinary prose accepted (AC-6) | Linux | reviewer
- FAIL | newproj new with a standard TODO as the description or with backticks in a shell command; render the resulting command line with markdown-it | unrequested TODO in both files with a false completion summary; rendered command lost literal backticks (AC-2, AC-3) | Linux, Markdown renderer used only for review | reviewer
- FAIL | newproj doctor on generated projects with a bracketed MIT holder, a description starting with Name:, or skipped facts followed by standard TODO lines | falsely reported filled facts missing and omitted INFO for skipped facts that remain unfilled (AC-7) | Linux | reviewer
- FAIL | newproj adopt on committed fixtures with standard TODOs and existing project-owned files | preserved files and added no starter; could omit the unfilled Run fact entirely after 40 unrelated TODOs (AC-8) | Linux | reviewer
- FAIL | send EOF after answering terminal prompts; compare a malformed workspace glob to uv lock | new lists already answered or inapplicable options; adopt says nothing was written after initializing .git; workspace diagnosis differs from uv's malformed-pattern error | Linux | reviewer
- PASS | git diff --check 12712faf...HEAD and inspect protected paths and added lines | no whitespace violations; spec, skills, protocol, and state.py unchanged; decisions and errata append only (AC-9) | Git, Linux | reviewer
- PASS | uv run --no-project template/.agents/skills/resume/scripts/state.py check --neutral-dir template/.agents/skills/handoff/neutral | no violations | Linux | reviewer
- NOT RUN | native macOS and Windows; exact-commit CI; live GitHub publication | environment: Linux only and CI runs after push; skipped: live publication, fake remote covered by suite | Linux | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/gpt-6.2-sol, 2026-12-31
Reviewed at: 657c4a11529e65406ef48fb240856e79f885db32
Contract: 4fbe408cf9dc1c86dfe8eb7ab3c416bb85d4161a
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Real Python/Go and Go terminal sessions showed the applicable questions and blank retries; tests/test_new.py:307 checks every question and its skip/TODO hints.
- AC-2: UNSATISFIED | The render matrix passes, but an answer of `- TODO: describe the project` writes a standard placeholder without the `todo` choice.
- AC-3: UNSATISFIED | Explicit skip and TODO choices render and summarize separately; the unrequested TODO exists in both files while creation says nothing is left.
- AC-4: VERIFIED | All five Python/MIT starter commands exited 0; the run command printed `word-count 0.1.0`, and the initial commit contained the starter and lockfile. Missing-uv tests passed; a real lock failure left no commit and the printed recovery worked.
- AC-5: VERIFIED | The Go terminal session asked for all four commands and accepted `none`; the render matrix covers `none` for each command.
- AC-6: VERIFIED | Closed stdin with only the language provided listed all applicable missing options and wrote nothing. Tests cover options for answers, skips and TODOs.
- AC-7: UNSATISFIED | Generated and legacy standard TODO lines warn with file and line and do not fail doctor, but skipped Run and copyright facts lose their INFO when replaced by standard TODO lines; a filled description and MIT holder can be reported missing.
- AC-8: UNSATISFIED | Adoption preserves project-owned files and creates neither a starter nor a placeholder, but an unfilled Run can disappear entirely from the report after 40 other TODO lines.
- AC-9: VERIFIED | E-028 records all five required sections; the frozen spec and protected workflow files are unchanged, and decisions and errata are append only.
- AC-10: VERIFIED | `uv run pytest`: 776 passed, 12 skipped. Inspected coverage in the new, render, doctor, and adopt tests for AC-1 through AC-8 and AC-11.
- AC-11: VERIFIED | Both prompts appeared; Go wrote the agent and payments rules; Python wrote the user rule, and `none` neither wrote an extra-care rule nor counted as skipped.

Findings:
- P2 (blocking), `src/newproj/facts.py:29-32,133-135`: Create a Go project with `--description '- TODO: describe the project'` and the other required options. The answer passes validation, both files get a standard TODO that doctor warns about, and creation says nothing is left.
- P2 (blocking), `template/AGENTS.md.jinja:28-31`: Create a non-Python project with ``--run 'echo `date`'``. In rendered AGENTS.md the command reads `echo date`; it prints the literal word rather than performing shell substitution when copied.
- P2 (blocking), `src/newproj/facts.py:57-61`, `src/newproj/doctor.py:345-347`, `src/newproj/adopt.py:349-352`: Create with `--run skip --license MIT --copyright-holder skip`, then add `- Run: TODO: add the command` and `Copyright (c) TODO: name the copyright holder.` to their normal locations. Doctor warns about both TODOs but drops both still-missing INFO entries. For adoption, put 40 standard `- TODO: note` lines before the Run line in an otherwise filled AGENTS.md; adopt omits the Run fact entirely, rather than naming it before truncation.
- P2 (blocking), `src/newproj/facts.py:57-59`: Create with `--license MIT --copyright-holder 'Acme [US], LLC'`. Creation writes the holder in the exact standard form, but doctor reports it as not in the standard format because the name contains `[`.
- P2 (blocking), `src/newproj/facts.py:93-102`: Create with a description such as ``Name: `name-app` counts words.``. Both files contain the description in the expected place, but doctor reports both missing. The prefix exclusion mistakes the description for the generated name line, even in README.md, which has no generated name line.
- P3 (not blocking), `src/newproj/new.py:127-146`: Put `members = ["d**o"]` under `[tool.uv.workspace]` above a Python project named `demo`. Newproj reports workspace membership; uv rejects the malformed recursive glob.
- P3 (not blocking), `src/newproj/adopt.py:98-102,420-424`: Adopt an empty directory, approve `git init`, then send EOF at the language question. Adoption exits 2 and says nothing was written, although .git remains.
- P3 (not blocking), `src/newproj/new.py:265-271,297-299`: Start creation without fact options, select Python and no license, then send EOF at the description prompt. No files are written, but the diagnostic forgets the selected language and license and lists inapplicable command and MIT holder options.
- The criteria were confirmed by the user on 2026-12-26. Implementation used OMP/claude-opus-5-6; this independent review used OMP/gpt-6.2-sol. The earlier review used a different contract; findings requiring interpretation of arbitrary Markdown are not blockers under this one.

## Exact next steps

1. Review the task in a different agent with the `review` skill.
2. Push, wait for CI on Linux, macOS, and Windows, then accept.

## Blockers / open questions

- Decided by the user on 2026-12-31 (`TASK.md`, Context): one standard format for project facts, no interpretation of other wording or Markdown, and a limit on which findings block (D-012, E-028, item 5).
- Decided by the user on 2026-12-27: the version is `0.2.0.dev0` until the user releases `0.2.0` (D-010). Without `--template-path` this checkout stops with an error, as intended.
- Unverified: the terminal questions and the starter on macOS and Windows; only CI's automated tests cover them there.
- `test_starter_commands_work` runs the real uv and downloads packages when uv's cache is empty.
- Known limitation: printed commands are quoted for POSIX shells, and for PowerShell on Windows. In cmd.exe a path containing the name of a set variable between percent signs is expanded; cmd.exe has no quoting for that.

## Relevant decisions

- D-012 (standard format; supersedes D-011), D-002 (runtime dependency), D-006 and D-007 (`newproj adopt`)
- D-010 (development version between releases)
- E-028 (this change)
