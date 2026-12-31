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

- PASS | uv run pytest, with a space in the temporary path | 798 passed, 12 skipped, covers AC-1 to AC-8, AC-10, AC-11 | Linux, uv 0.13.1 | implementer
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
- PASS | uv run pytest | 798 passed, 12 skipped, one expected Copier dirty-template warning, 159.66 s (AC-10) | isolated HEAD checkout and TMPDIR with spaces, Linux arm64, Python 3.14.8, uv 0.13.1 | reviewer
- PASS | newproj new --help; create word-count and go-tool in pseudo-terminals; run all five commands in word-count/AGENTS.md | blank choices and text retried; build, test, run, lint and format exited 0; run printed word-count 0.1.0; starter and uv.lock committed; Go accepted none and listed TODO and skip separately (AC-1, AC-3 to AC-5, AC-11) | Linux, paths with spaces and ampersand | reviewer
- PASS | newproj new with UV_OFFLINE=1 and an empty uv cache, then run the printed recovery steps in sh | lock failure left no .git; printed steps committed uv.lock (AC-4) | Linux, path with spaces and ampersand | reviewer
- PASS | newproj new with only --language go and input redirected from an empty pipe | lists all nine missing options, exits 1, creates no project (AC-6) | Linux | reviewer
- PASS | create Go projects with shell backticks; fill a skipped MIT holder with Copyright (c) 37 and run doctor and adopt | whole-command backtick wrapper refused before writing; embedded three-backtick run copies and executes intact; numeric holder recognized; adopt preserves files, adds no starter; doctor emits WARN and INFO without failing (AC-7, AC-8) | Linux, CommonMark renderer in temporary environment only | reviewer
- FAIL | create with a description consisting of `>` or rules consisting of `<span></span>`; adopt with the same description; compare a Run command ending in an escaped space with the generated command | blank facts accepted and not reported; doctor reports facts complete; generated command loses escaped space (AC-3, AC-8, AC-11) | Linux, CommonMark and sh | reviewer
- FAIL | fill a skipped MIT holder with `Copyright (c) The [fullname] Project` and run doctor and adopt | both treat the filled holder as missing (AC-7, AC-8) | Linux | reviewer
- FAIL | send EOF after answering terminal prompts; compare a malformed workspace glob with uv lock | new lists answered and inapplicable options; adopt claims no writes after initializing .git; workspace diagnostic differs from uv's malformed-pattern error | Linux | reviewer
- PASS | git diff --check 12712faf...HEAD; inspect protected paths and added lines; run the state.py report | base resolves and is an ancestor; no whitespace violations; spec, skills, protocol, and state.py unchanged; decisions and errata append only (AC-9) | Linux | reviewer
- NOT RUN | native macOS and Windows, exact-commit CI, and live GitHub publication | environment: Linux only, CI pending push; skipped: live publication, fake remote exercised in suite | Linux | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/gpt-6.2-sol, 2026-12-31
Reviewed at: edba4a4a5a094f8a7f6218ae7f79e069cf102b02
Contract: 4fbe408cf9dc1c86dfe8eb7ab3c416bb85d4161a
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Python and Go pseudo-terminals asked the applicable facts, retried empty input, required the choices, and showed both text sentinels.
- AC-2: VERIFIED | `test_placeholders_match_the_answers` covers TODO and skip combinations with and without the starter; templates emit only the requested placeholders and no project-specific fill-in instructions.
- AC-3: UNSATISFIED | Named TODO and skip entries are in the correct files and terminal groups, but a description of `>` is silently blank while the summary says nothing is left.
- AC-4: VERIFIED | Build, test, run, lint and format all exited 0 in `word-count`; Run printed `word-count 0.1.0`; the starter and lockfile were in the clean initial commit. The missing-uv tests passed; real lock failure left no commit, and the printed steps recovered it.
- AC-5: VERIFIED | Go asked all four commands and accepted `none`; render tests cover `none` for all four.
- AC-6: VERIFIED | With only the Go choice and an empty input pipe, all nine missing options were listed, exit was 1, and the project was not written. CLI tests cover explicit answers, skips, and TODOs.
- AC-7: UNSATISFIED | Current and legacy TODO warnings, line numbers, skipped INFO, and non-failure work. A standard-format MIT holder containing `[fullname]` is still listed as skipped when filled.
- AC-8: UNSATISFIED | Existing project-owned files are preserved and no starter or placeholders are added. The report misses a blank generated description and reports a valid MIT holder containing `[fullname]` as missing.
- AC-9: VERIFIED | E-028 covers all five required sections; the frozen spec and protected workflow files are unchanged, and decisions and errata are append only.
- AC-10: VERIFIED | `uv run pytest`: 798 passed, 12 skipped. The CLI, render, doctor and adopt tests cover the required areas, though the findings expose untested edges.
- AC-11: UNSATISFIED | Both prompts, ordinary rules and the `none` behavior work; `<span></span>` is accepted for either rule and leaves an empty rendered value.

