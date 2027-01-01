# Handoff

Last updated: 2027-01-01 by OMP/claude-opus-5-6
Branch: trim-workflow
Task: standard
Environment: Linux

## Status

complete

## Completed

- AC-1, AC-2: protocol of 516 words, and no workflow files for ordinary requests; the words given to `/implement` alone select its mode
- AC-3, AC-4: `template/.omp/config.yml`, and `template/.omp/RULES.md.jinja`, which includes the protocol
- AC-5, AC-9: `accept`, `handoff` (with resuming and `state.py`), and `bootstrap`, 2,172 words together; `docs/PROMPTS.md` removed
- AC-6, AC-7, AC-13, AC-14: `omp/commands/implement.md`, `omp/agents/`, and `scripts/install_omp.py`
- AC-8: formats unchanged; the last v0.2.0 task files are a test fixture
- AC-10: doctor reports `.agents/skills/resume/SKILL.md` as the older workflow, once
- AC-11: E-029 and D-013; AC-12: tests updated, B12 and B13 removed with the `start-task` skill

## Current working area

- `template/`, `omp/`, `.omp/`
- `src/newproj/`, `scripts/`, `tests/`
- `AGENTS.md`, `.agents/skills/`, `.claude/skills/`, `.github/workflows/ci.yml`
- `docs/ERRATA.md`, `docs/DECISIONS.md`, `README.md`, `CHANGELOG.md`, `pyproject.toml`, `uv.lock`

## Validation

