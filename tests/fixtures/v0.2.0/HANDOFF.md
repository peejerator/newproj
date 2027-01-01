# Handoff

Last updated: 2027-01-01 by OMP/claude-opus-5-6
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

- PASS | uv run pytest, with a space in the temporary path | 804 passed, 12 skipped, covers AC-1 to AC-8, AC-10, AC-11 | Linux, uv 0.13.1 | implementer
- PASS | newproj new word-count in a pseudo-terminal with Python, then every command its AGENTS.md lists | all exit 0, working tree clean after them, covers AC-1 and AC-4 | Linux, uv 0.13.1 | implementer
- PASS | git diff 12712faf -- docs/spec.md | empty, covers AC-9 | Linux | implementer
- PASS | newproj new with 17 names special to uv, ruff, or the starter (foo-stubs, version, app, node-modules, ...), then the listed commands | all exit 0, covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new with 53 risky Python project names (ignored directories, standard library modules, tool names), then the listed commands | all exit 0, package committed, covers AC-4; activate was among them and is refused since then | Linux, uv 0.13.1 | implementer
- PASS | newproj new inside a uv workspace as a member and as an excluded directory, and with the name activate | refused before writing with the parent uv.lock unchanged; created when excluded; name refused; covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | the uv workspace check compared with the real uv for 164 combinations of members, exclude, and directory, absolute patterns included | same result in 162; in the other 2 uv fails and newproj refuses; covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new and newproj adopt without --template-path | stop with an error, nothing written (D-010) | Linux | implementer
- PASS | newproj adopt on a repository with a few facts in the standard format | lists each other fact with the line to write, and the TODO by line, covers AC-8 | Linux | implementer
- PASS | the fact check on the user's eight local projects that have these files, read only | no crash; the two TODOs from the old template found; reworded or absent facts listed | Linux | implementer
- PASS | CI run 53068044365 at 27f3551: uv run pytest and state.py under Python 3.9 | 804 passed, 12 skipped on each system; on Windows the PowerShell quoting and cd tests ran, and the 12 POSIX shell cases were skipped | GitHub Actions on Linux, macOS, and Windows | implementer
- PASS | uv run pytest | 804 passed, 12 skipped, 2 expected Copier dirty-template warnings, 160.53 s (AC-10) | isolated HEAD clone, TMPDIR with spaces, Linux arm64, Python 3.14.8, uv 0.13.1 | reviewer
- PASS | Create word-count and go-tool in pseudo-terminals and run every command listed in the Python AGENTS.md | blank choice and text answers retried; all five commands exited 0; run printed word-count 0.1.0; initial commit contained the starter and lock and the worktree stayed clean; Go accepted none and reported TODO and skip separately (AC-1, AC-3 to AC-5, AC-11) | Linux, paths with spaces and an ampersand, `tests/` and `*.lock` globally ignored plus Git template `info/exclude` | reviewer
- PASS | Force an offline lock failure with an empty UV_CACHE_DIR, run the printed recovery commands, clone and run uv run pytest -q | no initial commit on failure; recovery committed the staged test and the lock; 1 passed in the clone (AC-4) | Linux, global Git ignores and `init.templateDir` with `tests/` in `info/exclude` | reviewer
- PASS | Create a Python project from a template checkout with an uncommitted README edit, inspect the commit, and run uv run pytest -q | starter test committed, 1 passed (AC-4) | Linux, global Git ignores and `init.templateDir` with `tests/` in `info/exclude` | reviewer
- PASS | Run new with only --language go and piped stdin; run doctor before and after filling TODOs and skips; adopt with a filled MIT holder and missing build line | new listed nine missing options without writes; doctor identified both descriptions by line and both unfilled skips, then cleared them; adopt named the missing build fact, preserved AGENTS.md, README.md, and LICENSE, and added no starter (AC-6 to AC-8) | Linux | reviewer
- FAIL | Try empty-rendering Markdown, EOF in new and adopt, and an invalid d**o uv workspace glob | reproduced the four nonblocking findings below | Linux, pseudo-terminals and real uv | reviewer
- PASS | git diff --check 12712faf...HEAD; compare protected paths and accepted decisions and errata; run state.py report with --neutral-dir | base is an ancestor; protected paths are unchanged; decisions and errata are append only; only HANDOFF.md differs from the implementation commit (AC-9) | Linux | reviewer
- PASS | uv run --no-project template/.agents/skills/resume/scripts/state.py check --neutral-dir template/.agents/skills/handoff/neutral | No violations found | Linux | reviewer
- NOT RUN | Native macOS and Windows, CI on the exact reviewed commit, and live GitHub publication | environment: Linux only and no exact-commit CI result independently verified; skipped: live publication, exercised with a local fake remote in pytest | Linux | reviewer

## Review