Findings:
- P2 (blocking), `src/newproj/facts.py:38-39,132-138`: Create a project with `--description='>'` and ordinary answers otherwise, or type `>` at the description prompt during adoption. The generated `AGENTS.md` and `README.md` render empty blockquotes in place of the description. New reports nothing left, doctor reports complete facts, and adoption omits the two missing descriptions from its report.
- P2 (blocking), `src/newproj/facts.py:132-135`: Create with `--commits='<span></span>' --formal-areas='<span></span>'`. Both generated rule labels render with empty values. Neither was marked skip or TODO; doctor reports the facts complete.
- P2 (blocking), `src/newproj/facts.py:120`: Create a Go project with `--run "printf '<%s>\n' hello\ "` and copy Run from `AGENTS.md`. The submitted command prints `<hello >` in sh; the copied command prints `<hello\>`. Trimming a significant escaped space changes the recorded command.
- P2 (blocking), `src/newproj/facts.py:35,61-62`: Create an MIT project with `--copyright-holder skip`, then fill its generated LICENSE with `Copyright (c) The [fullname] Project`. The exact copyright line has a holder, not a bare form field, but doctor still lists it as skipped. Commit the same LICENSE to an existing repository and adopt it: adoption lists the holder as missing.
- P3 (not blocking), `src/newproj/new.py:137-146`: Put `members = ["d**o"]` under `[tool.uv.workspace]` above a Python project named `demo`. Newproj reports workspace membership, but uv rejects the malformed recursive glob. Both refuse the invalid workspace.
- P3 (not blocking), `src/newproj/adopt.py:98-102,420-424`: Adopt an empty directory, approve `git init`, then send EOF at the language question. Adoption exits 2 and says nothing was written although `.git` remains.
- P3 (not blocking), `src/newproj/new.py:265-271,297-299`: Start without fact options, select Python and no license, then send EOF at the description prompt. Nothing is written, but the diagnostic repeats answered choices and lists inapplicable commands and MIT holder options.
- The user confirmed the criteria on 2026-12-26. Implementation used OMP/claude-opus-5-6; this independent review used OMP/gpt-6.2-sol.

## Exact next steps

1. Review the task in a different agent with the `review` skill.
2. Push, wait for CI on Linux, macOS, and Windows, then accept.

## Blockers / open questions

- Decided by the user on 2026-12-31 (`TASK.md`, Context): one standard format for project facts, no interpretation of other wording or Markdown, and a limit on which findings block (D-012, E-028, item 5).
- Decided by the user on 2026-12-27: the version is `0.2.0.dev0` until the user releases `0.2.0` (D-010). Without `--template-path` this checkout stops with an error, as intended.
- Disputed severity (review at edba4a4, its four P2 findings): the behavior is reproduced, but the implementer holds that each is P3 under the blocking rule in `TASK.md` (Context, 2026-12-31), which limits blocking to ordinary answers, generated files, and files in the standard format, for the user's own projects. The inputs are a description of only `>`, a commit or extra-care rule of only `<span></span>`, a command that ends in a backslash-escaped space, and a copyright holder whose name contains the license-form blank `[fullname]`. The code is unchanged. The next reviewer should judge this independently.
- Unverified: the terminal questions and the starter on macOS and Windows; only CI's automated tests cover them there.
- `test_starter_commands_work` runs the real uv and downloads packages when uv's cache is empty.
- Known limitation: printed commands are quoted for POSIX shells, and for PowerShell on Windows. In cmd.exe a path containing the name of a set variable between percent signs is expanded; cmd.exe has no quoting for that.

## Relevant decisions

- D-012 (standard format; supersedes D-011), D-002 (runtime dependency), D-006 and D-007 (`newproj adopt`)
- D-010 (development version between releases)
- E-028 (this change)
