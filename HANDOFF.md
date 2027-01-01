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

- PASS | uv run pytest, with a space in the temporary path | 803 passed, 12 skipped, covers AC-1 to AC-8, AC-10, AC-11 | Linux, uv 0.13.1 | implementer
- PASS | newproj new word-count in a pseudo-terminal with Python, then every command its AGENTS.md lists | all exit 0, working tree clean after them, covers AC-1 and AC-4 | Linux, uv 0.13.1 | implementer
- PASS | git diff 12712faf -- docs/spec.md | empty, covers AC-9 | Linux | implementer
- PASS | newproj new with 17 names special to uv, ruff, or the starter (foo-stubs, version, app, node-modules, ...), then the listed commands | all exit 0, covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new with 53 risky Python project names (ignored directories, standard library modules, tool names), then the listed commands | all exit 0, package committed, covers AC-4; activate was among them and is refused since then | Linux, uv 0.13.1 | implementer
- PASS | newproj new inside a uv workspace as a member and as an excluded directory, and with the name activate | refused before writing with the parent uv.lock unchanged; created when excluded; name refused; covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | the uv workspace check compared with the real uv for 164 combinations of members, exclude, and directory, absolute patterns included | same result in 162; in the other 2 uv fails and newproj refuses; covers AC-4 | Linux, uv 0.13.1 | implementer
- PASS | newproj new and newproj adopt without --template-path | stop with an error, nothing written (D-010) | Linux | implementer
- PASS | newproj adopt on a repository with a few facts in the standard format | lists each other fact with the line to write, and the TODO by line, covers AC-8 | Linux | implementer
- PASS | the fact check on the user's eight local projects that have these files, read only | no crash; the two TODOs from the old template found; reworded or absent facts listed | Linux | implementer
- PASS | CI run 53065256793 at 273d5d2: uv run pytest and state.py under Python 3.9 | 803 passed, 12 skipped on each system; on Windows the PowerShell quoting and cd tests ran, and the 12 POSIX shell cases were skipped | GitHub Actions on Linux, macOS, and Windows | implementer
- PASS | uv run pytest | 803 passed, 12 skipped, one expected Copier dirty-template warning, 161.31 s (AC-10) | isolated HEAD snapshot, TMPDIR with spaces, Linux arm64, Python 3.14.8, uv 0.13.1 | reviewer
- PASS | Create word-count and go-tool in pseudo-terminals and run all five listed Python commands | blank choice and text answers retried; all commands exited 0; run printed word-count 0.1.0; clean-template initial commit contained the starter and lock; Go accepted none and reported TODO and skip separately (AC-1, AC-3 to AC-5, AC-11) | Linux, paths with spaces and an ampersand, global `tests/` and `*.lock` ignores | reviewer
- PASS | Create a Python project with UV_OFFLINE=1 and an empty UV_CACHE_DIR, then run the printed recovery steps with normal uv access | failure left no .git; recovery tracked the starter and lock despite core.excludesFile rules (AC-4) | Linux, clean template | reviewer
- FAIL | Repeat lock failure and recovery with `tests/` in `init.templateDir`'s info/exclude; clone and run `uv run pytest` | recovery committed uv.lock but omitted tests/test_main.py; clone's pytest exited 5 (AC-4) | Linux, isolated Git config | reviewer
- FAIL | Create from a template with an unrelated uncommitted README edit and a global `tests/` ignore, then run `uv run pytest` | creation succeeded and committed uv.lock but omitted tests/test_main.py; pytest exited 5 (AC-4) | Linux, isolated Git config | reviewer
- PASS | Run new with only `--language go` and piped stdin; run doctor before and after filling TODOs and skips; adopt with the filled MIT holder and a missing build line | new listed nine missing options without writes; doctor identified TODOs by line and skips by fact then cleared both; adopt identified the missing build fact, preserved existing files, and added no starter (AC-6 to AC-8) | Linux | reviewer
- FAIL | Try empty-rendering Markdown values, EOF during new and adopt, and an invalid `d**o` uv workspace glob | confirmed the four P3 findings below | Linux, real terminals and uv | reviewer
- PASS | git diff --check 12712faf...HEAD; compare protected paths and appended entries; run state.py report with --neutral-dir | base is an ancestor; protected files are unchanged; decisions and errata are append only; only HANDOFF.md differs from the reported CI commit (AC-9) | Linux | reviewer
- NOT RUN | Native macOS and Windows, CI on the exact reviewed commit, and live GitHub publication | environment: Linux only and no exact-commit run verified; skipped: live publication, fake remote exercised by pytest | Linux | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/gpt-6.2-sol, 2026-12-31
Reviewed at: cde9896b17642899dc36f197162726c4b547807f
Contract: 4fbe408cf9dc1c86dfe8eb7ab3c416bb85d4161a
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Python and Go terminal runs asked all applicable questions, showed both sentinels on text prompts, and retried empty choice and text answers.
- AC-2: VERIFIED | Render tests cover answer, skip, and TODO combinations with and without the starter; only explicit TODO answers create project-fact placeholders.
- AC-3: VERIFIED | The Go run and render tests show skipped facts omitted and named TODOs in place. The final output separates them by file; the Python run reported no open items.
- AC-4: UNSATISFIED | All five listed Python commands worked with a clean template, and the successful initial commit contained the starter and uv.lock. Missing uv preflight passed in pytest. Recovery now handles core.excludesFile, but both failures below omit the starter test and make its listed command exit 5.
- AC-5: VERIFIED | Go prompted for build, test, run, and lint and accepted `none` for all four.
- AC-6: VERIFIED | With only Go chosen and piped stdin, new listed all nine missing options, exited 1, and wrote nothing. CLI tests cover option-based skips and TODOs.
- AC-7: VERIFIED | Doctor warned by file and line, reported still-missing skips as INFO, exited 0, and dropped the diagnostics after filling those fields in standard format. The suite checks legacy placeholders.
- AC-8: VERIFIED | Adoption preserved existing project-owned files, named a missing build fact without writing a placeholder, recognized the filled holder, and did not add a starter.
- AC-9: VERIFIED | E-028 covers all five named sections. The base diff leaves the frozen spec and protected workflow files unchanged and appends decisions and errata.
- AC-10: VERIFIED | `uv run pytest` passed: 803 passed, 12 skipped. Tests cover AC-1 to AC-8 and AC-11, but miss the two AC-4 combinations below.
- AC-11: VERIFIED | Both terminal runs asked the two questions. Go wrote the selected commit and extra-care rules; Python with `none` wrote no extra-care rule and listed no skip.