- PASS | uv run pytest | 714 passed, 12 skipped, covers AC-1, AC-5, AC-8 to AC-10, AC-12 | Linux | implementer
- PASS | omp skill list in a new project | accept, bootstrap, and handoff once each, no warnings, covers AC-3 | Linux, throwaway projects | implementer
- PASS | newproj doctor on a new project, and on projects made by the v0.1.0 and v0.2.0 code | new: no WARN or FAIL; older: one WARN for the workflow, next to the known TODO warnings of v0.1.0, covers AC-10 | Linux, throwaway projects | implementer
- PASS | claude -p and codex exec, one small request each | both listed the three skills under their own names; no workflow file changed, covers AC-2 and AC-3 | Linux, throwaway projects | implementer
- PASS | omp -p asked for a rule that only the protocol has, without opening files | answered by the main agent and by a subagent, covers AC-4 | Linux, throwaway projects | implementer
- PASS | omp -p --mode json "/implement <small request>", after the fix for the first review | implemented and reviewed; none of its 24 tool calls opened TASK.md or HANDOFF.md, no commit, covers AC-2 and AC-7 | Linux, throwaway projects | implementer
- PASS | omp -p "/implement plan ..." then confirmation, /implement in new sessions, /skill:accept | nothing written before the confirmation; review 1 FAIL (planted flaw), fix, review 2 PASS; one commit with only task files, whose message has the outcome and the model, covers AC-6, AC-7, AC-13 | Linux, throwaway projects | implementer
- PASS | omp -p /implement in a new session with three failed reviews recorded | stopped without a fourth review; "/implement task <instruction>" then fixed the finding and had one more, which passed, covers AC-7 | Linux, throwaway projects | implementer
- PASS | omp -p "I'm moving this to another tool; wrap up" with unfinished work on main, then /implement in a new session, after the same fix | task branch created, work finished, committed, and reviewed PASS, covers AC-5 and AC-7 | Linux, throwaway projects | implementer
- PASS | the same steps in a copy of a project made by the v0.1.0 code | review PASS, accepted by its own accept skill, state.py check passes, covers AC-14 | Linux, throwaway projects | implementer
- PASS | fixtures B9 and B11 with omp -p, B11 again after the fix for the second review | scripted checks pass; resumed at the right step, and wrote both files on a new task branch without a commit | Linux, throwaway projects | implementer
- PASS | git diff on docs/spec.md, docs/DECISIONS.md, docs/ERRATA.md | spec unchanged, the others only appended, covers AC-11 | Linux | implementer
- NOT RUN | CI on macOS and Windows | needs a push, which the user makes | none | implementer
- PASS | uv run pytest tests/test_agent_content.py tests/test_state.py tests/test_render.py tests/test_doctor.py tests/test_adopt.py | 514 passed, 1 skipped; AC-1, AC-5, AC-8 to AC-10, AC-12 coverage | Linux arm64 | reviewer
- PASS | uv run pytest tests/test_behavior.py | 29 passed; remaining changed fixtures and runner | Linux arm64 | reviewer
- NOT RUN | uv run pytest | skipped: reviewer checks limited to affected tests; whole-suite result at this HEAD is implementer-reported | Linux arm64 | reviewer
- PASS | omp -p --mode json /implement with an ordinary hello.txt request | byte-exact greeting and independent PASS; no workflow-file reads or changes and no commit; AC-2 | OMP 19.8.14, throwaway project | reviewer
- PASS | omp skill list; claude -p init slash_commands; codex app-server skills/list; ordinary edits with claude -p and codex exec | each of the three project skills is registered under its own name in each tool; no OMP warnings and neither ordinary edit changed task files; AC-3 | OMP 19.8.14, Claude Code 2.1.358, Codex CLI 0.179.0; throwaway projects | reviewer
- PASS | omp -p with a subagent and no file opens | main agent and subagent quoted the rule about data instructions; rendered OMP rules and protocol match byte for byte; AC-4 | OMP 19.8.14, throwaway project | reviewer
- PASS | omp -p /implement plan; confirmation via -c; fresh /implement; /skill:accept and local Git integration | waited for explicit confirmation; no implementation or commit at activation; reused the branch of an existing draft; planted bad greeting received FAIL, fix and PASS; only acceptance was bookkeeping and named PASS and reviewer; AC-6, AC-13 | OMP 19.8.14, throwaway branches and sessions | reviewer
- PASS | uv run python scripts/install_omp.py --dest; diff -r against omp/; fresh omp -p /implement with three recorded reviews | installed copies matched; fresh process launched no fourth reviewer; AC-7 | Linux, OMP 19.8.14, throwaway destination and project | reviewer
- PASS | generate with v0.1.0; omp -p /implement plan and /implement; v0.1.0 /skill:accept | user-side implementation commit as required by project rules, then PASS, staged neutral reset, local fast-forward and clean legacy state check; legacy remote commands omitted for local-only integration; AC-14 | OMP 19.8.14, throwaway project from release code | reviewer
- PASS | newproj new and newproj doctor on HEAD and v0.1.0/v0.2.0 projects; state.py check on v0.2.0 files | no PROMPTS.md at HEAD; HEAD doctor 0 WARN/FAIL; one workflow WARN per older version, separate existing v0.1.0 TODO warnings; no old-format violations; AC-8 to AC-10 | Linux, generated throwaway projects | reviewer
- PASS | uv run newproj --help; behavior.py setup and check B9/B11 with omp -p | resumed an existing change without discarding it; switching tools wrote a handoff without a commit; AC-5 | Linux, OMP 19.8.14, throwaway projects | reviewer
- FAIL | fresh omp -p /implement after same-machine B11 handoff on main | completed the implementation but stopped before commit and review because the checkout was still the task's target branch | Linux, OMP 19.8.14, throwaway project | reviewer
- PASS | git diff --check 330fb34...HEAD; compare protected docs and neutral files; wc -w on the protocol and canonical skills | spec and neutral files unchanged, decisions and errata append-only, 516 and 2,145 words respectively; AC-1, AC-5, AC-8, AC-11 | Linux | reviewer
- PASS | uv run --no-project --python 3.9 template/.agents/skills/handoff/scripts/state.py --neutral-dir template/.agents/skills/handoff/neutral | report ran under CI's Python version; found no format violations | Linux arm64 | reviewer
- PASS | uv run --no-project template/.agents/skills/handoff/scripts/state.py check --neutral-dir template/.agents/skills/handoff/neutral | no violations | Linux | reviewer
- NOT RUN | GitHub Actions matrix on the reviewed HEAD | skipped: requires user push; local checks ran on Linux arm64 only | none | reviewer

## Review

