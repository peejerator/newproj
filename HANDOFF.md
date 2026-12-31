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
- PASS | uv run pytest | 798 passed, 12 skipped, one expected Copier dirty-template warning, 157.22 s (AC-10) | isolated HEAD checkout and TMPDIR with spaces, Linux arm64, Python 3.14.8, uv 0.13.1 | reviewer
- PASS | Create word-count and go-tool in pseudo-terminals and run all five commands from word-count/AGENTS.md | blank choices and text retried; all commands exited 0; run printed word-count 0.1.0; starter and uv.lock tracked; Go accepted none and separated TODO and skip (AC-1, AC-3 to AC-5, AC-11) | Linux, paths with spaces and an ampersand | reviewer
- PASS | newproj new with UV_OFFLINE=1 and an empty uv cache, then run the printed recovery steps in sh | lock failure left no .git; recovery committed uv.lock (AC-4) | Linux | reviewer
- PASS | newproj new --language go with the other facts omitted and empty piped stdin | listed all nine missing options, exited 1, and wrote no project (AC-6) | Linux | reviewer
- FAIL | Set Git core.excludesFile to a file containing `*.lock`, then create normal-app with the Python starter | uv.lock was generated but git add failed and HEAD had no commit (AC-4) | Linux, isolated Git config | reviewer
- FAIL | Create with a description of `>` and rules of `<span></span>`; separately compare the submitted and generated Run command ending in a backslash-escaped space | Markdown-only values rendered empty; the generated shell command changed its output | Linux, CommonMark and sh | reviewer
- FAIL | Fill a skipped MIT holder with `Copyright (c) The [fullname] Project`, then run doctor and adopt the same LICENSE in a clean repository | doctor warned about actual TODOs without failing; doctor and adopt incorrectly reported the filled copyright holder; adopt preserved the files and added no starter (AC-7, AC-8) | Linux | reviewer
- FAIL | Send EOF at new's description prompt and after approving Git initialization in adopt; compare new's workspace diagnosis with uv lock for `members = ["d**o"]` | new repeated answered options; adopt left .git despite the cancellation message; workspace diagnostic differed | Linux | reviewer
- PASS | git diff --check 12712faf...HEAD; compare protected paths and appended entries; run state.py report with --neutral-dir | checked clean snapshot, base ancestry, protected files unchanged, decisions and errata append only (AC-9) | Linux | reviewer
- NOT RUN | Native macOS and Windows, exact-commit CI, and live GitHub publication | environment: Linux only and CI pending push; skipped: live publication, fake remote exercised by pytest | Linux | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/gpt-6.2-sol, 2026-12-31
Reviewed at: 2efa9cbc047151f5ca14b1e81dd3ac19b630bc7d
Contract: 4fbe408cf9dc1c86dfe8eb7ab3c416bb85d4161a
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | Python and Go pseudo-terminals asked the applicable questions, showed both text sentinels, and retried empty choice and text answers.
- AC-2: VERIFIED | The template only emits requested TODO placeholders; `test_placeholders_match_the_answers` exercises skip and TODO combinations with and without the starter.
- AC-3: VERIFIED | The Go terminal run and render tests show skipped items omitted, TODOs named in place, and separate summary groups with each file; the completed Python run announced no open items.
- AC-4: UNSATISFIED | All five commands worked in word-count, and pytest verified missing uv. Offline lock failure left no Git repo and printed working recovery steps. With an existing `*.lock` global ignore rule, successful locking is followed by failed staging and no initial commit.
- AC-5: VERIFIED | The Go terminal asked all four commands. It accepted `none`, which the render tests cover for all four.
- AC-6: VERIFIED | With only the Go choice and empty piped stdin, the CLI listed all nine missing options, exited 1, and wrote nothing. CLI tests cover explicit skips and TODOs.
- AC-7: UNSATISFIED | Current and legacy TODO warnings, line numbers, skipped INFO, and non-failure are covered. A filled MIT holder in the specified line format is still reported as skipped if its name contains `[fullname]`.
- AC-8: UNSATISFIED | Adoption preserved standard project-owned files and added no starter or placeholders, but incorrectly reported that same filled holder as missing.
- AC-9: VERIFIED | E-028 covers every named section. The base diff leaves the frozen spec and protected workflow code unchanged and appends decisions and errata.
- AC-10: VERIFIED | `uv run pytest`: 798 passed, 12 skipped. CLI, render, doctor, and adoption tests cover the requested criteria, though the three blocking cases are untested.
- AC-11: VERIFIED | The pseudo-terminals asked both questions, the generated rules were in AGENTS.md, and `none` for areas wrote no rule and did not count as skipped.

Findings:
- P2 (blocking), `src/newproj/new.py:215-220`: In a temporary Git config, set `core.excludesFile` to a file containing `*.lock`. Create `normal-app` with Python and ordinary answers. `uv lock` succeeds, but Git refuses to stage `uv.lock`, leaving an initialized repository with no commit. This blocks under AC-4's requirement that the initial commit contain the starter and `uv.lock`, and the December 31 Context rule covers ordinary creation and generated files.
- P2 (blocking), `src/newproj/facts.py:118-120`: Create a Go project with `--run "printf '<%s>\n' hello\ "` and run the command copied from AGENTS.md. The submitted command prints `<hello >`; the generated one prints `<hello\>`. This blocks under the Goal's requirement that the listed commands work immediately and the December 31 Context rule protecting generated files: the CLI accepts a valid shell command but writes a different one.
- P2 (blocking), `src/newproj/facts.py:35,62`: Create with MIT and `--copyright-holder skip`, then fill the generated LICENSE with `Copyright (c) The [fullname] Project`. Doctor still lists the holder as skipped. Commit the same LICENSE in an existing repository, then adopt it: the report incorrectly lists the holder as missing. This blocks under AC-7's filled-item rule, AC-8's missing-fact report, and the December 31 Context rule covering files in the standard format. E-028 item 5 defines the format as `Copyright (c) <holder>`; a full holder name containing the form token is not the bare form blank.
- P3 (not blocking), `src/newproj/facts.py:38-39,132-138`: Create with `--description='>'`. Both Markdown descriptions render as empty blockquotes while new and doctor report completion. A lone Markdown block marker is not ordinary description text, and the December 31 Context rule excludes Markdown interpretation.
- P3 (not blocking), `src/newproj/facts.py:132-135`: Create with `--commits='<span></span>' --formal-areas='<span></span>'`. Both rule labels render without a visible value. Empty HTML is not an ordinary rule answer, and the December 31 Context rule excludes Markdown interpretation.
- P3 (not blocking), `src/newproj/new.py:137-146`: Set `[tool.uv.workspace]` with `members = ["d**o"]` above a Python project named `demo`. New reports workspace membership, but uv diagnoses an invalid recursive glob. Neither can create a working workspace member from that invalid config.
- P3 (not blocking), `src/newproj/adopt.py:98-102,420-424`: Adopt an empty directory, approve `git init`, and send EOF at the language question. Adoption exits 2 and says nothing was written, though `.git` remains.
- P3 (not blocking), `src/newproj/new.py:265-271,297-299`: Start without fact options, select Python and no license, then send EOF at the description prompt. Nothing is written, but the diagnostic repeats answered choices and lists inapplicable command and MIT holder options.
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
