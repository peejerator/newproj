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
- PASS | uv run pytest | 803 passed, 12 skipped, one expected Copier dirty-template warning, 203.74 s (AC-10) | isolated HEAD archive and TMPDIR with spaces, Linux arm64, Python 3.14.8, uv 0.13.1 | reviewer
- PASS | Create word-count and go-tool in pseudo-terminals and run all five commands from word-count/AGENTS.md | blank choices and text retried; all commands exited 0; run printed word-count 0.1.0; starter and lock tracked despite `*.lock` and `tests/` global ignores; Go accepted none and separated TODO and skip (AC-1, AC-3 to AC-5, AC-11) | Linux, paths with spaces and an ampersand | reviewer
- FAIL | Create a Python project with UV_OFFLINE=1 and an empty uv cache; restore the cache and run the printed recovery steps in sh | lock failure left no .git; recovery committed uv.lock but omitted the starter test under the global `tests/` ignore (AC-4) | Linux, isolated Git config | reviewer
- PASS | newproj new with `--language go`, other facts omitted, and empty piped stdin; repeat with complete options and a command with a trailing escaped space | first listed nine missing options; second rejected the command with quoting advice; neither wrote a project (AC-6) | Linux | reviewer
- PASS | Run doctor before and after filling TODO and skipped items, then adopt a repository with the same filled MIT holder | doctor warned by line without failing; filling items cleared messages; adopt accepted the holder, named a missing command, preserved the existing files, and added no starter (AC-7, AC-8) | Linux | reviewer
- FAIL | Create with `--description='>' --commits='<span></span>' --formal-areas='<span></span>'`; send EOF at new's description prompt and after approving Git initialization in adopt; compare with uv lock for `members = ["d**o"]` | Markdown values are visually empty; new repeats answered options; adopt leaves .git despite the message; the invalid workspace pattern gets the wrong diagnosis | Linux | reviewer
- PASS | git diff --check 12712faf...HEAD; compare protected paths and appended entries; run state.py report with --neutral-dir | clean snapshot, base ancestry, protected files unchanged, decisions and errata append only (AC-9) | Linux | reviewer
- NOT RUN | Native macOS and Windows, exact-commit CI, and live GitHub publication | environment: Linux only and CI pending push; skipped: live publication, fake remote exercised by pytest | Linux | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/gpt-6.2-sol, 2026-12-31
Reviewed at: 5f3be505740944419729860d22a889372398b284
Contract: 4fbe408cf9dc1c86dfe8eb7ab3c416bb85d4161a
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Python and Go pseudo-terminals asked all applicable questions, showed both text sentinels, and retried empty choice and text answers.
- AC-2: VERIFIED | Reviewed generated facts and tested skip and TODO combinations with and without the starter. Only explicit TODO answers introduce placeholders.
- AC-3: VERIFIED | The Go terminal run and render tests show skipped items omitted, named TODOs in place, and a final by-file summary. Python announced no open items.
- AC-4: UNSATISFIED | All five listed commands worked; the successful initial commit contained the starter and uv.lock despite global ignore rules. Missing uv stops before writes, and lock failure leaves no commit, but the printed recovery can make an incomplete initial commit.
- AC-5: VERIFIED | The Go terminal prompted for all four commands; it accepted `none`, and the render tests cover `none` for all four.
- AC-6: VERIFIED | With only Go chosen and empty piped stdin, the CLI listed all nine missing options, failed, and wrote nothing. CLI tests exercise option-based skips and TODOs.
- AC-7: VERIFIED | Doctor reported TODOs by line and skips as INFO without failing, and stopped reporting filled items in standard format. The suite also covers legacy TODO lines.
- AC-8: VERIFIED | Adoption preserved the existing project-owned files, reported the missing build command without adding a placeholder, accepted the filled holder, and added no starter.
- AC-9: VERIFIED | E-028 records every named section. The base diff leaves the frozen spec and protected workflow files unchanged and appends decisions and errata.
- AC-10: VERIFIED | `uv run pytest`: 803 passed, 12 skipped; CLI, render, doctor, and adopt tests cover the requested criteria, though the combined recovery and global-ignore case is missing.
- AC-11: VERIFIED | Both terminals asked the two questions. Go printed the chosen rules in AGENTS.md; Python with `none` added no extra-care rule and listed no skip.

Findings:
- P2 (blocking), `src/newproj/new.py:203`: Set `core.excludesFile` to a file containing `tests/` and create a Python project with ordinary answers, `UV_OFFLINE=1`, and an empty `UV_CACHE_DIR`. Restore normal uv access and run the printed recovery steps. The commit contains `uv.lock` but not `tests/test_main.py` because recovery only force-adds the lock. A clone lacks the test and its listed pytest command finds no tests. AC-4 requires recovery instructions that finish creation and an initial commit containing the starter and `uv.lock`; the December 31 Context clause covers generated files.
- P3 (not blocking), `src/newproj/facts.py:38-39,132-138`: Create with `--description='>' --commits='<span></span>' --formal-areas='<span></span>'`. These values render without visible text. These are not ordinary descriptions or rules; the December 31 Context clause excludes interpreting other Markdown.
- P3 (not blocking), `src/newproj/new.py:137-146`: Set `[tool.uv.workspace]` with `members = ["d**o"]` above a Python project named `demo`. New claims workspace membership; uv diagnoses an invalid recursive glob. This is a diagnostic mismatch for invalid uv configuration.
- P3 (not blocking), `src/newproj/adopt.py:98-102,420-424`: Adopt an empty directory, approve `git init`, and send EOF at the language question. Adoption says nothing was written, though `.git` remains.
- P3 (not blocking), `src/newproj/new.py:266-272,298-300`: Start in a terminal without fact options, select Python and no license, then send EOF at the description prompt. Nothing is written, but the diagnostic repeats answered choices and lists inapplicable command and MIT holder options.
- At this snapshot the prior successful-path global-ignore failure is fixed, an escaped trailing space is rejected with quoting advice rather than silently changed, and the filled `The [fullname] Project` holder is recognized by doctor and adopt.
- The user confirmed the criteria on 2026-12-26. Implementation used OMP/claude-opus-5-6; this independent review used OMP/gpt-6.2-sol.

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