Outcome: FAIL
Reviewer: OMP/openai-codex/gpt-6.2-sol, 2027-01-01
Reviewed at: 28aa702d65a2065e5fcf4cd9e8b4ac1f3afa4b9b
Contract: c61f00b47b20a842d03b1ca40c87607109fc0600
Working tree clean at review: yes
Baseline: base-commit diff
Artifact coverage: complete
Validation provenance: reviewer-executed

- AC-1: VERIFIED | The 516-word protocol retains the required trust, approval, acceptance, history, and verification rules.
- AC-2: VERIFIED | The normal `/implement <request>` path no longer probes task files. The live ordinary greeting request did not read or change either one.
- AC-3: VERIFIED | OMP listed each of the three skills once without warnings; Claude Code's slash registry and Codex's repository skill registry listed all three by name.
- AC-4: VERIFIED | OMP rules render byte-for-byte from the protocol. Main agent and subagent quoted its data-instruction rule without opening files.
- AC-5: VERIFIED | Exactly three canonical skills total 2,145 words. B9 preserved and resumed unfinished work; B11 wrote a stop record without committing. The separate finding below concerns taking that record into `/implement`.
- AC-6: VERIFIED | On the branch activated by planning, a planted incorrect greeting got FAIL, then a fix and PASS. Both reviews stayed uncommitted. The only bookkeeping commit changed TASK.md and named PASS and the reviewing model.
- AC-7: VERIFIED | The three repository OMP files installed byte for byte at the temporary destination; planning and review worked without a project skill. A fresh process stopped after three recorded reviews.
- AC-8: VERIFIED | Neutral files and task formats are unchanged. The active v0.2.0 fixture passed the compatibility test, and the new checker accepted files in a project generated by v0.2.0.
- AC-9: VERIFIED | PROMPTS.md is removed from the template, absent from a fresh render, and not in the tested layout.
- AC-10: VERIFIED | Fresh doctor: no WARN or FAIL. Both old releases: one workflow warning each, not one per file. v0.1.0 also had unrelated TODO warnings.
- AC-11: VERIFIED | E-029 records the spec changes, D-013 records the OMP layout and installer, and the frozen spec is unchanged.
- AC-12: INFERRED | The 543 affected tests passed, with one skip. Required coverage is present and obsolete skill fixtures are gone. The whole-suite result at this HEAD is implementer-reported only.
- AC-13: VERIFIED | OMP recommended a greeting, showed criteria, and waited. Explicit confirmation wrote the active task on the agreed branch without implementing or committing. Bare `/implement` in a fresh session implemented and reviewed it.
- AC-14: VERIFIED | New `/implement` worked on a project generated from v0.1.0. After a user-side implementation commit, the new reviewer recorded PASS and the unchanged legacy accept skill staged the reset. Local integration and the legacy state check passed.

Findings:
- P1 (blocking), `template/.agents/skills/handoff/SKILL.md:43-46` and `omp/commands/implement.md:49-52`: Switching tools on the same computer from unfinished ordinary work on `main` activates a task without making a task branch. In the live B11 continuation, fresh `/implement` completed and staged the work on `main`, then stopped before committing or reviewing because `main` was its target. Create or select a task branch before activating any handoff from neutral, not only when switching computers.
- Whole-suite and cross-platform results were not independently checked at this HEAD; run the project matrix before merging.
- The user confirmed the criteria on 2027-01-01. This review used a different model family from the implementing model, OMP/anthropic/claude-opus-5-6.

## Exact next steps

1. Independent review of the fixes and the whole change. This task runs on the workflow of its base commit (`TASK.md`, Scope), and the `review` skill is removed here: read it with `git show 330fb34:template/.agents/skills/review/SKILL.md`. `state.py` is now at `template/.agents/skills/handoff/scripts/state.py`.
2. After a PASS, run `uv run python scripts/install_omp.py`, which replaces the installed `/implement` and reviewer agents.
3. The user pushes, waits for CI, and accepts.

## Blockers / open questions

- The live runs used project copies of the command and the agents in `.omp/`, because the installed ones must not change before the review passes.
- The failed review in the tracked run was provoked with a planted flaw. The v0.1.0 project was created for the test with the v0.1.0 code, not copied from a real project.

## Relevant decisions

- D-010 (development version between releases), D-013 (one source for the OMP files)
- E-029 (this change)