Findings:
- P2 (blocking), `src/newproj/new.py:203-204`: Configure `init.templateDir` to a Git template with `tests/` in `info/exclude`. Create a Python project with ordinary answers, `UV_OFFLINE=1`, and an empty `UV_CACHE_DIR`. Restore normal uv access and run the printed recovery steps. Recovery disables core.excludesFile, not `.git/info/exclude`, so the initial commit has `uv.lock` but not the generated `tests/test_main.py`. In a clone, `uv run pytest` exits 5. This violates TASK.md AC-4's recovery and initial-commit requirements and affects generated files under the December 31 Context clause. The prior core.excludesFile-only reproduction is fixed.
- P2 (blocking), `src/newproj/source.py:124-127`, `src/newproj/new.py:329-337`: Set a global Git exclude rule `tests/`, make an unrelated uncommitted edit to the template checkout's root README, and create an ordinary Python project with `--template-path` pointing at that checkout. Copier's dirty-template staging drops the tracked starter test. New exits 0 and commits the lock without the test; its listed `uv run pytest` exits 5. This confirms the handoff's development limitation and violates TASK.md AC-4's starter and working-test requirements for generated files under the December 31 Context clause.
- P3 (not blocking), `src/newproj/facts.py:38-39,134-139`: Create with `--description='>' --commits='<span></span>' --formal-areas='<span></span>'`. All three values can render with no visible text. These are not ordinary answers; the Context clause excludes interpretation of other Markdown.
- P3 (not blocking), `src/newproj/new.py:137-146`: Set `[tool.uv.workspace]` with `members = ["d**o"]` above a Python target named `demo`. New reports membership; uv reports an invalid recursive glob instead.
- P3 (not blocking), `src/newproj/adopt.py:98-102,420-424`: Adopt an empty directory, approve `git init`, and send EOF at the language prompt. Adoption says nothing was written, but `.git` remains.
- P3 (not blocking), `src/newproj/new.py:267-272,299-301`: Start in a terminal without fact options, choose Python and no license, and send EOF at the description prompt. Nothing is written, but the error repeats already-answered choices and lists inapplicable command and MIT holder options.
- The user confirmed the criteria on 2026-12-26. The implementing model was OMP/claude-opus-5-6; this independent review used OMP/gpt-6.2-sol.

## Exact next steps

1. Review the task in a different agent with the `review` skill.
2. After a PASS, accept. CI passed at 273d5d2; commits after it change only `HANDOFF.md` unless this file says otherwise.

## Blockers / open questions

- Decided by the user on 2026-12-31 (`TASK.md`, Context): one standard format for project facts, no interpretation of other wording or Markdown, and a limit on which findings block (D-012, E-028, item 5).
- Decided by the user on 2026-12-27: the version is `0.2.0.dev0` until the user releases `0.2.0` (D-010). Without `--template-path` this checkout stops with an error, as intended.
- On macOS and Windows, only CI's automated tests cover the terminal questions and the starter; nobody has used them there by hand.
- Known limitation, development only: with uncommitted template changes, Copier leaves files that match the user's global ignore rules out of the rendered project.
- `test_starter_commands_work` runs the real uv and downloads packages when uv's cache is empty.
- Known limitation: printed commands are quoted for POSIX shells, and for PowerShell on Windows. In cmd.exe a path containing the name of a set variable between percent signs is expanded; cmd.exe has no quoting for that.

## Relevant decisions

- D-012 (standard format; supersedes D-011), D-002 (runtime dependency), D-006 and D-007 (`newproj adopt`)
- D-010 (development version between releases)
- E-028 (this change)
