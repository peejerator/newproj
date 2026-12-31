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
- PASS | uv run pytest | 781 passed, 12 skipped, one expected Copier dirty-template warning, 156.53 s (AC-10) | isolated snapshot of a18147f, checkout and TMPDIR with spaces, Linux arm64, Python 3.14.8, uv 0.13.1 | reviewer
- PASS | newproj --help; newproj new word-count and go-tool in pseudo-terminals; run all five commands from word-count/AGENTS.md | blank choices and text retried; build, test, run, lint and format exited 0; run printed word-count 0.1.0, starter and uv.lock committed, tree stayed clean; Go accepted none and listed TODO and skip separately (AC-1, AC-3 to AC-5, AC-11) | Linux, paths with spaces and ampersand | reviewer
- PASS | newproj new with UV_OFFLINE=1 and an empty cache; run the printed recovery steps in sh | lock failure left no .git; printed steps committed uv.lock (AC-4) | Linux, path with spaces | reviewer
- PASS | newproj new with only --language go and closed stdin; newproj new --description='- TODO: describe it' with other answers supplied | every missing option listed; the unrequested TODO answer was refused; neither wrote a project (AC-2, AC-6) | Linux | reviewer
- FAIL | newproj new with a non-Python command starting with backticks; render AGENTS.md and run the copied command in sh | submitted command printed hello; copied command printed echo (AC-3) | Linux, external Markdown renderer in temporary environment only | reviewer
- FAIL | newproj doctor on generated fact-collision projects; check an explicit skipped Run after replacing it with a standard TODO line | standard TODO still gives WARN and skipped INFO; bracketed holder is recognized; numeric holder and exact Name-shaped description are misclassified; a Run-shaped description hides an actually skipped Run (AC-7) | Linux | reviewer
- FAIL | newproj adopt on existing standard TODO and project-owned fixtures; adopt with a Run-shaped description in a pseudo-terminal | preserved existing files with no starter and listed Run ahead of 50 other TODOs; the generated Run-shaped description still hides the missing command (AC-8) | Linux | reviewer
- FAIL | send EOF after answering terminal prompts; compare a malformed workspace glob to uv lock | new lists answered or inapplicable options; adopt claims no writes after initializing .git; workspace diagnosis differs from uv's malformed-pattern error | Linux | reviewer
- PASS | git diff --check 12712faf...HEAD and inspect protected paths and added lines | no whitespace violations; spec, skills, protocol, and state.py unchanged; decisions and errata append only (AC-9) | Git, Linux | reviewer
- PASS | uv run --no-project template/.agents/skills/resume/scripts/state.py check --neutral-dir template/.agents/skills/handoff/neutral | no violations | Linux | reviewer
- NOT RUN | native macOS and Windows; exact-commit CI; live GitHub publication | environment: Linux only and CI runs after push; skipped: live publication, fake remote covered by suite | Linux | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/gpt-6.2-sol, 2026-12-31
Reviewed at: a18147ff72420eb0dd201cbe72027e7c819a9f86
Contract: 4fbe408cf9dc1c86dfe8eb7ab3c416bb85d4161a
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Real Python/Go and Go terminals showed the applicable questions and retried blanks; `tests/test_new.py:307` checks every text prompt's skip/TODO hints.
- AC-2: VERIFIED | `tests/test_render.py:446` exercises explicit TODO and skip combinations with and without the starter; the CLI refused an unrequested standard TODO, and the added instructions contain no instruction to fill in another fact later.
- AC-3: UNSATISFIED | Explicit TODOs and skips are normally separate and file-labeled, but a Run-shaped description puts a `- Run:` fact line in `AGENTS.md` when the summary says Run was left out; a command beginning with backticks also changes when copied from the generated page.
- AC-4: VERIFIED | All five Python/MIT starter commands exited 0; `uv run word-count` printed `word-count 0.1.0`, and the initial commit contained the starter and lockfile. Missing-uv tests passed; offline lock failure left no commit and the printed recovery worked.
- AC-5: VERIFIED | The Go terminal asked all four command questions and accepted `none`; `tests/test_render.py:446` exercises `none` for each command.
- AC-6: VERIFIED | Closed stdin with only the Go choice listed all applicable missing options without creating a directory; CLI tests cover explicit answers, skips and TODOs.
- AC-7: UNSATISFIED | Current and legacy TODO warnings carry file and line; a later TODO in a skipped Run stays WARN plus INFO without failure. But a Run-shaped description suppresses missing Run INFO, and generated descriptions and holders can be falsely reported as unfilled.
- AC-8: UNSATISFIED | Adoption preserved project files, added neither starter nor placeholders, and listed Run before truncating unrelated TODOs. A terminal adoption with a Run-shaped description still omits the unfilled Run command.
- AC-9: VERIFIED | E-028 covers every required section; frozen spec and protected workflow files are unchanged; decisions and errata are append only.
- AC-10: VERIFIED | `uv run pytest`: 781 passed, 12 skipped. The new, render, doctor and adopt tests cover the required criterion areas, though they miss the failure cases below.
- AC-11: VERIFIED | The Go session wrote agent and payments rules; Python wrote the user rule, and `none` added no extra-care rule and no skip entry.

Findings:
- P2 (blocking), `template/AGENTS.md.jinja:28-31`: Create a non-Python project with ``--run '`printf echo` hello'``. The leading backtick is treated as preformatted Markdown; the copied command is `printf echo hello` and prints `echo`, while the submitted command prints `hello`. A fixed double-backtick delimiter also fails when the command itself contains double backticks. This is rendering of newly generated files, not a request for doctor to parse arbitrary Markdown.
- P2 (blocking), `src/newproj/facts.py:62-63`, `template/AGENTS.md.jinja:10-11`, `src/newproj/adopt.py:348-349`: Create a Go project with `--description '- Run: make run' --run skip`. `## Commands` has no Run line, but the description becomes an exact `- Run:` fact line under `## Project`, so doctor suppresses skipped INFO. Likewise, adopt an empty Git repository in a terminal with that description: the report omits the Run command although `## Commands` is empty.
- P2 (blocking), `src/newproj/facts.py:95-104`: Create with the description ``Name: `Acme Sync` ``. Both files receive the answer, but doctor says `AGENTS.md` lacks a standard description because the matcher discards every Name-shaped line instead of just the generated name.
- P2 (blocking), `src/newproj/facts.py:59-61`: Create with `--license MIT --copyright-holder '37'`. The program accepts an explicit holder and emits `Copyright (c) 37`, then doctor flags the holder as not in the standard format. The contract's exact format does not require alphabetic characters; validation and detection disagree on newly generated text.
- P3 (not blocking), `src/newproj/new.py:137-146`: Put `members = ["d**o"]` under `[tool.uv.workspace]` above a Python project named `demo`. Newproj reports workspace membership, but uv rejects the malformed recursive glob. Both refuse this invalid workspace.
- P3 (not blocking), `src/newproj/adopt.py:98-102,420-424`: Adopt an empty directory, approve `git init`, then send EOF at the language question. Adoption exits 2 and says nothing was written although `.git` remains.
- P3 (not blocking), `src/newproj/new.py:265-271,297-299`: Start without fact options, select Python and no license, then send EOF at the description prompt. Nothing is written, but the diagnostic repeats the answered choices and lists inapplicable commands and MIT holder options.
- The user confirmed the criteria on 2026-12-26. Implementation used OMP/claude-opus-5-6; this independent review used OMP/gpt-6.2-sol.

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