Outcome: PASS
Reviewer: OMP/gpt-6.2-sol, 2026-12-31
Reviewed at: 81e682f0d4d80bd7476c45b2b966f8b58d28d2bb
Contract: 4fbe408cf9dc1c86dfe8eb7ab3c416bb85d4161a
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Python and Go pseudo-terminals asked every applicable fact; text prompts showed both sentinels. Python retried blank language, license, MIT holder, and description.
- AC-2: VERIFIED | Render tests exercise ordinary answers, all-skip, all-TODO and per-fact combinations with and without the starter. Only explicit TODO answers produce placeholders; the previous fill-in prompts for conventions and environment are gone.
- AC-3: VERIFIED | The Go and noninteractive MIT runs showed omissions and named placeholders in place and separate file-specific summary lists. The ordinary Python run printed "Nothing is left to fill in."
- AC-4: VERIFIED | All five listed Python commands exited 0; run printed word-count 0.1.0. The first commit contained the package, test, manifest, and uv.lock. The suite verifies no writes when uv is missing. Real offline failure and printed recovery produced a usable clone, and the dirty-template reproduction retained the test even with both types of Git ignore in effect.
- AC-5: VERIFIED | Go prompted for all four commands and accepted `none`; the terminal tests cover all four answers without a starter.
- AC-6: VERIFIED | A piped invocation with only Go chosen listed nine missing options, exited 1, and wrote nothing. Noninteractive MIT creation exercised both sentinel answers through options.
- AC-7: VERIFIED | Doctor warned by file and line, listed still-missing skips as INFO, returned 0, and cleared the diagnostics once the facts were filled in standard format. Pytest verifies earlier template placeholders.
- AC-8: VERIFIED | Adoption preserved AGENTS.md, README.md, and LICENSE byte for byte, named the missing build line without creating a placeholder, recognized the filled MIT holder, and added no starter. Pytest also covers noninteractive and terminal adoption.
- AC-9: VERIFIED | E-028 records all five specified sections. The base diff leaves the frozen spec, skills, protocol, and state.py unchanged; decisions and errata append entries only.
- AC-10: VERIFIED | `uv run pytest` collected 816 tests: 804 passed, 12 skipped. The terminal, rendering, real starter, noninteractive, doctor, and adopt tests cover AC-1 to AC-8 and AC-11.
- AC-11: VERIFIED | Terminal runs asked both questions and wrote the selected commit rule. Go wrote the payments rule; Python with `none` wrote no extra-care line and reported no skip.

Findings:
- P3 (not blocking), `src/newproj/facts.py:38-39,134-139`: Create with `--description='>' --commits='<span></span>' --formal-areas='<span></span>'`. These nonstandard Markdown answers can render with no visible text. They are outside the December 31 Context clause for ordinary answers and standard-format facts.
- P3 (not blocking), `src/newproj/new.py:137-146`: Put `[tool.uv.workspace]` with `members = ["d**o"]` above a Python target named `demo`. New refuses without writes but reports workspace membership; uv diagnoses invalid recursive glob syntax. The parent config is invalid.
- P3 (not blocking), `src/newproj/adopt.py:98-102,420-424`: Adopt a plain empty directory, approve `git init`, and send EOF at the language prompt. Adoption says nothing was written, but the approved `.git` initialization remains. This does not affect project-owned files.
- P3 (not blocking), `src/newproj/new.py:263-269,295-297`: Start in a terminal without fact options, choose Python and no license, and send EOF at the description prompt. Nothing is written, but the diagnostic repeats answered choices and lists inapplicable command and MIT holder options. Noninteractive missing-option reporting works.
- The two previous blockers did not reproduce at this snapshot: recovery uses the already-staged starter, and dirty-template rendering preserves the test despite both Git exclude sources.
- The user confirmed the criteria on 2026-12-26. The implementing model was OMP/claude-opus-5-6; this independent review used OMP/gpt-6.2-sol.

## Exact next steps

1. Review the task in a different agent with the `review` skill.
2. After a PASS, accept. CI passed at 27f3551; the commits after it change only `HANDOFF.md`.

## Blockers / open questions

- Decided by the user on 2026-12-31 (`TASK.md`, Context): one standard format for project facts, no interpretation of other wording or Markdown, and a limit on which findings block (D-012, E-028, item 5).
- Decided by the user on 2026-12-27: the version is `0.2.0.dev0` until the user releases `0.2.0` (D-010). Without `--template-path` this checkout stops with an error, as intended.
- On macOS and Windows, only CI's automated tests cover the terminal questions and the starter; nobody has used them there by hand.
- `test_starter_commands_work` runs the real uv and downloads packages when uv's cache is empty.
- Known limitation: printed commands are quoted for POSIX shells, and for PowerShell on Windows. In cmd.exe a path containing the name of a set variable between percent signs is expanded; cmd.exe has no quoting for that.

## Relevant decisions

- D-012 (standard format; supersedes D-011), D-002 (runtime dependency), D-006 and D-007 (`newproj adopt`)
- D-010 (development version between releases)
- E-028 (this change)
